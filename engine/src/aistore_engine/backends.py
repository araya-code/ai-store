"""Run installed models. Each function maps one 'app type' onto an open-source runtime."""

from __future__ import annotations

import asyncio
import json
import os
import re
import secrets
import socket
import subprocess
import time
from pathlib import Path
from typing import Any

import httpx

from . import catalog, hardware, installer, jobs, paths, runtimes

_servers: dict[str, dict[str, Any]] = {}   # model_id -> {proc, port, url, started}


def _no_window() -> int:
    return getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _require(model_id: str) -> tuple[dict[str, Any], dict[str, Any]]:
    if not catalog.safe_id(model_id):
        raise RuntimeError(f"Invalid model id {model_id!r}")
    rec = installer.installed(model_id)
    model = catalog.installed_manifest(model_id, rec) if rec else catalog.get_current(model_id)
    if not model:
        raise RuntimeError(f"Unknown model '{model_id}'")
    if not rec:
        raise RuntimeError(f"'{model['name']}' is not installed yet. Install it from the store first.")
    return model, rec


def _file_args(model: dict[str, Any], rec: dict[str, Any]) -> list[str]:
    variant = catalog.find_variant(model, rec["variant"])
    if not variant:
        raise RuntimeError(f"The installed variant '{rec['variant']}' of {model['name']} is missing from the model list.")
    args: list[str] = []
    for spec in variant["files"]:
        if spec.get("arg") and spec.get("role") in rec["files"]:
            args += [spec["arg"], rec["files"][spec["role"]]]
    return args


def _out_path(kind: str, ext: str, hint: str = "") -> Path:
    d = paths.OUTPUTS / kind
    d.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", hint.lower()).strip("-")[:40] or kind
    return d / f"{time.strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(4)}-{slug}.{ext}"


def file_url(p: str | Path) -> str:
    rel = Path(p).resolve().relative_to(paths.OUTPUTS.resolve())
    return "/files/" + rel.as_posix()


# ------------------------------------------------------------------ LLM servers (llama.cpp)


def servers() -> list[dict[str, Any]]:
    out = []
    for mid, s in list(_servers.items()):
        if s["proc"].poll() is not None:
            _servers.pop(mid, None)
            continue
        out.append({"model_id": mid, "port": s["port"], "url": s["url"], "started": s["started"]})
    return out


def stop_server(model_id: str) -> bool:
    s = _servers.pop(model_id, None)
    if not s:
        return False
    s["proc"].terminate()
    try:
        s["proc"].wait(timeout=10)
    except subprocess.TimeoutExpired:
        s["proc"].kill()
    return True


def stop_all() -> None:
    for mid in list(_servers):
        stop_server(mid)


def free_memory_gb() -> float | None:
    """Memory a new process can still commit (free RAM + free page file), in GB. None if unknown."""
    try:
        if os.name == "nt":
            import ctypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

            st = MEMORYSTATUSEX()
            st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):
                return st.ullAvailPageFile / 1024**3  # "commit" still available
        import psutil

        return (psutil.virtual_memory().available + psutil.swap_memory().free) / 1024**3
    except Exception:
        return None


def kill_orphans() -> list[int]:
    """Stop llama-server / sd-cli / audiocpp_cli processes left behind by an engine that crashed or was killed.

    Windows does not stop child processes with their parent, and a leftover server keeps
    gigabytes of graphics memory, so the next big model fails. Only processes started from
    AI Store's own runtimes folder whose parent engine is gone are stopped.
    """
    import psutil

    root = str(paths.RUNTIMES.resolve()).lower()
    killed = []
    for p in psutil.process_iter(["pid", "name", "exe", "ppid", "create_time"]):
        try:
            if (p.info["name"] or "").lower() not in ("llama-server.exe", "sd-cli.exe", "audiocpp_cli.exe", "llama-server", "sd-cli", "audiocpp_cli"):
                continue
            if not str(p.info["exe"] or "").lower().startswith(root):
                continue
            try:
                parent = psutil.Process(p.info["ppid"])
                alive = parent.is_running() and parent.create_time() <= p.info["create_time"]
            except psutil.NoSuchProcess:
                alive = False
            if not alive:
                p.kill()
                killed.append(p.info["pid"])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return killed


