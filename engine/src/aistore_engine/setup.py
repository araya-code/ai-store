"""One-click setup: "I want to make videos" -> the best model for this PC, installed and ready.

The user never has to pick a model. For each task (app type) we choose the highest-quality
available model that runs well on the detected hardware, show one permission box (sizes +
licenses), then install everything in one job.
"""

from __future__ import annotations

from typing import Any

from . import catalog, hardware, installer, jobs, paths, state

# What a non-technical user sees on the home screen. "app" = the model app type that does the job.
TASKS: list[dict[str, Any]] = [
    {"id": "chat", "app": "chat", "category": "chat", "title": "Chat & write", "blurb": "Ask questions, write stories, emails and notes.",
     "route": "chat", "icon": "MessageSquare"},
    {"id": "image", "app": "image", "title": "Make images", "blurb": "Type an idea, get a picture.",
     "route": "image", "icon": "Image"},
    {"id": "video", "app": "video", "title": "Make videos", "blurb": "Turn text or a picture into a short clip.",
     "route": "video", "icon": "Clapperboard"},
    {"id": "speak", "app": "speak", "title": "Text to voice", "blurb": "Read any text aloud in natural voices.",
     "route": "voice/speak", "icon": "AudioLines"},
    {"id": "transcribe", "app": "transcribe", "title": "Voice to text",
     "blurb": "Transcribe recordings and make subtitles.", "route": "voice", "icon": "Captions"},
    {"id": "dub", "app": "speak", "needs": ["transcribe", "translate", "speak"], "title": "Dub a video",
     "blurb": "Translate a video or recording and re-voice it in another language.", "route": "voice/dub",
     "icon": "Film"},
    {"id": "voice-clone", "app": "voice-clone", "title": "Clone a voice",
     "blurb": "Speak any text in your own voice (with consent).", "route": "voice/clone", "icon": "Mic"},
    {"id": "remove-bg", "app": "image-tool", "tool": "remove-bg", "title": "Remove backgrounds",
     "blurb": "Cut the subject out of any photo as a transparent PNG.", "route": "image-tools", "icon": "Eraser"},
    {"id": "depth-map", "app": "image-tool", "tool": "depth", "title": "Depth maps",
     "blurb": "Turn a photo into a depth map for 3D, parallax and game engines.", "route": "image-tools/depth",
     "icon": "Layers"},
    {"id": "upscale", "app": "image-tool", "tool": "upscale", "title": "Upscale pictures",
     "blurb": "Make small or blurry pictures sharp and 4x larger.", "route": "image-tools/upscale",
     "icon": "Maximize2"},
    {"id": "image-edit", "app": "image-edit", "title": "Edit photos",
     "blurb": "Change a picture by describing the edit you want.", "route": "image/edit", "icon": "Wand2"},
    {"id": "music", "app": "music", "title": "Make music", "blurb": "Turn a description or your own lyrics into a song.",
     "route": "music", "icon": "Music"},
    {"id": "code", "app": "chat", "category": "code", "title": "Write code", "blurb": "A coding helper that runs offline.",
     "route": "chat", "icon": "Code"},
    {"id": "translate", "app": "chat", "category": "translate", "title": "Translate", "blurb": "Translate text between 30+ languages.",
     "route": "chat", "icon": "Languages"},
    {"id": "vision", "app": "chat", "category": "vision", "title": "Read images & documents",
     "blurb": "Describe photos, read scans and receipts (OCR).", "route": "chat", "icon": "ScanText"},
]

_FIT = {"great": 0, "ok": 1, "slow": 2, "no": 3}


def _need(key: str) -> dict[str, Any]:
    """A task id ("code") or a plain app type ("image") -> {"app", "category"}."""
    t = next((t for t in TASKS if t["id"] == key), None)
    return ({"app": t["app"], "category": t.get("category"), "tool": t.get("tool")} if t
            else {"app": key, "category": None, "tool": None})


def _match(m: dict[str, Any], need: dict[str, Any]) -> bool:
    return (m.get("app") == need["app"] and (not need["category"] or m.get("category") == need["category"])
            and (not need.get("tool") or (m.get("run") or {}).get("tool") == need["tool"]))


def _needs(key: str) -> list[str]:
    """A combined task (e.g. "dub" = transcribe + chat + speak) -> its parts; anything else -> [key]."""
    t = next((t for t in TASKS if t["id"] == key), None)
    return list(t["needs"]) if t and t.get("needs") else [key]


def installed_for(key: str) -> str | None:
    parts = _needs(key)
    if parts != [key]:
        have = [installed_for(p) for p in parts]
        return have[-1] if all(have) else None
    need = _need(key)
    for mid in state.installed.load():
        m = catalog.get(mid)
        if m and _match(m, need):
            return mid
    return None


