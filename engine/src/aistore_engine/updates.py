"""Check GitHub releases and refresh the local model catalog."""

import time
from copy import deepcopy
from importlib import metadata
from threading import Lock
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException

from . import catalog, paths, state

router = APIRouter()
_HEADERS = {"User-Agent": "AIStore-update-check"}
_RELEASE = "https://api.github.com/repos/araya-code/ai-store/releases/latest"
_cache: dict[str, Any] = {}
_check_lock = Lock()
_catalog_lock = Lock()


def _newer(latest: str, current: str) -> bool:
    try:
        from packaging.version import Version
    except ImportError:
        def parts(value: str) -> tuple[int, ...]:
            numbers = list(map(int, value.split(".")))
            while numbers and not numbers[-1]:
                numbers.pop()
            return tuple(numbers)

        return parts(latest) > parts(current)
    return Version(latest) > Version(current)


@router.get("/api/updates")
def check_updates(force: bool = False) -> dict[str, Any]:
    global _cache
    with _check_lock:
        ttl = 300 if _cache.get("error") else 6 * 3600
        if not force and _cache and time.time() - _cache["checked_at"] < ttl:
            return _cache
        result = dict(current_version=None, latest_version=None, update_available=False,
                      url=None, notes="", checked_at=time.time())
        try:
            current = result["current_version"] = metadata.version("aistore-engine")
            response = httpx.get(_RELEASE, headers=_HEADERS, timeout=5)
            response.raise_for_status()
            release = response.json()
            latest = release["tag_name"].removeprefix("v")
            url = release["html_url"]
            if not url.startswith("https://github.com/araya-code/ai-store/releases/"):
                raise ValueError("Unexpected release URL")
            result.update(latest_version=latest, url=url, notes=(release.get("body") or "")[:1500],
                          update_available=_newer(latest, current))
        except Exception as exc:
            result["error"] = str(exc) or type(exc).__name__
        _cache = result
        return result


@router.post("/api/catalog/update")
def update_catalog() -> dict[str, Any]:
    try:
        response = httpx.get(f"{catalog.REMOTE_BASE}/dist/catalog.json", headers=_HEADERS, timeout=5)
        response.raise_for_status()
        data = response.json()
        built = catalog.built_at(data)
        bundled = catalog._load_bundled()
        bundled_built = catalog.built_at(bundled) if bundled else None
        dropped = catalog.filter_remote(deepcopy(data), bundled)
    except (httpx.HTTPError, ValueError, TypeError, OverflowError, RecursionError) as exc:
        raise HTTPException(502, f"Could not update model list: {exc}") from exc

    with _catalog_lock:
        before = {m["id"] for m in catalog.raw()["models"]}
        if bundled_built is not None and built <= bundled_built:
            return dict(models_before=len(before), models_after=len(before), added=[], dropped=[],
                        message="Your model list is already up to date")
        try:
            catalog.preserve_installed_manifests(bundled)
            state.JsonStore(paths.STATE / "catalog-remote.json", {}).save(data)
        except OSError as exc:
            raise HTTPException(500, f"Could not save model list: {exc}") from exc
        catalog.reload()
        after = {m["id"] for m in catalog.raw()["models"]}
        return dict(models_before=len(before), models_after=len(after),
                    added=sorted(after - before), dropped=dropped)


@router.post("/api/catalog/reset")
def reset_catalog() -> dict[str, bool]:
    with _catalog_lock:
        catalog.preserve_installed_manifests(catalog._load_bundled())
        (paths.STATE / "catalog-remote.json").unlink(missing_ok=True)
        catalog.reload()
        return {"ok": True}
