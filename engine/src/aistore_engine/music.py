"""Offline song and instrumental generation with audio.cpp."""
import asyncio
import re
import secrets
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from . import backends, catalog, hardware, jobs, runtimes, state

router = APIRouter()

MAX_PROMPT, MAX_LYRICS = 2000, 8000  # keeps the command line far below Windows' 32k limit
MAX_SECONDS = {"stable_audio": 120, "ace_step": 240}  # audio.cpp cuts Stable Audio at ~120 s
# (log marker, progress, label): ACE-Step prints these session phases; Stable Audio is done in ~1 s.
_PHASES = (("ensure_planner", .08, "Writing the song plan"), ("ensure_pre_dit", .45, "Making music"),
           ("ensure_diffusion", .5, "Making music"), ("ensure_vae_decoder", .85, "Decoding audio"),
           ("session.wall_ms", .97, "Saving"))
_NOISE = ("[TRACE", "[TIMING", "text_output=", "audio_out", "audio_output")  # also keeps prompts out of reports


def check_request(prompt: str, lyrics: str, seed: int) -> None:
    if len(prompt) > MAX_PROMPT:
        raise ValueError(f"The description is too long (at most {MAX_PROMPT} characters).")
    if len(lyrics) > MAX_LYRICS:
        raise ValueError(f"The lyrics are too long (at most {MAX_LYRICS} characters).")
    if not -1 <= seed < 2 ** 32:
        raise ValueError("Seed must be -1 (random) or a whole number from 0 to 4294967295.")


def _failure(code: int | None, logs: list[str]) -> str:
    useful = [line for line in logs if line and not line.startswith(_NOISE)]
    key = [line for line in useful if "fail" in line.lower() or "error" in line.lower()]
    text = " ".join((key or useful)[-3:])[-500:]
    if "outofdevicememory" in text.lower().replace(" ", "") or "out of memory" in text.lower():
        text += (" The graphics card ran out of memory: close other programs that use the GPU, "
                 "or make a shorter piece.")
    return f"audio.cpp failed (exit {code}). {text}".strip()


class MusicReq(BaseModel):
    prompt: str
    lyrics: str = ""
    seconds: int = 30
    seed: int = -1
    model_id: str | None = None


@router.get("/api/music/models")
def models() -> list[dict]:
    ranked = []
    hw = hardware.detect()
    for mid, rec in state.installed.load().items():
        model = catalog.get(mid)
        if not model or model.get("runtime") != "audiocpp" or model.get("app") != "music":
            continue
        variant = next((v for v in model["variants"] if v["id"] == rec["variant"]), None)
        if not variant:
            continue
        level = hardware.verdict(variant, hw, model.get("cpu_ok", False))["level"]
        rank = (["great", "ok", "slow", "no"].index(level), -model["quality"], mid)
        ranked.append((rank, {"id": mid, "name": model["name"], "lyrics": (model.get("run") or {}).get("family") == "ace_step"}))
    return [item for _, item in sorted(ranked)]


def _command(model, rec, prompt, lyrics, seconds, seed, out: Path) -> list[str]:
    family = (model.get("run") or {}).get("family")
    if family not in ("ace_step", "stable_audio"):
        raise RuntimeError(f"{model.get('name', 'This model')} is not a music model this version of AI Store can run.")
    backend = runtimes.native_backend("audiocpp", rec["backend"])
    files = backends._file_args(model, rec)
    if "--model" not in files:
        raise RuntimeError("Missing music model file. Reinstall the model.")
    cmd = [str(runtimes.native_exe("audiocpp", backend)), "--task", "gen", "--family", family,
           *files, "--backend", backend, "--text", prompt, "--duration-seconds", str(seconds),
           "--seed", str(secrets.randbits(31) if seed == -1 else seed), "--log", "--load-progress", "1", "--out", str(out)]
    if family == "ace_step":
        cmd += ["--task-route", "text2music", "--lyrics", lyrics or "[Instrumental]"]
        # Without these ACE-Step's VAE decode runs out of memory even on a 16 GB card (it asked for
        # one 3.5 GB buffer for a 20 s song). Smaller decode tiles give bit-identical audio.
        cmd += ["--session-option", "ace_step.mem_saver=true",
                "--session-option", "ace_step.vae_tile_frames=256",
                "--session-option", "ace_step.vae_tile_overlap_frames=32"]
    return cmd


async def generate(mid, prompt, lyrics, seconds, seed, job, p0=0.0, p1=1.0) -> dict:
    model, rec = backends._require(mid)
    if model.get("app") != "music" or model.get("runtime") != "audiocpp":
        raise ValueError("Choose a music model.")
    check_request(prompt, lyrics, seed)
    seconds = max(5, min(MAX_SECONDS.get((model.get("run") or {}).get("family"), 120), seconds))
    out = backends._out_path("audio", "wav", prompt)
    note = ""
    if lyrics and (model.get("run") or {}).get("family") != "ace_step":
        note = "This model makes instrumentals only. Lyrics were ignored."
        job.log(note)
        lyrics = ""
    cmd = _command(model, rec, prompt, lyrics, seconds, seed, out)
    job.update(p0, "Loading " + model["name"])
    backends.stop_all()
    proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.STDOUT,
                                                creationflags=backends._no_window())
    try:
        progress = 0.03
        while True:
            job.update()
            try:
                raw = await asyncio.wait_for(proc.stdout.readline(), 0.5)
            except asyncio.TimeoutError:
                continue
            if not raw:
                break
            line = raw.decode(errors="replace").strip()
            job.log(line)
            if "runtime.load.phase" in line or "weights.upload_progress" in line:
                job.update(p0 + progress * (p1 - p0), "Loading model…")
                continue
            for marker, fraction, label in _PHASES:
                if marker in line and fraction > progress:
                    progress = fraction
                    job.update(p0 + progress * (p1 - p0), label)
            match = re.search(r"step\s+(\d+)\s*/\s*([1-9]\d*)", line, re.I)
            if match:
                progress = max(progress, min(.84, .25 + .59 * int(match[1]) / int(match[2])))
                job.update(p0 + progress * (p1 - p0), "Making music · " + match[0])
        code = await proc.wait()
        job.update()
        if code or not out.is_file() or out.stat().st_size <= 44:
            raise RuntimeError(_failure(code, job.logs))
        job.update(p1, note or "Music ready")
    except BaseException:
        await backends._kill(proc)
        out.unlink(missing_ok=True)
        raise
    result = {"audio": str(out), "url": backends.file_url(out), "seconds": seconds,
              "prompt": prompt, "lyrics": lyrics}
    if note:
        result["note"] = note
    return result


@router.post("/api/music")
async def make_music(req: MusicReq) -> dict:
    prompt = req.prompt.strip()
    if not prompt:
        raise HTTPException(400, "Describe the music you want.")
    choices = [m for m in models() if not req.model_id or m["id"] == req.model_id]
    if not choices:
        raise HTTPException(400, "Choose an installed music model.")
    try:
        check_request(prompt, req.lyrics.strip(), req.seed)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    mid = choices[0]["id"]
    return jobs.start("music", f"Music: {prompt[:40]}",
                      lambda job: generate(mid, prompt, req.lyrics.strip(), req.seconds, req.seed, job),
                      {"model_id": mid}).to_dict()
