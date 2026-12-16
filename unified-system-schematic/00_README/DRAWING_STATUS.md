# DRAWING STATUS — UNIFIED SINGLE-SHEET

> **Optimized version available:** `01_MASTER_DRAWING_OPTIMIZED/`,
> `02_EASYEDA_NATIVE/PROJECT_OPTIMIZED/`. Canvas 4676 × 1900, area -42.5%,
> density +73.9%, 7 direct links preserved, 0 netlist mismatch.
> See `04_VALIDATION/LAYOUT_OPTIMIZATION_REPORT.md`.

## 1. Identity

| Field | Value |
|---|---|
| Project | SMART-PLUG-UNIFIED-SINGLE-SHEET |
| Drawing title | UNIFIED SMART PLUG SYSTEM ELECTRICAL SCHEMATIC |
| Hardware revision | REV_D_CORE_ONLY |
| Documentation revision | DOC-A |
| Sheet | SHEET 1 OF 1 |
| Size | A0 landscape, 4676 × 3304 EasyEDA units |
| Status | UNIFIED DOCUMENTATION GENERATED — ENGINEERING HOLD |

## 2. Coverage

| Category | Count | Status |
|---|---:|---|
| Electrical components | 46 | PASS — all placed |
| Symbol pins | 225 | PASS — all classified |
| Mapped pins | 134 | PASS — 0 mismatch |
| Intentional NC / unmapped | 91 | PASS — classified, not silently removed |
| Nets | 23 | PASS — endpoint sets verified |
| Connectors | 17 | PASS — documented |
| Cable assemblies | 16 | PASS — documented; physical samples not measured |
| Functional zones | 13 | PASS — graphical boundaries only |
| Native net labels | 134 | PASS |
| Native stub wires | 134 | PASS |
| Native direct wires | 7 | PARTIAL — key output/relay/PZEM/CT links |
| Annotation texts | 66 | PASS |

## 3. What is drawn on the sheet

- AC input `P1`, PE stud `PE1`, terminal `TB1`, fuse `F1_PSU`, MOV `MOV1_PSU`,
  TCO `TF1_PSU`, terminal `TB2`.
- PSU module `PS1`, PTC `F2_PSU`, TVS `D1_PSU`, bulk/decoupling
  `C1_PSU`/`C2_PSU`, outputs `J5_PSU`/`J6_PSU`/`J7_PSU`.
- Carrier input `J8`, jumper `JP1`, `C1`/`C2`, sockets `J1A`/`J1B`,
  ESP32-S3 `U1`, level shifter `U9`, divider `R4`/`R5`, `C3`, `J2`.
- Relay driver `R1`, `R2`, `C4`, `Q1`, connector `J3`.
- User input `R8`, `J6`, `SW1`; sensor `U10`, `R9`; test points
  `TP1`, `TP2`, `TP4`, `TP5`.
- PZEM `U2`, CT `CT1`; relay module `K1`; output socket `X1`;
  cable component `W5V_CARRIER`.
- Cable schedule (16 cables), domain legend, 9 unresolved HOLD items,
  title-block notes.

## 4. Direct wiring vs net labels

Direct native wires are used for the highest-value traces:

| Link | Net | Why |
|---|---|---|
| `K1.6 → X1.1` | `LOAD_L` | switched output, visible end-to-end |
| `K1.8 → X1.2` | `LOAD_N` | switched output, visible end-to-end |
| `Q1.3 → J3.3` | `RELAY_IN` | actuator driver to connector |
| `U9.3 → J2.2` | `PZEM_RX_5V` | level shifter to PZEM TTL |
| `R4.1 → J2.3` | `PZEM_TX_5V` | divider to PZEM TTL |
| `CT1.1 → U2.3` | `CT_P` | CT to PZEM |
| `CT1.2 → U2.4` | `CT_N` | CT to PZEM |

All other connections are native net labels at pin stubs. This is a
**documented trade-off**: the generator cannot safely auto-route every
cross-zone wire without crossing unrelated stubs and merging nets. The
electrical result is still fully native and validated by netlist.

## 5. Known cosmetic / quality defects

- Title-block `Page Size` field was initially `A4` from the template; it was
  corrected to `A0` via the native API and verified by readback. An explicit
  A0 note also remains next to the title block.
- Drawing is sparse; the native symbols are fixed-size and the A0 canvas is
  large. Text is readable on zoom, not as a poster print.
- Some net-label text can overlap long pin names on `U1`/`U9`; this is visual,
  not electrical.
- No junction dots are needed on the seven point-to-point direct links; the
  power rails use net labels rather than drawn buses.

## 6. Safety status

**HOLD — QUALIFIED ELECTRICAL ENGINEERING REVIEW REQUIRED.**

The drawing is documentation, not an approval. It must not be used to energize
mains, assemble, or release fabrication. See
`04_VALIDATION/ENGINEERING_ISSUES.csv` and the issue register on the sheet.
