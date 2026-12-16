# Automation Pipeline

Run from the repository root:

```powershell
.\assembly_documentation\automation\run.ps1
```

The pipeline reads the two native KiCad boards and regenerates the documentation
package. It does not modify the PCB files.

## Order

1. `extract_inventory.py` - footprint/pad/net inventory from pcbnew.
2. `build_core.py` - assembly, placement, silkscreen, pad maps, mechanical, orientation.
3. `build_exploded.py` - exploded/stack reference panels.
4. `build_bom.py` - per-board and combined purchasing BOM.
5. `build_assembly_docs.py` - step-by-step, catalog, connectors, inspection, interboard, safety.
6. `build_3d.py` - STEP/STL exports and bare-board isometric.
7. `build_manual.py` - complete manual and quick-start.
8. `build_audit.py` - coverage, geometry, visual audit, DRC/ERC summary, reports.

## Requirements

- KiCad 10.0.8 portable at `tools/kicad` (`kicad-cli.exe`, `python.exe`, pcbnew).
- Python 3.11.
- Python packages in `requirements/requirements.txt`.
- The build scripts append `.venv/Lib/site-packages` automatically when run with
  KiCad Python.

## Notes

- The pipeline uses the **current** `hardware/kicad/smartplug.kicad_pcb` and
  `hardware/kicad/psu_rev_d.kicad_pcb`.
- The carrier is the FAB_RULES_2026-11-28 revision.
- The PSU is REV_D_CORE_ONLY and is not redesigned.
- Outputs are provisional. Do not treat a successful build as a safety or
  fabrication release.
