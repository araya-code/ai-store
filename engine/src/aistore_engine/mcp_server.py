"""MCP server: lets Claude, Gemini CLI, Cursor, VS Code, etc. use AI Store's offline models.

It is a thin client of the running engine (127.0.0.1), so the desktop app and any
AI agent share the same installed models, GPU scheduling and outputs.

  aistore-engine mcp                 # stdio (Claude Desktop / Claude Code / Gemini CLI)
  aistore-engine mcp --http 47861    # streamable HTTP on localhost
"""

from __future__ import annotations

import asyncio
import logging
import subprocess
import sys
import time
from typing import Any

import httpx
from mcp.server import MCPServer
from mcp.server.mcpserver import Context, Image

from . import paths

BASE = f"http://127.0.0.1:{paths.DEFAULT_PORT}"
logging.getLogger("httpx").setLevel(logging.WARNING)

mcp = MCPServer(
    "ai-store",
    title="AI Store (offline models)",
    instructions=(
        "AI Store runs open-source AI models fully offline on the user's PC. Use search_models to see "
        "what exists and whether it fits the user's hardware, install_model to add one (ask the user first: "
        "it downloads gigabytes and they must accept the model's license), then chat/generate_image/"
        "transcribe/speak or run_pipeline. Many models are NON-COMMERCIAL: check the license field. "
        "export_to_app copies a result into the user's Unity/Godot/Blender project."),
)


