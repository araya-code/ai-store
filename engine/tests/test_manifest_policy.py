"""Round-2 review fixes: which manifest runs an installed model, junctioned models folder, music validation."""

import copy
import pytest

from aistore_engine import catalog, installer, paths


def _model(args, path="m-q4.gguf", variants=("q4",)):
    return {"id": "m", "name": "M", "runtime": "sdcpp", "run": {"args": args},
            "variants": [{"id": v, "files": [{"role": "model", "repo": "o/r", "path": path, "arg": "--model"}]}
                         for v in variants]}


def test_catalog_fix_reaches_installed_model_when_files_unchanged(monkeypatch):
    old = _model(["--cfg-scale", "9.0"])
    new = _model(["--cfg-scale", "1.0"], variants=("q4", "q8"))
    monkeypatch.setattr(catalog, "get_current", lambda mid: new)
    rec = {"variant": "q4", "runtime": "sdcpp", "manifest": old}
    assert catalog.installed_manifest("m", rec) is new


def test_stored_manifest_wins_when_files_changed(monkeypatch):
    old = _model(["--cfg-scale", "9.0"])
    new = _model(["--cfg-scale", "1.0"], path="m-q4-v2.gguf")
    monkeypatch.setattr(catalog, "get_current", lambda mid: new)
    rec = {"variant": "q4", "runtime": "sdcpp", "manifest": old}
    assert catalog.installed_manifest("m", rec) is old


def test_stored_manifest_wins_when_entry_needs_newer_app(monkeypatch):
    old = _model([])
    new = {**copy.deepcopy(old), "needs_newer_app": True, "available": False}
    monkeypatch.setattr(catalog, "get_current", lambda mid: new)
    assert catalog.installed_manifest("m", {"variant": "q4", "runtime": "sdcpp", "manifest": old}) is old


def test_models_folder_may_be_a_junction(tmp_path, monkeypatch):
    """People move %LOCALAPPDATA%\\AIStore\\models to another drive with a junction to save space."""
    _winapi = pytest.importorskip("_winapi")
    real = tmp_path / "D_drive_models"
    real.mkdir()
    link = tmp_path / "models"
    _winapi.CreateJunction(str(real), str(link))
    monkeypatch.setattr(paths, "MODELS", link)
    target = installer._model_path("flux", "q4")
    assert target == real.resolve() / "flux" / "q4"
    with pytest.raises(RuntimeError):
        installer._model_path("..")


@pytest.mark.parametrize("run", [{}, {"family": "--weird"}, {"family": "yue"}, {"family": []}, {"family": {}}])
def test_music_entries_need_a_known_family(run):
    assert not catalog._valid_run(run, "audiocpp")


def test_known_music_family_is_valid():
    assert catalog._valid_run({"family": "stable_audio"}, "audiocpp")
