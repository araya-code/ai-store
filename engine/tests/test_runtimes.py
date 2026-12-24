import pytest

from aistore_engine import hardware, runtimes


@pytest.fixture(autouse=True)
def windows(monkeypatch):
    monkeypatch.setattr(runtimes.sys, "platform", "win32")


def with_nvidia(monkeypatch, nvidia):
    monkeypatch.setattr(hardware, "detect", lambda force=False: {"nvidia": nvidia})


def test_llamacpp_uses_vulkan_when_cuda13_not_ok(monkeypatch):
    with_nvidia(monkeypatch, {"cuda13_ok": False, "cuda12_ok": True})
    assert runtimes.native_backend("llamacpp", "cuda") == "vulkan"


def test_llamacpp_uses_cuda_when_cuda13_ok(monkeypatch):
    with_nvidia(monkeypatch, {"cuda13_ok": True, "cuda12_ok": True})
    assert runtimes.native_backend("llamacpp", "cuda") == "cuda"


def test_llamacpp_keeps_cuda_when_nvidia_smi_gave_nothing(monkeypatch):
    with_nvidia(monkeypatch, None)
    assert runtimes.native_backend("llamacpp", "cuda") == "cuda"


def test_sdcpp_keeps_cuda_on_older_cards(monkeypatch):
    with_nvidia(monkeypatch, {"cuda13_ok": False, "cuda12_ok": True})
    assert runtimes.native_backend("sdcpp", "cuda") == "cuda"


@pytest.mark.parametrize("requested, expected", [
    ("vulkan", "vulkan"), ("cpu", "cpu"), ("metal", "vulkan")])
def test_backend_without_a_build_falls_back(requested, expected):
    assert runtimes.native_backend("sdcpp", requested) == expected


def test_platform_without_builds_gets_cpu(monkeypatch):
    monkeypatch.setattr(runtimes.sys, "platform", "linux")
    assert runtimes.native_backend("sdcpp", "vulkan") == "cpu"


@pytest.mark.parametrize("name", list(runtimes.NATIVE))
def test_pinned_files_match_the_asset_patterns(name):
    """A version bump that renames a zip must keep NATIVE's patterns and pins in step."""
    spec = runtimes.NATIVE[name]
    for backend, files in spec["pinned"]["win32"].items():
        patterns = spec["assets"]["win32"][backend]
        assert len(files) == len(patterns)
        for file, pattern in zip(files, patterns):
            assert runtimes.re.match(pattern, file), (backend, file, pattern)


def test_status_of_unknown_runtime():
    assert runtimes.status("comfyui", "cpu")["installed"] is False
