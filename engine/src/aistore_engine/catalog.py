"""The model catalog.

Each model is one JSON manifest in catalog/models/*.json (see catalog/schema).
Adding a model is adding a file; no engine code changes are needed as long as
its runtime and app template already exist.
"""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from pathlib import PureWindowsPath
from threading import Lock
from typing import Any
from urllib.parse import urlsplit

from . import hardware, paths, state

_catalog: dict[str, Any] | None = None
_reload_lock = Lock()
_log = logging.getLogger(__name__)
REMOTE_BASE = "https://raw.githubusercontent.com/araya-code/ai-store/main/catalog"
# Keep in sync with openRoute in ModelDetail.tsx.
_APPS = {"chat", "image", "video", "voice-clone", "image-tool", "image-edit", "speak", "transcribe", "music"}
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
_FILE_FLAGS = {
    "llamacpp": {"-m", "--model", "--mmproj"},
    "sdcpp": {"-m", "--model", "--diffusion-model", "--vae", "--llm", "--llm_vision",
              "--t5xxl", "--clip_l", "--clip_g"},
    "speech": set(),
    "audiocpp": {"--model"},
}
MUSIC_FAMILIES = {"ace_step", "stable_audio"}  # audio.cpp model families AI Store knows how to drive
# Only pass known tuning options to native tools. Some other options can open paths or URLs.
_SD_FLAGS = {"--offload-to-cpu", "--vae-tiling", "--diffusion-fa"}
_SD_NUMBERS = {"--cfg-scale", "--flow-shift", "--max-vram"}
_SD_VALUES = {
    "-M": {"vid_gen"},
    "--sampling-method": {"euler", "euler_a", "heun", "dpm2", "dpm++2s_a", "dpm++2m", "lcm", "ddim_trailing"},
    "--attn-type": {"auto"},
    "--model-args": {"qwen_image_zero_cond_t=true", "qwen_image_zero_cond_t=false"},
}


def safe_id(value: Any) -> bool:
    return (isinstance(value, str) and bool(_ID.fullmatch(value)) and ".." not in value
            and not value.endswith(".") and not PureWindowsPath(value).is_reserved())


def safe_repo_path(value: Any) -> bool:
    if not isinstance(value, str) or value.lower().split("/")[0] == ".cache":
        return False
    return all(part not in ("", ".", "..") and not part.endswith((".", " "))
               and not re.search(r'[<>:"\\|?*\x00-\x1f]', part)
               and not PureWindowsPath(part).is_reserved() for part in value.split("/"))


