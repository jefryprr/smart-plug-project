# Automation Run

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$doc = Join-Path $root "system-electrical-documentation"
$py = "python"
$scripts = Join-Path $doc "10_AUTOMATION\scripts"

Write-Host "SMART-PLUG-V2 system electrical documentation pipeline"
Write-Host "Root: $root"

$steps = @(
    "extract_pcb.py",
    "build_registries.py",
    "build_procurement_validation.py",
    "build_reports.py",
    "build_drawings.py",
    "build_e01.py",
    "build_e04.py",
    "build_remaining_drawings.py",
    "validate_drawings.py",
    "build_support.py",
    "build_support_pdfs.py",
    "build_master_book.py"
)
foreach ($step in $steps) {
    Write-Host "--- $step ---"
    & $py (Join-Path $scripts $step)
    if ($LASTEXITCODE -ne 0) { throw "$step failed with exit $LASTEXITCODE" }
}
Write-Host "Done. See $doc\README.md and $doc\09_VALIDATION\VALIDATION_REPORT.md"