async def start_llm(model_id: str) -> dict[str, Any]:
    model, rec = _require(model_id)
    if model["runtime"] != "llamacpp":
        raise RuntimeError(f"{model['name']} is not a llama.cpp model")
    s = _servers.get(model_id)
    if s and s["proc"].poll() is None:
        return {"model_id": model_id, "url": s["url"], "port": s["port"]}
    # One chat model on the GPU at a time keeps small cards happy.
    stop_all()
    port = _free_port()
    exe = runtimes.native_exe("llamacpp", rec["backend"])
    run = model.get("run", {})
    cmd = [str(exe), *_file_args(model, rec), "--host", "127.0.0.1", "--port", str(port),
           "-c", str(run.get("ctx", 8192)), "--alias", model_id]
    # llama.cpp's own --fit (on by default) decides how many layers fit in VRAM; we only force CPU.
    if rec["backend"] == "cpu":
        cmd += ["-ngl", "0"]
    cmd += [str(x) for x in run.get("args", [])]
    log = open(paths.STATE / f"llama-{model_id}.log", "w", encoding="utf-8", errors="replace")
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, creationflags=_no_window(),
                            cwd=str(exe.parent))
    url = f"http://127.0.0.1:{port}"
    _servers[model_id] = {"proc": proc, "port": port, "url": url, "started": time.time()}
    async with httpx.AsyncClient(timeout=2) as c:
        for _ in range(600):
            if proc.poll() is not None:
                _servers.pop(model_id, None)
                tail = (paths.STATE / f"llama-{model_id}.log").read_text(errors="replace")[-1500:]
                raise RuntimeError(f"llama-server exited early:\n{tail}")
            try:
                r = await c.get(url + "/health")
                if r.status_code == 200:
                    return {"model_id": model_id, "url": url, "port": port}
            except httpx.HTTPError:
                pass
            await asyncio.sleep(0.5)
    raise RuntimeError("llama-server did not become ready in 5 minutes")


async def chat(model_id: str, messages: list[dict[str, Any]], max_tokens: int = 1024,
               temperature: float = 0.7, json_schema: dict | None = None, think: bool = False) -> str:
    srv = await start_llm(model_id)
    # Tasks (pipelines, MCP) want the answer, not a long hidden reasoning trace.
    body: dict[str, Any] = {"model": model_id, "messages": messages, "max_tokens": max_tokens,
                            "temperature": temperature,
                            "chat_template_kwargs": {"enable_thinking": think}}
    if json_schema:
        body["response_format"] = {"type": "json_schema", "json_schema": {"name": "out", "schema": json_schema}}
    async with httpx.AsyncClient(timeout=None) as c:
        r = await c.post(srv["url"] + "/v1/chat/completions", json=body)
        r.raise_for_status()
        msg = r.json()["choices"][0]["message"]
        return msg.get("content") or msg.get("reasoning_content") or ""


# ------------------------------------------------------------------ images (stable-diffusion.cpp)


async def _run_sd(model: dict[str, Any], rec: dict[str, Any], extra: list[str], out: Path, job: jobs.Job,
                  what: str) -> None:
    """Run stable-diffusion.cpp's sd-cli with the model's files + args, streaming step progress."""
    stop_all()  # free graphics memory held by chat models
    run = model.get("run", {})
    exe = runtimes.native_exe("sdcpp", rec["backend"])
    cmd = [str(exe), *_file_args(model, rec), *extra, "-o", str(out), *[str(x) for x in run.get("args", [])]]
    hw = hardware.detect()
    variant = catalog.find_variant(model, rec["variant"]) or {}
    need = float(variant.get("vram_gb", 0))
    if hw["vram_gb"] < need or run.get("mode") == "video":
        cmd.append("--offload-to-cpu")  # video models swap parts in and out; keeps peak VRAM low
    if "--offload-to-cpu" in cmd:
        # Offloaded weights live in normal memory. Without enough free memory sd-cli crashes
        # minutes later with no message, so check first and say what to do.
        need_ram = float(variant.get("disk_gb") or 0) + 1.5
        free = free_memory_gb()
        if free is not None and need_ram > 2 and free < need_ram:
            raise RuntimeError(
                f"{model['name']} needs about {need_ram:.0f} GB of free memory (RAM + page file), but only "
                f"{free:.1f} GB is free right now. Close other programs (browsers, games, other AI apps), "
                "pause OneDrive or Dropbox syncing if it is busy, then try again.")
    job.log("$ " + " ".join(cmd))
    proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.STDOUT,
                                                creationflags=_no_window(), cwd=str(exe.parent))
    assert proc.stdout
    buf = b""
    phase = 0  # video: 1st progress bar = sampling, later bars = decoding
    try:
        await _pump_sd(proc, job, buf, phase)
        if job.cancel_requested:
            raise jobs.Cancelled()
        code = await proc.wait()
    except BaseException:
        await _kill(proc)
        raise
    if code != 0 or not out.exists():
        tail = "\n".join(job.logs[-15:])
        hint = ""
        if code != 0 and not re.search(r"\[E\]|error", tail, re.I):
            # sd-cli sometimes exits without a message when the graphics card runs out of memory.
            hint = ("\n\nThe generator stopped without an error message (exit code "
                    f"{code}). This usually means the graphics card or the computer ran out of memory. Close other "
                    "programs that use the GPU or a lot of memory (games, browsers with many tabs, other AI apps) and try again, "
                    "or use a smaller model.")
        raise RuntimeError(f"{what} failed (exit code {code}):\n" + tail + hint)


