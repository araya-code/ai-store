"""Runtimes = the open-source engines that actually run models.

Native (no Python, prebuilt binaries from the projects' GitHub releases):
  llamacpp  -> ggml-org/llama.cpp            (MIT)   chat / code / vision / embeddings
  sdcpp     -> leejet/stable-diffusion.cpp   (MIT)   images (and some video)

Python recipes (isolated uv environments, created on demand):
  speech    -> sherpa-onnx (Apache-2.0) + faster-whisper (MIT): STT, TTS, VAD

We never compile anything on the user's machine.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

import httpx

from . import paths
from .jobs import Job

GITHUB_API = "https://api.github.com/repos/{repo}/releases?per_page=15"

NATIVE: dict[str, dict[str, Any]] = {
    "llamacpp": {
        "label": "llama.cpp",
        "repo": "ggml-org/llama.cpp",
        "license": "MIT",
        "exe": "llama-server",
        # Pinned, tested build (downloads don't touch the rate-limited GitHub API).
        "pinned": {"tag": "b13683", "win32": {
            "cuda": ["llama-b13683-bin-win-cuda-13.5-x64.zip", "cudart-llama-bin-win-cuda-13.5-x64.zip"],
            "vulkan": ["llama-b13683-bin-win-vulkan-x64.zip"],
            "cpu": ["llama-b13683-bin-win-cpu-x64.zip"]}},
        "assets": {
            "win32": {
                "cuda": [r"^llama-b\d+-bin-win-cuda-13\.\d+-x64\.zip$", r"^cudart-llama-bin-win-cuda-13\.\d+-x64\.zip$"],
                "vulkan": [r"^llama-b\d+-bin-win-vulkan-x64\.zip$"],
                "cpu": [r"^llama-b\d+-bin-win-cpu-x64\.zip$"],
            },
        },
    },
    "audiocpp": {
        "label": "audio.cpp",
        "repo": "0xShug0/audio.cpp",
        "license": "Apache-2.0",
        "exe": "audiocpp_cli",
        # Only the "portable" builds: the regular Vulkan build needs AVX-512 and crashes with
        # "Illegal instruction" on most CPUs (audio.cpp issue #908; seen on a Ryzen 5000 with ACE-Step).
        # There is no portable CUDA build yet, so NVIDIA cards use Vulkan too (also a 59 MB download
        # instead of 1.1 GB). Add CUDA back once testers confirm it runs on CPUs without AVX-512.
        "pinned": {"tag": "v0.9.9", "win32": {
            "vulkan": ["audio-v0.9.9-bin-windows-x64-vulkan-portable.zip"],
            "cpu": ["audio-v0.9.9-bin-windows-x64-cpu-portable.zip"]}},
        "assets": {"win32": {
            "vulkan": [r"^audio-v.*-bin-windows-x64-vulkan-portable\.zip$"],
            "cpu": [r"^audio-v.*-bin-windows-x64-cpu-portable\.zip$"],
        }},
    },
    "sdcpp": {
        "label": "stable-diffusion.cpp",
        "repo": "leejet/stable-diffusion.cpp",
        "license": "MIT",
        "exe": "sd-cli",
        "pinned": {"tag": "master-1300-43c763e", "win32": {
            "cuda": ["sd-master-43c763e-bin-win-cuda12-x64.zip", "cudart-sd-bin-win-cu12-x64.zip"],
            "vulkan": ["sd-master-43c763e-bin-win-vulkan-x64.zip"],
            "cpu": ["sd-master-43c763e-bin-win-cpu-x64.zip"]}},
        "assets": {
            "win32": {
                "cuda": [r"^sd-.*-bin-win-cuda12-x64\.zip$", r"^cudart-sd-bin-win-cu12-x64\.zip$"],
                "vulkan": [r"^sd-.*-bin-win-vulkan-x64\.zip$"],
                "cpu": [r"^sd-.*-bin-win-cpu-x64\.zip$"],
            },
        },
    },
}

RECIPES: dict[str, dict[str, Any]] = {
    "speech": {
        "label": "Speech recipe (sherpa-onnx + faster-whisper)",
        "python": "3.12",
        # sherpa-onnx 2.x dropped espeak-ng for Kokoro (only English/Chinese work there);
        # 1.13.8 speaks all 9 Kokoro languages and runs Parakeet v3.
        "packages": ["sherpa-onnx==1.13.8", "faster-whisper>=1.2.1", "soundfile>=0.13",
                     "numpy>=2", "imageio-ffmpeg>=0.6", "pillow>=11"],
    },
}

RUNTIME_FOR = {"llamacpp": "native", "sdcpp": "native", "audiocpp": "native", "speech": "recipe"}


def _exe(name: str) -> str:
    return name + (".exe" if sys.platform == "win32" else "")


def _no_window() -> int:
    return getattr(subprocess, "CREATE_NO_WINDOW", 0)


# ---------------------------------------------------------------- native


def native_dir(name: str, backend: str) -> Path:
    return paths.RUNTIMES / name / backend


def native_backend(name: str, backend: str) -> str:
    """Use the requested backend if a build exists for it (and the driver supports it), else Vulkan/CPU."""
    plat = NATIVE[name]["assets"].get(sys.platform, {})
    if backend == "cuda" and name in ("llamacpp", "audiocpp"):
        from . import hardware

        nv = hardware.detect().get("nvidia")
        if nv and not nv.get("cuda13_ok" if name == "llamacpp" else "cuda12_ok"):
            backend = "vulkan"
    if backend in plat:
        return backend
    return "vulkan" if "vulkan" in plat and backend != "cpu" else "cpu"


def native_status(name: str, backend: str) -> dict[str, Any]:
    b = native_backend(name, backend)
    d = native_dir(name, b)
    info = d / "aistore-runtime.json"
    if info.exists() and (d / _exe(NATIVE[name]["exe"])).exists():
        return {"installed": True, "backend": b, **json.loads(info.read_text())}
    return {"installed": False, "backend": b}


def native_exe(name: str, backend: str, exe: str | None = None) -> Path:
    b = native_backend(name, backend)
    return native_dir(name, b) / _exe(exe or NATIVE[name]["exe"])


async def _release_assets(repo: str, patterns: list[str]) -> tuple[str, list[dict[str, Any]]]:
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as c:
        r = await c.get(GITHUB_API.format(repo=repo), headers={"Accept": "application/vnd.github+json"})
        r.raise_for_status()
        for rel in r.json():
            found = []
            for pat in patterns:
                a = next((a for a in rel.get("assets", []) if re.match(pat, a["name"])), None)
                if a:
                    found.append(a)
            if len(found) == len(patterns):
                return rel["tag_name"], found
    raise RuntimeError(f"No release of {repo} has assets matching {patterns}")


async def _download(url: str, dest: Path, job: Job, label: str, p0: float, p1: float, attempts: int = 6) -> None:
    """Download with automatic retry: a dropped connection resumes where it stopped (HTTP Range)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.unlink(missing_ok=True)
    total = 0
    for attempt in range(attempts):
        done = dest.stat().st_size if dest.exists() else 0
        headers = {"Range": f"bytes={done}-"} if done else {}
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(60, connect=30), follow_redirects=True) as c:
                async with c.stream("GET", url, headers=headers) as r:
                    if r.status_code == 416 and total and done >= total:
                        return  # already complete
                    r.raise_for_status()
                    if done and r.status_code != 206:
                        done = 0  # server ignored the Range header: start over
                    length = int(r.headers.get("content-length", 0))
                    total = done + length if length else total
                    with open(dest, "ab" if done else "wb") as f:
                        async for chunk in r.aiter_bytes(1 << 20):
                            f.write(chunk)
                            done += len(chunk)
                            job.update(p0 + (p1 - p0) * done / max(total, 1),
                                       f"Downloading {label}: {done / 1e6:.0f} / {total / 1e6:.0f} MB")
            if total and dest.stat().st_size < total:
                raise httpx.ReadError("connection closed before the download finished")
            return
        except (httpx.TransportError, httpx.HTTPStatusError) as e:
            status = getattr(getattr(e, "response", None), "status_code", None)
            if isinstance(e, httpx.HTTPStatusError) and status not in (408, 429) and (status or 0) < 500:
                raise  # 404 and similar will not fix themselves
            if attempt == attempts - 1:
                raise RuntimeError(f"Download of {label} kept failing ({type(e).__name__}). "
                                   "Check your internet connection and try again.") from e
            wait = min(60, 2 ** attempt * 2)
            job.update(p0 + (p1 - p0) * (dest.stat().st_size if dest.exists() else 0) / max(total, 1),
                       f"Connection dropped while downloading {label}; retrying in {wait} s")
            await asyncio.sleep(wait)


