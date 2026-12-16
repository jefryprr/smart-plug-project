# VALIDATION REPORT — REFERENCE-DRIVEN RECONSTRUCTION

> **SUPERSEDED for the direct-wired objective.** This report covers the earlier
> PARTIAL attempt. The current no-socket V3 result is documented in
> `DIRECT_WIRED_V3_REPORT.md` and `00_START_HERE/FINAL_STATUS.md`.

**Status: PARTIAL / HOLD — NOT COMPLETED (historical).**

## 1. Scorecard

| Gate / requirement | Status | Evidence |
|---|---|---|
| Reference access (A01–A03, B01, C01–C05, D01, E01–E04) | **PASS** | 14 repos cloned; `REFERENCE_MANIFEST.csv` |
| Reference learning evidence | **PASS** | master study + A01/A02/A03/B01/D01 reports |
| Native reference open tests | **NOT EXECUTED** | formats/PDF inspected; editor open not performed |
| Generator source analysis | **PASS** | B01 `add_wire` L564, `add_junction` L615, `get_pin_position` L628 |
| Root cause analysis | **PASS** | `04_ROOT_CAUSE_ANALYSIS/` |
| Coordinate calibration | **PASS** | 1 unit = 0.254 mm; pin anchors measured |
| Direct wire PoC | **PASS** | 7 native links; 0 mismatch |
| Functional circuit PoC | **FAIL** | 48 label-only pins; no compact fully direct local circuit |
| Subsystem integration PoC | **FAIL** | PSU→carrier and external cables remain label-based |
| Component coverage | **PASS** | 46/46 |
| Internal connectivity | **PASS** | 225 pins, 134 mapped, 23 nets, 0 mismatch |
| External direct wiring coverage | **FAIL** | 0% of 16 cable assemblies |
| Primary direct wiring coverage | **FAIL** | 19/134 endpoints (14.2%) direct |
| Unexpected connection | **PASS** | 0 |
| Missing verified endpoint | **PASS** | 0 |
| Critical symbol overlap | **PASS** | min ref distance 72 pt in optimized layout |
| Critical text overlap | **HOLD** | some same-net labels close |
| Critical clipping | **PASS** | text inside page |
| Native document count | **PASS** | 1 |
| Native sheet count | **PASS** | 1 |
| PDF page count | **PASS** | 1 |
| Native reopen | **PASS** | 1 doc / 1 sheet / 46 components / 0 mismatch |
| PDF vector export | **PASS** | 1 page, 1190 × 485 mm |
| Visual benchmark comparison | **FAIL** | still label-heavy vs A01/A03 direct wiring |
| Source integrity | **PASS** | PCB SHA-256 unchanged |

## 2. Direct wiring coverage

| Category | Count |
|---|---:|
| Direct native nets | 7 / 23 (30.4%) |
| Direct pin endpoints | 19 / 134 (14.2%) |
| Common-rail labels | 67 pins |
| Label-only pins | 48 |
| External cable direct coverage | 0 / 16 (0%) |

Detailed rows: `DIRECT_WIRING_COVERAGE.csv`.

## 3. What is valid

- PDF: 1 page, 1190 × 485 mm, vector.
- SVG valid; PNG 14,055 × 5,732 at 300 DPI.
- EasyEDA: 1 document, 1 sheet, 46 components, 225 pins, 134 mapped, 23 nets.
- Netlist: 0 mismatch; identical to the verified 18-page project.
- Reopen: PASS.
- DRC: 0 errors, 5 warnings.

## 4. What failed

The core requirement — **100% direct native pin-to-pin wiring for primary and
external connections** — is not met. The schematic remains a hybrid: 7 direct
links plus 134 native net labels/stubs.

Root causes:

1. 10-unit pin pitch on U1/U2/connectors; adjacent labels merge or overwrite.
2. No public junction-create method in `eda 0.3.78`.
3. No net-aware orthogonal router in the installed API.
4. Direct-wire attempts over the existing label network produced 20–74
   mismatches; the valid netlist was restored.

## 5. Safety

**HOLD — QUALIFIED ELECTRICAL ENGINEERING REVIEW REQUIRED.**

All previous holds remain: PZEM, relay module, Type F/PE, CT, DS18B20, JP1,
fuse rating, PSU ERC, and mains safety tests. This is not an energization
approval.
