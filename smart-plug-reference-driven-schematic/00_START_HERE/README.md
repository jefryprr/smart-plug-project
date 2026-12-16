# SMART PLUG — REFERENCE-DRIVEN SCHEMATIC RECONSTRUCTION

**Status: `DIGITAL_COMPLETE` / `ENGINEERING_REVIEW_REQUIRED` /
`HARDWARE_VALIDATION_REQUIRED` / safety `HOLD`.**

This package contains the reference study, generator audit, coordinate
calibration, proof-of-concept results, native EasyEDA project, and one-page
master drawing for the Smart Plug reconstruction.

## Read first

- `FINAL_STATUS.md` — current status and historical context.
- `07_VALIDATION/DIRECT_WIRED_V3_REPORT.md` — no-socket V3 evidence.
- `03_REFERENCE_STUDY/MASTER_REFERENCE_ENGINEERING_STUDY.md`
- `04_ROOT_CAUSE_ANALYSIS/ROOT_CAUSE_ANALYSIS.md`
- `09_AUTOMATION/DIRECT_WIRED_V3/README.md` — reproducible pipeline.

## Main files

| Deliverable | Path |
|---|---|
| No-socket PDF (1 page) | `01_MASTER_ENGINEERING_DRAWING/DIRECT_WIRED_V3/SMART_PLUG_DIRECT_WIRED_V3.pdf` |
| No-socket SVG | same folder, `.svg` |
| No-socket PNG | same folder, `.png` |
| Native EasyEDA project | `02_NATIVE_EASYEDA/SMART_PLUG_DIRECT_WIRED_V3/SMART_PLUG_DIRECT_WIRED_V3.eprj3` |
| Reference study | `03_REFERENCE_STUDY/` |
| Root cause | `04_ROOT_CAUSE_ANALYSIS/` |
| PoC | `05_PROOF_OF_CONCEPT/` |
| Connectivity data | `06_CONNECTIVITY_DATA/` |
| Validation | `07_VALIDATION/` |
| Before/after | `08_BEFORE_AFTER_COMPARISON/` |
| Automation | `09_AUTOMATION/` |

## Honest result

- 44 components, 181 pins, 122 mapped, 23 nets (no-socket V3).
- `J1A`/`J1B` removed; `U1` is the direct ESP32-S3 connection point.
- 122/122 mapped pins have an exact native wire endpoint (100%).
- 32/32 external-component pins have an exact native wire endpoint (100%).
- 0 netlist mismatches, 0 missing, 0 extra.
- 0 cross-net geometric conflicts (no co-linear overlap, no T endpoint).
- 250 native wire groups, 344 line segments, 12 power/ground symbols.
- Native project: 1 document, 1 sheet, reopen PASS; delivered-project reopen PASS.
- PDF: 1 page, 789.69 × 447.21 mm, vector.
- DRC: 0 errors, 3 expected warnings.
- Source PCB hashes unchanged: carrier `BAEEF30F…`, PSU `B02657FE…`.

The earlier V2 (with sockets) and the original PARTIAL attempt are retained as
historical context in `FINAL_STATUS.md` and `07_VALIDATION/`. V3 supersedes
them for the no-socket schematic revision.

**Do not energize, assemble, or release for fabrication.** Physical 230 VAC
validation, isolation, creepage, thermal, and fault testing remain HOLD.
