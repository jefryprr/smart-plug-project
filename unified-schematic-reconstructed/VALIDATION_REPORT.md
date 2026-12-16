# VALIDATION REPORT — COMPLETE DIRECT-WIRED RECONSTRUCTION

**Status: PARTIAL / HOLD — NOT COMPLETED.**
The native project is electrically valid, but the visual direct-wiring
requirement is not fully met.

## 1. Gate results

| Gate | Result | Evidence |
|---|---|---|
| Gate 1 — coordinate calibration | **PASS** | 1 unit = 0.254 mm; pin anchors verified |
| Gate 2 — local circuit quality | **PARTIAL** | AC/PSU chain and 7 links local; most signal paths still label-based |
| Gate 3 — global integration | **FAIL** | no continuous native wire from PSU to carrier / external cables |
| Gate 4 — compactness | **PASS** | canvas area -42.5%; density +73.9% |
| Gate 5 — readability | **HOLD** | native text 4.42 pt (1.56 mm), below 2.5 mm target |
| Gate 6 — electrical integrity | **PASS** | netlist 0 mismatch; 225 pins / 134 mapped / 23 nets |
| Gate 7 — native project | **PASS** | reopen 1 doc / 1 sheet / 46 components |
| Gate 8 — single sheet | **PASS** | PDF 1 page, EasyEDA 1 schematic/1 sheet |
| Gate 9 — end-to-end traceability | **FAIL / PARTIAL** | see `END_TO_END_TRACEABILITY_REPORT.md` |
| Gate 10 — final visual acceptance | **FAIL** | still label-heavy; not a fully continuous direct-wired schematic |

## 2. What is valid

- PDF: exactly **1 page**, 1190 × 485 mm, vector.
- SVG: valid XML.
- PNG: 14,055 × 5,732, 300 DPI, from vector PDF.
- EasyEDA: exactly **1 schematic document** (`UNIFIED_OPT`) and **1 sheet**
  (`SHEET_1`).
- Components: **46 / 46**.
- Pins: 225; **134 mapped**.
- Nets: **23**.
- Netlist mismatch: **0**.
- Reopen: **PASS**, netlist unchanged.
- DRC: 0 errors / 5 warnings.
- Source PCB/firmware: unchanged.

## 3. Direct wiring coverage (measured)

- Direct native nets: **7 / 23** (30.4%).
- Direct pin endpoints: **19 / 134** (14.2%).
- Common-rail labels: 67 pins.
- Label-only pins: 48.
- External cable direct coverage: **0%** (16 cable assemblies documented, no
  continuous native wire).
- Detailed rows: `DIRECT_WIRING_COVERAGE.csv`.

## 4. What failed and why

1. **Adjacent-pin collisions.** Native 10-unit pin pitch plus 10–20-unit label
   stubs causes labels to merge or overwrite when a full label set is added to
   a dense multi-pin IC. This produced 20–74 mismatches in the direct-wire
   attempts.
2. **No public junction API.** `eda 0.3.78` exposes wire and net-label add but
   no junction-create method. Multi-branch buses could not be dotted reliably.
3. **No schematic autorouter.** The API has no net-aware schematic router or
   collision-aware bus planner. A custom A* router was attempted; it produced
   mass shorts when adjacent pins/wires touched, and was not accepted.
4. **Native font size is library-controlled.** The 4.42 pt text cannot be
   enlarged through the source text API.

## 5. Closure required

A supervised EasyEDA GUI session (or a junction-capable API/plugin) is needed
to complete the direct pin-to-pin routing for the remaining 48 label-only pins
and 16 external cable assemblies. Until then this deliverable must not be
declared COMPLETED or READY.

**Engineering holds remain unchanged: PZEM, relay module, Type F/PE, CT,
DS18B20, JP1, fuse rating, PSU ERC, mains safety.**
