# Safety Review Status

Date: 2026-12-06

**Status: HOLD — NOT RELEASED FOR ENERGISATION.**

This package documents the design. It is not a safety approval and does not
authorize connection to 230 VAC.

## What is documented

- Mains input path: P1 -> TB1 -> F1 -> MOV1/TF1 -> TB2 -> K1 -> X1.
- PE path: P1 PE -> chassis stud PE1 -> X1 PE. PE is not switched or fused.
- SELV path: HLK-5M05 -> F2 PTC -> +5V -> carrier/relay/PZEM.
- Isolation boundary: HLK-5M05 (claimed) and PZEM internal optocouplers (claimed).
- Creepage/clearance are **not** proven to IEC 60664-1.

## What is NOT proven

- Creepage, clearance, insulation, hipot and leakage.
- PE continuity, bonding torque and fault-current path.
- Fuse/MOV/TCO/terminal/JST ratings and breaking capacity.
- Relay contact rating, weld and lifecycle; the two channels are not a linked DPST.
- Thermal rise at 6 A / 8 A; enclosure flame rating, gasket and IP.
- PZEM batch isolation and OUT3 conditional supply.
- USB/PSU backfeed and JP1 interlock.

## Required before any energisation

1. Qualified electrical engineering review of schematic, PCB, enclosure and harness.
2. PE continuity and bonding test.
3. Mains-to-SELV hipot/leakage test on the assembled unit.
4. Creepage/clearance measurement against the chosen standard.
5. Thermal/load test at the declared rating.
6. Relay/socket/terminal torque and strain-relief check.
7. Update the rating label only after the rating chain is approved.

Do not probe mains with ordinary test leads. Mains work is qualified-personnel
and lab-only.
