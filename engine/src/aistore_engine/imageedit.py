"""Instruction-based editing with a reference image and stable-diffusion.cpp."""

from __future__ import annotations

from math import sqrt
from pathlib import Path
from struct import unpack
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from . import backends, catalog, jobs, state

router = APIRouter()

# JPEG start-of-frame markers carrying the height and width.
JPEG_SOF = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
MAX_PIXELS = 1024 * 1024
ALIGNMENT = 16


class ImageEditReq(BaseModel):
    input: str
    instruction: str
    model_id: str | None = None
    steps: int | None = Field(default=None, ge=1)
    seed: int = -1


def _image_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as image:
        header = image.read(24)
        if len(header) == 24 and header[:16] == b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR":
            return unpack(">II", header[16:24])
        if header.startswith(b"\xff\xd8"):
            image.seek(2)
            while image.read(1) == b"\xff":
                marker = image.read(1)
                while marker == b"\xff":
                    marker = image.read(1)
                if not marker or marker in (b"\x00", b"\xd9", b"\xda"):
                    break
                length = int.from_bytes(image.read(2), "big")
                if length < 2:
                    break
                if marker[0] in JPEG_SOF:
                    frame = image.read(5) if length >= 8 else b""
                    if len(frame) == 5:
                        height, width = unpack(">HH", frame[1:5])
                        return width, height
                    break
                image.seek(length - 2, 1)
    raise ValueError("Choose a PNG or JPEG with a readable image header")


def _output_size(width: int, height: int) -> tuple[int, int]:
    if width <= 0 or height <= 0:
        raise ValueError("The image has invalid dimensions")
    scale = min(1.0, sqrt(MAX_PIXELS / (width * height)))
    w = max(1, round(width * scale / ALIGNMENT))
    h = max(1, round(height * scale / ALIGNMENT))
    max_blocks = MAX_PIXELS // (ALIGNMENT * ALIGNMENT)
    if w >= h:
        w = min(w, max_blocks // h)
    else:
        h = min(h, max_blocks // w)
    return w * ALIGNMENT, h * ALIGNMENT


def prepare_edit(req: ImageEditReq) -> tuple[str, str, Path, int, int]:
    instruction = req.instruction.strip()
    if not instruction:
        raise HTTPException(400, "Describe how to edit the image")

    try:
        source = Path(req.input).resolve(strict=True)
        if not source.is_file():
            raise HTTPException(400, f"Image not found: {req.input}")
    except (OSError, ValueError) as exc:
        raise HTTPException(400, f"Image not found: {req.input}") from exc

    mid = next(
        (mid for mid in state.installed.load()
         if (req.model_id is None or req.model_id == mid)
         and (catalog.get(mid) or {}).get("app") == "image-edit"),
        None,
    )
    if mid is None:
        raise HTTPException(400, "No matching image editing model is installed")

    try:
        width, height = _output_size(*_image_size(source))
    except OSError as exc:
        raise HTTPException(400, "Could not read the input image") from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc

    return mid, instruction, source, width, height


async def run_edit(mid: str, instruction: str, source: Path, width: int, height: int,
                   job: jobs.Job, *, steps: int | None = None, seed: int = -1) -> dict[str, Any]:
    model, rec = backends._require(mid)
    out = backends._out_path("images", "png", "edit-" + instruction[:30])
    steps = steps or model.get("run", {}).get("defaults", {}).get("steps", 20)
    extra = [
        "-p", instruction, "-r", str(source), "--steps", str(steps),
        "-W", str(width), "-H", str(height), "--seed", str(seed),
    ]
    await backends._run_sd(model, rec, extra, out, job, "Image edit")
    return {"image": str(out), "url": backends.file_url(out), "instruction": instruction}


@router.post("/api/image-edit")
async def image_edit(req: ImageEditReq) -> dict[str, Any]:
    prepared = prepare_edit(req)
    mid, instruction, *_ = prepared
    job = jobs.start("image-edit", f"Image edit: {instruction[:40]}",
                     lambda job: run_edit(*prepared, job, steps=req.steps, seed=req.seed), {"model_id": mid})
    return job.to_dict()
