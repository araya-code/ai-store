"""Catalog update regressions with fake downloads and no model runtime."""

import asyncio
import json
import os
from copy import deepcopy

import httpx
import pytest
from fastapi import HTTPException

from aistore_engine import backends, catalog, hardware, installer, jobs, paths, pipelines, runtimes, setup, state, updates
from conftest import make_hw


@pytest.fixture
def update_files(tmp_path, monkeypatch):
    bundled = catalog._load_bundled()
    model = next(m for m in bundled["models"] if m["id"] == "qwen3.5-0.8b")
    pipe = next(p for p in bundled["pipelines"] if p["id"] == "meeting-notes")
    bundled = {"version": "test", "built": "2026-01-01T00:00:00", "models": [model], "pipelines": [pipe]}
    remote = {**deepcopy(bundled), "built": "2027-01-01T00:00:00"}
    monkeypatch.setattr(paths, "STATE", tmp_path)
    monkeypatch.setattr(catalog, "_load_bundled", lambda: deepcopy(bundled))
    monkeypatch.setattr(updates.httpx, "get", lambda url, **kw: httpx.Response(
        200, json=remote, request=httpx.Request("GET", url)))
    monkeypatch.setattr(hardware, "detect", lambda: make_hw(vram=16, ram=32))
    return bundled, remote, tmp_path / "catalog-remote.json"


def test_download_keeps_entries_removed_by_current_app(update_files, monkeypatch):
    _, remote, saved = update_files
    model = remote["models"][0]
    model.update(runtime="future-runtime", app="future-app")
    step = remote["pipelines"][0]["steps"][0]
    step_type = pipelines.STEP_TYPES[step["uses"]]
    step["uses"] = "future-step"

    updates.update_catalog()
    assert json.loads(saved.read_text(encoding="utf-8")) == remote
    assert catalog.get(model["id"])["available"] is False
    assert catalog.get(model["id"])["needs_newer_app"] is True
    assert catalog.pipelines() == []

    monkeypatch.setitem(runtimes.RUNTIME_FOR, "future-runtime", "native")
    monkeypatch.setattr(catalog, "_APPS", catalog._APPS | {"future-app"})
    monkeypatch.setitem(pipelines.STEP_TYPES, "future-step", step_type)
    catalog.reload()
    assert catalog.get(model["id"])["available"] is True
    assert "needs_newer_app" not in catalog.get(model["id"])
    assert catalog.pipelines() == remote["pipelines"]


def test_bundled_catalog_can_be_downloaded():
    bundled = catalog._load_bundled()
    downloaded = deepcopy(bundled)
    assert catalog.filter_remote(downloaded, bundled) == []
    assert downloaded == bundled


@pytest.mark.parametrize("change", ["removed_variant", "removed_model", "changed_file"])
def test_installed_manifest_survives_catalog_changes(update_files, monkeypatch, change):
    bundled, remote, _ = update_files
    original = bundled["models"][0]
    model_id = original["id"]
    variant = original["variants"][0]
    spec = variant["files"][0]

    async def ensure(*args):
        return {"backend": "vulkan"}

    monkeypatch.setattr(runtimes, "ensure", ensure)
    monkeypatch.setattr(installer, "resolve_files", lambda m, v: [
        {"role": spec["role"], "repo": spec["repo"], "revision": "abc", "files": [spec["path"]],
         "bytes": 1, "is_dir": False, "main": spec["path"]},
    ])

    def download(repo, filename, *, local_dir, **kwargs):
        local_dir.mkdir(parents=True)
        (local_dir / filename).write_bytes(b"test")

    monkeypatch.setattr(installer, "hf_hub_download", download)
    record = asyncio.run(installer.install(model_id, variant["id"], jobs.Job("install", "test")))
    assert record["manifest"] == original

    if change == "removed_variant":
        remote["models"][0]["variants"][0]["id"] = "new-variant"
    elif change == "removed_model":
        remote["models"][0]["id"] = "another-model"
    else:
        remote["models"][0]["variants"][0]["files"][0].update(role="new-role", arg="--model")
    updates.update_catalog()

    model, installed = backends._require(model_id)
    assert model == original
    assert backends._file_args(model, installed) == [spec["arg"], record["files"][spec["role"]]]
    assert any(m["id"] == model_id and m["installed"]["variant"] == variant["id"]
               for m in catalog.enriched()["models"])
    assert setup.installed_for("chat") == model_id
    assert installer.uninstall(model_id)
    assert installer.installed(model_id) is None
    assert not (paths.MODELS / model_id).exists()
    if change == "removed_model":
        assert catalog.get(model_id) is None


