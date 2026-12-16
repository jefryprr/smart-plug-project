# VALIDATION REPORT — OPTIMIZED LAYOUT

**Version:** REV_D_CORE_ONLY / DOC-A / OPTIMIZED
**Status:** `OPTIMIZED LAYOUT GENERATED — ENGINEERING HOLD`

## 1. Automated summary

**26 PASS, 0 FAIL, 4 HOLD.**

HOLDs: external wiring interface verification, full-size print readability,
2.5 mm typography target (measured 1.56 mm), and 75–90% raw bbox utilization
(measured 52.0% for component refs; width 90.3%). See
`ACCEPTANCE_TESTS_OPTIMIZED.json`.

## 2. Mandatory acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| PDF exactly one page | **PASS** | 1 page, 1190 × 485 mm |
| EasyEDA exactly one schematic sheet | **PASS** | 1 document `UNIFIED_OPT`, 1 page `SHEET_1` |
| All components in one canvas | **PASS** | 46/46 |
| All verified connectivity retained | **PASS** | 0 netlist mismatch |
| No component missing | **PASS** | 46/46 |
| No pin missing | **PASS** | 225 pins; 134 mapped |
| No topology change | **PASS** | endpoint map identical to 18-page project |
| Symbol size proportional | **PASS / HOLD** | canvas height reduced 42.5%; absolute text still 1.56 mm |
| Text clearly readable | **HOLD** | vector, readable at zoom; full-size print not verified |
| Component spacing more efficient | **PASS** | canvas area -42.5%; density +73.9% |
| Subsystem spacing more rational | **PASS** | functional clustering, compact blocks |
| Unnecessary whitespace reduced | **PASS** | page area -42.5%; note boxes removed |
| Notes not oversized | **PASS** | compact bottom band, no empty frames |
| No critical text overlap | **HOLD** | some same-net labels are close; no net corruption |
| No symbol overlap | **PASS** | minimum ref distance 72 pt |
| No ambiguous wires | **PASS** | 7 direct links + native labels; 0 mismatch |
| No critical clipping | **PASS** | all text inside page |
| Electrical flow traceable | **PASS** | AC → PSU → DC → ESP32 → relay/PZEM |
| Native project reopens | **PASS** | 1 doc / 1 sheet / 46 components |
| PDF/SVG/PNG open | **PASS** | validated |
| Connectivity before/after identical | **PASS** | 0 differences |

## 3. Netlist

| Item | Value |
|---|---:|
| Components | 46 |
| Symbol pins | 225 |
| Mapped pins | 134 |
| Nets | 23 |
| Mismatches vs plan | **0** |
| Differences vs 18-page project | **0** |
| Differences before/after reopen | **0** |

Full details: `NETLIST_EQUIVALENCE_REPORT.json`.

## 4. DRC

- Errors: **0**
- Warnings: **5** (1 `ATTRMATCHCODE` + 4 `CHECKFLOATPIN` groups, intentional
  NC/mechanical pins)
- Raw: `ERC_REPORT/easyeda_optimized_drc.json`

## 5. Reopen test

- Saved, closed, reopened from the delivered package copy.
- 1 schematic document, 1 page, 46 components, 225 pins, 134 mapped, 23 nets.
- Netlist identical before/after: **PASS**.
- Project UUID retained (`aab12dd2…`); schematic/page UUIDs retained.
- Editability: components and text remain selectable/editable; the prior
  property round-trip test was performed on the same project family.

## 6. Export

| File | Result |
|---|---|
| PDF | 1 page, vector, 0 embedded raster images, 7,621 text chars |
| SVG | valid XML, viewBox present, no external assets |
| PNG | 14,055 × 5,732, 300 DPI, from vector PDF |
| Monochrome PNG | 14,055 × 5,732 grayscale |

## 7. Layout metrics

- Canvas: 4676 × 1900 vs 4676 × 3304 → **-42.5% area**
- Component density: **+73.9%**
- Stub wire length: 10,720 → 7,370 → **-31.2%**
- Minimum component-ref distance: 32.9 → 72.0 pt → **2.19×**
- Direct links: 7 preserved
- Minimum font: 4.42 pt (1.56 mm) → **HOLD** vs 2.5 mm target
- Component-ref bbox: 52.0% of page → target 75–90% **not fully met**

## 8. HOLDs

1. PZEM pin order/UART/isolation.
2. Relay module pinout/level/rating.
3. Type F plug/socket/PE stud and PE bonding.
4. CT ratio/orientation/clamp.
5. DS18B20/R9 off-board.
6. JP1/USB backfeed.
7. Fuse holder 8 A vs 6.3 A / 6 A.
8. PSU native ERC.
9. Mains safety: creepage, clearance, hipot, leakage, thermal, PE, load tests.

**No energization, assembly, or fabrication release is approved.**
