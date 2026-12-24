"""The model catalog.

Each model is one JSON manifest in catalog/models/*.json (see catalog/schema).
Adding a model is adding a file; no engine code changes are needed as long as
its runtime and app template already exist.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from . import hardware, paths, state

_catalog: dict[str, Any] | None = None


def _load_raw() -> dict[str, Any]:
    built = paths.CATALOG_DIR / "dist" / "catalog.json"
    if built.exists():
        return json.loads(built.read_text(encoding="utf-8"))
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