def best_model(key: str, hw: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """Best installable model for an app type on this PC (fit first, then quality, then smaller download)."""
    hw = hw or hardware.detect()
    parts = _needs(key)
    if parts != [key]:  # combined task: what is still missing, as one recommendation
        missing = [best_model(p, hw) for p in parts if not installed_for(p)]
        if not missing or None in missing:
            return None
        restrictive = next((b for b in missing if b["license"].get("commercial") != "yes"), missing[0])
        worst = max(missing, key=lambda b: _FIT[b["verdict"]["level"]])
        return {"model_id": missing[0]["model_id"], "name": " + ".join(b["name"] for b in missing),
                "variant": missing[0]["variant"], "variant_label": None,
                "disk_gb": round(sum(b["disk_gb"] for b in missing), 2), "verdict": worst["verdict"],
                "license": restrictive["license"], "homepage": None}
    need = _need(key)
    cands = []
    installed = state.installed.load()
    for m in catalog.raw()["models"]:
        if m["id"] in installed or not _match(m, need) or not m.get("available") or m.get("gated"):
            continue
        v = catalog.pick_variant(m, hw)
        if not v or v["verdict"]["level"] == "no":
            continue
        cands.append((_FIT[v["verdict"]["level"]], -m.get("quality", 0), float(v.get("disk_gb") or 0), m, v))
    if not cands:
        return None
    _, _, size, m, v = min(cands, key=lambda c: c[:3])
    return {"model_id": m["id"], "name": m["name"], "variant": v["id"], "variant_label": v.get("label"),
            "disk_gb": round(size, 2), "verdict": v["verdict"], "license": m["license"],
            "homepage": m.get("homepage")}


def apps_for_pipeline(pipe: dict[str, Any]) -> list[str]:
    from .pipelines import STEP_TYPES

    apps: list[str] = []
    for s in pipe.get("steps", []):
        sel = s.get("model") or {}
        step_type = STEP_TYPES.get(s.get("uses"), {})
        app = step_type.get("task") or (sel.get("app") if isinstance(sel, dict) else None) or step_type.get("app")
        if app and app not in apps:
            apps.append(app)
    return apps


def plan(apps: list[str]) -> dict[str, Any]:
    """What would be installed for these tasks / app types: the permission box content."""
    hw = hardware.detect()
    items, missing = [], []
    apps = list(dict.fromkeys(a for k in apps for a in _needs(k)))  # expand combined tasks, no duplicates
    picked: set[str] = set()
    for app in apps:
        have = installed_for(app)
        if have:
            items.append({"app": app, "model_id": have, "name": catalog.get(have)["name"], "installed": True})
            continue
        b = best_model(app, hw)
        if b and b["model_id"] in picked:  # e.g. one chat model serves two tasks
            continue
        if b:
            picked.add(b["model_id"])
            items.append({"app": app, "installed": False, **b})
        else:
            missing.append(app)
    todo = [i for i in items if not i["installed"]]
    from .installer import _dir_size  # partly downloaded models only need what is missing
    need_gb = sum(max(0.0, i["disk_gb"] - _dir_size(paths.MODELS / i["model_id"] / i["variant"]) / 1024**3)
                  for i in todo)
    return {
        "disk_free_gb": hw.get("disk_free_gb"),
        "disk_ok": need_gb <= max(0.0, float(hw.get("disk_free_gb") or 0) - 2),
        "items": items,
        "to_install": todo,
        "total_gb": round(sum(i["disk_gb"] for i in todo), 2),
        "non_commercial": [i["name"] for i in todo if i["license"].get("commercial") != "yes"],
        "unsupported": missing,  # no model for this task fits this PC (yet)
        "ready": not todo and not missing,
        "hardware": {"gpu": hw.get("gpu"), "vram_gb": hw["vram_gb"], "tier": hw["tier"], "backend": hw["backend"]},
    }


async def run(apps: list[str], job: jobs.Job, approved: dict[str, Any] | None = None) -> dict[str, Any]:
    """Install exactly what the user approved (the plan shown in the permission box)."""
    p = approved or plan(apps)
    if not p["to_install"] and p["unsupported"]:
        raise RuntimeError("No model for this task fits this PC yet: " + ", ".join(p["unsupported"]))
    if not p.get("disk_ok", True):
        raise RuntimeError(f"Not enough free disk space: need {p['total_gb']} GB, have {p.get('disk_free_gb')} GB")
    todo = p["to_install"]
    done = []
    for n, item in enumerate(todo, 1):
        job.meta["current"] = {"index": n, "count": len(todo), "name": item["name"]}
        job.log(f"Installing {item['name']} ({n}/{len(todo)})")
        await installer.install(item["model_id"], item["variant"], job)
        done.append(item["model_id"])
    final = plan(apps)
    job.update(1.0, "Ready" if final["ready"] else "Installed what fits this PC")
    return {"installed": done, "plan": final}