_native_locks: dict[tuple[str, str], asyncio.Lock] = {}


async def install_native(name: str, backend: str, job: Job, p0: float = 0.0, p1: float = 1.0) -> dict[str, Any]:
    """Download a prebuilt runtime. Two installs that need the same one (e.g. two music models)
    wait for each other instead of sharing one half-downloaded folder."""
    b = native_backend(name, backend)
    async with _native_locks.setdefault((name, b), asyncio.Lock()):
        return await _install_native(name, b, job, p0, p1)


async def _install_native(name: str, b: str, job: Job, p0: float, p1: float) -> dict[str, Any]:
    spec = NATIVE[name]
    st = native_status(name, b)
    if st["installed"]:
        return st
    pats = spec["assets"].get(sys.platform, {}).get(b)
    if not pats:
        raise RuntimeError(f"{spec['label']}: no prebuilt build for {sys.platform}/{b} yet")
    pinned = spec.get("pinned", {})
    names = pinned.get(sys.platform, {}).get(b)
    if names:
        tag = pinned["tag"]
        assets = [{"name": n, "size": 0,
                   "browser_download_url": f"https://github.com/{spec['repo']}/releases/download/{tag}/{n}"}
                  for n in names]
    else:
        job.update(p0, f"Finding latest {spec['label']} build ({b})")
        tag, assets = await _release_assets(spec["repo"], pats)
    d = native_dir(name, b)
    tmp = d.with_name(d.name + ".partial")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    n = len(assets)
    for i, a in enumerate(assets):
        zpath = tmp / a["name"]
        await _download(a["browser_download_url"], zpath, job, a["name"],
                        p0 + (p1 - p0) * i / n, p0 + (p1 - p0) * (i + 0.95) / n)
        job.log(f"Downloaded {a['name']} ({zpath.stat().st_size / 1e6:.0f} MB)")
        await asyncio.to_thread(_extract_flat, zpath, tmp)
        zpath.unlink()
    (tmp / "aistore-runtime.json").write_text(json.dumps({
        "name": name, "backend": b, "version": tag, "repo": spec["repo"], "license": spec["license"],
    }))
    shutil.rmtree(d, ignore_errors=True)
    tmp.rename(d)
    job.log(f"Installed {spec['label']} {tag} ({b})")
    return native_status(name, b)


