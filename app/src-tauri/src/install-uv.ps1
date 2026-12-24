$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$stage = Join-Path $env:AISTORE_UV_BIN ([IO.Path]::GetRandomFileName())
New-Item -ItemType Directory -Path $stage | Out-Null
try {
    $zip = Join-Path $stage 'uv.zip'
    $unpacked = Join-Path $stage 'unpacked'
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing -Uri $env:AISTORE_UV_URL -OutFile $zip -TimeoutSec 120
    Expand-Archive -LiteralPath $zip -DestinationPath $unpacked
    $binaries = @(Get-ChildItem -LiteralPath $unpacked -Recurse -File -Filter 'uv.exe')
    if ($binaries.Count -ne 1) { throw 'The uv archive does not contain exactly one uv.exe.' }

    $destination = Join-Path $env:AISTORE_UV_BIN 'uv.exe'
    try {
        [IO.File]::Move($binaries[0].FullName, $destination)
    }
    catch [IO.IOException] {
        if (-not [IO.File]::Exists($destination)) { throw }
    }
}
finally {
    $resolvedBin = [IO.Path]::GetFullPath($env:AISTORE_UV_BIN).TrimEnd('\') + '\'
    $resolvedStage = [IO.Path]::GetFullPath($stage)
    if ($resolvedStage.StartsWith($resolvedBin, [StringComparison]::OrdinalIgnoreCase)) {
        Remove-Item -LiteralPath $resolvedStage -Recurse -Force -ErrorAction SilentlyContinue
    }
}
