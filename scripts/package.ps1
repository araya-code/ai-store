$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot

Push-Location (Join-Path $root 'app')
try {
    npm.cmd run build
    if ($LASTEXITCODE -ne 0) { throw "UI build failed with exit code $LASTEXITCODE." }

    $python = Join-Path $root 'engine/.venv/Scripts/python.exe'
    $catalogBuilder = Join-Path $root 'catalog/tools/build.py'
    if ((Test-Path -LiteralPath $python -PathType Leaf) -and (Test-Path -LiteralPath $catalogBuilder -PathType Leaf)) {
        & $python $catalogBuilder
        if ($LASTEXITCODE -ne 0) { throw "Catalog build failed with exit code $LASTEXITCODE." }
    }

    npx.cmd tauri build
    if ($LASTEXITCODE -ne 0) { throw "Tauri build failed with exit code $LASTEXITCODE." }
}
finally {
    Pop-Location
}
