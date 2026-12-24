"""Voice cloning: speak text in the voice of a short reference clip, with the speaker's consent."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from . import backends, catalog, jobs, state

APP = "voice-clone"
CONSENT_MESSAGE = "Only clone your own voice or a voice you have permission to use."

router = APIRouter()


class VoiceCloneReq(BaseModel):
    text: str
    ref_audio: str  # a path from /api/upload
    ref_text: str = ""  # transcript of the clip; optional, Pocket TTS does not need it
    consent: bool = False
    model_id: str | None = None
    speed: float = Field(1.0, ge=0.5, le=2.0)


def installed_models() -> list[dict[str, Any]]:
    out = []
    for mid, rec in state.installed.load().items():
        m = catalog.get(mid)
        if m and m.get("app") == APP:
            out.append({"id": mid, "name": m["name"], "variant": rec["variant"], "license": m["license"]})
    return out


async def clone(model_id: str, text: str, ref_audio: str, job: jobs.Job, ref_text: str = "",
                speed: float = 1.0, *, p0: float = 0, p1: float = 1) -> dict[str, Any]:
    _, rec = backends._require(model_id)
    tfile = backends._out_path("voice-clone", "txt", text[:30])
    tfile.write_text(text, encoding="utf-8")
    # "--opt=value" so a transcript starting with "-" is not read as an option
    try:
        res = await backends._worker(job, [
            "clone", "--model", rec["files"]["model"], "--ref-audio", ref_audio, f"--ref-text={ref_text}",
            "--text-file", str(tfile), "--out", str(tfile.with_suffix(".wav")), "--speed", str(speed)],
            p0, p1, script_name="clone_worker.py")
    finally:
        tfile.unlink(missing_ok=True)
    res["url"] = backends.file_url(res["audio"])
    return res


@router.get("/api/voice-clone/models")
def voice_clone_models() -> list[dict[str, Any]]:
    return installed_models()


def validate_input(text: str, ref_audio: str, consent: bool) -> None:
    if not consent:
        raise HTTPException(400, CONSENT_MESSAGE)
    if not text.strip():
        raise HTTPException(400, "Type the text to speak")
    if not Path(ref_audio).is_file():
        raise HTTPException(400, f"File not found: {ref_audio}")


@router.post("/api/voice-clone")
async def voice_clone(req: VoiceCloneReq) -> dict[str, Any]:
    validate_input(req.text, req.ref_audio, req.consent)
    ids = [m["id"] for m in installed_models()]
    if req.model_id and req.model_id not in ids:
        raise HTTPException(400, f"'{req.model_id}' is not an installed voice cloning model")
    mid = req.model_id or (ids[0] if ids else None)
    if not mid:
        raise HTTPException(400, "No voice cloning model installed")
    j = jobs.start("voice-clone", f"Clone voice: {req.text[:40]}", lambda job: clone(
        mid, req.text, req.ref_audio, job, req.ref_text, req.speed), {"model_id": mid})
    return j.to_dict()