def _strings(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _number(value: Any) -> bool:
    return type(value) in (int, float) and -1e12 <= value <= 1e12


def _url(value: Any, *, media: bool = False) -> bool:
    if not isinstance(value, str):
        return False
    if media and value.startswith("/catalog-media/"):
        return safe_repo_path(value.removeprefix("/catalog-media/")) and "%" not in value
    try:
        parsed = urlsplit(value)
        return parsed.scheme in ("http", "https") and bool(parsed.hostname)
    except ValueError:
        return False


def _valid_media(media: Any) -> bool:
    if not isinstance(media, dict) or not _strings(media.get("images", [])):
        return False
    if not all(_url(image, media=True) for image in media.get("images", [])):
        return False
    if "video" in media and not _url(media["video"], media=True):
        return False
    demos = media.get("demos", [])
    return isinstance(demos, list) and all(
        isinstance(demo, dict)
        and demo.get("type") in ("image", "video", "audio", "text", "compare", "audio-pair")
        and all(k not in demo or _url(demo[k], media=True) for k in ("src", "before", "after", "ref_src"))
        and all(k not in demo or isinstance(demo[k], str) for k in ("caption", "prompt", "output", "made_on"))
        for demo in demos
    )


def _valid_args(args: Any, runtime: str) -> bool:
    if (not isinstance(args, list) or len(args) > 40
            or not all(_number(arg) or (isinstance(arg, str) and len(arg) <= 128
                                        and not re.search(r"[/\\:\x00-\x1f]", arg)) for arg in args)):
        return False
    # Only sd.cpp uses manifest tuning flags in the bundled catalog.
    if runtime == "llamacpp":
        return not args
    if runtime != "sdcpp":
        return True
    tokens = iter(map(str, args))
    for flag in tokens:
        if flag in _SD_FLAGS:
            continue
        value = next(tokens, "")
        if flag in _SD_NUMBERS and re.fullmatch(r"-?\d{1,8}(?:\.\d{1,8})?", value):
            continue
        if value not in _SD_VALUES.get(flag, ()):
            return False
    return True


def _valid_run(run: Any, runtime: str) -> bool:
    if not isinstance(run, dict) or not _valid_args(run.get("args", []), runtime):
        return False
    if runtime == "audiocpp" and not (isinstance(run.get("family"), str) and run["family"] in MUSIC_FAMILIES):
        return False
    defaults = run.get("defaults", {})
    if not isinstance(defaults, dict) or not all(
        k not in defaults or (type(defaults[k]) is int and 0 < defaults[k] <= 10000)
        for k in ("width", "height", "steps", "fps", "frames")
    ):
        return False
    voices = run.get("voices", [])
    return (all(k not in run or (type(run[k]) is int and 0 <= run[k] <= 1_000_000)
                for k in ("ctx", "default_voice"))
            and all(k not in run or safe_id(run[k]) for k in ("mode", "engine", "tool"))
            and isinstance(voices, list) and all(
                isinstance(v, dict) and type(v.get("id")) is int
                and all(isinstance(v.get(k), str) for k in ("name", "lang", "language", "gender", "label"))
                and (not v["lang"] or safe_id(v["lang"])) for v in voices))


def _valid_variant(variant: Any, runtime: str) -> bool:
    if (not isinstance(variant, dict) or not safe_id(variant.get("id"))
            or not isinstance(variant.get("label"), str)
            or not isinstance(variant.get("tier"), str) or variant["tier"] not in hardware.TIER_ORDER
            or not all(k not in variant or (_number(variant[k]) and variant[k] >= 0)
                       for k in ("vram_gb", "ram_gb", "disk_gb"))
            or not isinstance(variant.get("files"), list)):
        return False
    roles = set()
    for i, spec in enumerate(variant["files"]):
        if not isinstance(spec, dict) or not isinstance(spec.get("repo"), str) or not spec["repo"]:
            return False
        role = spec.get("role", f"part{i}")
        if not safe_id(role) or role.lower() in roles:
            return False
        roles.add(role.lower())
        if "arg" in spec:
            arg = spec["arg"]
            if not isinstance(arg, str) or not re.fullmatch(r"--?[A-Za-z0-9_-]+", arg):
                return False
            if runtime in _FILE_FLAGS and arg not in _FILE_FLAGS[runtime]:
                return False
        if "revision" in spec and not isinstance(spec["revision"], str):
            return False
        if "main" in spec and not safe_repo_path(spec["main"]):
            return False
        if "path" in spec:
            if "include" in spec or not safe_repo_path(spec["path"]):
                return False
        elif not _strings(spec.get("include")) or not spec["include"]:
            return False
    return True


def _valid_model(model: Any) -> bool:
    if not isinstance(model, dict) or not safe_id(model.get("id")):
        return False
    if not all(isinstance(model.get(k), str) for k in
               ("name", "publisher", "app", "runtime", "category", "summary", "description", "status")):
        return False
    if not safe_id(model["category"]):
        return False
    license = model.get("license")
    if (not isinstance(license, dict) or not isinstance(license.get("id"), str)
            or license.get("commercial") not in ("yes", "no", "conditional", "unknown")
            or ("note" in license and not isinstance(license["note"], str))):
        return False
    if not (model["name"] and model["app"] and model["runtime"] and _url(model.get("homepage"))
            and _strings(model.get("tags")) and _number(model.get("quality"))
            and _valid_media(model.get("media")) and _valid_run(model.get("run", {}), model["runtime"])
            and type(model.get("available")) is bool
            and all(k not in model or type(model[k]) is bool for k in ("cpu_ok", "gated", "needs_newer_app"))):
        return False
    io = model.get("io", {"in": [], "out": []})
    stats = model.get("stats", {"likes": 0, "downloads": 0, "updated": ""})
    if (not isinstance(io, dict) or not all(_strings(io.get(k)) for k in ("in", "out"))
            or not isinstance(stats, dict) or not all(_number(stats.get(k)) for k in ("likes", "downloads"))
            or not isinstance(stats.get("updated"), str)):
        return False
    variants = model.get("variants")
    if not isinstance(variants, list) or not all(_valid_variant(v, model["runtime"]) for v in variants):
        return False
    if model["available"] and (not variants or any(not v["files"] for v in variants)):
        return False
    return len({v["id"].lower() for v in variants}) == len(variants)


def _valid_pipeline(pipe: Any, step_types: dict[str, Any], bundled: dict[str, Any] | None) -> bool:
    if (not isinstance(pipe, dict) or not safe_id(pipe.get("id")) or not isinstance(pipe.get("name"), str)
            or any(k in pipe and not isinstance(pipe[k], str) for k in ("description", "category", "tier"))
            or ("tier" in pipe and pipe["tier"] not in hardware.TIER_ORDER)
            or "planned_by" in pipe or "user" in pipe
            or not isinstance(pipe.get("inputs"), list)
            or not isinstance(pipe.get("steps"), list) or not pipe["steps"]):
        return False
    file_refs = set()
    input_ids = set()
    for inp in pipe["inputs"]:
        if (not isinstance(inp, dict) or not safe_id(inp.get("id")) or inp["id"] in input_ids
                or inp.get("type") not in ("text", "image", "audio", "file")
                or not isinstance(inp.get("label"), str)):
            return False
        input_ids.add(inp["id"])
        if inp["type"] != "text":
            file_refs.add(f"inputs.{inp['id']}")
            if inp.get("default") not in (None, ""):
                return False
        elif "default" in inp and not isinstance(inp["default"], str):
            return False
    step_ids = set()
    for step in pipe["steps"]:
        if (not isinstance(step, dict) or not safe_id(step.get("id")) or step["id"] in step_ids
                or not isinstance(step.get("uses"), str) or step["uses"] not in step_types
                or ("label" in step and not isinstance(step["label"], str))):
            return False
        uses = step["uses"]
        # Only built-in templates can send files to projects outside AI Store.
        if uses == "export" and pipe != bundled:
            return False
        selector = step.get("model", {})
        if isinstance(selector, str):
            if not safe_id(selector):
                return False
        elif (not isinstance(selector, dict)
              or any(k in selector and not safe_id(selector[k]) for k in ("id", "app", "category"))
              or ("prefer" in selector and (not _strings(selector["prefer"])
                                            or not all(map(safe_id, selector["prefer"]))))):
            return False
        fields = step.get("with")
        if not isinstance(fields, dict) or not all(isinstance(v, str) for v in fields.values()):
            return False
        for name, kind in step_types[uses]["with"].items():
            if kind.split()[0] in ("image", "audio", "file") and fields.get(name):
                match = re.fullmatch(r"\{\{\s*([A-Za-z0-9_.-]+)\s*\}\}", fields[name].strip())
                if not match or match[1] not in file_refs:
                    return False
        step_ids.add(step["id"])
        file_refs.update(f"steps.{step['id']}.{name}" for name, kind in step_types[uses]["out"].items()
                         if kind in ("image", "audio", "video", "file"))
    return "output" not in pipe or (isinstance(pipe["output"], str) and pipe["output"] in step_ids)


def built_at(data: Any) -> datetime:
    value = data.get("built") if isinstance(data, dict) else None
    if not isinstance(value, str):
        raise ValueError("The model list needs a built timestamp")
    try:
        built = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("The model list has an invalid built timestamp") from exc
    return built if built.tzinfo else built.replace(tzinfo=timezone.utc)


def filter_remote(data: dict[str, Any], bundled: dict[str, Any] | None = None) -> list[str]:
    """Filter unusable entries from a candidate catalog in memory."""
    from . import pipelines, runtimes

    if not isinstance(data, dict) or not all(isinstance(data.get(k), list) for k in ("models", "pipelines")):
        raise ValueError("Expected models and pipelines lists")
    # Python's decoder accepts NaN and Infinity, which cannot be served as JSON.
    json.dumps(data, allow_nan=False, ensure_ascii=False).encode("utf-8")
    if not data["models"]:
        raise ValueError("The model list is empty")
    kept, dropped = [], []
    ids = set()
    existing_ids = {m["id"].lower(): m["id"] for m in (bundled or {}).get("models", [])}
    existing_ids.update({mid.lower(): mid for mid in state.installed.load()})
    for m in data["models"]:
        mid = m.get("id") if isinstance(m, dict) else None
        if not _valid_model(m) or mid.lower() in ids or existing_ids.get(mid.lower(), mid) != mid:
            _log.warning("Skipping invalid or duplicate remote model %r", mid)
            if isinstance(mid, str):
                dropped.append(mid)
            continue
        ids.add(mid.lower())
        if m.get("available") and (m.get("runtime") not in runtimes.RUNTIME_FOR or m.get("app") not in _APPS):
            # Keep it visible, but this app version cannot run it: show it like "Coming soon".
            m["available"] = False
            m["needs_newer_app"] = True
            dropped.append(m["id"])
        kept.append(m)
    if not kept:
        raise ValueError("The model list has no valid models")
    data["models"] = kept
    trusted_pipes = {p["id"]: p for p in (bundled or {}).get("pipelines", [])}
    kept_pipes = {}
    for pipe in data["pipelines"]:
        pid = pipe.get("id") if isinstance(pipe, dict) else None
        if not safe_id(pid) or pid in kept_pipes or not _valid_pipeline(pipe, pipelines.STEP_TYPES, trusted_pipes.get(pid)):
            _log.warning("Skipping invalid or duplicate remote pipeline %r", pid)
            continue
        kept_pipes[pid] = pipe
    data["pipelines"] = list(kept_pipes.values())
    return dropped


def _media_urls(value: Any) -> Any:
    if isinstance(value, list):
        return [_media_urls(item) for item in value]
    if isinstance(value, dict):
        return {k: _media_urls(v) for k, v in value.items()}
    if isinstance(value, str) and value.startswith("/catalog-media/"):
        relative = value.removeprefix("/catalog-media/")
        if safe_repo_path(relative) and not (paths.CATALOG_DIR / "media" / relative).is_file():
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
        built = built_at(remote)
        if bundled is None or built >= built_at(bundled):
            filter_remote(remote, bundled)
            for model in remote["models"]:
                if "media" in model:
                    model["media"] = _media_urls(model["media"])
            return remote
    except FileNotFoundError:
        pass
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as exc:
        _log.warning("Ignoring downloaded catalog: %s", exc)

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
    with _reload_lock:
        _catalog = _load_raw()


def raw() -> dict[str, Any]:
    if _catalog is None:
        reload()
    assert _catalog is not None
    return _catalog


def get_current(model_id: str) -> dict[str, Any] | None:
    return next((m for m in raw()["models"] if m["id"] == model_id), None)


def find_variant(model: dict[str, Any], variant_id: str | None) -> dict[str, Any] | None:
    return next((v for v in model["variants"] if v["id"] == variant_id), None)


def _matches_install(model: dict[str, Any], record: dict[str, Any]) -> bool:
    return (model.get("runtime") == record.get("runtime", model.get("runtime"))
            and find_variant(model, record.get("variant")) is not None)


def _bundled_manifest(model_id: str, record: dict[str, Any],
                      bundled: dict[str, Any] | None) -> dict[str, Any] | None:
    return next((m for m in (bundled or {}).get("models", [])
                 if m["id"] == model_id and _matches_install(m, record)), None)


def _file_key(model: dict[str, Any], variant_id: str | None) -> list[tuple[str, str]] | None:
    v = find_variant(model, variant_id)
    if v is None:
        return None
    return sorted((str(f.get("role")), json.dumps([f.get("repo"), f.get("path"), f.get("include")], sort_keys=True))
                  for f in v.get("files", []))


def installed_manifest(model_id: str, record: dict[str, Any]) -> dict[str, Any] | None:
    """How to run an installed model.

    The current catalog entry wins while it still describes the files on disk (same runtime,
    variant and files), so fixes such as better run settings reach installed models. If the
    entry changed its files, was removed, or needs a newer app, the manifest saved at install
    time keeps the model working.
    """
    current = get_current(model_id)
    stored = record.get("manifest")
    if (current and not current.get("needs_newer_app") and _matches_install(current, record)
            and (stored is None or _file_key(current, record.get("variant")) == _file_key(stored, record.get("variant")))):
        return current
    if stored is not None:
        return stored
    # A catalog downloaded by an older app may already have removed this variant.
    return _bundled_manifest(model_id, record, _load_bundled()) or current


def preserve_installed_manifests(bundled: dict[str, Any] | None) -> None:
    """Snapshot legacy installs while the outgoing catalog is still available."""
    current = {m["id"]: m for m in raw()["models"]}

    def preserve(records: dict[str, Any]) -> bool:
        changed = False
        for mid, record in records.items():
            if "manifest" not in record:
                manifest = current.get(mid)
                if not manifest or not _matches_install(manifest, record):
                    manifest = _bundled_manifest(mid, record, bundled)
                if manifest:
                    record["manifest"] = manifest
                    changed = True
        return changed

    state.installed.update(preserve)


def get(model_id: str) -> dict[str, Any] | None:
    record = state.installed.load().get(model_id)
    return installed_manifest(model_id, record) if record else get_current(model_id)


def _models(current: list[dict[str, Any]], installed: dict[str, Any]) -> list[dict[str, Any]]:
    by_id = {m["id"]: m for m in current}
    for mid, record in installed.items():
        manifest = installed_manifest(mid, record)
        if manifest:
            by_id[mid] = manifest
    return list(by_id.values())


def models() -> list[dict[str, Any]]:
    return _models(raw()["models"], state.installed.load())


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
    data = raw()
    inst = state.installed.load()
    revs = state.reviews.load()
    out = []
    for m in _models(data["models"], inst):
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
            "installed": {k: v for k, v in inst[m["id"]].items() if k != "manifest"} if m["id"] in inst else None,
            "rating": {"count": len(r), "avg": round(sum(x["stars"] for x in r) / len(r), 1) if r else None},
        })
    return {**data, "models": out, "hardware": hw}
