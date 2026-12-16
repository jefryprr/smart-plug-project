# VALIDATION REPORT — UNIFIED SINGLE-SHEET

**Date:** 2026-12-06
**Revision:** REV_D_CORE_ONLY / DOC-A
**Overall:** `UNIFIED DOCUMENTATION GENERATED — ENGINEERING HOLD`

## 1. Validation summary

| Validation | Target | Result | Evidence |
|---|---|---|---|
| PDF page count | Exactly 1 | **PASS** | `PDF_PAGE_COUNT.json` — 1 page |
| PDF size | A0 landscape | **PASS** | 1190.0 × 841.9 mm |
| PDF vector | Vector linework | **PASS** | 1679 vector drawings, 0 embedded images |
| EasyEDA schematic documents | Exactly 1 | **PASS** | `UNIFIED` only |
| EasyEDA schematic sheets | Exactly 1 | **PASS** | `SHEET_1` only |
| Component coverage | 100% | **PASS** | 46/46 |
| Pin classification | 100% | **PASS** | 225/225; 134 mapped, 91 NC/unmapped |
| Internal PCB connectivity | 100% | **PASS** | 0 netlist mismatches |
| External connections | All verified | **HOLD** | 16 cables documented; 9 unresolved interfaces |
| Unexpected connections | Zero | **PASS** | 23 nets, exact endpoint match |
| Domain merge | Zero unintended | **PASS** | No mains↔SELV or PE merge |
| Native electrical objects | All intended | **PASS** | native symbols, pins, wires, labels |
| Native project reopen | Successful | **PASS** | 1 doc / 1 page / 46 components |
| Netlist after reopen | Identical | **PASS** | 0 endpoint differences |
| Equivalence vs 18-page project | Identical | **PASS** | 225 endpoints / 23 nets identical |
| SVG integrity | Valid XML | **PASS** | viewBox 4697 × 3325 |
| PNG integrity | 300 DPI | **PASS** | 14055 × 9944 |
| Drawing clipping | No critical clipping | **PASS** | Text bbox inside page; border touches edge by design |
| Critical label collision | None | **HOLD** | Some long U1/U9 names overlap visually |
| Source integrity | Unchanged | **PASS** | PCB SHA-256 matches previous |
| Safety transparency | Complete | **PASS** | 9 HOLDs on sheet + 27-row register |
| Direct wiring priority | As far as practical | **HOLD** | 7 direct links; remainder net labels |

## 2. Netlist and equivalence

### 2.1 Expected vs actual

- Expected mapped pins: **134**
- Actual symbol pins: **225**
- Mismatches: **0**
- Nets: **23**
- `NETLIST_COMPARISON.csv`: 134 rows, all `PASS`

### 2.2 Cross-project equivalence

Dataset A: previous 18-page native project (`easyeda_netlist.json`).
Dataset B: unified single-sheet reopened project
(`easyeda_unified_netlist_reopened.json`).

| Metric | A | B |
|---|---:|---:|
| Components | 46 | 46 |
| Pins | 225 | 225 |
| Mapped pins | 134 | 134 |
| Nets | 23 | 23 |
| Endpoint map | — | **identical** |
| Endpoint differences | — | **0** |

Result: **PASS** — the flattening to one sheet did not change any verified
endpoint group. See `SINGLE_SHEET_EQUIVALENCE.json`.

### 2.3 Reopen test

1. Source project saved and closed.
2. Folder copied to `02_EASYEDA_NATIVE/PROJECT/SMART_PLUG_UNIFIED_SINGLE_SHEET/`.
3. Copied project opened in a fresh headless session.
4. Counts: 1 schematic, 1 page, 46 components, 225 pins, 134 mapped, 23 nets.
5. Netlist exported and compared: **0 differences**.
6. Property/text editability test: update → readback → revert **PASS**.

EasyEDA assigns a new project UUID when a copied folder is opened. This does
not affect the schematic/page UUIDs or the netlist. See
`EASYEDA_REOPEN_REPORT.md`.

## 3. ERC / DRC

EasyEDA DRC was executed on the reopened project.

| Type | Count |
|---|---:|
| Errors | **0** |
| Warnings | **5** |
| Total | 5 |

Warnings:

1. `ATTRMATCHCODE` — `C1_PSU` vs `C1` attribute match.
2. Four `CHECKFLOATPIN` groups — intentional NC/mechanical pins on
   `P1`, `X1`, `J5_PSU`–`J7_PSU`, `J8`, `CT1`, `J6`, `W5V_CARRIER`,
   `J1A`, `J1B`, `U1`, `J2`, `J3`, `U9`.

No warning was suppressed or converted to a no-connect marker just to pass.
PSU native ERC is **NOT EXECUTED / NOT AVAILABLE** because the PSU has no
native designer schematic; this remains HOLD-08 in the issue register.

