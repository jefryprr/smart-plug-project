# LAYOUT OPTIMIZATION REPORT — UNIFIED SINGLE-SHEET

**Status:** `OPTIMIZED LAYOUT GENERATED — ENGINEERING HOLD`

## 1. Objective

Re-layout the existing 46-component / 134-mapped-pin unified schematic to
remove unnecessary whitespace, compact functional clusters, reduce stub wire
length, and improve drawing density without changing electrical topology.

## 2. Before / after

| Metric | Before (A0) | After (optimized) | Change |
|---|---:|---:|---:|
| Canvas | 4676 × 3304 | **4676 × 1900** | -42.5% area |
| PDF page | 1190 × 842 mm | **1190 × 485 mm** | -42.4% area |
| Components | 46 | 46 | unchanged |
| Symbol pins | 225 | 225 | unchanged |
| Mapped pins | 134 | 134 | unchanged |
| Nets | 23 | 23 | unchanged |
| Stub wire length | 134 × 80 = 10,720 | 134 × 55 = **7,370** | **-31.2%** |
| Native direct links | 7 | **7** | preserved |
| Component density | 1.0× | **1.74×** | **+73.9%** |
| Component-ref width utilization | 91.8% | **90.3%** | -1.4 pp |
| Component-ref height utilization | 66.5% | 57.6% | -9.0 pp |
| Component-ref bbox area | 61.1% | 52.0% | -9.0 pp |
| Average nearest-neighbour distance | 167.2 pt | 164.2 pt | -3.0 pt |
| Minimum nearest-neighbour distance | 32.9 pt | **72.0 pt** | **+39.1 pt** |
| Minimum text size | 4.42 pt (1.56 mm) | 4.42 pt (1.56 mm) | unchanged |
| DRC | 0 error / 5 warning | 0 error / 5 warning | unchanged |

The **minimum nearest-neighbour distance increased 2.19×**, meaning components
are less likely to collide. The canvas area fell 42.5% while component count
and connectivity stayed identical, so component density rose 73.9%.

## 3. What changed

1. **Canvas changed from A0 (4676 × 3304) to custom wide format
   (4676 × 1900).** The topology is wide and shallow: AC/PSU chain, ESP32
   block, and PZEM/relay column. A 2.46:1 canvas fits it better than 1.41:1.
2. **Functional clustering.** AC input/protection/PSU, DC distribution,
   ESP32/sockets, PZEM/logic, relay driver, relay/output, and input/sensor/test
   are placed as compact blocks.
3. **Stub length reduced 80 → 55 units.** All 134 mapped pins still have native
   stubs and native net labels; no pin was removed.
4. **Note area compacted.** The oversized note boxes were removed. Cable
   schedules, 9 HOLD items, legend, and status are arranged in a compact bottom
   band with no empty framed box.
5. **Title block corrected.** Page Size field now reads `CUSTOM`; page
   metadata is 4676 × 1900.
6. **Seven direct links preserved:** `LOAD_L`, `LOAD_N`, `RELAY_IN`,
   `PZEM_RX_5V`, `PZEM_TX_5V`, `CT_P`, `CT_N`.
7. **All 46 components, 225 pins, 134 mapped pins, and 23 nets are unchanged.**

## 4. Canvas utilization — honest assessment

- **Horizontal utilization is strong:** component references span 90.3% of the
  page width.
- **Vertical utilization is lower:** 57.6% of page height for the component
  reference band. The remaining vertical space is used by notes, title block,
  and wiring corridors.
- **Component-ref bounding area is 52.0%** of the page. The 75–90% target was
  **not fully met** as a raw bounding-box metric. The target is reported as
  **HOLD / partial**, not claimed as PASS.
- The page area is 42.5% smaller and component density 73.9% higher than the
  previous A0 sheet, which is the primary measured improvement.

## 5. Typography

Native EasyEDA source text is 4.42 pt on this page (≈1.56 mm), below the
2.5 mm target. The source API does not expose a net-label font-size option;
changing it would require editing the library/theme, which was outside this
layout-only task. This is recorded as **HOLD** for print readability. The PDF
is vector and readable at normal screen zoom.

## 6. Not measured

- Exact wire-crossing count.
- Exact text-overlap count (manual visual review only).
- Full-size printed legibility on paper.
- Formal IEC 60617 / ISO 128 compliance.

## 7. Electrical integrity

- Optimized netlist vs previous 18-page netlist: **identical**, 225 endpoints,
  134 mapped, 23 nets, 0 differences.
- Optimized netlist before vs after reopen: **identical**, 0 differences.
- No component, pin, net, or domain was intentionally changed.

## 8. Files

- `01_MASTER_DRAWING_OPTIMIZED/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC_OPTIMIZED.pdf`
- `01_MASTER_DRAWING_OPTIMIZED/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC_OPTIMIZED.svg`
- `01_MASTER_DRAWING_OPTIMIZED/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC_OPTIMIZED.png`
- `01_MASTER_DRAWING_OPTIMIZED/SCHEMATIC_BEFORE_OPTIMIZATION.png`
- `01_MASTER_DRAWING_OPTIMIZED/SCHEMATIC_AFTER_OPTIMIZATION.png`
- `01_MASTER_DRAWING_OPTIMIZED/BEFORE_AFTER_COMPARISON.png`
- `02_EASYEDA_NATIVE/PROJECT_OPTIMIZED/SMART_PLUG_UNIFIED_OPTIMIZED/`
- `04_VALIDATION/VALIDATION_REPORT_OPTIMIZED.md`
- `04_VALIDATION/NETLIST_EQUIVALENCE_REPORT.json`
