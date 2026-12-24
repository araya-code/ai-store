"""Pipelines: one model's output feeds the next.

A pipeline is JSON (catalog/pipelines/*.json or user-made):

  {"id": "...", "name": "...", "inputs": [{"id": "audio", "type": "audio"}],
   "steps": [
     {"id": "t", "uses": "transcribe", "model": {"app": "transcribe"}, "with": {"input": "{{inputs.audio}}"}},
     {"id": "x", "uses": "llm", "model": {"app": "chat"}, "with": {"prompt": "Translate: {{steps.t.text}}"}},
     {"id": "s", "uses": "speak", "model": {"app": "speak"}, "with": {"text": "{{steps.x.text}}"}}],
   "output": "s"}

Step types ("uses"): llm, music, image, video, transcribe, speak, remove-bg, depth,
upscale, edit-image, clone-voice, export.
Steps run one after another; each model is loaded only for its step, so an
8 GB card can run a chain of several models.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any

from . import backends, catalog, hardware, imageedit, imagetools, jobs, music, setup, state, voiceclone

STEP_TYPES = {
    "llm": {"app": "chat", "label": "Write / translate / summarize with a language model",
            "with": {"prompt": "text", "system": "text (optional)"}, "out": {"text": "text"}},
    "music": {"app": "music", "label": "Make music",
              "with": {"prompt": "text", "lyrics": "text (optional)", "seconds": "number (optional)"},
              "out": {"audio": "audio"}},
    "image": {"app": "image", "label": "Generate an image", "with": {"prompt": "text"},
              "out": {"image": "image"}},
    "video": {"app": "video", "label": "Generate a short video (from text, or from an image)",
              "with": {"prompt": "text", "image": "image (optional start frame)"}, "out": {"video": "video"}},
    "transcribe": {"app": "transcribe", "label": "Speech to text", "with": {"input": "audio",
                   "language": "text (optional)"}, "out": {"text": "text", "srt": "file"}},
    "speak": {"app": "speak", "label": "Text to speech", "with": {"text": "text", "voice": "text (optional)"},
              "out": {"audio": "audio"}},
    "remove-bg": {"app": "image-tool", "task": "remove-bg", "tool": "remove-bg", "label": "Remove the background",
                  "with": {"image": "image"}, "out": {"image": "image"}},
    "depth": {"app": "image-tool", "task": "depth-map", "tool": "depth", "label": "Create a depth map",
              "with": {"image": "image"}, "out": {"image": "image", "depth16": "image"}},
    "upscale": {"app": "image-tool", "task": "upscale", "tool": "upscale", "label": "Upscale an image 4×",
                "with": {"image": "image"}, "out": {"image": "image"}},
    "edit-image": {"app": "image-edit", "task": "image-edit", "label": "Edit an image with an instruction",
                   "with": {"image": "image", "instruction": "text"}, "out": {"image": "image"}},
    "clone-voice": {"app": "voice-clone", "task": "voice-clone", "label": "Speak in a reference voice",
                    "with": {"text": "text", "reference_audio": "audio", "consent": "yes, or use the consent input"},
                    "out": {"audio": "audio"}},
    "export": {"app": None, "label": "Send a file to Unity / Godot / Blender / a folder",
               "with": {"file": "file", "target": "export target name"}, "out": {"path": "file"}},
}

def _int(v: Any) -> int:
    try:
        return int(float(v))
    except (TypeError, ValueError, OverflowError) as e:
        raise RuntimeError(f"'{v}' is not a number") from e


_TPL = re.compile(r"\{\{\s*([a-zA-Z0-9_.\-]+)\s*\}\}")


def _render(value: Any, ctx: dict[str, Any]) -> Any:
    if isinstance(value, str):
        def sub(m: re.Match) -> str:
            cur: Any = ctx
            for part in m.group(1).split("."):
                if isinstance(cur, dict) and part in cur:
                    cur = cur[part]
                else:
                    raise RuntimeError(f"Pipeline reference '{m.group(1)}' has no value")
            return cur if isinstance(cur, str) else json.dumps(cur, ensure_ascii=False)
        whole = _TPL.fullmatch(value.strip())
        if whole:
            return sub(whole)
        return _TPL.sub(sub, value)
    if isinstance(value, dict):
        return {k: _render(v, ctx) for k, v in value.items()}
    if isinstance(value, list):
        return [_render(v, ctx) for v in value]
    return value


def choose_model(step: dict[str, Any]) -> str | None:
    """Pick an installed model for a step: explicit id, else the best installed model for its app type."""
    sel = step.get("model") or {}
    if isinstance(sel, str):
        sel = {"id": sel}
    inst = state.installed.load()
    pinned = catalog.get(sel["id"]) if sel.get("id") else None
    step_type = STEP_TYPES[step["uses"]]
    tool = step_type.get("tool")
    app = step_type["app"] if step_type.get("task") else (
        sel.get("app") or (pinned or {}).get("app") or step_type["app"])
    if sel.get("id") in inst and (not step_type.get("task") or (
            pinned and pinned.get("app") == app
            and (not tool or (pinned.get("run") or {}).get("tool") == tool))):
        return sel["id"]
    # An unavailable or incompatible pinned model falls back to the best matching installed model.
    hw = hardware.detect()
    cands = []
    for mid in inst:
        m = catalog.get(mid)
        if m and m.get("app") == app and (not tool or (m.get("run") or {}).get("tool") == tool):
            v = next((v for v in m["variants"] if v["id"] == inst[mid]["variant"]), {})
            pref = sel.get("prefer", [])
            rank = pref.index(mid) if mid in pref else len(pref)
            fit = hardware.verdict(v, hw, m.get("cpu_ok", False))["level"]
            # language steps prefer general chat models over coder/OCR/translation specialists
            cat = 0 if app != "chat" or m.get("category") == (sel.get("category") or "chat") else 1
            cands.append((rank, cat, {"great": 0, "ok": 1, "slow": 2, "no": 3}[fit], -m.get("quality", 0), mid))
    return min(cands)[-1] if cands else None


def check(pipe: dict[str, Any]) -> dict[str, Any]:
    """Which models does this pipeline need, and which are missing?"""
    need = []
    for step in pipe["steps"]:
        if not isinstance(step, dict) or step.get("uses") not in STEP_TYPES:
            raise RuntimeError(f"Unknown step type '{step.get('uses') if isinstance(step, dict) else step}'")
        uses = step["uses"]
        step_type = STEP_TYPES[uses]
        fields = step.get("with") or {}
        required = ([MAIN_IN[uses]] if uses in MAIN_IN else []) + EXTRA_REQUIRED.get(uses, [])
        for field in required:
            if not str(fields.get(field) or "").strip():
                raise RuntimeError(f"Step '{step.get('label') or step.get('id')}' needs its '{field}' filled in")
        if uses == "clone-voice" and fields.get("consent") != "yes" and not any(
                i["id"] == "consent" and i.get("type") == "text" for i in pipe.get("inputs", [])):
            raise RuntimeError(f"{voiceclone.CONSENT_MESSAGE} Add a text input named 'consent' or set with.consent to 'yes'.")
        app = step_type["app"]
        if not app:
            continue
        mid = choose_model(step)
        best = None if mid else setup.best_model(step_type.get("task") or app)
        # A pipeline may ship before its preferred model is enabled. Explain the
        # missing dependency without offering an unavailable download.
        recommendation = best
        selector = step.get("model")
        if uses == "music" and not mid and not best and isinstance(selector, dict):
            for preferred in selector.get("prefer", []):
                candidate = catalog.get(preferred)
                if candidate and candidate["app"] == app and not candidate.get("available"):
                    recommendation = {"model_id": preferred, "available": False,
                                      "name": candidate["name"] + " (coming soon)"}
                    break
        need.append({"step": step["id"], "app": app, "model": mid, "ready": mid is not None,
                     "recommended": recommendation, "suggestions": [best["model_id"]] if best else []})
    return {"ready": all(n["ready"] for n in need), "steps": need}


def export_file(src: str, target_name: str | None) -> dict[str, Any]:
    targets = state.settings.load().get("export_targets", [])
    t = next((t for t in targets if t["name"] == target_name), None) if target_name else (targets[0] if targets else None)
    if not t:
        raise RuntimeError("No export target set. Add your Unity / Godot / Blender project in Settings.")
    srcp = Path(src)
    kind = {".png": "Textures", ".jpg": "Textures", ".wav": "Audio", ".mp3": "Audio", ".glb": "Models",
            ".fbx": "Models", ".obj": "Models", ".webm": "Videos", ".mp4": "Videos", ".srt": "Text", ".txt": "Text", ".json": "Text"}.get(
        srcp.suffix.lower(), "Files")
    base = Path(t["path"])
    if t["kind"] == "unity":
        dest_dir = base / "Assets" / "AIStore" / kind
    elif t["kind"] == "godot":
        dest_dir = base / "ai_store" / kind.lower()
    else:
        dest_dir = base / kind
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / srcp.name
    shutil.copy2(srcp, dest)
    return {"path": str(dest), "target": t["name"], "kind": t["kind"]}


async def run(pipe: dict[str, Any], inputs: dict[str, Any], job: jobs.Job) -> dict[str, Any]:
    chk = check(pipe)
    if not chk["ready"]:
        missing = [f"{s['step']} needs a '{s['app']}' model"
                   + (f" (recommended: {s['recommended']['name']})" if s.get("recommended") else " (none fits this PC yet)")
                   for s in chk["steps"] if not s["ready"]]
        raise RuntimeError("Install these first: " + "; ".join(missing))
    # Consent is never a default: it must be given for this run, before any step runs.
    defaults = {i["id"]: i.get("default") for i in pipe.get("inputs", []) if "default" in i and i["id"] != "consent"}
    if any(s["uses"] == "clone-voice" for s in pipe["steps"]) and str(inputs.get("consent", "")).strip().lower() != "yes":
        raise RuntimeError(voiceclone.CONSENT_MESSAGE)
    ctx: dict[str, Any] = {"inputs": {**defaults, **inputs}, "steps": {}}
    n = len(pipe["steps"])
    job.meta["steps"] = [{"id": s["id"], "uses": s["uses"], "status": "waiting"} for s in pipe["steps"]]
    for i, step in enumerate(pipe["steps"]):
        p0, p1 = i / n, (i + 1) / n
        job.meta["steps"][i]["status"] = "running"
        job.update(p0, f"Step {i + 1}/{n}: {step.get('label') or STEP_TYPES[step['uses']]['label']}")
        args = _render(step.get("with", {}), ctx)
        mid = choose_model(step)
        uses = step["uses"]
        if uses == "llm":
            msgs = []
            if args.get("system"):
                msgs.append({"role": "system", "content": args["system"]})
            msgs.append({"role": "user", "content": args["prompt"]})
            text = await backends.chat(mid, msgs, max_tokens=int(args.get("max_tokens", 2048)))
            text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
            out = {"text": text}
        elif uses == "music":
            out = await music.generate(mid, args["prompt"], args.get("lyrics") or "",
                                       _int(args.get("seconds") or 30), -1, job, p0, p1)
        elif uses == "image":
            num = lambda k, f=int: f(args[k]) if str(args.get(k) or "").strip() else None  # noqa: E731
            out = await backends.generate_image(mid, args["prompt"], job, width=num("width", _int),
                                                height=num("height", _int), steps=num("steps", _int))
        elif uses == "video":
            num = lambda k, f=int: f(args[k]) if str(args.get(k) or "").strip() else None  # noqa: E731
            out = await backends.generate_video(mid, args["prompt"], job, width=num("width", _int),
                                                height=num("height", _int), seconds=num("seconds", float),
                                                steps=num("steps", _int), init_image=args.get("image") or None)
        elif uses == "transcribe":
            out = await backends.transcribe(mid, args["input"], job, language=args.get("language", ""),
                                            task=args.get("task", "transcribe"), p0=p0, p1=p1)
        elif uses == "speak":
            out = await backends.speak(mid, args["text"], job, voice=args.get("voice"),
                                       speed=float(args.get("speed", 1.0)), p0=p0, p1=p1)
        elif uses in imagetools.TOOLS:
            inp, mid, model_dir = imagetools.prepare_tool(uses, args["image"], mid)
            out = await imagetools.run_tool(uses, inp, model_dir, job, p0=p0, p1=p1)
        elif uses == "edit-image":
            req = imageedit.ImageEditReq(input=args["image"], instruction=args["instruction"], model_id=mid)
            out = await imageedit.run_edit(*imageedit.prepare_edit(req), job)
        elif uses == "clone-voice":
            consent = str(ctx["inputs"].get("consent", "")).strip().lower() == "yes"  # per run, never saved
            voiceclone.validate_input(args["text"], args["reference_audio"], consent)
            out = await voiceclone.clone(mid, args["text"], args["reference_audio"], job, p0=p0, p1=p1)
        elif uses == "export":
            if not str(args.get("target") or "").strip() and not state.settings.load().get("export_targets"):
                # No game/3D project set up yet: keep the result in AI Store instead of failing the whole run.
                out = {"path": args["file"], "skipped": "No export target set, so the file stays in AI Store's "
                       "outputs. Add your Unity / Godot / Blender project in Settings to export it automatically."}
            else:
                out = export_file(args["file"], args.get("target"))
        else:
            raise RuntimeError(f"Unknown step type {uses}")
        out["model"] = mid
        ctx["steps"][step["id"]] = out
        job.meta["steps"][i]["status"] = "skipped" if out.get("skipped") else "done"
        job.meta["steps"][i]["output"] = {k: v for k, v in out.items() if k != "segments"}
        job.update(p1)
    final = ctx["steps"].get(pipe.get("output") or pipe["steps"][-1]["id"])
    return {"output": final, "steps": ctx["steps"]}


PLAN_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "inputs": {"type": "array", "items": {"type": "object", "properties": {
            "id": {"type": "string"}, "type": {"type": "string", "enum": ["text", "audio", "image", "file"]},
            "label": {"type": "string"}}, "required": ["id", "type", "label"]}},
        "steps": {"type": "array", "minItems": 1, "maxItems": 6, "items": {"type": "object", "properties": {
            "id": {"type": "string"},
            "uses": {"type": "string", "enum": [k for k in STEP_TYPES if k != "export"]},
            "label": {"type": "string"},
            "with": {"type": "object", "additionalProperties": {"type": "string"}}},
            "required": ["id", "uses", "with"]}},
    },
    "required": ["name", "inputs", "steps"],
}


MAIN_IN = {"music": "prompt", "llm": "prompt", "image": "prompt", "video": "prompt", "transcribe": "input", "speak": "text",
           "remove-bg": "image", "depth": "image", "upscale": "image", "edit-image": "image", "clone-voice": "text"}
MAIN_OUT = {uses: next(iter(spec["out"])) for uses, spec in STEP_TYPES.items()}
EXTRA_REQUIRED = {"edit-image": ["instruction"], "clone-voice": ["reference_audio"]}
_PLACEHOLDERS = {"text", "text (optional)", "audio", "image", "file", "string", ""}


def _repair(pipe: dict[str, Any]) -> dict[str, Any]:
    """Fix common small-model planning mistakes so the pipeline actually chains."""
    inputs = pipe.setdefault("inputs", [])
    steps = pipe.setdefault("steps", [])
    clean = lambda s: re.sub(r"[^a-zA-Z0-9_]", "_", s)  # noqa: E731
    in_map: dict[str, str] = {}
    for i, inp in enumerate(inputs):
        old = str(inp.get("id") or f"input{i}")
        inp["id"] = clean(old)
        in_map[old] = inp["id"]
        inp.setdefault("label", inp["id"])
    step_map: dict[str, str] = {}
    for i, step in enumerate(steps):
        old = str(step.get("id") or f"s{i}")
        new = clean(old)
        if new[:1].isdigit():
            new = f"s{new}"
        base, n = new, 2
        while new in step_map.values():  # "a-b" and "a_b" must not collapse into one id
            new, n = f"{base}_{n}", n + 1
        step_map[old] = new
        step["id"] = new

    def remap(v: str) -> str:
        v = re.sub(r"\{\{\s*steps\.([^.}]+?)\s*\.", lambda m: "{{steps.%s." % step_map.get(m.group(1), clean(m.group(1))), v)
        return re.sub(r"\{\{\s*inputs\.([^.}]+?)\s*\}\}",
                      lambda m: "{{inputs.%s}}" % in_map.get(m.group(1), clean(m.group(1))), v)

    if any(s["uses"] == "clone-voice" for s in steps):
        consent = next((i for i in inputs if i["id"] == "consent"), None)
        if consent is None:
            consent = {"id": "consent"}
            inputs.append(consent)
        consent.update(type="text", label="I own this voice or have permission to clone it")
        consent.pop("default", None)

    seen: list[dict[str, Any]] = []
    for step in steps:
        allowed = set(STEP_TYPES.get(step.get("uses"), {}).get("with", {})) | {
            "max_tokens", "width", "height", "steps", "speed", "task", "seconds"}
        w = {k: remap(str(v)) for k, v in (step.get("with") or {}).items()
             if k in allowed and str(v).strip().lower() not in _PLACEHOLDERS}
        kinds = {s["id"]: s["uses"] for s in seen}

        def fix_ref(mt: re.Match) -> str:
            sid, field = mt.group(1), mt.group(2)
            if sid in kinds and field not in STEP_TYPES[kinds[sid]]["out"] and field != "srt_text":
                field = MAIN_OUT[kinds[sid]]
            return "{{steps.%s.%s}}" % (sid, field)

        w = {k: re.sub(r"\{\{\s*steps\.([a-zA-Z0-9_]+)\.([a-zA-Z0-9_]+)\s*\}\}", fix_ref, v) for k, v in w.items()}
        main = MAIN_IN.get(step.get("uses"))
        if STEP_TYPES.get(step.get("uses"), {}).get("task"):
            for field in [main, *EXTRA_REQUIRED.get(step["uses"], [])]:
                kind = STEP_TYPES[step["uses"]]["with"][field]
                # Keep real values; a file field without a {{reference}} is a made-up placeholder.
                if field in w and ("{{" in w[field] or kind not in ("image", "audio")):
                    continue
                w.pop(field, None)
                previous = next(((s["id"], out) for s in reversed(seen)
                                 for out, output_kind in STEP_TYPES[s["uses"]]["out"].items()
                                 if output_kind == kind), None)
                inp = next((i for i in inputs if i.get("type") == kind and i["id"] != "consent"), None)
                if field == "reference_audio" and inp:  # clone the user's voice, not a synthetic one
                    previous = None
                if previous:
                    w[field] = "{{steps.%s.%s}}" % previous
                elif inp:
                    w[field] = "{{inputs.%s}}" % inp["id"]
        elif seen and not any("{{steps." in v for v in w.values()) and main:
            prev = seen[-1]
            ref = "{{steps.%s.%s}}" % (prev["id"], MAIN_OUT[prev["uses"]])
            if step["uses"] == "video" and MAIN_OUT[prev["uses"]] == "image":
                w["image"] = ref  # animate the picture; keep the motion prompt
            elif step["uses"] == "llm" and w.get(main):
                w[main] = w[main].rstrip() + "\n\n" + ref
            else:
                w[main] = ref
        if not seen and main and main not in w and not STEP_TYPES.get(step.get("uses"), {}).get("task"):
            first = next((i for i in inputs if i["id"] != "consent"), None)
            if first:
                w[main] = "{{inputs.%s}}" % first["id"]
        if step.get("uses") == "video" and seen and MAIN_OUT[seen[-1]["uses"]] == "image" and not w.get("image"):
            img_ref = "{{steps.%s.image}}" % seen[-1]["id"]
            if img_ref in w.get("prompt", ""):  # model put the picture in the prompt: move it
                w["prompt"] = w["prompt"].replace(img_ref, "").strip()
            w["image"] = img_ref
        if step.get("uses") == "video" and not w.get("prompt"):
            w["prompt"] = "gentle natural motion, cinematic"
        if step["uses"] == "clone-voice":
            w["consent"] = "{{inputs.consent}}"
        step["with"] = w
        seen.append(step)
    # Drop declared inputs nobody uses (small models often invent them).
    used = json.dumps([s["with"] for s in steps])
    pipe["inputs"] = [i for i in inputs if "inputs.%s}" % i["id"] in used]
    return pipe


async def plan(task: str, planner_model: str | None = None) -> dict[str, Any]:
    """Turn a plain-language task into a pipeline using a local chat model (grammar-constrained JSON)."""
    mid = planner_model or choose_model({"uses": "llm", "model": {"app": "chat"}})
    if not mid:
        raise RuntimeError("Install a chat model first; it is used to plan pipelines.")
    types = "\n".join(f"- {k}: {v['label']}. inputs: {v['with']}. outputs: {v['out']}"
                      for k, v in STEP_TYPES.items() if k != "export")
    example = json.dumps({
        "name": "Translated voice note",
        "inputs": [{"id": "audio", "type": "audio", "label": "Voice note"}],
        "steps": [
            {"id": "t", "uses": "transcribe", "label": "Transcribe", "with": {"input": "{{inputs.audio}}"}},
            {"id": "x", "uses": "llm", "label": "Translate",
             "with": {"prompt": "Translate to French, reply with the translation only:\n{{steps.t.text}}"}},
            {"id": "s", "uses": "speak", "label": "Speak", "with": {"text": "{{steps.x.text}}"}}]})
    system = (
        "You design pipelines for an offline AI app. Use only these step types:\n" + types +
        "\nReference user inputs as {{inputs.<id>}} and earlier step outputs as {{steps.<step id>.<output>}}."
        " Every step after the first must use an earlier step's output. Put fixed instructions directly in"
        " the llm prompt. For clone-voice, declare a text input with id consent and let the user provide it."
        " Keep it to the fewest steps that do the task. Example:\n" + example +
        "\nReply with JSON only.")
    raw = await backends.chat(mid, [{"role": "system", "content": system},
                                    {"role": "user", "content": task}],
                              max_tokens=1500, temperature=0.2, json_schema=PLAN_SCHEMA)
    raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.S).strip()
    m = re.search(r"\{.*\}", raw, re.S)
    if not m:
        raise RuntimeError("The planner did not return a pipeline. Try a bigger chat model.")
    pipe = _repair(json.loads(m.group(0)))
    pipe["id"] = "custom-" + re.sub(r"[^a-z0-9]+", "-", pipe["name"].lower()).strip("-")[:40]
    pipe["description"] = task
    pipe["planned_by"] = mid
    pipe["check"] = check(pipe)
    return pipe
