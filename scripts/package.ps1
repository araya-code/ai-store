[CmdletBinding()]
param (
    [string]$VersionTag,
    [switch]$ValidateOnly
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$engine = Join-Path $root 'engine'
$catalogBuilder = Join-Path $root 'catalog/tools/build.py'

@'
import json
import sys
import tomllib
from pathlib import Path

root = Path(sys.argv[1])
tag = sys.argv[2] if len(sys.argv) > 2 else ""

versions = {}
for path, section in (
    ("engine/pyproject.toml", "project"),
    ("app/src-tauri/Cargo.toml", "package"),
):
    with (root / path).open("rb") as manifest:
        versions[path] = tomllib.load(manifest)[section]["version"]

tauri_path = "app/src-tauri/tauri.conf.json"
versions[tauri_path] = json.loads((root / tauri_path).read_text(encoding="utf-8"))["version"]

version = versions["engine/pyproject.toml"]
expected_tag = f"v{version}"
details = ", ".join(f"{path}={value}" for path, value in versions.items())
if len(set(versions.values())) != 1:
    sys.exit(f"Release versions must match: {details}")
if tag and tag != expected_tag:
    sys.exit(f"Release tag {tag} does not match {expected_tag}: {details}")
print(f"Release version verified: {expected_tag} ({details})")
'@ | uv run --project $engine python - $root $VersionTag
if ($LASTEXITCODE -ne 0) { throw "Release version check failed with exit code $LASTEXITCODE." }
if ($ValidateOnly) { return }

Push-Location (Join-Path $root 'app')
try {
    npm.cmd run build
    if ($LASTEXITCODE -ne 0) { throw "UI build failed with exit code $LASTEXITCODE." }

    uv run --project $engine python $catalogBuilder
    if ($LASTEXITCODE -ne 0) { throw "Catalog build failed with exit code $LASTEXITCODE." }

    npx.cmd tauri build
    if ($LASTEXITCODE -ne 0) { throw "Tauri build failed with exit code $LASTEXITCODE." }
}
finally {
    Pop-Location
}
