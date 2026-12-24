"""HTTP API used by the desktop UI and the MCP server. Listens on 127.0.0.1 only."""

from __future__ import annotations

import os
import sys
import shutil
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import __version__, backends, catalog, hardware, installer, jobs, paths, pipelines, runtimes, setup, state

app = FastAPI(title="AI Store engine", version=__version__)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173",
                                                  "tauri://localhost", "http://tauri.localhost"],
                   allow_methods=["*"], allow_headers=["*"])

_ALLOWED_HOSTS = {"127.0.0.1", "localhost", "tauri.localhost"}


@app.middleware("http")
async def local_only(request: Request, call_next):
    # Blocks DNS-rebinding: a web page cannot reach the engine through another hostname.
    host = (request.headers.get("host") or "").split(":")[0]
    if host and host not in _ALLOWED_HOSTS:
        return JSONResponse({"detail": "forbidden host"}, status_code=403)
    return await call_next(request)


@app.on_event("startup")
def _clean_up_leftovers() -> None:
    try:
        if killed := backends.kill_orphans():
            print(f"Stopped {len(killed)} model server(s) left over from an earlier run: {killed}")
    except Exception as e:  # never block startup on cleanup
        print(f"Leftover cleanup skipped: {e}")


@app.on_event("shutdown")
def _stop_model_servers() -> None:
    backends.stop_all()


def _job(j: jobs.Job) -> dict[str, Any]:
    return j.to_dict()


# ------------------------------------------------------------------ basics


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"ok": True, "version": __version__, "home": str(paths.HOME)}


@app.get("/api/hardware")
def get_hardware(refresh: bool = False) -> dict[str, Any]:
    return hardware.detect(force=refresh)


@app.get("/api/catalog")
def get_catalog() -> dict[str, Any]:
    return catalog.enriched()


@app.post("/api/catalog/reload")
def reload_catalog() -> dict[str, Any]:
    catalog.reload()
    return {"ok": True, "models": len(catalog.raw()["models"])}


@app.get("/api/models/{model_id}")
def get_model(model_id: str) -> dict[str, Any]:
    m = next((m for m in catalog.enriched()["models"] if m["id"] == model_id), None)
    if not m:
        raise HTTPException(404, "unknown model")
    return m


class InstallReq(BaseModel):
    variant: str | None = None
    accept_license: bool = False


@app.post("/api/models/{model_id}/install")
async def install_model(model_id: str, req: InstallReq) -> dict[str, Any]:
    m = catalog.get_current(model_id)
    if not m:
        raise HTTPException(404, "unknown model")
    if not req.accept_license:
        raise HTTPException(400, "You must accept the model license and the AI Store disclaimer first.")
    j = jobs.start("install", f"Install {m['name']}",
                   lambda job: installer.install(model_id, req.variant, job), {"model_id": model_id})
    return _job(j)


# ---------- one-click setup ("I want to make videos")


@app.get("/api/tasks")
def tasks() -> list[dict[str, Any]]:
    """Home-screen tasks with what is installed / what we'd install on this PC."""
    hw = hardware.detect()
    out = []
    for t in setup.TASKS:
        have = setup.installed_for(t["id"])
        out.append({**t, "installed_model": have,
                    "installed_name": catalog.get(have)["name"] if have else None,
                    "recommended": None if have else setup.best_model(t["id"], hw)})
    return out


def _setup_apps(apps: list[str] | None, pipeline_id: str | None) -> list[str]:
    if pipeline_id:
        p = catalog.pipeline(pipeline_id) or next(
            (p for p in state.JsonStore(paths.STATE / "pipelines.json", []).load() if p["id"] == pipeline_id), None)
        if not p:
            raise HTTPException(404, "unknown pipeline")
        return setup.apps_for_pipeline(p)
    if not apps:
        raise HTTPException(400, "Say what to set up: apps or pipeline_id")
    return apps


@app.get("/api/setup/plan")
def setup_plan(apps: str = "", pipeline_id: str | None = None) -> dict[str, Any]:
    return setup.plan(_setup_apps([a for a in apps.split(",") if a], pipeline_id))


class SetupReq(BaseModel):
    apps: list[str] | None = None
    pipeline_id: str | None = None
    accept_license: bool = False
    # "model_id:variant" list the user saw in the permission box; if the pick changed, ask again
    expect: list[str] | None = None


