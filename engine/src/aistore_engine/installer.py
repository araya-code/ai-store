"""Install / uninstall models.

Weights always come straight from Hugging Face to the user's PC (we host nothing).
Only safetensors / GGUF / ONNX / CTranslate2 files are allowed: no pickles.
"""

from __future__ import annotations

import asyncio
import fnmatch
import shutil
import time
from copy import deepcopy
from pathlib import Path
from typing import Any

import psutil
from huggingface_hub import HfApi, hf_hub_download
from huggingface_hub.errors import GatedRepoError, RepositoryNotFoundError

from . import catalog, hardware, jobs, paths, runtimes, state

SAFE_SUFFIXES = (".gguf", ".safetensors", ".onnx", ".bin", ".json", ".txt", ".model", ".yaml", ".npz",
                 ".tiktoken", ".png", ".jpg", ".md", ".wav", ".dict", ".fst", ".far", "")
BLOCKED_SUFFIXES = (".pt", ".pth", ".ckpt", ".pkl", ".pickle")


def _token() -> str | None:
    return state.settings.load().get("hf_token") or None


def _dir_size(p: Path) -> int:
    total = 0
    if p.exists():
        for f in p.rglob("*"):
            try:
                if f.is_file():
                    total += f.stat().st_size
            except OSError:
                pass
    return total


def _model_path(model_id: str, *parts: str) -> Path:
    """Resolve install and removal targets inside this model's own directory."""
    if not catalog.safe_id(model_id):
        raise RuntimeError(f"Unsafe model directory for {model_id!r}")
    try:
        root = paths.MODELS.resolve()  # the models folder itself may be a junction to another drive
        base = root / model_id
        resolved = base.resolve()
        target = base.joinpath(*parts).resolve()
    except (OSError, ValueError, RuntimeError) as exc:
        raise RuntimeError(f"Could not resolve model directory for {model_id!r}") from exc
    if resolved != base or resolved.name != model_id or not target.is_relative_to(base):
        raise RuntimeError(f"Unsafe model directory for {model_id!r}")
    return target


def resolve_files(model: dict[str, Any], variant: dict[str, Any]) -> list[dict[str, Any]]:
    """Expand a variant's file specs into a concrete list using the HF API."""
    api = HfApi()
    out: list[dict[str, Any]] = []
    for i, spec in enumerate(variant["files"]):
        repo = spec["repo"]
        try:
            info = api.model_info(repo, revision=spec.get("revision"), files_metadata=True, token=_token())
        except GatedRepoError as e:
            raise RuntimeError(
                f"'{repo}' is gated. Add your Hugging Face token in Settings and accept the terms at "
                f"https://huggingface.co/{repo}") from e
        except RepositoryNotFoundError as e:
            raise RuntimeError(f"Hugging Face repo '{repo}' was not found (it may have moved).") from e
        sib = {s.rfilename: (s.size or 0) for s in (info.siblings or [])}
        if "path" in spec:
            wanted = [spec["path"]] if spec["path"] in sib else []
            if not wanted:
                raise RuntimeError(f"File '{spec['path']}' is no longer in {repo}")
        else:
            pats = spec["include"]
            wanted = [f for f in sib if any(fnmatch.fnmatch(f, p) for p in pats)]
            if not wanted:
                raise RuntimeError(f"No files in {repo} match {pats}")
        for f in wanted:
            if f.lower().endswith(BLOCKED_SUFFIXES):
                raise RuntimeError(f"Refusing unsafe pickle file {f} from {repo}")
        role = spec.get("role", f"part{i}")
        out.append({"role": role, "repo": repo, "revision": info.sha, "files": wanted,
                    "bytes": sum(sib[f] for f in wanted), "is_dir": "include" in spec,
                    "main": spec.get("path") or spec.get("main")})
    return out