async def _kill(proc: asyncio.subprocess.Process) -> None:
    if proc.returncode is None:
        try:
            proc.kill()
        except ProcessLookupError:
            pass
        try:
            await asyncio.wait_for(proc.wait(), 10)
        except asyncio.TimeoutError:
            pass


async def _pump_sd(proc: asyncio.subprocess.Process, job: jobs.Job, buf: bytes, phase: int) -> None:
    assert proc.stdout
    while True:
        if job.cancel_requested:
            raise jobs.Cancelled()
        chunk = await proc.stdout.read(512)
        if not chunk:
            break
        buf += chunk
        *lines, buf = re.split(rb"[\r\n]", buf)
        for ln in lines:
            s = ln.decode(errors="replace")
            if s.strip() and not re.match(r"^\s*\|", s):
                job.log(s)
            m = re.search(r"\|\s*(\d+)/(\d+)", s)
            if m:
                cur, tot = int(m.group(1)), int(m.group(2))
                if phase == 0:
                    job.update(0.1 + 0.85 * cur / max(1, tot), f"Step {cur}/{tot}")
                    if cur == tot:
                        phase = 1
                else:
                    job.update(max(job.progress, 0.96), "Decoding frames")
            elif "loading" in s.lower() and phase == 0:
                job.update(0.05, "Loading model")


async def generate_image(model_id: str, prompt: str, job: jobs.Job, width: int | None = None,
                         height: int | None = None, steps: int | None = None, seed: int = -1,
                         negative: str = "", init_image: str | None = None) -> dict[str, Any]:
    model, rec = _require(model_id)
    if model.get("app") != "image":
        raise RuntimeError(f"{model['name']} is not an image model")
    d = model.get("run", {}).get("defaults", {})
    out = _out_path("images", "png", prompt)
    extra = ["-p", prompt, "-W", str(width or d.get("width", 1024)), "-H", str(height or d.get("height", 1024)),
             "--steps", str(steps or d.get("steps", 20)), "-s", str(seed)]
    if negative:
        extra += ["-n", negative]
    if init_image:
        extra += ["-i", init_image]
    await _run_sd(model, rec, extra, out, job, "Image generation")
    return {"image": str(out), "url": file_url(out), "prompt": prompt}


async def generate_video(model_id: str, prompt: str, job: jobs.Job, width: int | None = None,
                         height: int | None = None, seconds: float | None = None, steps: int | None = None,
                         seed: int = -1, negative: str = "", init_image: str | None = None) -> dict[str, Any]:
    """Text-to-video, or image-to-video when init_image is given (Wan 2.2 via stable-diffusion.cpp)."""
    model, rec = _require(model_id)
    if model.get("app") != "video":
        raise RuntimeError(f"{model['name']} is not a video model")
    d = model.get("run", {}).get("defaults", {})
    fps = int(d.get("fps", 16))
    frames = int(d.get("frames", 33))
    if seconds:
        frames = max(5, min(121, round(seconds * fps)))
        frames = round((frames - 1) / 4) * 4 + 1  # Wan wants 4n+1 frames
    out = _out_path("videos", "webm", prompt)
    extra = ["-p", prompt, "-W", str(width or d.get("width", 832)), "-H", str(height or d.get("height", 480)),
             "--steps", str(steps or d.get("steps", 20)), "-s", str(seed),
             "--video-frames", str(frames), "--fps", str(fps)]
    if negative:
        extra += ["-n", negative]
    if init_image and "image" in (model.get("io", {}).get("in") or []):
        extra += ["-i", init_image]
    elif init_image:
        job.log(f"{model['name']} makes video from text only; the start image is ignored.")
    await _run_sd(model, rec, extra, out, job, "Video generation")
    return {"video": str(out), "url": file_url(out), "prompt": prompt, "frames": frames, "fps": fps,
            "seconds": round(frames / fps, 1)}