async def _ensure_engine() -> None:
    async with httpx.AsyncClient(timeout=2) as c:
        try:
            if (await c.get(BASE + "/api/health")).status_code == 200:
                return
        except httpx.HTTPError:
            pass
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "DETACHED_PROCESS", 0)
    subprocess.Popen([sys.executable, "-m", "aistore_engine", "serve"], creationflags=flags,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    async with httpx.AsyncClient(timeout=2) as c:
        for _ in range(60):
            await asyncio.sleep(0.5)
            try:
                if (await c.get(BASE + "/api/health")).status_code == 200:
                    return
            except httpx.HTTPError:
                pass
    raise RuntimeError("Could not start the AI Store engine")


async def _call(method: str, path: str, **kw: Any) -> Any:
    await _ensure_engine()
    async with httpx.AsyncClient(timeout=None) as c:
        r = await c.request(method, BASE + path, **kw)
        if r.status_code >= 400:
            try:
                detail = r.json().get("detail")
            except Exception:  # noqa: BLE001
                detail = r.text
            raise RuntimeError(str(detail))
        return r.json()


async def _wait(job: dict[str, Any], ctx: Context | None, timeout: float = 3600) -> dict[str, Any]:
    t0 = time.time()
    while job["status"] in ("queued", "running"):
        if time.time() - t0 > timeout:
            return job
        if ctx:
            await ctx.report_progress(job["progress"], 1.0, job.get("message") or job["title"])
        await asyncio.sleep(1.0)
        job = await _call("GET", f"/api/jobs/{job['id']}")
    if job["status"] == "error":
        raise RuntimeError(job["error"])
    return job


def _brief(m: dict[str, Any]) -> dict[str, Any]:
    return {"id": m["id"], "name": m["name"], "category": m["category"], "app": m.get("app"),
            "summary": m.get("summary"), "license": m["license"], "gated": m.get("gated", False),
            "fits_this_pc": m["verdict"]["text"], "recommended_variant": m.get("recommended_variant"),
            "installed": bool(m.get("installed"))}


@mcp.tool()
async def get_hardware() -> dict[str, Any]:
    """The user's CPU, RAM, GPU, graphics memory and AI Store tier (eco / balanced / high / max)."""
    return await _call("GET", "/api/hardware")


@mcp.tool()
async def search_models(query: str = "", category: str = "", installed_only: bool = False) -> list[dict[str, Any]]:
    """Search the AI Store catalog. category examples: chat, code, vision, image, speech-to-text,
    text-to-speech, translate, music, video, 3d. Each result says whether it fits this PC and its license."""
    cat = await _call("GET", "/api/catalog")
    q = query.lower()
    out = []
    for m in cat["models"]:
        if category and m["category"] != category:
            continue
        if installed_only and not m.get("installed"):
            continue
        hay = " ".join([m["id"], m["name"], m.get("summary", ""), " ".join(m.get("tags", []))]).lower()
        if q and q not in hay:
            continue
        out.append(_brief(m))
    return out[:40]


@mcp.tool()
async def model_details(model_id: str) -> dict[str, Any]:
    """Full catalog entry for one model: variants per tier, file sizes, license and fit verdicts."""
    return await _call("GET", f"/api/models/{model_id}")


@mcp.tool()
async def install_model(model_id: str, user_accepted_license: bool, variant: str = "",
                        ctx: Context | None = None) -> dict[str, Any]:
    """Download and set up a model (runtime + weights from Hugging Face). Only call after the user has
    agreed: it can download many GB, and they must accept the model's license (some are non-commercial)."""
    job = await _call("POST", f"/api/models/{model_id}/install",
                      json={"variant": variant or None, "accept_license": user_accepted_license})
    job = await _wait(job, ctx)
    return {"status": job["status"], "result": job.get("result")}


@mcp.tool()
async def setup_for_task(task: str, user_accepted_license: bool = False,
                         ctx: Context | None = None) -> dict[str, Any]:
    """One-click setup for a task: chat, image, video, speak, transcribe, code, translate, vision, dub,
    voice-clone, remove-bg, depth-map, upscale or image-edit (or a pipeline id). Picks the best model for this PC. Call first with user_accepted_license=false to
    see what would be downloaded (sizes, licenses); call again with true only after the user agrees."""
    from .setup import TASKS
    is_pipe = task not in {t["id"] for t in TASKS}
    q = {"pipeline_id": task} if is_pipe else {"apps": task}
    plan = await _call("GET", "/api/setup/plan", params=q)
    if not user_accepted_license or plan["ready"]:
        return {"plan": plan, "next": "Ask the user to accept, then call again with user_accepted_license=true"
                if not plan["ready"] else "Ready to use"}
    body = {"pipeline_id": task} if is_pipe else {"apps": [task]}
    job = await _call("POST", "/api/setup", json={**body, "accept_license": True})
    job = await _wait(job, ctx)
    return {"status": job["status"], "error": job.get("error"), "result": job.get("result")}


@mcp.tool()
async def chat(prompt: str, system: str = "", model_id: str = "", max_tokens: int = 1024) -> str:
    """Ask an installed local language model. Leave model_id empty to use the best installed one."""
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    r = await _call("POST", "/api/chat", json={"model_id": model_id or None, "messages": msgs,
                                                "max_tokens": max_tokens})
    return r["text"]


@mcp.tool()
async def generate_image(prompt: str, model_id: str = "", width: int = 1024, height: int = 1024,
                         steps: int = 0, ctx: Context | None = None) -> list[Any]:
    """Generate an image offline. Returns the picture and its file path."""
    job = await _call("POST", "/api/image", json={"model_id": model_id or None, "prompt": prompt,
                                                   "width": width, "height": height, "steps": steps or None})
    job = await _wait(job, ctx)
    path = job["result"]["image"]
    return [Image(path=path), f"Saved to {path}"]


@mcp.tool()
async def generate_music(prompt: str, lyrics: str = "", seconds: int = 30, seed: int = -1,
                         model_id: str = "", ctx: Context | None = None) -> dict[str, Any]:
    """Make a WAV offline. ACE-Step accepts lyrics. Stable Audio makes instrumentals only."""
    job = await _call("POST", "/api/music", json={"prompt": prompt, "lyrics": lyrics,
                      "seconds": seconds, "seed": seed, "model_id": model_id or None})
    job = await _wait(job, ctx)
    return job["result"] if job["status"] == "done" else job


@mcp.tool()
async def generate_video(prompt: str, start_image_path: str = "", seconds: float = 2.0, width: int = 0,
                         height: int = 0, model_id: str = "", ctx: Context | None = None) -> dict[str, Any]:
    """Generate a short video clip offline (text-to-video, or image-to-video from start_image_path).
    Takes minutes. Returns the .webm path."""
    job = await _call("POST", "/api/video", json={
        "model_id": model_id or None, "prompt": prompt, "image": start_image_path or None,
        "seconds": seconds, "width": width or None, "height": height or None})
    job = await _wait(job, ctx)
    if job["status"] != "done":
        return {"status": job["status"], "error": job.get("error")}
    r = job["result"]
    return {"video": r["video"], "seconds": r["seconds"], "frames": r["frames"]}


@mcp.tool()
async def dub_media(input_path: str, target_language: str, voice: str = "",
                    ctx: Context | None = None) -> dict[str, Any]:
    """Dub an audio or video file into another language, offline (transcribe -> translate -> speak).
    target_language: en-us, en-gb, es, fr-fr, hi, it, ja, pt-br or zh. Also writes translated .srt.
    Returns the dubbed file path (.mp4 for video, .wav for audio)."""
    job = await _call("POST", "/api/dub", json={"input": input_path, "target_lang": target_language,
                                                 "voice": voice or None})
    job = await _wait(job, ctx)
    if job["status"] != "done":
        return {"status": job["status"], "error": job.get("error")}
    r = job["result"]
    return {"output": r["output"], "srt": r["srt"], "seconds": r.get("seconds")}


@mcp.tool()
async def clone_voice(text: str, reference_audio_path: str, reference_text: str = "",
                      user_has_consent: bool = False, ctx: Context | None = None) -> dict[str, Any]:
    """Speak English text in the voice of a 5-15 second reference clip on this PC. Returns the .wav path.
    Ask the user first: set user_has_consent=true only if they confirm it is their own voice or they have
    the speaker's permission. Never use it to impersonate anyone. reference_text is optional."""
    job = await _call("POST", "/api/voice-clone", json={
        "text": text, "ref_audio": reference_audio_path, "ref_text": reference_text,
        "consent": user_has_consent})
    job = await _wait(job, ctx)
    if job["status"] != "done":
        return {"status": job["status"], "error": job.get("error")}
    return job["result"]


@mcp.tool()
async def remove_background(image_path: str, model_id: str = "", ctx: Context | None = None) -> list[Any]:
    """Remove the background from a picture on this PC, fully offline. Returns the transparent PNG and its path."""
    job = await _call("POST", "/api/image-tools/remove-bg",
                      json={"input": image_path, "model_id": model_id or None})
    job = await _wait(job, ctx)
    if job["status"] != "done":
        return [f"Status: {job['status']} {job.get('error') or ''}"]
    path = job["result"]["image"]
    return [Image(path=path), f"Saved to {path}"]


@mcp.tool()
async def edit_image(image_path: str, instruction: str, ctx: Context | None = None) -> list[Any]:
    """Edit a local PNG or JPEG offline with a text instruction ("make it night time", "remove the car").
    Needs the Qwen-Image-Edit model (setup_for_task("image-edit")). Takes a few minutes."""
    job = await _call("POST", "/api/image-edit", json={"input": image_path, "instruction": instruction})
    job = await _wait(job, ctx)
    if job["status"] != "done":
        return [f"Status: {job['status']} {job.get('error') or ''}"]
    path = job["result"]["image"]
    return [Image(path=path), f"Saved to {path}"]


@mcp.tool()
async def depth_map(image_path: str, model_id: str = "", ctx: Context | None = None) -> list[Any]:
    """Make a depth map of a picture on this PC, fully offline (white = near, relative depth).
    Returns a colored preview, plus the paths of the preview and the 16-bit grayscale PNG."""
    job = await _call("POST", "/api/image-tools/depth",
                      json={"input": image_path, "model_id": model_id or None})
    job = await _wait(job, ctx)
    if job["status"] != "done":
        return [f"Status: {job['status']} {job.get('error') or ''}"]
    r = job["result"]
    return [Image(path=r["image"]), f"16-bit depth map: {r['depth16']}\nPreview: {r['image']}"]


@mcp.tool()
async def upscale_image(image_path: str, model_id: str = "", ctx: Context | None = None) -> list[Any]:
    """Upscale a picture 4x and sharpen it on this PC, fully offline. Inputs over 1600 px on the long side
    are shrunk to 1600 px first. Returns the path of the new PNG."""
    job = await _call("POST", "/api/image-tools/upscale",
                      json={"input": image_path, "model_id": model_id or None})
    job = await _wait(job, ctx)
    if job["status"] != "done":
        return [f"Status: {job['status']} {job.get('error') or ''}"]
    r = job["result"]
    # no inline image: a 4x result can be tens of megabytes
    return [f"Saved to {r['image']} ({r['width']}x{r['height']}). {r.get('note', '')}".strip()]


@mcp.tool()
async def transcribe(file_path: str, language: str = "", translate_to_english: bool = False,
                     model_id: str = "", ctx: Context | None = None) -> dict[str, Any]:
    """Speech to text for an audio or video file on this PC. Also writes .srt subtitles and .txt."""
    job = await _call("POST", "/api/transcribe", json={
        "model_id": model_id or None, "input": file_path, "language": language,
        "task": "translate" if translate_to_english else "transcribe"})
    job = await _wait(job, ctx)
    r = job["result"]
    return {"text": r["text"], "srt": r["srt"], "txt": r["txt"], "language": r.get("language")}


@mcp.tool()
async def speak(text: str, voice: str = "", speed: float = 1.0, model_id: str = "",
                ctx: Context | None = None) -> dict[str, Any]:
    """Text to speech with an installed preset voice (not voice cloning). Returns the .wav path."""
    job = await _call("POST", "/api/speak", json={"model_id": model_id or None, "text": text,
                                                   "voice": voice or None, "speed": speed})
    job = await _wait(job, ctx)
    return job["result"]


@mcp.tool()
async def list_pipelines() -> list[dict[str, Any]]:
    """Ready-made multi-model pipelines (e.g. video -> subtitles -> translated voice) and whether
    the models each one needs are installed."""
    r = await _call("GET", "/api/pipelines")
    return [{"id": p["id"], "name": p["name"], "description": p.get("description"),
             "inputs": p.get("inputs", []), "ready": p["check"]["ready"]} for p in r["pipelines"]]


@mcp.tool()
async def run_pipeline(pipeline_id: str, inputs: dict[str, Any], ctx: Context | None = None) -> dict[str, Any]:
    """Run a pipeline by id with its inputs (file inputs are paths on this PC)."""
    job = await _call("POST", "/api/pipelines/run", json={"pipeline_id": pipeline_id, "inputs": inputs})
    job = await _wait(job, ctx)
    return job["result"]


@mcp.tool()
async def plan_pipeline(task: str) -> dict[str, Any]:
    """Let a local model turn a plain-language task into a pipeline (returned, not run)."""
    return await _call("POST", "/api/pipelines/plan", json={"task": task})


@mcp.tool()
async def export_to_app(file_path: str, target: str = "") -> dict[str, Any]:
    """Copy a generated file into the user's Unity / Godot / Blender project or folder (set in Settings).
    Unity files land in Assets/AIStore/<Textures|Audio|Models>/ and import automatically."""
    return await _call("POST", "/api/export", json={"file": file_path, "target": target or None})


@mcp.tool()
async def recent_outputs(limit: int = 20) -> list[dict[str, Any]]:
    """Files AI Store generated recently (images, audio, transcripts)."""
    return (await _call("GET", "/api/outputs", params={"limit": limit}))


def main(http_port: int | None = None) -> None:
    if http_port:
        mcp.run("streamable-http", host="127.0.0.1", port=http_port)
    else:
        mcp.run("stdio")