def test_update_snapshots_legacy_install_before_model_disappears(update_files):
    bundled, remote, _ = update_files
    model = bundled["models"][0]
    model_id = model["id"]
    state.installed.save({model_id: {"variant": model["variants"][0]["id"], "runtime": model["runtime"]}})
    remote["models"][0]["id"] = "another-model"

    assert backends._require(model_id)[0] == model
    updates.update_catalog()
    assert state.installed.load()[model_id]["manifest"] == model
    assert backends._require(model_id)[0] == model


@pytest.mark.parametrize(("path", "value"), [
    (("license",), None),
    (("license", "id"), None),
    (("license", "commercial"), None),
    (("quality",), "great"),
    (("run",), []),
    (("tags",), "chat"),
    (("homepage",), None),
    (("summary",), {}),
    (("category",), []),
    (("media",), []),
    (("media", "images"), "picture.png"),
    (("variants", 0, "files"), {}),
    (("variants", 0, "files"), [1]),
    (("variants", 0, "disk_gb"), "huge"),
    (("run", "args"), [None]),
    (("run", "args"), ["--threads"] * 41),
    (("run", "args"), ["--log-file", "outside.log"]),
    (("variants", 0, "files", 0, "arg"), "--log-file"),
    (("variants", 0, "files", 0, "path"), "../outside.gguf"),
])
def test_bad_model_is_dropped(update_files, path, value, caplog):
    _, remote, _ = update_files
    bad = deepcopy(remote["models"][0])
    bad["id"] = "bad-model"
    target = bad
    for key in path[:-1]:
        target = target[key]
    if value is None:
        del target[path[-1]]
    else:
        target[path[-1]] = value
    remote["models"].insert(0, bad)

    updates.update_catalog()
    assert catalog.get(bad["id"]) is None
    assert "Skipping invalid or duplicate remote model" in caplog.text
    assert setup.best_model("chat")["model_id"] == remote["models"][1]["id"]
    for task in setup.TASKS:
        setup.best_model(task["id"])
    assert catalog.enriched()["models"]


@pytest.mark.parametrize("field", ["id", "uses", "model", "with", "export", "planned_by"])
def test_bad_pipeline_is_dropped(update_files, field):
    _, remote, _ = update_files
    bad = deepcopy(remote["pipelines"][0])
    bad["id"] = "bad-pipeline"
    if field == "id":
        del bad["steps"][0]["id"]
    elif field == "export":
        bad["steps"].append({"id": "save", "uses": "export", "with": {"file": "outside.txt"}})
    elif field == "planned_by":
        bad["planned_by"] = {}
    else:
        bad["steps"][0][field] = []
    remote["pipelines"].insert(0, bad)

    updates.update_catalog()
    assert catalog.pipeline(bad["id"]) is None
    assert catalog.pipelines() == remote["pipelines"][1:]
    pipelines.check(catalog.pipelines()[0])
    setup.apps_for_pipeline(catalog.pipelines()[0])


def test_duplicate_model_ids_are_dropped_case_insensitively(update_files):
    _, remote, _ = update_files
    duplicate = deepcopy(remote["models"][0])
    remote["models"].append(duplicate)
    remote["models"].append({**duplicate, "id": duplicate["id"].upper()})
    updates.update_catalog()
    assert len(catalog.raw()["models"]) == 1


