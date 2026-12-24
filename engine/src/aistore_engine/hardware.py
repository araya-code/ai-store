"""Hardware detection.

We reuse llmfit (MIT, https://github.com/AlexsJones/llmfit) for GPU/VRAM/backend
detection: it already handles NVIDIA, AMD, Intel and Apple, and reads real VRAM
(Windows' WMI AdapterRAM is 32-bit and caps at 4 GB). If llmfit is missing or
fails, we fall back to psutil + the Windows registry.
"""

from __future__ import annotations

import ctypes
import json
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import psutil

_cache: dict[str, Any] = {}
_CACHE_SECONDS = 300

TIERS = [
    # id, label, rule text
    ("eco", "Eco", "CPU only or under 6 GB of graphics memory"),
    ("balanced", "Balanced", "6–11 GB of graphics memory"),
    ("high", "High", "12–23 GB of graphics memory"),
    ("max", "Max", "24 GB or more of graphics memory (or 64 GB+ unified memory)"),
]
TIER_ORDER = {t[0]: i for i, t in enumerate(TIERS)}


def _llmfit_exe() -> str | None:
    scripts = Path(sys.executable).parent
    for name in ("llmfit.exe", "llmfit"):
        p = scripts / name
        if p.exists():
            return str(p)
    return shutil.which("llmfit")


def _from_llmfit() -> dict[str, Any] | None:
    exe = _llmfit_exe()
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "system", "--json"], capture_output=True, text=True, timeout=60,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        data = json.loads(out.stdout)
        return data.get("system")
    except Exception:
        return None


def _windows_vram_registry() -> list[dict[str, Any]]:
    """Read 64-bit VRAM sizes from the display-adapter class key."""
    gpus: list[dict[str, Any]] = []
    try:
        import winreg

        base = r"SYSTEM\ControlSet001\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base) as root:
            for i in range(64):
                try:
                    sub = winreg.EnumKey(root, i)
                except OSError:
                    break
                if not sub.isdigit():
                    continue
                try:
                    with winreg.OpenKey(root, sub) as k:
                        name = winreg.QueryValueEx(k, "DriverDesc")[0]
                        try:
                            size = int(winreg.QueryValueEx(k, "HardwareInformation.qwMemorySize")[0])
                        except OSError:
                            size = 0
                        gpus.append({"name": name, "vram_gb": round(size / 1024**3, 2)})
                except OSError:
                    continue
    except Exception:
        pass
    return gpus


def _cpu_flags() -> dict[str, bool]:
    flags = {"avx2": False, "avx512": False}
    if sys.platform == "win32":
        try:
            f = ctypes.windll.kernel32.IsProcessorFeaturePresent
            flags["avx2"] = bool(f(40))     # PF_AVX2_INSTRUCTIONS_AVAILABLE
            flags["avx512"] = bool(f(41))   # PF_AVX512F_INSTRUCTIONS_AVAILABLE
        except Exception:
            pass
    else:
        try:
            txt = Path("/proc/cpuinfo").read_text()
            flags["avx2"] = " avx2 " in txt
            flags["avx512"] = " avx512f " in txt
        except Exception:
            pass
    return flags


def _backend_for(gpu_name: str, llmfit_backend: str | None) -> str:
    n = (gpu_name or "").lower()
    if "nvidia" in n or "geforce" in n or "rtx" in n or (llmfit_backend or "").lower() == "cuda":
        return "cuda"
    if sys.platform == "darwin":
        return "metal"
    if any(k in n for k in ("amd", "radeon", "intel arc", "arc(tm)", "intel(r) arc")):
        return "vulkan"
    if (llmfit_backend or "").lower() in ("vulkan", "rocm", "sycl"):
        return "vulkan"
    return "cpu"


