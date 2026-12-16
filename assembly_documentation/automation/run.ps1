$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$py = Join-Path $root "tools\kicad\bin\python.exe"
$scripts = Join-Path $root "assembly_documentation\automation\scripts"

Write-Host "SMART-PLUG-V2 documentation pipeline"
Write-Host "Root: $root"

$steps = @(
    "extract_inventory.py",
    "build_core.py",
    "build_exploded.py",
    "build_bom.py",
    "build_assembly_docs.py",
    "build_3d.py",
    "build_manual.py",
    "build_audit.py"
)

foreach ($step in $steps) {
    $path = Join-Path $scripts $step
    Write-Host "`n=== $step ==="
    & $py $path
    if ($LASTEXITCODE -ne 0) {
        throw "$step failed with exit code $LASTEXITCODE"
    }
}

Write-Host "`nPipeline complete. See assembly_documentation/MASTER_INDEX.md"