@pytest.mark.parametrize("value", ["..", ".", "a/b", "a..b", "NUL", "a."])
@pytest.mark.parametrize("part", ["model", "variant", "role"])
def test_path_components_are_validated(update_files, part, value):
    _, remote, _ = update_files
    bad = deepcopy(remote["models"][0])
    bad["id"] = "bad-model"
    if part == "model":
        bad["id"] = value
    elif part == "variant":
        bad["variants"][0]["id"] = value
    else:
        bad["variants"][0]["files"][0]["role"] = value
    remote["models"].append(bad)
    updates.update_catalog()
    assert len(catalog.raw()["models"]) == 1


@pytest.mark.parametrize("model_id", ["..", ".", "a/b"])
def test_installer_rejects_unsafe_model_paths(model_id):
    with pytest.raises(RuntimeError, match="Unsafe model directory"):
        asyncio.run(installer.install(model_id, None, jobs.Job("install", "test")))
    with pytest.raises(RuntimeError, match="Unsafe model directory"):
        installer.uninstall(model_id)
    assert paths.MODELS.is_dir()


def test_installer_rejects_resolved_paths_outside_model_dir(tmp_path, monkeypatch):
    models = tmp_path / "models"
    models.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    sentinel = outside / "keep.txt"
    sentinel.write_text("keep", encoding="utf-8")
    link = models / "linked"
    if os.name == "nt":
        import _winapi

        _winapi.CreateJunction(str(outside), str(link))
    else:
        link.symlink_to(outside, target_is_directory=True)
    monkeypatch.setattr(paths, "MODELS", models)

    with pytest.raises(RuntimeError, match="Unsafe model directory"):
        installer.uninstall("linked")
    with pytest.raises(RuntimeError, match="Unsafe model directory"):
        asyncio.run(installer.install("linked", None, jobs.Job("install", "test")))
    assert sentinel.read_text(encoding="utf-8") == "keep"


def test_installer_rejects_variant_removed_after_approval(update_files):
    _, remote, _ = update_files
    model = remote["models"][0]
    approved = model["variants"][0]["id"]
    model["variants"][0]["id"] = "new-variant"
    updates.update_catalog()
    with pytest.raises(RuntimeError, match="is no longer available"):
        asyncio.run(installer.install(model["id"], approved, jobs.Job("install", "test")))


def test_empty_model_list_is_rejected(update_files):
    _, remote, saved = update_files
    remote["models"] = []
    with pytest.raises(HTTPException, match="model list is empty"):
        updates.update_catalog()
    assert not saved.exists()


@pytest.mark.parametrize("built", [None, "not a timestamp"])
def test_download_requires_built_timestamp(update_files, built):
    _, remote, saved = update_files
    if built is None:
        del remote["built"]
    else:
        remote["built"] = built
    with pytest.raises(HTTPException, match="built timestamp"):
        updates.update_catalog()
    assert not saved.exists()


@pytest.mark.parametrize("built", ["2025-12-31T23:59:59", "2026-01-01T00:00:00"])
def test_older_or_equal_catalog_does_not_replace_saved_download(update_files, built):
    _, remote, saved = update_files
    updates.update_catalog()
    original = saved.read_bytes()
    remote["built"] = built
    assert updates.update_catalog()["message"] == "Your model list is already up to date"
    assert saved.read_bytes() == original


def test_failed_update_check_expires_after_five_minutes(monkeypatch):
    now = 1000
    calls = []

    def offline(url, **kwargs):
        calls.append(url)
        raise httpx.ConnectError("offline")

    monkeypatch.setattr(updates, "_cache", {})
    monkeypatch.setattr(updates.time, "time", lambda: now)
    monkeypatch.setattr(updates.httpx, "get", offline)
    assert updates.check_updates()["error"] == "offline"
    now += 299
    assert updates.check_updates()["error"] == "offline"
    assert len(calls) == 1
    now += 1
    assert updates.check_updates()["error"] == "offline"
    assert len(calls) == 2
