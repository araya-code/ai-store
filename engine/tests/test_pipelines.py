import asyncio
import copy
import json

import pytest

from aistore_engine import backends, catalog, hardware, jobs, pipelines, voiceclone
from conftest import make_hw, make_model, set_installed, variant

FILES = sorted((catalog.paths.CATALOG_DIR / "pipelines").glob("*.json"))


@pytest.fixture(autouse=True)
def pc(monkeypatch):
    monkeypatch.setattr(hardware, "detect", lambda force=False: make_hw(vram=12, ram=32))


@pytest.mark.parametrize("file", FILES, ids=lambda f: f.stem)
def test_shipped_pipeline_passes_check(file):
    pipe = json.loads(file.read_text(encoding="utf-8"))
    result = pipelines.check(pipe)
    assert result["ready"] is False          # nothing is installed
    # every step that needs a model is reported, in pipeline order (export has no app)
    expected = [s["id"] for s in pipe["steps"] if pipelines.STEP_TYPES[s["uses"]]["app"]]
    assert [s["step"] for s in result["steps"]] == expected
    for step in result["steps"]:
        assert step["recommended"], f"no model fits step {step['step']}"


@pytest.mark.parametrize("file", FILES, ids=lambda f: f.stem)
def test_shipped_pipeline_references_are_valid(file):
    pipe = json.loads(file.read_text(encoding="utf-8"))
    inputs = {i["id"] for i in pipe.get("inputs", [])}
    seen = {}
    for step in pipe["steps"]:
        for ref in pipelines._TPL.findall(json.dumps(step["with"])):
            parts = ref.split(".")
            if parts[0] == "inputs":
                assert parts[1] in inputs, ref
            else:
                assert parts[1] in seen, ref
                assert parts[2] in pipelines.STEP_TYPES[seen[parts[1]]]["out"] or parts[2] == "srt_text", ref
        seen[step["id"]] = step["uses"]
    assert pipe["output"] in seen


def test_shipped_catalog_has_the_same_pipelines_as_the_source_files():
    assert {p["id"] for p in catalog.pipelines()} == {f.stem for f in FILES}


@pytest.mark.parametrize("step, message", [
    ({"id": "a", "uses": "teleport"}, "Unknown step type"),
    ("llm", "Unknown step type"),
    ({"id": "a", "uses": "llm", "with": {"prompt": "  "}}, "'prompt'"),
    ({"id": "a", "uses": "edit-image", "with": {"image": "x"}}, "'instruction'"),
])
def test_check_rejects_broken_steps(step, message):
    with pytest.raises(RuntimeError, match=message):
        pipelines.check({"steps": [step]})


def clone_pipe(consent_input=True, **with_extra):
    inputs = [{"id": "words", "type": "text"}, {"id": "ref", "type": "audio"}]
    if consent_input:
        inputs.append({"id": "consent", "type": "text", "default": "yes"})
    return {"inputs": inputs, "steps": [{"id": "c", "uses": "clone-voice", "with": {
        "text": "{{inputs.words}}", "reference_audio": "{{inputs.ref}}", **with_extra}}]}


def test_check_requires_a_way_to_give_consent():
    with pytest.raises(RuntimeError, match="consent"):
        pipelines.check(clone_pipe(consent_input=False))
    assert pipelines.check(clone_pipe())["steps"]
    assert pipelines.check(clone_pipe(consent_input=False, consent="yes"))["steps"]


@pytest.fixture
def clone_run(use_catalog, monkeypatch):
    """Run a clone pipeline with the model call replaced; returns (run, calls)."""
    use_catalog(make_model("cloner", app="voice-clone"))
    set_installed("cloner")
    calls = []

    async def fake_clone(mid, text, ref, job, **kw):
        calls.append((mid, text, ref))
        return {"audio": "out.wav"}

    monkeypatch.setattr(voiceclone, "clone", fake_clone)
    ref = catalog.paths.HOME / "ref.wav"
    ref.write_bytes(b"RIFF")

    def run(pipe, **inputs):
        return asyncio.run(pipelines.run(pipe, {"words": "hi", "ref": str(ref), **inputs}, jobs.Job("t", "t")))

    return run, calls


@pytest.mark.parametrize("consent", [None, "", "no", "true", "y"])
def test_run_refuses_clone_without_consent_for_this_run(clone_run, consent):
    run, calls = clone_run
    pipe = clone_pipe(consent="yes")   # neither the step nor the input default may stand in
    inputs = {} if consent is None else {"consent": consent}
    with pytest.raises(RuntimeError, match=voiceclone.CONSENT_MESSAGE):
        run(pipe, **inputs)
    assert calls == []


