# VISUAL QA — OPTIMIZED LAYOUT

## 1. Method

- Full canvas: `FULL_CANVAS_OPTIMIZED.png` (110 dpi)
- Four tiles: `TL.png`, `TR.png`, `BL.png`, `BR.png` (170 dpi)
- Source: `01_MASTER_DRAWING_OPTIMIZED/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC_OPTIMIZED.pdf`
- Automated: PDF text bbox, component-ref bbox, nearest-neighbour distance,
  page count, font sizes.

## 2. What improved

- Canvas area reduced **42.5%** (A0 4676 × 3304 → custom 4676 × 1900).
- Component density increased **73.9%**.
- Stub wire length reduced **31.2%** (80 → 55 units).
- Minimum component-ref distance increased from 32.9 pt to **72.0 pt**.
- Oversized note boxes removed; cable schedules, 9 HOLDs, legend and status
  are compact.
- 7 direct links preserved: `LOAD_L`, `LOAD_N`, `RELAY_IN`, `PZEM_RX_5V`,
  `PZEM_TX_5V`, `CT_P`, `CT_N`.
- Title block `Size` field now reads `CUSTOM`; page metadata is 4676 × 1900.

## 3. Remaining visual defects

| Defect | Severity | Status |
|---|---|---|
| Native text is 4.42 pt ≈ 1.56 mm | Print readability | **HOLD** vs 2.5 mm target |
| Component-ref bbox is 52% of page area | Whitespace | **HOLD / partial** vs 75–90% target |
| Some same-net labels are close in relay driver / U1 block | Minor | No net corruption; documented |
| Large horizontal page (1190 mm) | Format | Intentional wide-format decision |
| PZEM/relay/CT labels are dense | Readability | Zoom required |

## 4. What was inspected

- AC input/protection/PSU left block.
- DC output and carrier-input block.
- ESP32/Socket block (U1 44 pins, J1A/J1B 22 pins).
- PZEM/logic strip.
- Relay driver and relay/output column.
- User input/sensor/test row.
- Cable tables, issue register, legend, title block.

No component, reference, or net is clipped. No symbol overlap was found.
The PDF is vector; the 300 DPI PNG is 14,055 × 5,732.

## 5. Honest conclusion

The optimization is a **measured improvement in canvas area, component
density, stub length, and minimum component separation** while preserving
100% of the verified netlist. It is **not** a full typography pass: native
net-label font size could not be increased through the layout API, and the
raw component-ref bbox does not reach the 75–90% target.

**Visual result: PASS for layout density and connectivity; HOLD for
full-size print typography.**
