# Engineering Issues and Blockers

**Design:** REV_D_CORE_ONLY / MECH_R2  
**Status:** PROVISIONAL — MEASUREMENT REQUIRED  
**Safety:** HARDWARE_VALIDATION_REQUIRED / HOLD

## 1. Blocked

| ID | Issue | Why it blocks | Required action |
|---|---|---|---|
| B-01 | Socket can diameter/depth/flange thickness | DV datasheet has no dimension drawing; values are photo/weight estimates | Measure received socket; update parameters; print coupon |
| B-02 | Relay module body/terminal height | HW-383-class module varies; relay top/lid clearance 4.5 mm nominal | Measure sample; update `relay_module_size_mm` |
| B-03 | PZEM-004T V4 hole spacing | ~65 × 23 mm is an estimate; batch may vary | Measure sample; update bracket |
| B-04 | BLX-A holder height/cover swing | Not individually modelled; fuse service under shelf | Measure holder; check cover swing and shelf removal |
| B-05 | M16 gland thread/nut | Thread 16.3/boss 22 from cart; nut clearance unverified | Measure gland; verify cable 5-10 mm |
| B-06 | Gasket leak/IP | Compression target 0.4 mm; no leak test | Cut silicone gasket; leak/IP test |
| B-07 | Material/flame rating | ABS/PC FR UL94 V-0 target not selected/verified | Select material with datasheet; flame test/review |
| B-08 | PE continuity/fault current | PE hardware not approved; plastic boss not a conductor | Competent-person continuity/fault test |
| B-09 | Hipot/leakage | No mains lab test | Competent-person lab test |
| B-10 | Label content/rating | No approved rating chain | Regulatory review; do not print CE/SNI/UL |
| B-11 | Insert quantity conflict | BOM_MECHANICAL.csv says 4; design uses 10 | Reconcile procurement to 10 |
| B-12 | Enclosure BOM conflict | BOM lists purchased ABS/IP65 box as BLOCKED; CAD is printed prototype | Decide purchased vs printed; do not mix |
| B-13 | OLED/RTC/external RGB | Deferred; no mechanical interface | Define FULL UI BOM and new mechanical revision |

## 2. Unverified

- Thermal rise and hot-spot location (relay, HLK-5M05, terminals).
- Creepage/clearance for 230 VAC; the barrier is mechanical only.
- Impact, drop, UV, and long-term material behavior.
- Tolerance stack across printed body, PCB, modules, and lid.
- Cable bend/strain relief and tool access.
- PSU component heights (30 mm lumped envelope).
- Socket can rear-wall clearance (0.3 mm nominal) and relay-shelf/socket clearance (0.55–0.8 mm).
- Button actuator height (15.1 mm estimated) and plunger travel.
- RGB light-pipe optical performance.
- Gasket compression uniformity.

## 3. Conflicts

1. **Inserts:** BOM_MECHANICAL.csv 4 vs design 10.
2. **Enclosure:** purchased ABS box vs printed prototype.
3. **Standoffs:** BOM lists nylon standoffs vs CAD direct inserts + 1 mm spacers.
4. **Size target:** generic prompt 10–15 cm vs actual 220 mm.
5. **Component scope:** generic prompt lists OLED/HLW8012/HLK-10M05/ISO7742/NTC; current REV_D BOM does not.

## 4. What can proceed

- Review of this digital package.
- Printing the socket coupon and test fit.
- Measuring purchased modules.
- Updating the parametric model and regenerating drawings.
- Mechanical fit trial with no mains energy.

## 5. What must not proceed

- Printing the final body before the socket coupon and key module measurements.
- Energizing 230 VAC.
- Claiming `READY_FOR_FABRICATION`, `READY_FOR_USE`, or mains safety.
- Adding OLED/HLW8012/HLK-10M05 placements without a new BOM and mechanical revision.
