# OPTIMIZED UNIFIED SCHEMATIC — START HERE

**Status:** `OPTIMIZED LAYOUT GENERATED — ENGINEERING HOLD`

This is the layout-optimized version. The previous A0 version is preserved in
`01_MASTER_DRAWING/BACKUP_A0/` and
`02_EASYEDA_NATIVE/BACKUP_A0_PROJECT/`.

## 1. Main files

| Deliverable | Path |
|---|---|
| Optimized PDF (1 page) | `01_MASTER_DRAWING_OPTIMIZED/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC_OPTIMIZED.pdf` |
| Optimized SVG | `01_MASTER_DRAWING_OPTIMIZED/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC_OPTIMIZED.svg` |
| Optimized PNG (300 DPI) | `01_MASTER_DRAWING_OPTIMIZED/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC_OPTIMIZED.png` |
| Before image | `01_MASTER_DRAWING_OPTIMIZED/SCHEMATIC_BEFORE_OPTIMIZATION.png` |
| After image | `01_MASTER_DRAWING_OPTIMIZED/SCHEMATIC_AFTER_OPTIMIZATION.png` |
| Side-by-side comparison | `01_MASTER_DRAWING_OPTIMIZED/BEFORE_AFTER_COMPARISON.png` |
| Native EasyEDA project | `02_EASYEDA_NATIVE/PROJECT_OPTIMIZED/SMART_PLUG_UNIFIED_OPTIMIZED/` |
| Layout report | `04_VALIDATION/LAYOUT_OPTIMIZATION_REPORT.md` |
| Netlist equivalence | `04_VALIDATION/NETLIST_EQUIVALENCE_REPORT.json` |
| Validation report | `04_VALIDATION/VALIDATION_REPORT_OPTIMIZED.md` |

## 2. Result

| Metric | Before | After |
|---|---:|---:|
| Canvas | 4676 × 3304 | **4676 × 1900** |
| PDF page | 1190 × 842 mm | **1190 × 485 mm** |
| Page area | 1.0× | **-42.5%** |
| Component density | 1.0× | **+73.9%** |
| Stub wire length | 10,720 | **7,370** (-31.2%) |
| Min component distance | 32.9 pt | **72.0 pt** (2.19×) |
| Direct links | 7 | **7 preserved** |
| Components / mapped pins / nets | 46 / 134 / 23 | **46 / 134 / 23** |
| Netlist mismatch | 0 | **0** |
| DRC | 0 error / 5 warning | **0 error / 5 warning** |
| Reopen | PASS | **PASS** |

## 3. Holds

- Native text is 4.42 pt (≈1.56 mm), below the 2.5 mm target. The source API
  does not expose net-label font size; this remains **HOLD**.
- Raw component-ref bbox is 52% of the page; the 75–90% utilization target is
  **not fully met**.
- All previous safety HOLDs remain: PZEM, relay module, Type F/PE, CT,
  DS18B20, JP1, fuse rating, PSU ERC, mains safety tests.

**Do not energize, assemble, or release for fabrication.**