def _extract_flat(zpath: Path, dest: Path) -> None:
    with zipfile.ZipFile(zpath) as z:
        for m in z.infolist():
            if m.is_dir():
                continue
            name = Path(m.filename).name  # flatten: binaries + dlls side by side
            with z.open(m) as src, open(dest / name, "wb") as out:
                shutil.copyfileobj(src, out)


# ---------------------------------------------------------------- python recipes


def uv_exe() -> str | None:
    found = shutil.which("uv")
    if found:
        return found
    local = paths.RUNTIMES / "uv" / _exe("uv")
    return str(local) if local.exists() else None


async def ensure_uv(job: Job) -> str:
    exe = uv_exe()
    if exe:
        return exe
    if sys.platform != "win32":
        raise RuntimeError("Please install uv: https://docs.astral.sh/uv/")
    url = "https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip"
    z = paths.RUNTIMES / "uv" / "uv.zip"
    await _download(url, z, job, "uv", 0.0, 0.05)
    await asyncio.to_thread(_extract_flat, z, z.parent)
    z.unlink()
    return str(paths.RUNTIMES / "uv" / _exe("uv"))


def recipe_python(name: str) -> Path:
    d = paths.ENVS / name
    return d / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def recipe_status(name: str) -> dict[str, Any]:
    marker = paths.ENVS / name / "aistore-recipe.json"
    if marker.exists() and recipe_python(name).exists():
        return {"installed": True, **json.loads(marker.read_text())}
    return {"installed": False}


