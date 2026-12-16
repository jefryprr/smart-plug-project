# VISUAL QA — UNIFIED SINGLE-SHEET

## 1. Method

- Full-canvas render at 110 dpi: `FULL_CANVAS_110dpi.png`
- Four quadrant tiles at 160 dpi: `TILE_TL.png`, `TILE_TR.png`,
  `TILE_BL.png`, `TILE_BR.png`
- Source: `01_MASTER_DRAWING/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.pdf`
- Automated checks: PDF page count, text block bounding box, vector count,
  raster image count.

## 2. Full-canvas observations

- One A0 landscape page, one title block, one continuous sheet.
- Functional zones Z01–Z13 are visible as dashed grey boundaries.
- Power flow reads left-to-right along the top: AC input → protection → PSU →
  DC outputs.
- Carrier/ESP32 block is lower-left; PZEM/logic block is right; relay/output is
  lower-right; notes/cables/issues are in the bottom band.
- The page is sparse because native symbols are fixed-size and the A0 canvas
  is large. This is a readability trade-off, not missing content.

## 3. Tile observations

### Top-left (AC input, protection, PSU)

- `P1`, `PE1`, `TB1`, `F1_PSU`, `MOV1_PSU`, `TF1_PSU`, `TB2`, `PS1`,
  `F2_PSU`, `D1_PSU`, `C1_PSU`, `C2_PSU` visible.
- `+5V_PRE` direct wire from `PS1.4` to `F2.2` is visible.
- Some pin labels (`L_IN`, `N_MAINS`, `L_FUSED`, `L_LOAD`) are readable at
  zoom; at full-page view they are small.
- `MOV1_PSU` sits below the main line and uses net labels; no direct L/N
  wire is drawn to it.

### Top-right (DC outputs, PZEM, logic)

- `J5_PSU`, `J6_PSU`, `J7_PSU` visible with `+5V`/`GND` stubs.
- `U2` and `CT1` in Z07; `U9`, `R4`, `R5`, `C3`, `J2` in Z06.
- Direct `CT_P`/`CT_N` routes from `CT1` to `U2` are visible.
- Direct `U9.3 → J2.2` and `R4.1 → J2.3` routes are visible.
- Z13 legend box is large and mostly empty; its header duplicates the
  “LEGEND / CONVENTIONS” text at the top-left corner. Cosmetic defect.

### Bottom-left (carrier, ESP32, relay driver, input/sensor)

- `J8`, `JP1`, `C1`, `C2`, `J1A`, `U1`, `J1B` visible.
- `U1` has 44 pins; long pin names create dense text and some overlap with
  net labels at normal zoom. Zooming resolves most of it.
- `R1`, `R2`, `C4`, `Q1`, `J3` in Z08; `K1`, `X1`, `W5V_CARRIER` in Z09.
- Direct `K1.6 → X1.1`, `K1.8 → X1.2`, and `Q1.3 → J3.3` routes are visible.
- `R8`, `J6`, `SW1`, `U10`, `R9`, `TP1`, `TP2`, `TP4`, `TP5` in Z10.

### Bottom-right (notes, cable schedule, issues, title block)

- Cable schedule tables for main and metering harness are present.
- 9 HOLD items are readable at zoom.
- Title block says `Page 1 Total 1` and `Size A0` after the API correction.
  An explicit A0 note is also placed above the title block.
- No component or text is cut off at the page edge. The page border linework
  touches the page edge by design.

## 4. Defects and holds

| Defect | Severity | Status |
|---|---|---|
| Title block `Size` now says A0 | Resolved | API readback verified |
| Sparse A0 composition | Cosmetic | Accepted; content complete |
| Long U1/U9 pin-name / net-label overlap | Readability | HOLD for full-size print |
| Z13 legend header duplication | Cosmetic | Documented |
| No direct wires for most cross-zone links | Engineering quality | HOLD; 7 direct links only |
| Net labels used for common rails | By design | Accepted and documented |

## 5. What was not verified

- Full-size printed legibility on paper.
- Colour-blind / monochrome print readability beyond the generated
  monochrome PNG.
- Formal IEC 60617 / ISO 128 compliance; the drawing follows the conventions
  but is not certified.
- Mechanical fit, creepage, clearance, or mains safety.

**Visual QA result: PASS for completeness and page integrity; HOLD for
full-size print readability and direct-wiring density.**
