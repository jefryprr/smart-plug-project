# COORDINATE CALIBRATION REPORT

## 1. Unit calibration

| Measurement | Result |
|---|---|
| 1 EasyEDA schematic unit | 10 mil = **0.254 mm** |
| A0 page readback | 4676 × 3304 units = 1189 × 842 mm |
| A1 page readback | 3304 × 2338 units = 841 × 594 mm |
| Custom optimized page | 4676 × 1900 units = 1190 × 485 mm |
| 80-unit stub | 20.3 mm |
| 55-unit stub | 14.0 mm |
| 40-unit rail stub | 10.2 mm |
| Native label text | 4.42 pt ≈ **1.56 mm** |

No 10×, 25.4×, or 100× coordinate factor was found in the generator. The unit
mapping is consistent; the visual problem is placement density and stub-only
connectivity, not a hidden scale bug.

## 2. Pin-anchor calibration

For every component, `sch_SourcePin.getGeometry` returns the actual pin anchor.
Examples:

| Component | Pin | Anchor (units) | Side |
|---|---|---|---|
| XH2.54-3P `P1` | 1 | x−5, y+10 relative to body | left |
| `PS1` HLK-5M05 | 4 | x+45, y+5 | right |
| `U1` ESP32 | 1 | x−420, y+115 | left |
| `K1` relay | 6 | x−10, y−15 | left |
| `Q1` AO3400 | 3 | x, y+20 | top |

Direct wires must start/end at these anchors, not at component centers.
The calibration confirms the anchor is stable at rotation 0.

## 3. Direct-wire calibration (actual project)

A four-link test was run on the optimized native page:

- `LOAD_L`: `K1.6 → X1.1`
- `LOAD_N`: `K1.8 → X1.2`
- `CT_P`: `CT1.1 → U2.3`
- `RELAY_IN`: `Q1.3 → J3.3`

Result: all four wires returned a native net name; the exported netlist stayed
at **0 mismatches / 23 nets**. Later, three more links
(`PZEM_RX_5V`, `PZEM_TX_5V`, `CT_N`) were added with the same result.

This proves:

- Native wire endpoints snap to pin anchors.
- Orthogonal polylines preserve connectivity.
- Point-to-point links do not merge unrelated nets when routed outside other
  pin stubs.
- A new sheet without pre-existing stubs is required for a global router.

## 4. Junction observation

The EasyEDA extension API exposes `addNetLabel` but no public junction-create
method in the audited `eda 0.3.78` surface. The reconstruction therefore uses
point-to-point native wires (each wire endpoint is a pin or a shared route
node) rather than relying on T-junction dots. Where a net needs a branch, the
branch is made at a pin or a wire endpoint so the native netlist can prove the
connection.

## 5. Page sizing

The optimized page was sized after placement:

- A0 was too tall for the wide topology: 42% of the page was below the
  functional content.
- The custom 4676 × 1900 page removed 42.5% of the canvas area.
- A1 (3304 × 2338) was tested and rejected: 134 labels at 55-unit stubs
  collided horizontally.
- The custom page keeps the A0 width needed for 46 components while cutting
  unused vertical area.

## 6. What this report does not claim

- No separate sandbox sheet was kept; the four-link calibration was performed
  on the actual optimized project and is recorded in the logs.
- Native text cannot be enlarged through the source text API; this is a
  library/theme limitation.
- Full-size print legibility was not measured with a printer.
