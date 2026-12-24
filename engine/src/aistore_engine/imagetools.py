"""Image tools: background removal, depth maps and 4x upscaling. api.py includes `router` automatically."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from . import backends, catalog, installer, jobs, state

router = APIRouter()

WORKER = "imagetools_worker.py"
TOOLS = {
    "remove-bg": ("background removal", "nobg"),
    "depth": ("depth map", "depth"),
    "upscale": ("upscaling", "4x"),
}


class RemoveBgReq(BaseModel):
    input: str  # a path from /api/upload or an earlier output
    model_id: str | None = None


class DepthReq(BaseModel):
    input: str
    model_id: str | None = None
    colorize: bool = True


class UpscaleReq(BaseModel):
    input: str
    model_id: str | None = None


def _installed_models() -> list[dict[str, Any]]:
    """Installed image-tool models with the tool each one does, best first."""
    out = []
    for mid in state.installed.load():
        m = catalog.get(mid)
        if m and m.get("app") == "image-tool":
            tool = (m.get("run") or {}).get("tool") or "remove-bg"
            out.append({"id": mid, "name": m["name"], "tool": tool, "quality": m.get("quality", 0)})
    return sorted(out, key=lambda m: (-m["quality"], m["id"]))


def prepare_tool(tool: str, path: str, model_id: str | None) -> tuple[Path, str, str]:
    """Check the input and pick the model for `tool`. Returns (input file, model id, model dir)."""
    inp = Path(path)
    if not inp.is_file():
        raise HTTPException(400, f"Image not found: {path}")
    mid = next((m["id"] for m in _installed_models()
                if m["tool"] == tool and (not model_id or m["id"] == model_id)), None)
    rec = installer.installed(mid) if mid else None
    if not rec:
        what, _ = TOOLS[tool]
        raise HTTPException(400, f"No {what} model installed")
    return inp, mid, rec["files"]["model"]


@router.get("/api/image-tools/models")
def models() -> list[dict[str, Any]]:
    return [{"id": m["id"], "name": m["name"], "tool": m["tool"]} for m in _installed_models()]


async def run_tool(tool: str, inp: Path, model_dir: str, job: jobs.Job, *,
                   colorize: bool = True, p0: float = 0, p1: float = 1) -> dict[str, Any]:
    _, suffix = TOOLS[tool]
    out = backends._out_path("images", "png", suffix)
    args = [tool, "--model", model_dir, "--input", str(inp), "--out", str(out)]
    if tool == "depth" and colorize:
        args.append("--colorize")
    res = await backends._worker(job, args, p0, p1, script_name=WORKER)
    res["url"] = backends.file_url(res["image"])
    if tool == "depth":
        res["depth16_url"] = backends.file_url(res["depth16"])
    return res


@router.post("/api/image-tools/remove-bg")
async def remove_bg(req: RemoveBgReq) -> dict[str, Any]:
    inp, mid, model_dir = prepare_tool("remove-bg", req.input, req.model_id)
    j = jobs.start("image-tool", f"Remove background: {inp.name[:40]}",
                   lambda job: run_tool("remove-bg", inp, model_dir, job), {"model_id": mid})
    return j.to_dict()


@router.post("/api/image-tools/depth")
async def depth(req: DepthReq) -> dict[str, Any]:
    inp, mid, model_dir = prepare_tool("depth", req.input, req.model_id)
    j = jobs.start("image-tool", f"Depth map: {inp.name[:40]}",
                   lambda job: run_tool("depth", inp, model_dir, job, colorize=req.colorize), {"model_id": mid})
    return j.to_dict()


@router.post("/api/image-tools/upscale")
async def upscale(req: UpscaleReq) -> dict[str, Any]:
    inp, mid, model_dir = prepare_tool("upscale", req.input, req.model_id)
    j = jobs.start("image-tool", f"Upscale 4x: {inp.name[:40]}",
                   lambda job: run_tool("upscale", inp, model_dir, job), {"model_id": mid})
    return j.to_dict()
