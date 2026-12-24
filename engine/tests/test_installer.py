"""installer.install() with Hugging Face, the runtime and the folder size faked."""

import asyncio
from types import SimpleNamespace

import pytest

from aistore_engine import hardware, installer, jobs, paths, runtimes, state
from conftest import make_hw, make_model

GB = 1024**3


@pytest.fixture
def fake_install(use_catalog, monkeypatch):
    """A 10 GB model. `run(downloaded, free)` installs it; returns the files that were fetched."""
    use_catalog(make_model("big", runtime="llamacpp"))
    fetched = []

    async def no_runtime(*a, **k):
        return {"backend": "vulkan"}

    def fake_download(repo, filename, **kw):
        fetched.append(filename)

    monkeypatch.setattr(runtimes, "ensure", no_runtime)
    monkeypatch.setattr(installer, "resolve_files", lambda m, v: [
        {"role": "model", "repo": "org/repo", "revision": "abc", "files": ["w.gguf"],
         "bytes": 10 * GB, "is_dir": False, "main": None}])
    monkeypatch.setattr(installer, "hf_hub_download", fake_download)
    monkeypatch.setattr(installer.psutil, "net_io_counters", lambda: SimpleNamespace(bytes_recv=0))

    def run(downloaded, free):
        monkeypatch.setattr(installer, "_dir_size", lambda p: int(downloaded * GB))
        monkeypatch.setattr(hardware, "detect", lambda force=False: make_hw(vram=8, disk=free))
        asyncio.run(installer.install("big", "v", jobs.Job("install", "t")))
        return fetched

    return run


def test_resume_needs_only_the_missing_bytes(fake_install):
    # 10 GB model, 7 already here: 3 GB more + 2 GB margin fits in 5.5 GB
    assert fake_install(downloaded=7, free=5.5) == ["w.gguf"]
    record = state.installed.load()["big"]
    assert record["files"]["model"] == str(paths.MODELS.resolve() / "big" / "v" / "model" / "w.gguf")
    assert record["sources"] == [{"repo": "org/repo", "revision": "abc"}]


@pytest.mark.parametrize("downloaded, free", [(0, 11.5), (7, 4.5)])
def test_not_enough_disk_downloads_nothing(fake_install, downloaded, free):
    with pytest.raises(RuntimeError, match="Not enough disk space"):
        fake_install(downloaded=downloaded, free=free)
    assert state.installed.load() == {}


def test_dir_size(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "f").write_bytes(b"12345")
    (tmp_path / "g").write_bytes(b"123")
    assert installer._dir_size(tmp_path) == 8
    assert installer._dir_size(tmp_path / "missing") == 0


@pytest.fixture
def fake_hub(monkeypatch):
    def use(*names):
        info = SimpleNamespace(sha="abc", siblings=[SimpleNamespace(rfilename=n, size=10) for n in names])
        monkeypatch.setattr(installer, "HfApi", lambda: SimpleNamespace(model_info=lambda *a, **k: info))
    return use


def test_resolve_files_counts_only_the_wanted_files(fake_hub):
    fake_hub("a.gguf", "b.gguf", "readme.md")
    out = installer.resolve_files({}, {"files": [{"repo": "o/r", "include": ["*.gguf"]}]})
    assert (out[0]["files"], out[0]["bytes"], out[0]["is_dir"]) == (["a.gguf", "b.gguf"], 20, True)


@pytest.mark.parametrize("spec, message", [
    ({"include": ["*"]}, "unsafe pickle"),
    ({"path": "missing.gguf"}, "no longer in"),
    ({"include": ["*.onnx"]}, "No files"),
])
def test_resolve_files_refuses(fake_hub, spec, message):
    fake_hub("weights.ckpt")
    with pytest.raises(RuntimeError, match=message):
        installer.resolve_files({}, {"files": [{"repo": "o/r", **spec}]})


def test_uninstall_removes_files_and_record(use_catalog):
    folder = paths.MODELS / "x" / "v"
    folder.mkdir(parents=True)
    state.installed.save({"x": {"variant": "v"}})
    assert installer.uninstall("x") is True
    assert not (paths.MODELS / "x").exists()
    assert installer.installed("x") is None
    assert installer.uninstall("x") is False