def test_run_refuses_before_earlier_steps_run(clone_run, monkeypatch):
    run, calls = clone_run

    async def no_chat(*a, **k):
        raise AssertionError("ran a step before checking consent")

    monkeypatch.setattr(backends, "chat", no_chat)
    monkeypatch.setattr(pipelines, "check", lambda pipe: {"ready": True, "steps": []})
    pipe = clone_pipe()
    pipe["steps"].insert(0, {"id": "a", "uses": "llm", "with": {"prompt": "x"}})
    with pytest.raises(RuntimeError, match=voiceclone.CONSENT_MESSAGE):
        run(pipe)


def test_run_clones_with_consent(clone_run):
    run, calls = clone_run
    result = run(clone_pipe(), consent=" YES ")
    assert result["output"] == {"audio": "out.wav", "model": "cloner"}
    assert len(calls) == 1


def test_run_stops_when_a_model_is_missing(use_catalog):
    use_catalog()
    pipe = {"steps": [{"id": "a", "uses": "llm", "with": {"prompt": "x"}}]}
    with pytest.raises(RuntimeError, match="Install these first"):
        asyncio.run(pipelines.run(pipe, {}, jobs.Job("t", "t")))


def test_run_chains_outputs_and_defaults(use_catalog, monkeypatch):
    use_catalog(make_model("llm", app="chat", category="chat"))
    set_installed("llm")
    prompts = []

    async def fake_chat(mid, messages, **kw):
        prompts.append(messages[-1]["content"])
        return f"<think>hmm</think> answer{len(prompts)}"

    monkeypatch.setattr(backends, "chat", fake_chat)
    pipe = {"inputs": [{"id": "topic", "type": "text", "default": "cats"}], "steps": [
        {"id": "a", "uses": "llm", "with": {"prompt": "About {{inputs.topic}}"}},
        {"id": "b", "uses": "llm", "with": {"prompt": "Shorten: {{steps.a.text}}"}}]}
    result = asyncio.run(pipelines.run(pipe, {}, jobs.Job("t", "t")))
    assert prompts == ["About cats", "Shorten: answer1"]
    assert result["output"]["text"] == "answer2"


def test_render_missing_reference():
    with pytest.raises(RuntimeError, match="has no value"):
        pipelines._render("{{steps.nope.text}}", {"steps": {}})


def test_choose_model_prefers_the_pipeline_order_then_general_chat(use_catalog):
    use_catalog(
        make_model("coder", app="chat", category="code", quality=99),
        make_model("general", app="chat", category="chat", quality=50),
    )
    set_installed("coder", "general")
    assert pipelines.choose_model({"uses": "llm"}) == "general"
    assert pipelines.choose_model({"uses": "llm", "model": {"app": "chat", "prefer": ["coder"]}}) == "coder"
    assert pipelines.choose_model({"uses": "llm", "model": "coder"}) == "coder"
    assert pipelines.choose_model({"uses": "llm", "model": "not-installed"}) == "general"


def test_choose_model_ignores_a_pinned_model_of_the_wrong_kind(use_catalog):
    use_catalog(
        make_model("cutter", app="image-tool", run={"tool": "remove-bg"}),
        make_model("depther", app="image-tool", run={"tool": "depth"}),
    )
    set_installed("cutter", "depther")
    assert pipelines.choose_model({"uses": "depth", "model": {"id": "cutter"}}) == "depther"


# ---------------------------------------------------------------- _repair (planner output)


def repair(steps, inputs=()):
    return pipelines._repair({"inputs": copy.deepcopy(list(inputs)), "steps": copy.deepcopy(steps)})


def test_repair_cleans_ids_and_updates_references():
    p = repair(
        [{"id": "1-write", "uses": "llm", "with": {"prompt": "{{inputs.my-topic}}"}},
         {"id": "say it", "uses": "speak", "with": {"text": "{{steps.1-write.text}}"}}],
        [{"id": "my-topic", "type": "text"}])
    assert [s["id"] for s in p["steps"]] == ["s1_write", "say_it"]
    assert p["steps"][0]["with"]["prompt"] == "{{inputs.my_topic}}"
    assert p["steps"][1]["with"]["text"] == "{{steps.s1_write.text}}"
    assert p["inputs"] == [{"id": "my_topic", "type": "text", "label": "my_topic"}]


