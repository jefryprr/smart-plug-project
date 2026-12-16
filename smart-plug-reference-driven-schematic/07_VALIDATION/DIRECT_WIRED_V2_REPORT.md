# DIRECT_WIRED_V2 — validation report

**Design revision:** REV_D / DIRECT-V2  
**Schematic:** `DIRECT_WIRED` / `SHEET_1`  
**Status:** `DIGITAL_COMPLETE` + `ENGINEERING_REVIEW_REQUIRED` + `HARDWARE_VALIDATION_REQUIRED` / safety `HOLD`

This report covers the native EasyEDA reconstruction produced from the
verified optimized project. It does not claim physical mains validation.

## 1. Result summary

| Gate | Result | Evidence |
|---|---|---|
| Components preserved | PASS | 46 components |
| Pins preserved | PASS | 225 total, 134 mapped |
| Nets preserved | PASS | 23 nets, exact pin-set match |
| Netlist mismatch | PASS | 0 mismatches, 0 missing, 0 extra |
| Mapped-pin direct coverage | PASS | 134 / 134 exact native wire endpoints |
| External direct coverage | PASS | 32 / 32 exact native wire endpoints |
| Cross-net geometric conflicts | PASS | 0 co-linear overlaps, 0 endpoint-on-segment |
| Native project reopen | PASS | pre/post reopen netlist identical |
| Deliverable reopen | PASS | 0 mismatches after reopening the delivered `.eprj3` |
| Schematic count | PASS | 1 schematic document, 1 sheet |
| PDF count | PASS | 1 page, vector |
| DRC | PASS WITH WARNINGS | 0 errors, 5 expected warnings |
| Source PCB unchanged | PASS | carrier `BAEEF30F…`, PSU `B02657FE…` |
| Firmware unchanged | PASS | no firmware files touched |
| Safety | HOLD | physical 230 VAC validation not performed |

## 2. Direct wiring evidence

The native `SHEET_1.esch2` contains 193 `WIRE` groups and 359 wire `LINE`
segments. Every mapped pin coordinate was checked against the exact set of
wire endpoints:

- mapped pins with an exact wire endpoint: **134 / 134 (100%)**
- external-component pins with an exact wire endpoint: **32 / 32 (100%)**
- unrouted mapped pins: **0**

The external set is `P1, PE1, X1, U2, CT1, K1, SW1, U10, W5V_CARRIER`.

The 23 net pin sets match the canonical plan exactly:

`GND, +5V, +3V3, N_MAINS, L_IN, L_FUSED, L_LOAD, LOAD_L, LOAD_N, PE,
+5V_PRE, +5V_IN, RELAY_CTRL, BUTTON, PZEM_TX_3V3, PZEM_RX_3V3,
DS18B20_DQ, CT_P, CT_N, PZEM_TX_5V, PZEM_RX_5V, RELAY_GATE, RELAY_IN`.

The three common rails (`GND`, `+5V`, `+3V3`) are implemented as 12 local
native wire groups with power/ground symbols. All other nets are direct
native wires. No primary or external connection relies on a net label alone.

## 3. Geometric conflict check

Every wire segment was parsed from the native file with its `lineGroup` and
`NET` attribute. For all segment pairs belonging to different nets:

- co-linear overlap: **0**
- endpoint lying strictly inside another net's segment (T-connection): **0**

Mid-segment orthogonal crossings are permitted by the native wire semantics
and do not create electrical connections. The router forbids endpoint-on-
segment and co-linear overlap, which are the two ways an accidental merge can
occur.

## 4. Reopen and netlist stability

The project was closed and reopened twice:

1. work project reopen: 0 mismatches;
2. delivered project
   `02_NATIVE_EASYEDA/SMART_PLUG_DIRECT_WIRED_V2/SMART_PLUG_DIRECT_WIRED_V2.eprj3`
   reopen: 0 mismatches.

The pre-reopen and post-reopen pin→net maps are identical (225 pin entries,
including the 91 intentionally unmapped pins). The JSON file hash can differ
because of metadata ordering; the electrical map does not.

## 5. DRC

`sch_Drc.check(true, false, true)` returned 5 warnings and 0 errors:

- `ATTRMATCHCODE` ×1
- `CHECKFLOATPIN` ×4

The `CHECKFLOATPIN` warnings correspond to intentionally unconnected pins.
They are retained rather than hidden.

## 6. Drawing output

| Artifact | Result |
|---|---|
| PDF | 1 page, 789.69 × 447.21 mm, vector |
| SVG | valid, 3121 × 1771 viewBox |
| PNG preview | 4096 × 2333 |
| Page size | 3100 × 1750 native units (787.4 × 444.5 mm) |
| Title block | schematic `DIRECT_WIRED`, version `REV_D`, size `CUSTOM`, company `SMART-PLUG-V2` |

Typography:

- component designators/values: 9.5 native units ≈ 2.4 mm;
- net labels: 8 native units ≈ 2.0 mm;
- CT labels: 7.5 native units ≈ 1.9 mm;
- U1 pin names remain native symbol text at ~1.8 mm; they are dense but
  legible at normal zoom.

Visual QA found no critical wire-through-body collision and no clipped
component text. Some dense areas remain around U1 and the PZEM/relay modules;
these are recorded as `ENGINEERING_REVIEW_REQUIRED`, not as a safety pass.

## 7. What remains HOLD

The following are outside this digital schematic result:

- physical 230 VAC isolation, creepage, clearance, thermal, and fault testing;
- PZEM-004T and 2-channel relay module pin-order assumptions;
- HLK-5M05, fuse/PTC, MOV/TCO, and terminal-block fit/rating verification;
- enclosure, cable, strain relief, and PE continuity testing;
- production release and `READY_FOR_FABRICATION`.

The safety HOLD remains in force.

## 8. Artifacts

- Native project:
  `02_NATIVE_EASYEDA/SMART_PLUG_DIRECT_WIRED_V2/SMART_PLUG_DIRECT_WIRED_V2.eprj3`
- Drawing:
  `01_MASTER_ENGINEERING_DRAWING/DIRECT_WIRED_V2/SMART_PLUG_DIRECT_WIRED_V2.pdf`
- Netlist:
  `06_CONNECTIVITY_DATA/DIRECT_WIRED_V2_NETLIST.json`
- Coverage summary:
  `06_CONNECTIVITY_DATA/DIRECT_WIRED_V2_COVERAGE.json`
- Routes:
  `06_CONNECTIVITY_DATA/DIRECT_WIRED_V2_ROUTES.json`
- Reproducible pipeline:
  `09_AUTOMATION/DIRECT_WIRED_V2/README.md`
