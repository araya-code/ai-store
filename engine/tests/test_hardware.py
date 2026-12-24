from types import SimpleNamespace

import pytest

from aistore_engine import hardware
from conftest import make_hw


@pytest.mark.parametrize("name, llmfit, expected", [
    ("NVIDIA GeForce RTX 4070", None, "cuda"),
    ("GeForce GTX 1080", "Vulkan", "cuda"),
    ("Some Unnamed Card", "CUDA", "cuda"),
    ("AMD Radeon RX 7800 XT", None, "vulkan"),
    ("Intel(R) Arc(TM) A770", None, "vulkan"),
    ("Unknown Accelerator", "rocm", "vulkan"),
    ("Intel(R) UHD Graphics", None, "cpu"),
    ("", None, "cpu"),
    (None, None, "cpu"),
])
def test_backend_for(monkeypatch, name, llmfit, expected):
    monkeypatch.setattr(hardware.sys, "platform", "win32")
    assert hardware._backend_for(name, llmfit) == expected


def fake_smi(monkeypatch, stdout):
    monkeypatch.setattr(hardware.shutil, "which", lambda name: "nvidia-smi")
    monkeypatch.setattr(hardware.subprocess, "run", lambda *a, **k: SimpleNamespace(stdout=stdout))


@pytest.mark.parametrize("driver, cap, cuda13, cuda12", [
    ("581.29", "8.6", True, True),
    ("560.94", "8.6", False, True),
    ("581.29", "6.1", False, True),   # GTX 1080: CUDA 13 needs Turing (7.5)
    ("580.00", "7.5", True, True),    # exact CUDA 13 limits
    ("579.99", "8.6", False, True),
    ("525.00", "5.0", False, True),   # exact CUDA 12 limits
    ("516.94", "8.6", False, False),
    ("581.29", "3.5", False, False),
    ("garbage", "8.6", False, False),
])
def test_nvidia_info_thresholds(monkeypatch, driver, cap, cuda13, cuda12):
    fake_smi(monkeypatch, f"NVIDIA GPU, {driver}, {cap}, 8192\n")
    info = hardware.nvidia_info()
    assert (info["cuda13_ok"], info["cuda12_ok"]) == (cuda13, cuda12)
    assert info["vram_gb"] == 8.0


def test_nvidia_info_picks_largest_card_and_skips_bad_lines(monkeypatch):
    fake_smi(monkeypatch, "Small, 581.0, 8.6, 8192\n"
                          "Broken, 581.0, [N/A], 8192\n"
                          "Big, 581.0, 8.9, 24576\n")
    info = hardware.nvidia_info()
    assert info["name"] == "Big"
    assert info["vram_gb"] == 24.0
    assert info["gpus"] == 2


@pytest.mark.parametrize("stdout", ["", "nonsense", "a, b, c, d"])
def test_nvidia_info_unreadable_output(monkeypatch, stdout):
    fake_smi(monkeypatch, stdout)
    assert hardware.nvidia_info() is None


def test_nvidia_info_missing_program(monkeypatch):
    def missing(*a, **k):
        raise FileNotFoundError("nvidia-smi")
    monkeypatch.setattr(hardware.subprocess, "run", missing)
    assert hardware.nvidia_info() is None


@pytest.mark.parametrize("vram, unified, ram, tier", [
    (0, False, 128, "eco"), (5.9, False, 16, "eco"), (6, False, 16, "balanced"),
    (11.9, False, 16, "balanced"), (12, False, 16, "high"), (23.9, False, 16, "high"),
    (24, False, 16, "max"), (0, True, 16, "balanced"), (0, True, 64, "max"),
])
def test_tier_for(vram, unified, ram, tier):
    assert hardware.tier_for(vram, unified, ram) == tier


@pytest.mark.parametrize("need_vram, need_ram, cpu_ok, hw, level", [
    (0, 8, False, make_hw(vram=0, ram=16, backend="cpu"), "great"),
    (8, 8, False, make_hw(vram=12, ram=16), "great"),
    (8, 8, False, make_hw(vram=8, ram=16), "ok"),
    (8, 8, True, make_hw(vram=4, ram=16), "slow"),
    (8, 8, False, make_hw(vram=4, ram=16), "no"),
    (8, 8, True, make_hw(vram=4, ram=9), "no"),
    (8, 32, False, make_hw(vram=24, ram=16), "no"),
    # on the CPU backend graphics memory cannot be used
    (8, 8, True, make_hw(vram=24, ram=16, backend="cpu"), "slow"),
    # unified memory: 70% of RAM counts as graphics memory
    (8, 8, False, make_hw(vram=0, ram=32, unified=True), "great"),
])
def test_verdict(need_vram, need_ram, cpu_ok, hw, level):
    assert hardware.verdict({"vram_gb": need_vram, "ram_gb": need_ram}, hw, cpu_ok)["level"] == level


@pytest.fixture
def fake_pc(monkeypatch):
    """detect() with every probe replaced; returns a function that runs it."""

    def run(gpu, nvidia, vram=8, backend="CUDA"):
        monkeypatch.setattr(hardware.sys, "platform", "win32")
        monkeypatch.setattr(hardware, "_from_llmfit", lambda: {
            "gpu_name": gpu, "gpu_vram_gb": vram, "total_ram_gb": 32, "backend": backend,
            "cpu_name": "CPU", "cpu_cores": 8})
        monkeypatch.setattr(hardware, "_cpu_flags", lambda: {"avx2": True, "avx512": False})
        monkeypatch.setattr(hardware, "nvidia_info", lambda: nvidia)
        monkeypatch.setattr(hardware.psutil, "disk_usage", lambda p: SimpleNamespace(free=100 * 1024**3))
        monkeypatch.setattr(hardware.psutil, "virtual_memory",
                            lambda: SimpleNamespace(total=32 * 1024**3, available=16 * 1024**3))
        return hardware.detect(force=True)

    return run


def test_detect_falls_back_to_vulkan_when_driver_too_old_for_cuda12(fake_pc):
    nv = {"cuda12_ok": False, "cuda13_ok": False, "vram_gb": 8}
    assert fake_pc("NVIDIA GeForce RTX 3060", nv)["backend"] == "vulkan"


def test_detect_keeps_cuda_when_cuda12_ok(fake_pc):
    nv = {"cuda12_ok": True, "cuda13_ok": False, "vram_gb": 8}
    hw = fake_pc("NVIDIA GeForce RTX 3060", nv)
    assert (hw["backend"], hw["tier"], hw["disk_free_gb"]) == ("cuda", "balanced", 100.0)


def test_detect_uses_nvidia_smi_vram_when_llmfit_has_none(fake_pc):
    nv = {"cuda12_ok": True, "cuda13_ok": True, "vram_gb": 16.0}
    hw = fake_pc("NVIDIA GeForce RTX 4080", nv, vram=0)
    assert (hw["vram_gb"], hw["tier"]) == (16.0, "high")


def test_detect_does_not_ask_nvidia_smi_for_amd(fake_pc, monkeypatch):
    hw = fake_pc("AMD Radeon RX 7800 XT", {"cuda12_ok": False}, vram=16, backend="Vulkan")
    assert (hw["backend"], hw["nvidia"]) == ("vulkan", None)
    # the nvidia-smi probe must not even be reached for a non-NVIDIA GPU
    calls = []

    def probe():
        calls.append("nvidia_info")
        raise AssertionError("detect() asked nvidia-smi for an AMD GPU")

    monkeypatch.setattr(hardware, "nvidia_info", probe)
    hardware.detect(force=True)
    assert calls == []