async def _run(cmd: list[str], job: Job) -> None:
    job.log("$ " + " ".join(cmd))
    proc = await asyncio.create_subprocess_exec(
        *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
        creationflags=_no_window(), env={**env_for_subprocess(), "UV_LINK_MODE": "copy"},  # OneDrive-safe
    )
    assert proc.stdout
    try:
        async for line in proc.stdout:
            job.log(line.decode(errors="replace"))
            job.update(None, line.decode(errors="replace").strip()[:120] or None)
        code = await proc.wait()
    except BaseException:
        if proc.returncode is None:  # cancelled: never leave uv running on a half-built env
            proc.kill()
            await proc.wait()
        raise
    if code != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd[:3])} ... (see logs)")


_recipe_locks: dict[str, asyncio.Lock] = {}


async def install_recipe(name: str, job: Job, p0: float = 0.0, p1: float = 1.0) -> dict[str, Any]:
    # One install/upgrade per environment at a time (two speech jobs must not both run uv on it).
    lock = _recipe_locks.setdefault(name, asyncio.Lock())
    async with lock:
        return await _install_recipe(name, job, p0, p1)


async def _install_recipe(name: str, job: Job, p0: float, p1: float) -> dict[str, Any]:
    st = recipe_status(name)
    spec = RECIPES[name]
    if st.get("installed") and st.get("packages") == spec["packages"]:
        return st
    uv = await ensure_uv(job)
    env = paths.ENVS / name
    job.update(p0, f"Creating Python {spec['python']} environment '{name}'")
    await _run([uv, "venv", str(env), "--python", spec["python"], "--allow-existing"], job)
    job.update(p0 + (p1 - p0) * 0.3, f"Installing packages into '{name}'")
    await _run([uv, "pip", "install", "--python", str(recipe_python(name)), *spec["packages"]], job)
    (env / "aistore-recipe.json").write_text(json.dumps({"name": name, "packages": spec["packages"]}))
    job.update(p1, f"Environment '{name}' ready")
    return recipe_status(name)


# ---------------------------------------------------------------- common


def status(runtime: str, backend: str) -> dict[str, Any]:
    if RUNTIME_FOR.get(runtime) == "native":
        return native_status(runtime, backend)
    if RUNTIME_FOR.get(runtime) == "recipe":
        return recipe_status(runtime)
    return {"installed": False, "error": f"unknown runtime {runtime}"}


async def ensure(runtime: str, backend: str, job: Job, p0: float = 0.0, p1: float = 1.0) -> dict[str, Any]:
    if RUNTIME_FOR.get(runtime) == "native":
        return await install_native(runtime, backend, job, p0, p1)
    if RUNTIME_FOR.get(runtime) == "recipe":
        return await install_recipe(runtime, job, p0, p1)
    raise RuntimeError(f"Runtime '{runtime}' is not available in this version of AI Store yet")


def all_status(backend: str) -> list[dict[str, Any]]:
    out = []
    for n, s in NATIVE.items():
        out.append({"id": n, "label": s["label"], "kind": "native", "license": s["license"],
                    **native_status(n, backend)})
    for n, s in RECIPES.items():
        out.append({"id": n, "label": s["label"], "kind": "python", **recipe_status(n)})
    return out


def env_for_subprocess() -> dict[str, str]:
    env = dict(os.environ)
    env.setdefault("PYTHONIOENCODING", "utf-8")
    return env
