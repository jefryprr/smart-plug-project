# SMART-PLUG-V2 — System Electrical Documentation

**Status:** `PROVISIONAL / ENGINEERING HOLD / NOT RELEASED FOR ENERGISATION`
**Hardware revision:** `REV_D_CORE_ONLY`
**Documentation revision:** `DOC-A`
**Date:** 2026-12-06

This package contains the complete system electrical schematic, wiring
engineering, connector pinouts, cable schedule, native EasyEDA Pro project and
validation evidence for the SMART-PLUG-V2 carrier and PSU boards.

## Start here

1. **`MASTER_ELECTRICAL_ENGINEERING_BOOK.pdf`** — 30-page book with all 24 drawings.
2. **`00_START_HERE/SYSTEM_STATUS.md`** — status, counts and holds.
3. **`01_EASYEDA_NATIVE_PROJECT/`** — editable EasyEDA Pro project.
4. **`09_VALIDATION/VALIDATION_REPORT.md`** — scorecard and evidence.
5. **`08_ENGINEERING_ANALYSIS/SAFETY_REVIEW_STATUS.md`** — safety HOLD.

## What is included

| Area | Contents |
|---|---|
| Native EasyEDA | 18-page schematic, 46 components, 134 mapped pins, netlist verified |
| Engineering drawings | E01–E24, PDF vector + SVG + PNG 300 DPI |
| Wiring | Master point-to-point, inter-board, cable assemblies, WireViz harnesses |
| Connectors | 17 connectors, pinout book, reference index |
| Data | Device/component/pin/net/connector/cable registries, canonical connectivity |
| Procurement | Complete hardware BOM, off-board BOM, connector BOM, wiring BOM |
| Analysis | ICD, power distribution, firmware comparison, issue register, safety review |
| Validation | ERC/DRC, netlist comparison, drawing validation, source integrity |

## Key numbers

- 2 PCBs: carrier 100 × 70 mm, PSU 50 × 65 mm.
- 35 on-board components + 11 off-board/cable items = 46 native components.
- 225 pins recorded; 134 mapped electrical pins.
- 23 system nets; 17 connectors; 16 cable assemblies.
- 24 engineering drawings; 18 native schematic pages.
- EasyEDA DRC: **0 errors, 5 warnings** (intentional NC/mechanical pins + one cosmetic attribute match).
- Netlist comparison: **134/134 mapped pins match, 0 mismatches**.
- Source PCB SHA-256 unchanged.

## Native EasyEDA project

Open `01_EASYEDA_NATIVE_PROJECT/SMARTPLUG-V2-SYSTEM-EE-R5.eprj3` in
**EasyEDA Pro 4.1.105** (desktop). The project was created with the official
CLI/extension API, saved as `.eprj3`, closed, reopened from the copied folder,
and its netlist was compared again.

The schematic name inside the project is `Schematic1`; the project folder is
`SMARTPLUG-V2-SYSTEM-EE-R5.eprj3`. The page title block shows `A4` on A3
canvases; this is cosmetic. See `OPENING_INSTRUCTIONS.md`.

## What is NOT proven

- Mains creepage, clearance, hipot, leakage, PE continuity, thermal/load. **HOLD.**
- PZEM module pin order, CT orientation/ratio, internal isolation. **HOLD.**
- Relay module pinout, active level, contact rating/lifecycle. **HOLD.**
- Type F plug/socket, PE stud and enclosure samples. **UNVERIFIED.**
- PSU native schematic/ERC. **NOT EXECUTED.**
- 8 A product rating vs 6.3 A fuse holder. **CONFLICT.**
- Populated 3D model. **NOT AVAILABLE.**

Do not energize from 230 VAC. Do not fabricate or procure from this package
without resolving the issue register.

## Reproduce

```powershell
.\system-electrical-documentation\10_AUTOMATION\run_all.ps1
```

See `10_AUTOMATION/REGENERATE.md`.
