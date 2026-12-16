# Automation Pipeline

## Requirements

- Windows PowerShell.
- KiCad 10.0.8 portable at `tools/kicad` with `pcbnew` Python.
- EasyEDA Pro 4.1.105 for native project rebuild/export.
- Python packages in `requirements.txt` (install into the system Python; the
  drawing/report scripts do not need pcbnew).

## Run the offline part

```powershell
.\system-electrical-documentation\10_AUTOMATION\run_all.ps1
```

This regenerates the PCB extraction, registries, BOMs, reports, 24 drawings,
validation and master book. It assumes `generated/build_native_result.json`
and `06_SYSTEM_DATA/easyeda_netlist_reopened.json` already exist from the last
EasyEDA run.

## Rebuild the native EasyEDA project

The native project is built through the official EasyEDA Pro CLI. See
`10_AUTOMATION/scripts/create_final_project.js`,
`make_native_js.py`, `verify_netlist.js` and `export_easyeda.js`. The pipeline
requires an editor session:

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" open --headless true
# copy the returned sessionId into the invoke commands
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <id> --code-file <script> --ext-uuid eda
```

The project is saved as `.eprj3`, closed, reopened from the copied folder, and
its netlist is verified. See `01_EASYEDA_NATIVE_PROJECT/OPENING_INSTRUCTIONS.md`.

## Validation

```powershell
python 10_AUTOMATION/scripts/validate_drawings.py
```

Outputs `09_VALIDATION/DRAWING_VALIDATION.md` and `.json`.

## Notes

- The scripts do not modify the PCB files.
- The EasyEDA project is generated into a separate workspace and copied into
  `01_EASYEDA_NATIVE_PROJECT`.
- A successful build is not a safety or fabrication release.
