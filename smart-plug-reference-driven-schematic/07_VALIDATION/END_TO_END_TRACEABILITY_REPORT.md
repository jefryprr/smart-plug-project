# END-TO-END TRACEABILITY REPORT

**Status: PARTIAL / HOLD.** Electrical connectivity is verified by netlist, but
the visual direct-wire requirement is not fully met.

## Test A — Input to power distribution

- Path: P1 → TB1 → F1 → TF1 → TB2 → PS1.
- Result: **PARTIAL.** The netlist is correct, but most of this path is
  represented by native net labels at pin stubs, not one continuous wire.
- Failure reason: connector pins on one side and the compact layout make a
  clean continuous chain require multiple body-avoiding routes; only local
  segments were completed.

## Test B — PSU to Carrier Board

- Path: J5/J6/J7 → J8/K1/U2.
- Result: **FAIL for visual direct traceability.** The connections exist as
  native nets and cable annotations, but there is no continuous native wire
  from PSU connector to carrier connector.

## Test C — Sensor to controller

- CT1 → U2 (CT_P/CT_N) and U2 → J2/U9/R4 (PZEM UART) have native direct links.
- U1/GPIO side remains label-based.
- Result: **PARTIAL.**

## Test D — Controller to sensor

- U1/U9 PZEM UART path is label-based except the U9/J2/R4 links.
- Result: **PARTIAL.**

## Test E — Controller to actuator

- `RELAY_IN` has native direct links from Q1.3 to J3.3/4 and K1.3/4.
- `RELAY_CTRL` and `RELAY_GATE` remain label-based.
- Result: **PARTIAL.**

## Test F — Actuator to output

- `LOAD_L`: K1.6 → X1.1 direct native wire.
- `LOAD_N`: K1.8 → X1.2 direct native wire.
- Result: **PASS** for these two contacts; K1 COM-side L_LOAD/N_MAINS is
  label-based.

## Test G — User input to controller

- BUTTON net has labels at R8, J6, SW1, J1A, U1, TP5.
- Result: **FAIL for visual direct traceability.**

## Test H — Power and return path

- +5V, +3V3, GND, +5V_IN are native labels/stubs.
- Result: **PARTIAL.** Electrical connectivity is correct, but the physical
  distribution path is not a continuous visible wire.

## Test I — External physical wiring

- 16 cable assemblies are documented in the cable schedule.
- External direct wire coverage: **0%**.
- Result: **FAIL / HOLD.**

## Summary

| Test | Result |
|---|---|
| A Input to power | PARTIAL |
| B PSU to carrier | FAIL |
| C Sensor to controller | PARTIAL |
| D Controller to sensor | PARTIAL |
| E Controller to actuator | PARTIAL |
| F Actuator to output | PASS |
| G User input | FAIL |
| H Power/return | PARTIAL |
| I External wiring | FAIL |

**Overall traceability: PARTIAL / HOLD.** The netlist is correct, but the
user's visual traceability requirement is not met for the majority of paths.
