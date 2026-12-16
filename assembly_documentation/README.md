# PCB Engineering Assembly Documentation Package

**Project:** SMART-PLUG-V2  
**Boards:** Carrier SELV 100 x 70 mm + PSU REV D 50 x 65 mm  
**Status:** `PROVISIONAL / ENGINEERING_REVIEW_REQUIRED / NOT_FOR_FABRICATION`  
**Date:** 2026-12-04  
**Document revision:** A

This package helps a user identify, purchase, place, solder, and inspect the
components of both PCBs after bare-board fabrication. It is generated from the
native KiCad PCB geometry, not from screenshots or AI illustrations.

## Start here

1. **`QUICK_START_ASSEMBLY.pdf`** - 24-page condensed assembly reference.
2. **`COMPLETE_ASSEMBLY_MANUAL.pdf`** - 80-page complete manual with BOM,
   catalog, drawings, step-by-step assembly, inspection, and safety.
3. **`MASTER_INDEX.md`** - full file index.

## Key facts

| Item | Carrier | PSU |
|---|---|---|
| Footprints | 29 | 19 |
| Board size | 100 x 70 mm | 50 x 65 mm |
| Layers / thickness | 2 / 1.6 mm | 2 / 1.6 mm |
| Copper | 1 oz | 2 oz target |
| Assembly | SELV only | Mains hazard |
| DRC | 0 / 0 at 0.50 mm | 0 / 0 from existing report |
| ERC | 0 | no native schematic |

- **48/48 footprints documented** (100% documentation coverage).
- **99 PDF drawings/documents**, plus SVG, PNG, CSV, JSON, DXF, STEP, STL.
- **Purchasing BOM:** Carrier 17 lines, PSU 12 lines, combined 44 lines.
- **DRC/ERC are digital checks only.** They do not prove isolation, thermal,
  mechanical fit, or safety.

## What is reliable

- Footprint positions, rotations, sides, pad geometry, drill sizes, and nets
  are extracted from the `.kicad_pcb` files.
- Assembly/placement drawings are generated from the board geometry.
- Silkscreen sheets are native KiCad exports.
- Mechanical dimensions come from Edge.Cuts and pad centres.
- BOM rows are reconciled against the existing project BOM and marked with
  procurement status.

## Holds and limits

- **PSU mains is HOLD - NOT RELEASED FOR ENERGIZATION.** Creepage, clearance,
  hipot, leakage, PE, thermal, load, and enclosure are not verified.
- **D1 polarity is HOLD.** The board is SMBJ5.0A; an old BOM row (1N4007) also
  exists and is not used.
- **TB1/TB2 fit/rating is HOLD.** BOM value KF129-2P vs Phoenix MKDS footprint.
- **PSU C1 radial capacitor is HOLD.** No verified BOM row.
- **U9 requires a SOP-14 to DIP-14 adapter.** Adapter pinout must be checked.
- **3D populated model is not verified.** The KiCad 3D library is not installed;
  populated STEP/STL contain no validated component models.
- **No procurement row is automatically approved.** Check
  `audit/BOM_RECONCILIATION_REPORT.md` before buying.

## How to use

### Identify a component
Use `01_carrier_pcb/02_component_placement/` or
`02_psu_pcb/02_component_placement/`: balloon number -> placement table ->
orientation sheet -> BOM line.

### Buy components
Use `03_combined_documentation/combined_purchasing_bom.pdf` or the per-board
BOMs. Resolve `HOLD` and `NEEDS CONFIRMATION` rows before ordering. Do not treat
fiducials, mounting holes, test pads, or JP1 as purchasable components.

### Assemble
Follow the stage sheets in `01_carrier_pcb/08_step_by_step_assembly/` and
`02_psu_pcb/08_step_by_step_assembly/`. Red = install this stage, gray = already
installed, dashed = future stage. Do not energize mains.

### Inspect
Use `12_inspection/*_Assembly_Inspection_Checklist.pdf` and
`03_combined_documentation/electrical_safety_review.pdf`. Complete visual and
unpowered checks only. Mains tests require a qualified person and a lab.

## Directory map

```
assembly_documentation/
  README.md
  MASTER_INDEX.md
  QUICK_START_ASSEMBLY.pdf
  COMPLETE_ASSEMBLY_MANUAL.pdf
  01_carrier_pcb/        carrier drawings, BOM, steps, 3D, source data
  02_psu_pcb/            PSU drawings, BOM, steps, 3D, source data
  03_combined_documentation/  combined BOM, catalog, interboard, safety
  audit/                 environment, integrity, coverage, geometry, visual, DRC, discrepancies
  automation/            reproducible pipeline scripts
  references/            local datasheets and source register
```

## Source hashes

| Board | SHA-256 |
|---|---|
| Carrier `hardware/kicad/smartplug.kicad_pcb` | `BAEEF30F1BF0FF1BB7DDFB49A8C64D37312BE24931F3F63243361BBC8676BEFE` |
| PSU `hardware/kicad/psu_rev_d.kicad_pcb` | `B02657FEEB968879C1F470FD06BE188E7B6BB1A174D19F154D1C0BADC5F91F4E` |

The documentation workflow did not modify either PCB file. See
`audit/SOURCE_INTEGRITY_REPORT.md`.

## Reproduce

Run from the repository root:

```powershell
.\assembly_documentation\automation\run.ps1
```

The pipeline needs KiCad 10.0.8 (`tools/kicad/bin/kicad-cli.exe`) and the Python
libraries listed in `automation/requirements/requirements.txt`.

## Safety

This is not a fabrication release, not an energization procedure, and not a
certified electrical enclosure. Do not connect mains to the PSU or carrier.
Do not perform hipot/leakage tests without a competent engineer and lab
procedure. See `03_combined_documentation/electrical_safety_review.pdf`.
