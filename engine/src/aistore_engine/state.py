"""Small JSON files for persistent state (installed models, settings, reviews)."""

from __future__ import annotations

import json
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from . import paths

_lock = threading.RLock()


class JsonStore:
    def __init__(self, path: Path, default: Any):
        self.path = path
        self.default = default

    def load(self) -> Any:
        with _lock:
            if not self.path.exists():
                return json.loads(json.dumps(self.default))
            try:
                return json.loads(self.path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                return json.loads(json.dumps(self.default))

    def save(self, data: Any) -> None:
        with _lock:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            tmp.replace(self.path)

    def update(self, change: Callable[[Any], bool]) -> None:
        """Save a change to the latest data without losing concurrent writes."""
        with _lock:
            data = self.load()
            if change(data):
                self.save(data)


installed = JsonStore(paths.STATE / "installed.json", {})        # model_id -> install record
settings = JsonStore(paths.STATE / "settings.json", {
    "hf_token": None,
    "accepted_disclaimer": False,
    "export_targets": [],        # [{name, kind: unity|godot|blender|folder, path}]
    "runtime_backend": "auto",   # auto | vulkan | cuda | cpu
})
reviews = JsonStore(paths.STATE / "reviews.json", {})            # model_id -> [review]
consents = JsonStore(paths.STATE / "voice_consents.json", [])    # voice-clone consent records
