# Power Distribution Report

Date: 2026-12-06

## Rails

| Rail | Source | Nominal | Protection | Notes |
|---|---|---|---|---|
| L_IN | P1/TB1 | 230 VAC | F1 6.3 A | Mains input |
| L_FUSED | F1 | 230 VAC | MOV1/TF1 | Fused/protected line |
| L_LOAD | TF1 | 230 VAC | TB2/K1 | Relay/PZEM sense point |
| +5V_PRE | HLK-5M05 | 5 VDC | HLK internal | Before F2 |
| +5V | F2 PTC | 5 VDC | F2 1.0 A, D1 TVS | Protected 5 V |
| +5V_IN | J5/J8 cable | 5 VDC | F2 on PSU | Before JP1 |
| +3V3 | DevKit LDO | 3.3 VDC | DevKit | Logic rail |
| GND | HLK -Vo | 0 V | — | Common SELV return |

## Load allocation

- J5 -> carrier J8: ESP32 DevKit, 74HCT125, button, relay gate.
- J6 -> relay module VCC: module input/coil current (not measured).
- J7 -> PZEM V4: conditional on batch inspection and hipot/leakage (ADR-016).

HLK-5M05 is 5 V / 1 A / 5 W. The total load must stay below 1 A with margin.
The project has **not** measured the ESP32 peak, relay module current, PZEM
current, or cable drop. Do not add loads without a new budget.

## Conflicts / holds

- PSU F2 is a 1.0 A PTC on the total 5 V output.
- PSU J5/J6/J7 are JST-XH 2-pin, 3 A class claim.
- JP1 selects PSU or USB; USB must not be connected while mains is energised.
- 8 A product rating conflicts with the 6.3 A fuse holder; provisional rating is 6 A.
