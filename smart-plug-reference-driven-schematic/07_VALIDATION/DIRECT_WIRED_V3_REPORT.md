# DIRECT_WIRED_V3 — no-socket revision validation

**Design revision:** REV_D / DIRECT-V3 (no-socket)  
**Schematic:** `DIRECT_WIRED` / `SHEET_1`  
**Status:** `DIGITAL_COMPLETE` + `ENGINEERING_REVIEW_REQUIRED` + `HARDWARE_VALIDATION_REQUIRED` / safety `HOLD`

## 1. Revision

The carrier sockets `J1A` and `J1B` were removed. The ESP32-S3 DevKitC
module `U1` is now the direct connection point for every signal that used to
pass through those sockets. This is a schematic-level simplification: it no
longer models the carrier socket/header, and it is not a PCB-change proposal.

Removed components:

- `J1A` — 1×22 carrier socket for DevKit J1
- `J1B` — 1×22 carrier socket for DevKit J3

The electrical topology of the remaining 44 components is unchanged. The
12 mapped socket pins were removed from the expected netlist; the corresponding
`U1` pins remain connected to the same nets.

## 2. Result summary

| Gate | Result | Evidence |
|---|---|---|
| Components | PASS | 44 (46 − J1A/J1B) |
| Total pins | PASS | 181 |
| Mapped pins | PASS | 122 |
| Nets | PASS | 23, exact pin-set match |
| Mapped-pin direct coverage | PASS | 122 / 122 exact native wire endpoints |
| External direct coverage | PASS | 32 / 32 exact native wire endpoints |
| Netlist mismatch / missing / extra | PASS | 0 / 0 / 0 |
| Cross-net geometric conflicts | PASS | 0 |
| Native reopen | PASS | work project and delivered project |
| Schematic count | PASS | 1 document, 1 sheet |
| PDF | PASS | 1 page, 789.69 × 447.21 mm, vector |
| DRC | PASS WITH WARNINGS | 0 errors, 3 warnings |
| Source PCB unchanged | PASS | carrier `BAEEF30F…`, PSU `B02657FE…` |
| Safety | HOLD | physical 230 VAC validation not performed |

The 3 DRC warnings are `ATTRMATCHCODE` ×1 and `CHECKFLOATPIN` ×2. They are
expected warnings for intentionally unconnected pins, not electrical errors.

## 3. Direct wiring evidence

The native `SHEET_1.esch2` contains 250 `WIRE` groups and 344 wire `LINE`
segments. Every mapped pin coordinate was checked against the exact set of
wire endpoints:

- mapped pins with an exact wire endpoint: **122 / 122 (100%)**
- external-component pins with an exact wire endpoint: **32 / 32 (100%)**
- unrouted mapped pins: **0**

The external set is unchanged:
`P1, PE1, X1, U2, CT1, K1, SW1, U10, W5V_CARRIER`.

All 23 nets match the expected pin sets exactly:

`GND, +5V, +3V3, N_MAINS, L_IN, L_FUSED, L_LOAD, LOAD_L, LOAD_N, PE,
+5V_PRE, +5V_IN, RELAY_CTRL, BUTTON, PZEM_TX_3V3, PZEM_RX_3V3,
DS18B20_DQ, CT_P, CT_N, PZEM_TX_5V, PZEM_RX_5V, RELAY_GATE, RELAY_IN`.

The common rails (`GND`, `+5V`, `+3V3`) remain 12 local wire groups with
power/ground symbols. All other nets are direct native wires. No primary or
external connection relies on a label alone.

## 4. Geometric conflict check

Every wire segment was parsed with its `lineGroup` and `NET` attribute. For
all segment pairs belonging to different nets:

- co-linear overlap: **0**
- endpoint lying strictly inside another net's segment: **0**

Orthogonal mid-segment crossings are permitted by native EasyEDA semantics
and do not create electrical connections.

## 5. Reopen and netlist stability

The no-socket project was closed and reopened twice:

1. work project reopen: 0 mismatches;
2. delivered project
   `02_NATIVE_EASYEDA/SMART_PLUG_DIRECT_WIRED_V3/SMART_PLUG_DIRECT_WIRED_V3.eprj3`
   reopen: 0 mismatches.

The pre-reopen and post-reopen pin→net maps are identical. The 23 net pin
sets match the no-socket expected map.

## 6. Drawing output

| Artifact | Result |
|---|---|
| PDF | 1 page, 789.69 × 447.21 mm, vector |
| SVG | valid |
| PNG preview | 4096 × 2333 |
| Page size | 3100 × 1750 native units (787.4 × 444.5 mm) |
| Title block | schematic `DIRECT_WIRED`, version `REV_D`, size `CUSTOM`, company `SMART-PLUG-V2` |

Visual QA:

- component designators/values: 9.5 native units ≈ 2.4 mm;
- net labels: 8 native units ≈ 2.0 mm;
- CT labels: 7.5 native units ≈ 1.9 mm;
- U1 pin names remain native symbol text at ~1.8 mm and are dense;
- no wire-through-body collision, no critical clipping, no title-block overlap.

The dense U1 pin-name block is recorded as `ENGINEERING_REVIEW_REQUIRED`.

## 7. What remains HOLD

- physical 230 VAC isolation, creepage, clearance, thermal, and fault testing;
- PZEM-004T and relay-module pin-order assumptions;
- HLK-5M05, fuse/PTC, MOV/TCO, and terminal-block fit/rating verification;
- enclosure, cable, strain relief, and PE continuity testing;
- production release and `READY_FOR_FABRICATION`.

The safety HOLD remains in force.

## 8. Artifacts

- Native project:
  `02_NATIVE_EASYEDA/SMART_PLUG_DIRECT_WIRED_V3/SMART_PLUG_DIRECT_WIRED_V3.eprj3`
- Drawing:
  `01_MASTER_ENGINEERING_DRAWING/DIRECT_WIRED_V3/SMART_PLUG_DIRECT_WIRED_V3.pdf`
- Netlist:
  `06_CONNECTIVITY_DATA/DIRECT_WIRED_V3_NETLIST.json`
- Coverage summary:
  `06_CONNECTIVITY_DATA/DIRECT_WIRED_V3_COVERAGE.json`
- Routes:
  `06_CONNECTIVITY_DATA/DIRECT_WIRED_V3_ROUTES.json`
- Reproducible pipeline:
  `09_AUTOMATION/DIRECT_WIRED_V3/README.md`