def test_repair_updates_references_to_ids_with_spaces():
    p = repair([{"id": "a", "uses": "llm", "with": {"prompt": "About {{inputs.my topic}}"}}],
               [{"id": "my topic", "type": "text"}])
    assert p["steps"][0]["with"]["prompt"] == "About {{inputs.my_topic}}"
    assert [i["id"] for i in p["inputs"]] == ["my_topic"]


def test_repair_keeps_colliding_ids_apart():
    p = repair([{"id": "a-b", "uses": "llm", "with": {"prompt": "x"}},
                {"id": "a_b", "uses": "llm", "with": {"prompt": "{{steps.a-b.text}}"}}])
    assert [s["id"] for s in p["steps"]] == ["a_b", "a_b_2"]
    assert p["steps"][1]["with"]["prompt"] == "{{steps.a_b.text}}"


def test_repair_drops_placeholders_unknown_fields_and_unused_inputs():
    p = repair([{"id": "a", "uses": "llm", "with": {"prompt": "Hello", "system": "text (optional)",
                                                    "temperature": "1"}}],
               [{"id": "unused", "type": "text"}])
    assert p["steps"][0]["with"] == {"prompt": "Hello"}
    assert p["inputs"] == []


def test_repair_fixes_a_wrong_output_name():
    p = repair([{"id": "a", "uses": "image", "with": {"prompt": "cat"}},
                {"id": "b", "uses": "upscale", "with": {"image": "{{steps.a.picture}}"}}])
    assert p["steps"][1]["with"]["image"] == "{{steps.a.image}}"


def test_repair_chains_a_step_that_ignores_the_previous_one():
    p = repair([{"id": "a", "uses": "llm", "with": {}},
                {"id": "b", "uses": "llm", "with": {"prompt": "Translate to French:  "}},
                {"id": "c", "uses": "speak", "with": {"text": "made up words"}}],
               [{"id": "note", "type": "text"}])
    assert p["steps"][0]["with"]["prompt"] == "{{inputs.note}}"
    assert p["steps"][1]["with"]["prompt"] == "Translate to French:\n\n{{steps.a.text}}"
    assert p["steps"][2]["with"]["text"] == "{{steps.b.text}}"


def test_repair_replaces_made_up_file_names():
    p = repair([{"id": "a", "uses": "remove-bg", "with": {"image": "photo.png"}},
                {"id": "b", "uses": "upscale", "with": {"image": "result.png"}}],
               [{"id": "pic", "type": "image"}])
    assert p["steps"][0]["with"]["image"] == "{{inputs.pic}}"
    assert p["steps"][1]["with"]["image"] == "{{steps.a.image}}"


def test_repair_video_after_image_animates_the_picture():
    p = repair([{"id": "a", "uses": "image", "with": {"prompt": "cat"}},
                {"id": "b", "uses": "video", "with": {"prompt": "{{steps.a.image}} waves"}}])
    assert p["steps"][1]["with"] == {"image": "{{steps.a.image}}", "prompt": "waves"}


def test_repair_video_after_image_gets_a_motion_prompt():
    p = repair([{"id": "a", "uses": "image", "with": {"prompt": "cat"}},
                {"id": "b", "uses": "video", "with": {}}])
    assert p["steps"][1]["with"] == {"image": "{{steps.a.image}}", "prompt": "gentle natural motion, cinematic"}


def test_repair_never_lets_the_planner_give_consent():
    p = repair([{"id": "c", "uses": "clone-voice", "with": {
                    "text": "hi", "reference_audio": "{{inputs.voice}}", "consent": "yes"}}],
               [{"id": "voice", "type": "audio"},
                {"id": "consent", "type": "file", "default": "yes"}])
    consent = next(i for i in p["inputs"] if i["id"] == "consent")
    assert consent["type"] == "text" and "default" not in consent
    assert p["steps"][0]["with"]["consent"] == "{{inputs.consent}}"
    assert pipelines.check(p)["steps"]


def test_repair_clones_the_users_voice_not_a_generated_one():
    p = repair([{"id": "a", "uses": "speak", "with": {"text": "hello"}},
                {"id": "c", "uses": "clone-voice", "with": {"text": "{{steps.a.audio}}"}}],
               [{"id": "me", "type": "audio"}])
    assert p["steps"][1]["with"]["reference_audio"] == "{{inputs.me}}"
    assert "consent" in [i["id"] for i in p["inputs"]]