async def install(model_id: str, variant_id: str | None, job: jobs.Job) -> dict[str, Any]:
    _model_path(model_id)
    model = catalog.get_current(model_id)
    if not model:
        raise RuntimeError(f"Unknown model {model_id}")
    if not model.get("available"):
        raise RuntimeError(f"{model['name']} is not available to install")
    variant = catalog.find_variant(model, variant_id) if variant_id is not None else None
    if variant_id is not None and not variant:
        raise RuntimeError(f"Variant '{variant_id}' of {model['name']} is no longer available. Choose a variant again.")
    hw = hardware.detect()
    variant = variant or catalog.pick_variant(model, hw)
    if not variant:
        raise RuntimeError("This model has no variants")
    if not catalog.safe_id(variant["id"]):
        raise RuntimeError(f"Unsafe variant directory for {variant['id']!r}")
    base = _model_path(model_id, variant["id"])

    # 1. runtime (llama.cpp / sd.cpp binaries, or a Python environment)
    job.update(0.01, f"Preparing {model['runtime']} runtime")
    rt = await runtimes.ensure(model["runtime"], hw["backend"], job, 0.01, 0.15)

    # 2. weights from Hugging Face
    job.update(0.15, "Checking files on Hugging Face")
    parts = await asyncio.to_thread(resolve_files, model, variant)
    total = sum(p["bytes"] for p in parts) or 1
    base.mkdir(parents=True, exist_ok=True)
    start_bytes = _dir_size(base)
    # A resumed download only needs the bytes that are still missing.
    need = max(0, total - start_bytes)
    if need / 1024**3 > hw["disk_free_gb"] - 2:
        raise RuntimeError(f"Not enough disk space: need {need / 1024**3:.1f} GB more, "
                           f"have {hw['disk_free_gb']} GB free")

    done = asyncio.Event()

    def _net() -> int:
        try:
            return psutil.net_io_counters().bytes_recv
        except Exception:  # noqa: BLE001
            return 0

    async def watch() -> None:
        # hf_xet writes files in large out-of-order pieces, so the folder size can sit still for
        # minutes while data is arriving. Use network bytes received as well, so progress stays live.
        t0, net0, best = time.time(), _net(), 0
        while not done.is_set():
            disk = max(0, _dir_size(base) - start_bytes)
            # network bytes can include other downloads, so never run more than 300 MB ahead of disk
            net = min(int(total * 0.99), _net() - net0, disk + 300_000_000)
            got = best = max(best, disk, net)
            speed = got / max(1e-3, time.time() - t0) / 1e6
            try:
                job.update(0.15 + 0.84 * min(1.0, got / total),
                           f"Downloading {got / 1e9:.2f} / {total / 1e9:.2f} GB ({speed:.1f} MB/s)")
            except jobs.Cancelled:
                return
            await asyncio.sleep(0.7)

    watcher = asyncio.create_task(watch())
    resolved: dict[str, str] = {}
    try:
        for p in parts:
            role = p["role"]
            if not catalog.safe_id(role):
                raise RuntimeError(f"Unsafe model file role {role!r}")
            local = _model_path(model_id, variant["id"], role)
            main = p.get("main")
            if main and not catalog.safe_repo_path(main):
                raise RuntimeError(f"Unsafe main model file {main!r}")
            if main:
                _model_path(model_id, variant["id"], role, main)
            for f in p["files"]:
                if job.cancel_requested:
                    raise jobs.Cancelled()
                if not catalog.safe_repo_path(f):
                    raise RuntimeError(f"Unsafe model file path {f!r}")
                _model_path(model_id, variant["id"], role, f)
                _model_path(model_id, variant["id"], role, ".cache", "huggingface", "download", f + ".metadata")
                _model_path(model_id, variant["id"], role, ".cache", "huggingface", "download", f + ".lock")
                _model_path(model_id, variant["id"], role, ".cache", "huggingface", ".gitignore")
                _model_path(model_id, variant["id"], role, ".cache", "huggingface", ".gitignore.lock")
                job.log(f"Downloading {p['repo']}/{f}")
                await asyncio.to_thread(hf_hub_download, p["repo"], f, revision=p["revision"],
                                        local_dir=local, token=_token())
            if p["is_dir"]:
                resolved[p["role"]] = str(local / p["main"]) if p.get("main") else str(local)
            else:
                resolved[p["role"]] = str(local / p["files"][0])
    finally:
        done.set()
        await watcher

    if job.cancel_requested:  # cancelled during the last download: don't register a half install
        raise jobs.Cancelled()
    record = {
        "model_id": model_id, "variant": variant["id"], "tier": variant.get("tier"),
        "runtime": model["runtime"], "backend": rt.get("backend", "cpu"),
        "files": resolved, "sources": [{"repo": p["repo"], "revision": p["revision"]} for p in parts],
        "bytes": _dir_size(base), "installed_at": time.time(),
        "manifest": deepcopy(model),
    }

    def register(inst: dict[str, Any]) -> bool:
        inst[model_id] = record
        return True

    state.installed.update(register)
    job.update(1.0, "Installed")
    return record


def uninstall(model_id: str) -> bool:
    base = _model_path(model_id)
    try:
        shutil.rmtree(base)
    except FileNotFoundError:
        pass
    removed = False

    def unregister(inst: dict[str, Any]) -> bool:
        nonlocal removed
        removed = inst.pop(model_id, None) is not None
        return removed

    state.installed.update(unregister)
    return removed


def installed(model_id: str) -> dict[str, Any] | None:
    return state.installed.load().get(model_id)