@app.post("/api/setup")
async def setup_run(req: SetupReq) -> dict[str, Any]:
    if not req.accept_license:
        raise HTTPException(400, "You must accept the model licenses and the AI Store disclaimer first.")
    apps = _setup_apps(req.apps, req.pipeline_id)
    p = setup.plan(apps)
    names = ", ".join(i["name"] for i in p["to_install"]) or "nothing new"
    picked = sorted(f"{i['model_id']}:{i['variant']}" for i in p["to_install"])
    if req.expect is not None and sorted(req.expect) != picked:
        raise HTTPException(409, "The recommended models changed since you looked. Please review and accept again.")
    if not p["to_install"] and p["unsupported"]:
        raise HTTPException(400, "No model for this task fits this PC yet: " + ", ".join(p["unsupported"]))
    if not p["disk_ok"]:
        raise HTTPException(400, f"Not enough free disk space: need {p['total_gb']} GB, have {p['disk_free_gb']} GB")
    j = jobs.start("install", f"Set up: {names}", lambda job: setup.run(apps, job, p),
                   {"apps": apps, "model_ids": [i["model_id"] for i in p["to_install"]]})
    return _job(j)


@app.delete("/api/models/{model_id}")
def uninstall_model(model_id: str) -> dict[str, Any]:
    backends.stop_server(model_id)
    try:
        return {"removed": installer.uninstall(model_id)}
    except (OSError, RuntimeError) as exc:
        raise HTTPException(400, str(exc)) from exc


class ReviewReq(BaseModel):
    stars: int
    text: str = ""
    name: str = "Me"


@app.get("/api/models/{model_id}/reviews")
def get_reviews(model_id: str) -> list[dict[str, Any]]:
    return state.reviews.load().get(model_id, [])


@app.post("/api/models/{model_id}/reviews")
def add_review(model_id: str, req: ReviewReq) -> dict[str, Any]:
    if not 1 <= req.stars <= 5:
        raise HTTPException(400, "stars must be 1-5")
    hw = hardware.detect()
    rec = installer.installed(model_id) or {}
    r = {"stars": req.stars, "text": req.text[:2000], "name": req.name[:40] or "Me", "at": time.time(),
         "gpu": hw.get("gpu"), "vram_gb": hw.get("vram_gb"), "variant": rec.get("variant")}
    all_r = state.reviews.load()
    all_r.setdefault(model_id, []).insert(0, r)
    state.reviews.save(all_r)
    return r


@app.get("/api/runtimes")
def get_runtimes() -> list[dict[str, Any]]:
    return runtimes.all_status(hardware.detect()["backend"])


# ------------------------------------------------------------------ jobs


@app.get("/api/jobs")
def list_jobs() -> list[dict[str, Any]]:
    return [j.to_dict() for j in jobs.all_jobs()]


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str, logs: bool = False) -> dict[str, Any]:
    j = jobs.get(job_id)
    if not j:
        raise HTTPException(404, "unknown job")
    return j.to_dict(logs=logs)


@app.post("/api/jobs/{job_id}/cancel")
def cancel_job(job_id: str) -> dict[str, Any]:
    return {"cancelled": jobs.cancel(job_id)}


# ------------------------------------------------------------------ run models


class ModelReq(BaseModel):
    model_id: str


@app.post("/api/chat/start")
async def chat_start(req: ModelReq) -> dict[str, Any]:
    try:
        return await backends.start_llm(req.model_id)
    except RuntimeError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/api/chat/stop")
def chat_stop(req: ModelReq) -> dict[str, Any]:
    return {"stopped": backends.stop_server(req.model_id)}


@app.get("/api/servers")
def list_servers() -> list[dict[str, Any]]:
    return backends.servers()


class ChatReq(BaseModel):
    model_id: str | None = None
    messages: list[dict[str, Any]]
    max_tokens: int = 1024
    temperature: float = 0.7


@app.post("/api/chat")
async def chat(req: ChatReq) -> dict[str, Any]:
    mid = req.model_id or pipelines.choose_model({"uses": "llm"})
    if not mid:
        raise HTTPException(400, "No chat model installed")
    try:
        text = await backends.chat(mid, req.messages, req.max_tokens, req.temperature)
    except RuntimeError as e:
        raise HTTPException(400, str(e)) from e
    return {"model_id": mid, "text": text}


class ImageReq(BaseModel):
    model_id: str | None = None
    prompt: str
    negative: str = ""
    width: int | None = None
    height: int | None = None
    steps: int | None = None
    seed: int = -1


@app.post("/api/image")
async def image(req: ImageReq) -> dict[str, Any]:
    mid = req.model_id or pipelines.choose_model({"uses": "image"})
    if not mid:
        raise HTTPException(400, "No image model installed")
    j = jobs.start("image", f"Image: {req.prompt[:40]}", lambda job: backends.generate_image(
        mid, req.prompt, job, req.width, req.height, req.steps, req.seed, req.negative), {"model_id": mid})
    return _job(j)


