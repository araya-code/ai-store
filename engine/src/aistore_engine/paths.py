"""Where AI Store keeps things on disk.

Everything lives under one folder so the user can see, move or delete it:
  %LOCALAPPDATA%\\AIStore   (Windows)
  ~/.local/share/aistore    (Linux / macOS)
Override with the AISTORE_HOME environment variable.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parents[2]          # .../ai_store/engine
REPO_DIR = ENGINE_DIR.parent                               # .../ai_store
# The packaged app ships catalog/ and the built UI next to the engine; these env vars point at them.
CATALOG_DIR = Path(os.environ.get("AISTORE_CATALOG_DIR") or REPO_DIR / "catalog")
UI_DIST_DIR = Path(os.environ.get("AISTORE_UI_DIR") or REPO_DIR / "app" / "dist")
RECIPES_DIR = Path(__file__).resolve().parent / "recipes"


def _default_home() -> Path:
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(base) / "AIStore"
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "aistore"


HOME = Path(os.environ.get("AISTORE_HOME") or _default_home())
MODELS = HOME / "models"          # downloaded weights, one folder per model id
RUNTIMES = HOME / "runtimes"      # llama.cpp, stable-diffusion.cpp binaries
ENVS = HOME / "envs"              # uv-managed Python environments (one per recipe)
OUTPUTS = HOME / "outputs"        # everything the user generates
STATE = HOME / "state"            # installed.json, settings.json, reviews.json, logs

for _d in (MODELS, RUNTIMES, ENVS, OUTPUTS, STATE):
    _d.mkdir(parents=True, exist_ok=True)

DEFAULT_PORT = int(os.environ.get("AISTORE_PORT", "47860"))
