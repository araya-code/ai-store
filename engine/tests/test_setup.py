import pytest

from aistore_engine import catalog, hardware, installer, paths, setup
from conftest import make_hw, make_model, set_installed, variant

HW = make_hw(vram=12, ram=32)


def test_task_ids_are_unique():
    ids = [t["id"] for t in setup.TASKS]
    assert len(ids) == len(set(ids))


def test_task_needs_refer_to_existing_tasks():
    ids = {t["id"] for t in setup.TASKS}
    for t in setup.TASKS:
        for part in t.get("needs", []):
            assert part in ids and part != t["id"], (t["id"], part)


@pytest.mark.parametrize("task", [t["id"] for t in setup.TASKS])
def test_every_home_task_has_a_model_on_a_big_pc(task):
    """Uses the real catalog: a Home button must never lead to nothing on strong hardware."""
    assert setup.best_model(task, make_hw(vram=24, ram=64, backend="cuda")) is not None


def test_best_model_ranks_fit_then_quality_then_size(use_catalog):
    use_catalog(
        make_model("too-slow", quality=99, cpu_ok=True, variants=[variant(vram=20, ram=8)]),
        make_model("low", quality=10, variants=[variant(disk=0.5)]),
        make_model("good-big", quality=80, variants=[variant(disk=9)]),
        make_model("good-small", quality=80, variants=[variant(disk=3)]),
    )
    assert setup.best_model("image", HW)["model_id"] == "good-small"


def test_best_model_skips_unavailable_gated_and_too_heavy(use_catalog):
    use_catalog(
        {**make_model("unavailable"), "available": False},
        make_model("gated", gated=True),
        make_model("huge", variants=[variant(vram=80, ram=128)]),
    )
    assert setup.best_model("image", HW) is None


def test_best_model_respects_category(use_catalog):
    use_catalog(
        make_model("general", app="chat", category="chat", quality=90),
        make_model("coder", app="chat", category="code", quality=10),
    )
    assert setup.best_model("code", HW)["model_id"] == "coder"
    assert setup.best_model("chat", HW)["model_id"] == "general"


def test_best_model_respects_image_tool(use_catalog):
    use_catalog(
        make_model("cutter", app="image-tool", quality=90, run={"tool": "remove-bg"}),
        make_model("depther", app="image-tool", quality=10, run={"tool": "depth"}),
    )
    assert setup.best_model("depth-map", HW)["model_id"] == "depther"


DUB_MODELS = (
    make_model("stt", app="transcribe", variants=[variant(disk=1.5)]),
    make_model("tr", app="chat", category="translate", commercial="no",
               variants=[variant(vram=12, disk=2.0)]),
    make_model("tts", app="speak", variants=[variant(disk=0.5)]),
)


def test_best_model_combined_task_sums_the_missing_parts(use_catalog):
    use_catalog(*DUB_MODELS)
    best = setup.best_model("dub", HW)
    assert best["name"] == "STT + TR + TTS"
    assert best["disk_gb"] == 4.0
    assert best["license"]["commercial"] == "no"   # the most restrictive part
    assert best["verdict"]["level"] == "ok"        # the worst part


def test_best_model_combined_task_only_recommends_what_is_missing(use_catalog):
    use_catalog(*DUB_MODELS)
    set_installed("stt", "tts")
    best = setup.best_model("dub", HW)
    assert (best["model_id"], best["disk_gb"]) == ("tr", 2.0)


def test_best_model_combined_task_impossible_if_one_part_has_no_model(use_catalog):
    use_catalog(DUB_MODELS[0], DUB_MODELS[2])
    assert setup.best_model("dub", HW) is None


def test_installed_for(use_catalog):
    use_catalog(*DUB_MODELS)
    assert setup.installed_for("transcribe") is None
    set_installed("stt", "tr")
    assert setup.installed_for("transcribe") == "stt"
    assert setup.installed_for("translate") == "tr"
    assert setup.installed_for("chat") is None     # a translator is not a chat model
    assert setup.installed_for("dub") is None      # one part still missing
    set_installed("stt", "tr", "tts")
    assert setup.installed_for("dub") == "tts"


def test_installed_for_ignores_models_removed_from_the_catalog(use_catalog):
    use_catalog()
    set_installed("gone")
    assert setup.installed_for("image") is None


@pytest.fixture
def pc(monkeypatch):
    def use(disk=100.0):
        monkeypatch.setattr(hardware, "detect", lambda force=False: make_hw(vram=12, ram=32, disk=disk))
    use()
    return use


def test_plan_expands_combined_tasks_without_duplicates(use_catalog, pc):
    use_catalog(*DUB_MODELS)
    p = setup.plan(["dub", "speak"])
    assert [i["model_id"] for i in p["items"]] == ["stt", "tr", "tts"]
    assert p["total_gb"] == 4.0
    assert p["non_commercial"] == ["TR"]
    assert p["ready"] is False and p["unsupported"] == []


def test_plan_installs_a_shared_model_once(use_catalog, pc):
    use_catalog(make_model("depther", app="image-tool", run={"tool": "depth"}))
    p = setup.plan(["depth-map", "image-tool"])   # two different keys, same model
    assert [i["model_id"] for i in p["to_install"]] == ["depther"]
    assert p["unsupported"] == []


def test_plan_ready_and_unsupported(use_catalog, pc):
    use_catalog(DUB_MODELS[0])
    set_installed("stt")
    p = setup.plan(["transcribe", "video"])
    assert p["items"] == [{"app": "transcribe", "model_id": "stt", "name": "STT", "installed": True}]
    assert p["unsupported"] == ["video"]
    assert p["ready"] is False
    assert setup.plan(["transcribe"])["ready"] is True


def test_plan_disk_check_counts_only_missing_bytes(use_catalog, pc, monkeypatch):
    use_catalog(make_model("big", variants=[variant(disk=10)]))
    asked = []

    def half_downloaded(path):
        asked.append(path)
        return 6 * 1024**3

    monkeypatch.setattr(installer, "_dir_size", half_downloaded)
    pc(disk=6.5)   # 4 GB missing + 2 GB margin fits
    p = setup.plan(["image"])
    assert p["disk_ok"] is True
    assert p["total_gb"] == 10.0
    assert asked == [paths.MODELS / "big" / "v"]
    pc(disk=5.5)
    assert setup.plan(["image"])["disk_ok"] is False


def test_apps_for_pipeline_on_the_real_catalog():
    assert setup.apps_for_pipeline(catalog.pipeline("game-asset-pack")) == [
        "chat", "image", "remove-bg", "depth-map"]