class VideoReq(BaseModel):
    model_id: str | None = None
    prompt: str
    negative: str = ""
    width: int | None = None
    height: int | None = None
    seconds: float | None = None
    steps: int | None = None
    seed: int = -1
    image: str | None = None  # start frame (image-to-video): a path from /api/upload or an output


@app.post("/api/video")
async def video(req: VideoReq) -> dict[str, Any]:
    mid = req.model_id or pipelines.choose_model({"uses": "video"})
    if not mid:
        raise HTTPException(400, "No video model installed")
    j = jobs.start("video", f"Video: {req.prompt[:40]}", lambda job: backends.generate_video(
        mid, req.prompt, job, req.width, req.height, req.seconds, req.steps, req.seed, req.negative,
        req.image), {"model_id": mid})
    return _job(j)


class TranscribeReq(BaseModel):
    model_id: str | None = None
    input: str
    language: str = ""
    task: str = "transcribe"


@app.post("/api/transcribe")
async def transcribe(req: TranscribeReq) -> dict[str, Any]:
    mid = req.model_id or pipelines.choose_model({"uses": "transcribe"})
    if not mid:
        raise HTTPException(400, "No speech-to-text model installed")
    if not Path(req.input).exists():
        raise HTTPException(400, f"File not found: {req.input}")
    j = jobs.start("transcribe", f"Transcribe {Path(req.input).name}", lambda job: backends.transcribe(
        mid, req.input, job, req.language, req.task), {"model_id": mid})
    return _job(j)


class SpeakReq(BaseModel):
    model_id: str | None = None
    text: str
    voice: str | None = None
    speed: float = 1.0


@app.post("/api/speak")
async def speak(req: SpeakReq) -> dict[str, Any]:
    mid = req.model_id or pipelines.choose_model({"uses": "speak"})
    if not mid:
        raise HTTPException(400, "No text-to-speech model installed")
    j = jobs.start("speak", f"Speak: {req.text[:40]}", lambda job: backends.speak(
        mid, req.text, job, req.voice, req.speed), {"model_id": mid})
    return _job(j)


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)) -> dict[str, Any]:
    d = paths.OUTPUTS / "uploads"
    d.mkdir(parents=True, exist_ok=True)
    name = Path(file.filename or "upload.bin").name
    dest = d / f"{time.strftime('%Y%m%d-%H%M%S')}-{name}"
    with open(dest, "wb") as out:
        shutil.copyfileobj(file.file, out)
    return {"path": str(dest), "url": backends.file_url(dest)}


@app.get("/api/outputs")
def outputs(limit: int = 60) -> list[dict[str, Any]]:
    files = [p for p in paths.OUTPUTS.rglob("*") if p.is_file() and p.parent.name != "uploads"]
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return [{"path": str(p), "url": backends.file_url(p), "kind": p.parent.name, "name": p.name,
             "size": p.stat().st_size, "modified": p.stat().st_mtime} for p in files[:limit]]


# ------------------------------------------------------------------ pipelines


def _user_pipes() -> list[dict[str, Any]]:
    return state.JsonStore(paths.STATE / "pipelines.json", []).load()


@app.get("/api/pipelines")
def list_pipelines() -> dict[str, Any]:
    out = []
    for p in catalog.pipelines() + _user_pipes():
        try:
            out.append({**p, "check": pipelines.check(p)})
        except RuntimeError as e:
            out.append({**p, "check": {"ready": False, "error": str(e), "steps": []}})
    return {"pipelines": out, "step_types": pipelines.STEP_TYPES}


class PipeRunReq(BaseModel):
    pipeline_id: str | None = None
    pipeline: dict[str, Any] | None = None
    inputs: dict[str, Any] = {}


def _find_pipe(pid: str) -> dict[str, Any] | None:
    return catalog.pipeline(pid) or next((p for p in _user_pipes() if p["id"] == pid), None)


@app.post("/api/pipelines/run")
async def run_pipeline(req: PipeRunReq) -> dict[str, Any]:
    pipe = req.pipeline or (_find_pipe(req.pipeline_id) if req.pipeline_id else None)
    if not pipe:
        raise HTTPException(404, "unknown pipeline")
    try:
        chk = pipelines.check(pipe)
    except RuntimeError as e:
        raise HTTPException(400, str(e)) from e
    if not chk["ready"]:
        raise HTTPException(400, {"message": "Some models are missing", "check": chk})
    j = jobs.start("pipeline", f"Pipeline: {pipe['name']}", lambda job: pipelines.run(pipe, req.inputs, job),
                   {"pipeline_id": pipe["id"]})
    return _job(j)