def nvidia_info() -> dict[str, Any] | None:
    """Driver version + compute capability from nvidia-smi (ships with every NVIDIA driver)."""
    exe = shutil.which("nvidia-smi") or r"C:\Windows\System32\nvidia-smi.exe"
    try:
        out = subprocess.run([exe, "--query-gpu=name,driver_version,compute_cap,memory.total",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip()
    except Exception:  # noqa: BLE001
        return None
    if not out:
        return None
    gpus = []
    for line in out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 4:
            try:
                gpus.append({"name": parts[0], "driver": parts[1], "compute_cap": float(parts[2]),
                             "vram_gb": round(float(parts[3]) / 1024, 1)})
            except ValueError:
                continue
    if not gpus:
        return None
    best = max(gpus, key=lambda g: g["vram_gb"])
    try:
        major = int(best["driver"].split(".")[0])
    except ValueError:
        major = 0
    # llama.cpp's CUDA 13 build: driver >= 580 and Turing (7.5) or newer.
    # stable-diffusion.cpp's CUDA 12 build: driver >= 525, Maxwell (5.0) or newer.
    best["cuda13_ok"] = major >= 580 and best["compute_cap"] >= 7.5
    best["cuda12_ok"] = major >= 525 and best["compute_cap"] >= 5.0
    best["gpus"] = len(gpus)
    return best


def tier_for(vram_gb: float, unified: bool, ram_gb: float) -> str:
    effective = ram_gb * 0.7 if unified else vram_gb
    if effective >= 24:
        return "max"
    if effective >= 12:
        return "high"
    if effective >= 6:
        return "balanced"
    return "eco"


def detect(force: bool = False) -> dict[str, Any]:
    now = time.time()
    if not force and _cache.get("at", 0) + _CACHE_SECONDS > now:
        return _cache["data"]

    sysinfo = _from_llmfit() or {}
    vm = psutil.virtual_memory()
    ram_gb = round(sysinfo.get("total_ram_gb") or vm.total / 1024**3, 1)
    gpu_name = sysinfo.get("gpu_name") or ""
    vram_gb = float(sysinfo.get("gpu_vram_gb") or 0)
    unified = bool(sysinfo.get("unified_memory"))

    if not gpu_name and sys.platform == "win32":
        reg = [g for g in _windows_vram_registry() if "basic" not in g["name"].lower()]
        if reg:
            best = max(reg, key=lambda g: g["vram_gb"])
            gpu_name, vram_gb = best["name"], best["vram_gb"]

    disk = psutil.disk_usage(str(Path.home().anchor or "/"))
    from . import paths  # local import to avoid cycles
    data_disk = psutil.disk_usage(str(paths.HOME))

    backend = _backend_for(gpu_name, sysinfo.get("backend"))
    nv = nvidia_info() if backend == "cuda" else None
    if nv and not vram_gb:
        vram_gb = nv["vram_gb"]
    if backend == "cuda" and nv and not nv["cuda12_ok"]:
        backend = "vulkan"  # driver too old for CUDA builds; Vulkan works on any recent NVIDIA driver
    tier = tier_for(vram_gb, unified, ram_gb)
    data = {
        "os": f"{platform.system()} {platform.release()}",
        "cpu": sysinfo.get("cpu_name") or platform.processor(),
        "cpu_cores": sysinfo.get("cpu_cores") or psutil.cpu_count(),
        "cpu_flags": _cpu_flags(),
        "ram_gb": ram_gb,
        "ram_free_gb": round(vm.available / 1024**3, 1),
        "gpu": gpu_name or None,
        "vram_gb": round(vram_gb, 1),
        "unified_memory": unified,
        "backend": backend,                 # what runtime build to download
        "nvidia": nv,                       # driver / compute capability (NVIDIA only)
        "tier": tier,
        "tier_label": dict((t[0], t[1]) for t in TIERS)[tier],
        "tiers": [{"id": t[0], "label": t[1], "rule": t[2]} for t in TIERS],
        "disk_free_gb": round(data_disk.free / 1024**3, 1),
        "system_disk_free_gb": round(disk.free / 1024**3, 1),
        "detected_by": "llmfit" if sysinfo else "fallback",
    }
    _cache.update(at=now, data=data)
    return data


def verdict(variant: dict[str, Any], hw: dict[str, Any], cpu_ok: bool) -> dict[str, Any]:
    """Can this PC run this model variant?

    great  -> fits in graphics memory with headroom
    ok     -> fits, but tight
    slow   -> will run on CPU / with offloading, slower
    no     -> not enough memory
    """
    need_vram = float(variant.get("vram_gb", 0) or 0)
    need_ram = float(variant.get("ram_gb", 0) or 0)
    have_vram = hw["vram_gb"] if hw["backend"] != "cpu" else 0.0
    if hw.get("unified_memory"):
        have_vram = hw["ram_gb"] * 0.7
    have_ram = hw["ram_gb"]

    if need_vram == 0 and need_ram <= have_ram:
        return {"level": "great", "text": "Runs great on your PC (CPU)"}
    if have_vram >= need_vram * 1.2 and have_ram >= need_ram:
        return {"level": "great", "text": "Runs great on your PC"}
    if have_vram >= need_vram and have_ram >= need_ram:
        return {"level": "ok", "text": "Runs on your PC (tight fit)"}
    if cpu_ok and have_ram >= max(need_ram, need_vram) + 2:
        return {"level": "slow", "text": "Runs, but slowly (CPU / offloading)"}
    return {"level": "no", "text": "Too heavy for this PC"}
