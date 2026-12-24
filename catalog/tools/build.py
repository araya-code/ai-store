"""Validate every manifest against Hugging Face and build catalog/dist/catalog.json.

  uv run --project engine python catalog/tools/build.py [--offline]

For each model it checks:
  * required fields and allowed values
  * every repo exists and every file / pattern resolves (fails the build otherwise)
  * gated status, likes and downloads from the HF API
  * fills real download sizes per variant
  * pulls up to 4 sample images from the model card when the manifest has none
"""

from __future__ import annotations

import fnmatch
import json
import re
import sys
import time
from pathlib import Path

from huggingface_hub import HfApi
from huggingface_hub.errors import GatedRepoError, HfHubHTTPError, RepositoryNotFoundError

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {"chat", "code", "vision", "embed", "translate", "speech-to-text", "text-to-speech", "music",
              "image", "image-tools", "video", "3d"}
TIERS = {"eco", "balanced", "high", "max"}
COMMERCIAL = {"yes", "no", "conditional", "unknown"}
REQUIRED = ["id", "name", "publisher", "category", "app", "runtime", "available", "summary", "license",
            "homepage", "status", "variants"]
IMG_RE = re.compile(r"(?:!\[[^\]]*\]\(([^)\s]+)|<img[^>]+src=[\"']([^\"']+))", re.I)

api = HfApi()
_info: dict[str, object] = {}


def info(repo: str):
    if repo not in _info:
        for attempt in range(5):
            try:
                _info[repo] = api.model_info(repo, files_metadata=True)
            except GatedRepoError:
                _info[repo] = "gated"
            except RepositoryNotFoundError as e:
                _info[repo] = e
            except HfHubHTTPError as e:
                status = getattr(getattr(e, "response", None), "status_code", None)
                if (status == 429 or (status or 0) >= 500) and attempt < 4:
                    time.sleep(2 ** attempt * 3)  # rate limit or server hiccup: wait and retry
                    continue
                _info[repo] = e
            break
    return _info[repo]


def card_images(repo: str) -> list[str]:
    try:
        path = api.hf_hub_download(repo, "README.md")
    except Exception:  # noqa: BLE001
        return []
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    out = []
    for a, b in IMG_RE.findall(text):
        url = a or b
        if any(x in url.lower() for x in ("badge", "shields.io", "logo", ".svg", "icon")):
            continue
        if url.startswith("http"):
            if "huggingface.co" in url and "/blob/" in url:
                url = url.replace("/blob/", "/resolve/")
        else:
            url = f"https://huggingface.co/{repo}/resolve/main/{url.lstrip('./')}"
        if url not in out:
            out.append(url)
        if len(out) >= 4:
            break
    return out


def main() -> int:
    offline = "--offline" in sys.argv
    errors: list[str] = []
    warnings: list[str] = []
    models = []
    ids = set()
    for f in sorted((ROOT / "models").glob("*.json")):
        m = json.loads(f.read_text(encoding="utf-8"))
        where = f.name
        for k in REQUIRED:
            if k not in m:
                errors.append(f"{where}: missing '{k}'")
        if m.get("id") in ids:
            errors.append(f"{where}: duplicate id {m.get('id')}")
        ids.add(m.get("id"))
        if f.stem != m.get("id"):
            errors.append(f"{where}: file name must equal id")
        if m.get("category") not in CATEGORIES:
            errors.append(f"{where}: bad category {m.get('category')}")
        if m.get("license", {}).get("commercial") not in COMMERCIAL:
            errors.append(f"{where}: license.commercial must be one of {COMMERCIAL}")
        for v in m.get("variants", []):
            if v.get("tier") not in TIERS:
                errors.append(f"{where}: variant {v.get('id')} bad tier")
        if offline:
            models.append(m)
            continue

        if "huggingface.co/" not in m["homepage"]:
            # Homepage elsewhere (GitHub, project site): pictures/gating come from the first file's repo.
            first = next((f["repo"] for v in m.get("variants", []) for f in v.get("files", []) if f.get("repo")), None)
            if not first:
                models.append(m)
                continue
            home = first
        else:
            home = m["homepage"].split("huggingface.co/")[-1]
        hi = info(home)
        if isinstance(hi, Exception):
            errors.append(f"{where}: homepage repo {home} not found")
        elif hi == "gated":
            m["gated"] = True
        else:
            m["gated"] = bool(getattr(hi, "gated", False))
            m["stats"] = {"likes": getattr(hi, "likes", 0), "downloads": getattr(hi, "downloads", 0),
                          "updated": str(getattr(hi, "last_modified", "") or "")[:10]}
        visual = m["category"] in ("image", "image-tools", "video", "3d")
        if visual and not m.get("media", {}).get("images") and not isinstance(hi, Exception):
            m.setdefault("media", {})["images"] = card_images(home)

        if not m.get("available"):
            models.append(m)
            continue
        for v in m["variants"]:
            total = 0
            for spec in v["files"]:
                ri = info(spec["repo"])
                if isinstance(ri, Exception) or ri == "gated":
                    errors.append(f"{where}: {spec['repo']} not reachable ({'gated' if ri == 'gated' else ri})")
                    continue
                sib = {s.rfilename: (s.size or 0) for s in ri.siblings or []}
                if "path" in spec:
                    if spec["path"] not in sib:
                        errors.append(f"{where}/{v['id']}: {spec['repo']} has no file {spec['path']}")
                    total += sib.get(spec["path"], 0)
                else:
                    hits = [k for k in sib if any(fnmatch.fnmatch(k, p) for p in spec["include"])]
                    if not hits:
                        errors.append(f"{where}/{v['id']}: no files match {spec['include']} in {spec['repo']}")
                    if any(k.endswith((".pt", ".pth", ".ckpt", ".pkl")) for k in hits):
                        errors.append(f"{where}/{v['id']}: pickle files are not allowed")
                    total += sum(sib[k] for k in hits)
            v["disk_gb"] = round(total / 1e9, 2)
        models.append(m)
        print(f"  ok  {m['id']}")

    pipes = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "pipelines").glob("*.json"))]
    model_ids = {m["id"] for m in models}
    for p in pipes:
        for s in p["steps"]:
            sel = s.get("model") or {}
            for mid in (sel.get("prefer", []) if isinstance(sel, dict) else [sel]):
                if mid not in model_ids:
                    warnings.append(f"pipeline {p['id']}: prefers unknown model {mid}")

    for w in warnings:
        print("WARN", w)
    if errors:
        for e in errors:
            print("ERROR", e)
        return 1
    out = {"version": time.strftime("%Y.%m.%d"), "built": time.strftime("%Y-%m-%dT%H:%M:%S"),
           "models": models, "pipelines": pipes}
    (ROOT / "dist").mkdir(exist_ok=True)
    (ROOT / "dist" / "catalog.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Built catalog: {len(models)} models ({sum(m['available'] for m in models)} installable), "
          f"{len(pipes)} pipelines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