class PlanReq(BaseModel):
    task: str
    model_id: str | None = None


@app.post("/api/pipelines/plan")
async def plan_pipeline(req: PlanReq) -> dict[str, Any]:
    try:
        return await pipelines.plan(req.task, req.model_id)
    except RuntimeError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/api/pipelines/save")
def save_pipeline(pipe: dict[str, Any]) -> dict[str, Any]:
    pipe = {k: v for k, v in pipe.items() if k not in ("check", "planned_by")}
    if not pipe.get("id") or not pipe.get("name") or not pipe.get("steps"):
        raise HTTPException(400, "A pipeline needs a name and at least one step.")
    try:
        chk = pipelines.check(pipe)
    except RuntimeError as e:
        raise HTTPException(400, str(e)) from e
    if catalog.pipeline(pipe["id"]):  # editing a built-in template saves a personal copy
        pipe["id"] = pipe["id"] + "-mine"
    pipe["user"] = True
    store = state.JsonStore(paths.STATE / "pipelines.json", [])
    pipes = [p for p in store.load() if p["id"] != pipe["id"]]
    pipes.append(pipe)
    store.save(pipes)
    return {**pipe, "check": chk}


@app.post("/api/pipelines/check")
def check_pipeline(pipe: dict[str, Any]) -> dict[str, Any]:
    if not pipe.get("steps"):
        return {"ready": False, "error": "Add at least one step.", "steps": []}
    try:
        return pipelines.check(pipe)
    except RuntimeError as e:
        return {"ready": False, "error": str(e), "steps": []}


@app.delete("/api/pipelines/{pid}")
def delete_pipeline(pid: str) -> dict[str, Any]:
    store = state.JsonStore(paths.STATE / "pipelines.json", [])
    pipes = store.load()
    store.save([p for p in pipes if p["id"] != pid])
    return {"removed": len(pipes) - len(store.load())}


# ------------------------------------------------------------------ settings & export


@app.get("/api/settings")
def get_settings() -> dict[str, Any]:
    s = state.settings.load()
    tok = s.get("hf_token")
    return {**s, "hf_token": None, "hf_token_set": bool(tok), "engine_dir": str(paths.ENGINE_DIR),
            # How an MCP client starts our server: this engine's own Python (dev venv or the packaged engine-venv).
            "mcp_command": [os.environ.get("AISTORE_ENGINE_PY") or sys.executable, "-m", "aistore_engine", "mcp"],
            "data_dir": str(paths.HOME)}


@app.post("/api/settings")
def set_settings(update: dict[str, Any]) -> dict[str, Any]:
    s = state.settings.load()
    for k in ("hf_token", "accepted_disclaimer", "export_targets", "runtime_backend"):
        if k in update:
            s[k] = update[k]
    state.settings.save(s)
    return get_settings()


class ExportReq(BaseModel):
    file: str
    target: str | None = None


@app.post("/api/export")
def export(req: ExportReq) -> dict[str, Any]:
    try:
        return pipelines.export_file(req.file, req.target)
    except RuntimeError as e:
        raise HTTPException(400, str(e)) from e


# ------------------------------------------------------------------ feature modules
# Each feature lives in its own module exposing `router = fastapi.APIRouter()`; missing ones are skipped.
import importlib  # noqa: E402
import logging  # noqa: E402

FEATURES = ("voiceclone", "dub", "imagetools", "imageedit", "music", "updates")
for _name in FEATURES:
    try:
        _mod = importlib.import_module(f"{__package__}.{_name}")
        app.include_router(_mod.router)
    except ModuleNotFoundError as _e:
        if _e.name != f"{__package__}.{_name}":
            logging.getLogger("aistore").exception("feature %s failed to load", _name)
    except Exception:  # noqa: BLE001
        logging.getLogger("aistore").exception("feature %s failed to load", _name)


# ------------------------------------------------------------------ static


app.mount("/files", StaticFiles(directory=str(paths.OUTPUTS)), name="files")
(paths.CATALOG_DIR / "media").mkdir(parents=True, exist_ok=True)
# Demo images / clips / voice samples we made ourselves with each model (shown on store pages).
app.mount("/catalog-media", StaticFiles(directory=str(paths.CATALOG_DIR / "media")), name="catalog-media")

if paths.UI_DIST_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(paths.UI_DIST_DIR / "assets")), name="assets")

    @app.get("/{full_path:path}")
    def spa(full_path: str):
        f = paths.UI_DIST_DIR / full_path
        if full_path and f.is_file():
            return FileResponse(f)
        return FileResponse(paths.UI_DIST_DIR / "index.html")
