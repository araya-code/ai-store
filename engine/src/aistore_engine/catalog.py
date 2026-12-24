"""The model catalog.

Each model is one JSON manifest in catalog/models/*.json (see catalog/schema).
Adding a model is adding a file; no engine code changes are needed as long as
its runtime and app template already exist.
"""

from __future__ import annotations

import json
from typing import Any

from . import hardware, paths, state

_catalog: dict[str, Any] | None = None
REMOTE_BASE = "https://raw.githubusercontent.com/araya-code/ai-store/main/catalog"
# Keep in sync with openRoute in ModelDetail.tsx.
_APPS = {"chat", "image", "video", "voice-clone", "image-tool", "image-edit", "speak", "transcribe"}


def filter_remote(data: dict[str, Any]) -> list[str]:
    """Validate before saving and again on startup, filtering incompatible entries in place."""
    from . import pipelines, runtimes

    if not isinstance(data, dict) or not all(isinstance(data.get(k), list) for k in ("models", "pipelines")):
        raise ValueError("Expected models and pipelines lists")
    # Python's decoder accepts NaN and Infinity, which cannot be served as JSON.
    json.dumps(data, allow_nan=False, ensure_ascii=False).encode("utf-8")
    kept, dropped = [], []
    for m in data["models"]:
        if (not isinstance(m, dict) or not isinstance(m.get("variants"), list)
                or not all(isinstance(m.get(k), str) and m[k] for k in ("id", "name"))):
            raise ValueError("Each model needs an id, name and variants list")
        if m.get("available") and (m.get("runtime") not in runtimes.RUNTIME_FOR or m.get("app") not in _APPS):
            # Keep it visible, but this app version cannot run it: show it like "Coming soon".
            m["available"] = False
            m["needs_newer_app"] = True
            dropped.append(m["id"])
        for v in m["variants"]:
            if not isinstance(v, dict) or not isinstance(v.get("id"), str) or not isinstance(v.get("tier", ""), str):
                raise ValueError(f"Invalid variant for {m['id']}")
            for field in ("vram_gb", "ram_gb"):
                float(v.get(field) or 0)
        kept.append(m)
    data["models"] = kept
    data["pipelines"] = [
        p for p in data["pipelines"]
        if isinstance(p, dict) and isinstance(p.get("id"), str) and isinstance(p.get("steps"), list)
        and all(isinstance(s, dict) and s.get("uses") in pipelines.STEP_TYPES for s in p["steps"])
    ]
    return dropped


def _media_urls(value: Any) -> Any:
    if isinstance(value, list):
        return [_media_urls(item) for item in value]
    if isinstance(value, dict):
        return {k: _media_urls(v) for k, v in value.items()}
    if isinstance(value, str) and value.startswith("/catalog-media/"):
        relative = value.removeprefix("/catalog-media/")
        if not (paths.CATALOG_DIR / "media" / relative).is_file():
            return f"{REMOTE_BASE}/media/{relative}"
    return value


def _load_bundled() -> dict[str, Any] | None:
    built = paths.CATALOG_DIR / "dist" / "catalog.json"
    return json.loads(built.read_text(encoding="utf-8")) if built.exists() else None


def _load_raw() -> dict[str, Any]:
    bundled = _load_bundled()
    try:
        remote = json.loads((paths.STATE / "catalog-remote.json").read_text(encoding="utf-8"))
        # After an app update the bundled list can be newer than an old downloaded one: use the newest.
        if bundled is None or str(remote.get("built", "")) >= str(bundled.get("built", "")):
            filter_remote(remote)
            for model in remote["models"]:
                if "media" in model:
                    model["media"] = _media_urls(model["media"])
            return remote
    except (OSError, ValueError, TypeError, OverflowError, RecursionError, AttributeError):
        pass

    if bundled is not None:
        return bundled
    models = []
    for f in sorted((paths.CATALOG_DIR / "models").glob("*.json")):
        models.append(json.loads(f.read_text(encoding="utf-8")))
    pipes = []
    for f in sorted((paths.CATALOG_DIR / "pipelines").glob("*.json")):
        pipes.append(json.loads(f.read_text(encoding="utf-8")))
    return {"version": "dev", "models": models, "pipelines": pipes}


def reload() -> None:
    global _catalog
    _catalog = _load_raw()


def raw() -> dict[str, Any]:
    if _catalog is None:
        reload()
    assert _catalog is not None
    return _catalog


def get(model_id: str) -> dict[str, Any] | None:
    return next((m for m in raw()["models"] if m["id"] == model_id), None)


def pipelines() -> list[dict[str, Any]]:
    return raw().get("pipelines", [])


def pipeline(pid: str) -> dict[str, Any] | None:
    return next((p for p in pipelines() if p["id"] == pid), None)


def pick_variant(model: dict[str, Any], hw: dict[str, Any]) -> dict[str, Any] | None:
    """Best variant for this PC: the highest tier that fits fully, else the best slow one."""
    order = {"great": 0, "ok": 1, "slow": 2, "no": 3}
    scored = []
    for v in model.get("variants", []):
        vd = hardware.verdict(v, hw, model.get("cpu_ok", False))
        scored.append((order[vd["level"]], -hardware.TIER_ORDER.get(v.get("tier", "eco"), 0), v, vd))
    if not scored:
        return None
    fitting = [s for s in scored if s[0] <= 1]
    best = min(fitting, key=lambda s: s[1]) if fitting else min(scored, key=lambda s: (s[0], s[1]))
    return {**best[2], "verdict": best[3]}


def enriched(hw: dict[str, Any] | None = None) -> dict[str, Any]:
    hw = hw or hardware.detect()
    inst = state.installed.load()
    revs = state.reviews.load()
    out = []
    for m in raw()["models"]:
        variants = []
        for v in m.get("variants", []):
            variants.append({**v, "verdict": hardware.verdict(v, hw, m.get("cpu_ok", False))})
        rec = pick_variant(m, hw)
        r = revs.get(m["id"], [])
        out.append({
            **m,
            "variants": variants,
            "recommended_variant": rec["id"] if rec else None,
            "verdict": rec["verdict"] if rec else {"level": "no", "text": "No variant"},
            "installed": inst.get(m["id"]),
            "rating": {"count": len(r), "avg": round(sum(x["stars"] for x in r) / len(r), 1) if r else None},
        })
    return {**raw(), "models": out, "hardware": hw}