Raw report: `04_VALIDATION/ERC_REPORT/easyeda_drc.json`.

## 4. Export validation

### PDF

- Page count: **1**
- Page size: 3373.2 × 2386.55 pt = **1190.0 × 841.9 mm**
- Text: 10,164 characters, searchable
- Embedded raster images: **0**
- Vector drawings: 1,679
- SHA-256: `ec07886093f3d18973a7e2bb6798a9282dba1b1351425fb9ef4e8eaa7b969949`

### SVG

- Valid XML: **YES**
- viewBox: `-10.5 -3314.5 4697 3325`
- Width/height: 4697 × 3325
- External HTTP assets: **0**
- Embedded image tags: 1 (EasyEDA logo as embedded data URI, not external)
- SHA-256: `2ccd7173e570c89041c64f02cc4038f6cbb06ae25292c5354d79c149a89e6578`

### PNG

- Dimensions: **14055 × 9944**
- Effective DPI: **300**
- Mode: RGB
- SHA-256: `53e2d144eabfad0ab8e299c1bde4c6b6fa590f533a336f4af16b421e3b295e79`
- Rendered from the vector PDF, not from the capped EasyEDA PNG export.

## 5. Source integrity

| Source | SHA-256 | Match previous |
|---|---|---|
| `hardware/kicad/smartplug.kicad_pcb` | `baeef30f1bf0ff1bb7ddfb49a8c64d37312be24931f3f63243361bbc8676befe` | **YES** |
| `hardware/kicad/psu_rev_d.kicad_pcb` | `b02657feeb968879c1f470fd06be188e7b6bb1a174d19f154d1c0badc5f91f4e` | **YES** |

No PCB, routing, footprint, or firmware file was modified. The previous
`system-electrical-documentation/` package is preserved.

## 6. Acceptance tests

Automated summary: **22 PASS, 0 FAIL, 2 HOLD**. The two HOLDs are TEST-007
(external wiring still has unresolved interfaces) and TEST-017 (full-size
print readability). They are not machine failures.

| Test | Result | Note |
|---|---|---|
| TEST-001 PDF page count | **PASS** | 1 |
| TEST-002 EasyEDA sheet count | **PASS** | 1 |
| TEST-003 EasyEDA document count | **PASS** | 1 |
| TEST-004 Component coverage | **PASS** | 46/46 |
| TEST-005 Pin coverage | **PASS** | 225 classified; 134 mapped |
| TEST-006 Internal PCB connectivity | **PASS** | 0 mismatch |
| TEST-007 External wiring coverage | **HOLD** | 16 cables documented; PZEM/relay/TypeF/CT holds |
| TEST-008 Component identity | **PASS** | Original reference property retained |
| TEST-009 Duplicate components | **PASS** | 0 |
| TEST-010 Missing verified connections | **PASS** | 0 |
| TEST-011 Unexpected connections | **PASS** | 0 |
| TEST-012 Domain merge | **PASS** | No mains/SELV/PE merge |
| TEST-013 Native electrical objects | **PASS** | Native symbols/wires/labels |
| TEST-014 Project reopen | **PASS** | 1 doc / 1 sheet |
| TEST-015 Netlist after reopen | **PASS** | Identical |
| TEST-016 PDF drawing coverage | **PASS** | All 46 refs/225 pins in page text |
| TEST-017 Visual readability | **HOLD** | Zoom-readable; full-size print not verified |
| TEST-018 Drawing clipping | **PASS** | Text inside page; border at edge |
| TEST-019 SVG integrity | **PASS** | Valid XML |
| TEST-020 PNG integrity | **PASS** | 300 DPI full page |
| TEST-021 Source integrity | **PASS** | PCB hashes unchanged |
| TEST-022 Safety transparency | **PASS** | 9 HOLDs on sheet |
| TEST-023 PDF/EasyEDA equivalence | **PASS** | Same netlist, direct export |
| TEST-024 No visual collage | **PASS** | One native sheet, no imported background |

Automated result: `04_VALIDATION/ACCEPTANCE_TESTS.json`.

## 7. Visual QA

Full-canvas and four-quadrant tile inspection were performed at 140 dpi on the
PDF. Details are in `04_VALIDATION/VISUAL_QA/VISUAL_QA.md`.

Known visual defects:

- Title-block `Page Size` field was corrected to `A0` and verified; no longer a
  defect.
- Sparse A0 composition; native symbols are fixed-size.
- Some long U1/U9 pin names can overlap net labels at normal zoom.
- No junction dots on point-to-point direct links (not required).

No critical component, reference, or net is clipped. Full-size printed
readability is **HOLD**, not PASS.

## 8. Safety conclusion

This is a **documentation integration** result. It is **not** an electrical
safety approval, not a fabrication release, and not an energization procedure.

**HOLD — QUALIFIED ELECTRICAL ENGINEERING REVIEW REQUIRED.**