# ------------------------------------------------------------------ speech (recipe env)


async def _worker(job: jobs.Job, args: list[str], p0: float = 0.0, p1: float = 1.0,
                  script_name: str = "speech_worker.py") -> dict[str, Any]:
    """Run recipes/<script_name> inside the speech env. Protocol: PROGRESS <0..1> <msg> / RESULT <json>."""
    py = runtimes.recipe_python("speech")
    if not py.exists():
        raise RuntimeError("The speech environment is not installed. Install a voice model first.")
    if runtimes.recipe_status("speech").get("packages") != runtimes.RECIPES["speech"]["packages"]:
        job.update(p0, "Updating the speech environment (one time)")
        await runtimes.install_recipe("speech", job, p0, p0)
    script = paths.RECIPES_DIR / script_name
    cmd = [str(py), "-I", "-X", "utf8", str(script), *args]
    job.log("$ " + " ".join(cmd))
    proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.STDOUT,
                                                creationflags=_no_window(), env=runtimes.env_for_subprocess())
    assert proc.stdout
    result: dict[str, Any] | None = None
    try:
        async for raw in proc.stdout:
            line = raw.decode("utf-8", errors="replace").rstrip()
            if line.startswith("PROGRESS "):
                _, p, *msg = line.split(" ", 2)
                job.update(p0 + (p1 - p0) * float(p), msg[0] if msg else None)
            elif line.startswith("RESULT "):
                result = json.loads(line[7:])
            elif line:
                job.log(line)
            if job.cancel_requested:
                raise jobs.Cancelled()
        if job.cancel_requested:
            raise jobs.Cancelled()
        code = await proc.wait()
    except BaseException:
        await _kill(proc)
        raise
    if code != 0 or result is None:
        raise RuntimeError(f"{script_name} failed:\n" + "\n".join(job.logs[-15:]))
    return result


async def transcribe(model_id: str, input_path: str, job: jobs.Job, language: str = "",
                     task: str = "transcribe", p0: float = 0.0, p1: float = 1.0) -> dict[str, Any]:
    model, rec = _require(model_id)
    engine = model.get("run", {}).get("engine", "whisper")
    out = _out_path("transcripts", "json", Path(input_path).stem)
    res = await _worker(job, ["transcribe", "--engine", engine, "--model", rec["files"]["model"],
                              "--input", input_path, "--out", str(out), "--language", language,
                              "--task", task], p0, p1)
    for k in ("json", "srt", "txt"):
        res[k + "_url"] = file_url(res[k])
    res["srt_text"] = Path(res["srt"]).read_text(encoding="utf-8")
    return res


async def speak(model_id: str, text: str, job: jobs.Job, voice: str | int | None = None,
                speed: float = 1.0, p0: float = 0.0, p1: float = 1.0) -> dict[str, Any]:
    model, rec = _require(model_id)
    voices = model.get("run", {}).get("voices", [])
    sid = 0
    if isinstance(voice, int) or (isinstance(voice, str) and voice.isdigit()):
        sid = int(voice)
    elif voice:
        match = next((v for v in voices if v["name"] == voice), None)
        if not match:
            raise RuntimeError(f"Unknown voice '{voice}'. Options: {[v['name'] for v in voices][:20]}...")
        sid = match["id"]
    elif voices:
        sid = model["run"].get("default_voice", 0)
    lang = next((v.get("lang", "") for v in voices if v["id"] == sid), "")
    tfile = _out_path("speech", "txt", text[:30])
    tfile.write_text(text, encoding="utf-8")
    out = tfile.with_suffix(".wav")
    res = await _worker(job, ["tts", "--model", rec["files"]["model"], "--text-file", str(tfile),
                              "--out", str(out), "--speaker", str(sid), "--speed", str(speed),
                              "--lang", lang], p0, p1)
    res["url"] = file_url(res["audio"])
    res["voice"] = next((v["name"] for v in voices if v["id"] == sid), str(sid))
    return res
