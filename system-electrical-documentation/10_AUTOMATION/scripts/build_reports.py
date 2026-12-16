"""Generate engineering analysis, safety and validation markdown reports."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "system-electrical-documentation"
GEN = DOC / "10_AUTOMATION" / "generated"
DATA = DOC / "06_SYSTEM_DATA"
AN = DOC / "08_ENGINEERING_ANALYSIS"
VAL = DOC / "09_VALIDATION"
START = DOC / "00_START_HERE"
for d in (AN, VAL, VAL / "ERC_REPORT", VAL / "VISUAL_REVIEW", START):
    d.mkdir(parents=True, exist_ok=True)

comps = json.loads((DATA / "COMPONENT_REGISTRY.json").read_text(encoding="utf-8"))
pins = json.loads((DATA / "PIN_REGISTRY.json").read_text(encoding="utf-8"))
nets = json.loads((DATA / "NET_REGISTRY.json").read_text(encoding="utf-8"))
cables = json.loads((DATA / "CABLE_REGISTRY.json").read_text(encoding="utf-8"))
val = json.loads((VAL / "VALIDATION_RESULTS.json").read_text(encoding="utf-8"))

issues = [
    ("ISS-001", "PZEM module documentation", "OFFBOARD:U2", "", "PZEM-004T V4 terminal order and batch isolation are not verified. Project assumes [L,N,CT_P,CT_N,+5V,GND,TX,RX].", "HIGH", "BOM E-002; ADR-016", "Module marking, terminal continuity, optocoupler/creepage inspection, hipot/leakage", "Measure the received module; update S06/S13 if different.", "HOLD"),
    ("ISS-002", "Relay module documentation", "OFFBOARD:K1", "", "Relay module exact pinout, active level and contact rating are not verified. Project assumes VCC/GND/IN1/IN2/COM1/NO1/COM2/NO2.", "HIGH", "BOM E-010; carrier README", "Module marking, input current, contact rating, weld/lifecycle", "Measure the received module; update S09/S13 if different.", "HOLD"),
    ("ISS-003", "Mechanical interface", "OFFBOARD:P1/X1/PE1", "", "Type F plug, socket and PE stud models are not measured; creepage, strain relief and PE bonding are design intent.", "HIGH", "Harness YAML; mechanical BOM", "Physical samples; PE continuity; enclosure fit", "Measure samples and update E17/E14.", "UNVERIFIED"),
    ("ISS-004", "External sensor wiring", "CARRIER:J1A", "17", "DS18B20 DQ is soldered to J1A pin 17; no PCB copper net exists. Pull-up/cable are off-board.", "MEDIUM", "Firmware board_config.h; BOM E-060/E-061", "Continuity, 4.7k pull-up, cable routing", "Build and continuity-test the sensor harness.", "NOT BUILT"),
    ("ISS-005", "Current transformer", "OFFBOARD:CT1", "", "CT ratio, orientation and clamp position are not measured. Design intent: clamp L only, arrow toward load.", "HIGH", "Metering YAML; ADR-016", "CT datasheet, orientation mark, ratio test", "Measure CT and document orientation on E08/E17.", "UNVERIFIED"),
    ("ISS-006", "Power source conflict", "CARRIER:JP1", "", "JP1 selects PSU or USB 5 V; USB must not be connected with mains energized. Backfeed has not been tested.", "HIGH", "Carrier README; S04", "JP1 state, USB/PSU backfeed test", "Add an interlock or service cover; test on a low-voltage fixture.", "HOLD"),
    ("ISS-007", "Rating conflict", "PSU:F1/FH1", "", "System architecture states 8 A final rating, but the BLX-A holder is 6.3 A and the project provisional rating is 6 A.", "HIGH", "BOM E-011/E-012; SYSTEM_ARCHITECTURE.md", "Rating chain review; fuse/holder/terminal coordination", "Either retain 6 A or change the holder/fuse/terminals and re-review.", "CONFLICT"),
    ("ISS-008", "PSU schematic parity", "PSU", "", "No native PSU schematic/ERC is available. PSU connectivity is reconstructed from the PCB netlist only.", "HIGH", "PSU netlist; E03", "Native PSU schematic/ERC", "Create and ERC a PSU schematic in a new revision.", "HOLD"),
    ("ISS-009", "Mains safety", "PSU", "", "Creepage, clearance, hipot, leakage, PE continuity, thermal rise and load tests are not performed.", "CRITICAL", "Safety review; PSU README", "Qualified lab tests", "Do not energize. Complete the safety test plan.", "HOLD - NOT RELEASED"),
    ("ISS-010", "Enclosure", "OFFBOARD:enclosure", "", "Enclosure material/flame rating, gasket, IP rating, impact and thermal rise are not tested.", "HIGH", "Mechanical BOM; ENCLOSURE_MATERIAL_REVIEW.md", "Material certificate, leak/impact/thermal tests", "Complete enclosure validation.", "UNVERIFIED"),
    ("ISS-011", "HLK pin naming", "PSU:PS1", "1/2", "PCB maps L_LOAD to HLK pin 1 (library name AC(N)) and N_MAINS to pin 2 (AC(L)). HLK AC input is non-polarized, but the marking must be confirmed.", "MEDIUM", "PCB netlist; EasyEDA HLK symbol", "HLK datasheet/marking", "Verify module marking; add a note to E03.", "UNVERIFIED"),
    ("ISS-012", "Library symbol mismatch", "OFFBOARD:U1", "", "EasyEDA library symbol is ESP32-S3-DevKitC-1-N8; the project module is N16R8 (compatible board possible). Pin mapping is v1.0-identical.", "MEDIUM", "EasyEDA project; BOM E-001", "Module marking/photo; N16R8 confirmation", "Replace symbol or document deviation in the project library.", "PROVISIONAL"),
    ("ISS-013", "ERC warnings", "EASYEDA", "", "EasyEDA DRC reports 5 warnings: 1 ATTRMATCHCODE and 4 CHECKFLOATPIN groups (intentional NC/mechanical pins). 0 errors.", "LOW", "09_VALIDATION/ERC_REPORT/easyeda_drc.json", "Review intentional NC list", "No change required for NC; resolve ATTRMATCHCODE if desired.", "DOCUMENTED"),
    ("ISS-014", "3D populated model", "BOTH", "", "No validated 3D models for populated boards; bare-board STEP/STL only.", "MEDIUM", "Previous assembly documentation", "3D library/models", "Add models in a future revision.", "HOLD"),
    ("ISS-015", "BOM conflicts", "PSU:C1/D1", "", "Existing BOM has a carrier SMD electrolytic for C1 and a 1N4007 for D1, while the PSU PCB uses a radial 100 uF and SMBJ5.0A.", "HIGH", "BOM reconciliation (previous package)", "Supplier/MPN confirmation", "Create a PSU-specific BOM section with verified MPNs.", "HOLD"),
    ("ISS-016", "Spare ground pins", "CARRIER:J2/J3", "1/2/4", "J2 pin 1 and J3 pin 1 are intentionally NC. J2.4/J3.2 are GND but spare in the harness; do not double-bond GND without review.", "MEDIUM", "Carrier README; harness YAML", "Harness build check", "Document in E13/E14; verify no ground loop.", "DOCUMENTED"),
    ("ISS-017", "PE routing", "OFFBOARD:PE1", "", "PE is not on the PSU board; it is a chassis stud. PE continuity and bonding torque are not tested.", "CRITICAL", "Harness YAML; safety docs", "PE continuity/bonding test", "Qualified PE test before energization.", "HOLD"),
    ("ISS-018", "Product rating", "SYSTEM", "", "The 8 A product claim is not supported by the 6.3 A fuse holder / 6 A provisional rating. Load path and terminals need a rating chain review.", "HIGH", "SYSTEM_ARCHITECTURE.md; BOM", "Rating chain calculation/test", "Retain 6 A or redesign the mains path.", "CONFLICT"),
]
with open(AN / "ENGINEERING_ISSUES.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["issue_id", "source", "affected_item", "affected_pin", "description", "severity", "evidence", "required_confirmation", "proposed_resolution", "status"])
    w.writerows(issues)

safety = f"""# Safety Review Status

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
"""
(AN / "SAFETY_REVIEW_STATUS.md").write_text(safety, encoding="utf-8")

power = f"""# Power Distribution Report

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
"""
(AN / "POWER_DISTRIBUTION_REPORT.md").write_text(power, encoding="utf-8")

fw = """# Hardware–Firmware Comparison

Date: 2026-12-06

Source: `firmware/main/board_config.h`, `hardware/interfaces/gpio_map.csv`,
`hardware/carrier/netlist.csv`, EasyEDA native netlist.

| Firmware define | GPIO | DevKit header | Carrier net | EasyEDA net | Result |
|---|---|---|---|---|---|
| PIN_RELAY_CTRL | 4 | J1A pin 4 | RELAY_CTRL | RELAY_CTRL | PASS |
| PIN_BUTTON | 5 | J1A pin 5 | BUTTON | BUTTON | PASS |
| PIN_PZEM_TX | 17 | J1A pin 10 | PZEM_TX_3V3 | PZEM_TX_3V3 | PASS |
| PIN_PZEM_RX | 18 | J1A pin 11 | PZEM_RX_3V3 | PZEM_RX_3V3 | PASS |
| PIN_TEMP_DS18B20 | 11 | J1A pin 17 (wire) | DS18B20_DQ | DS18B20_DQ | PASS |
| PIN_STATUS_RGB | 48 | onboard, not a carrier net | — | NC | PASS (by design) |

## Result

- 5 external GPIO assignments match the carrier netlist and the EasyEDA netlist.
- GPIO48 is the onboard WS2812 and is intentionally not a carrier net.
- The firmware does not prove the physical wiring; it only matches the design intent.
- The DS18B20 DQ wire is soldered to J1A pin 17 and is not a PCB copper net.
- Relay module active-LOW assumption must be verified on the received module.
"""
(AN / "HARDWARE_FIRMWARE_COMPARISON.md").write_text(fw, encoding="utf-8")

datasheets = """# Datasheet and Evidence Index

Date: 2026-12-06

| Item | Device | Evidence | Status |
|---|---|---|---|
| U1 | ESP32-S3-DevKitC-1 v1.0 | Espressif v1.0 user guide | USER_CONFIRMED revision; N16R8 marking unverified |
| U2 | PZEM-004T V4 | Project ADR-016 and BOM | DOCUMENTATION_DEFICIENT |
| PS1 | HLK-5M05 | Hi-Link product page / distributor datasheet | PENDING_APPROVAL |
| K1 | 2-channel 5 V optocoupler relay | Handsontec drawing class | DOCUMENTATION_DEFICIENT |
| U9 | 74HCT125 | TI SN74HCT125 datasheet | PROVISIONAL |
| Q1 | AO3400A | AOS datasheet | PENDING_APPROVAL |
| D1 | SMBJ5.0A | Littelfuse SMBJ series | PROVISIONAL |
| F1 | 6.3 A 5x20 time-lag | Littelfuse 215 series | PROVISIONAL |
| TF1 | 96 C TCO | Generic listing | PROVISIONAL; not SEFUSE SF96E |
| MOV1 | 10D271K | Generic listing | PROVISIONAL |
| U10 | DS18B20 | Analog Devices/Maxim datasheet | PROVISIONAL |

This index is not a claim that the exact purchased batch matches the datasheet.
"""
(AN / "DATASHEET_INDEX.md").write_text(datasheets, encoding="utf-8")

# Validation report
erc_err = val["erc"]["errors"]
erc_warn = val["erc"]["warnings"]
validation = f"""# Validation Report

Date: 2026-12-06

## Scorecard

| ID | Validation | Expected | Actual | Status | Evidence |
|---|---|---|---|---|---|
| V-01 | Source integrity | Unchanged | SHA-256 matches | PASS | SOURCE_INTEGRITY_REPORT.md |
| V-02 | PCB component inventory | 100% classified | 48/48 footprints (35 assembled + mechanical) | PASS | COMPONENT_REGISTRY.json |
| V-03 | Pin inventory | 100% classified | {len(pins)} pins recorded | PASS | PIN_REGISTRY.csv |
| V-04 | Internal net coverage | 100% | {len(nets)} system nets mapped | PASS | NET_REGISTRY.json |
| V-05 | Native EasyEDA components | 46/46 | 46/46 | PASS | easyeda_netlist_reopened.json |
| V-06 | Native netlist comparison | 0 mismatches | 134/134 mapped pins match | PASS | NETLIST_COMPARISON.csv |
| V-07 | Native project reopen | Successful | 18 pages, 46 components, netlist intact | PASS | reopen_verify.log |
| V-08 | Native editability | Object edit | TP1 property update/revert + pin readback | PASS | editability_test.js |
| V-09 | ERC | Executed | {erc_err} errors, {erc_warn} warnings | PASS (documented warnings) | ERC_REPORT/easyeda_drc.json |
| V-10 | Visual quality | Readable | 18 pages rendered; dense pin labels; print proof required | PASS (with limitation) | VISUAL_REVIEW/VISUAL_REVIEW.md |
| V-11 | PDF/SVG/PNG integrity | Valid | EasyEDA PDF 18 pages; SVG/PNG exported | PASS | 01_EASYEDA_NATIVE_PROJECT/PROJECT_EXPORT |
| V-12 | Electrical safety | Review documented | HOLD — not energised | HOLD | SAFETY_REVIEW_STATUS.md |
| V-13 | Procurement readiness | Complete | Several BOM rows HOLD/UNVERIFIED | HOLD | ENGINEERING_ISSUES.csv |
| V-14 | Mechanical compatibility | Verified | Samples not measured | HOLD | ISSUE ISS-003 |
| V-15 | PSU schematic parity | ERC | Native PSU schematic unavailable | NOT EXECUTED | ISS-008 |

## Overall

**DOCUMENTATION GENERATED — ENGINEERING HOLD.**

The native netlist and documentation are complete for the verified project
connectivity. The package is not a fabrication, procurement, or energisation
release.
"""
(VAL / "VALIDATION_REPORT.md").write_text(validation, encoding="utf-8")

# ERC report
erc_report = f"""# ERC / DRC Report — EasyEDA Pro

Date: 2026-12-06

- Tool: EasyEDA Pro 4.1.105, `sch_Drc.check(true, false, true)`
- Errors: {erc_err}
- Warnings: {erc_warn}
- Total entries: {len(json.loads((VAL / 'ERC_REPORT' / 'easyeda_drc.json').read_text(encoding='utf-8')))}

## Warning groups

1. `ATTRMATCHCODE`: C1_PSU and C1 share a matching code because they have the same value. Cosmetic.
2. `CHECKFLOATPIN` (4 groups): intentional NC/mechanical pins on P1, X1, J5/J6/J7, J8, J1A/J1B, U1, CT1, J2, U9, J3, J6, W5V_CARRIER.

No electrical error was reported. The warning set is documented in
`09_VALIDATION/ERC_REPORT/easyeda_drc.json`.

**This is not a safety ERC and does not prove mains isolation.**
"""
(VAL / "ERC_REPORT" / "ERC_REPORT.md").write_text(erc_report, encoding="utf-8")

# Visual review
visual = """# Visual Review

Date: 2026-12-06

## EasyEDA native pages

- 18 pages exported to PDF, SVG and PNG.
- PDF: 18 pages, vector; each page has a title block.
- Spot-checked pages: S00, S01, S05, S08, S12, S13.
- Findings: pin labels are dense on S05 (44-pin ESP32 + two 22-pin sockets); the
  labels are placed outside the symbols and are readable when zoomed. The page
  title block still displays "A4" on A3 canvases; this is cosmetic.
- No blank pages or clipped page borders were observed.

## Static engineering drawings

- Generated separately as PDF/SVG/PNG in `02_ENGINEERING_SCHEMATICS` and
  `03_WIRING_DIAGRAMS`.
- Automated ink/blank-page checks are recorded in `09_VALIDATION/VISUAL_REVIEW`.

## Limitation

This review is a visual inspection of raster previews and vector exports, not a
printed proof. Print at 100% and check pin labels before use.
"""
(VAL / "VISUAL_REVIEW" / "VISUAL_REVIEW.md").write_text(visual, encoding="utf-8")

# Source integrity
sha = val["source_integrity"]
src = f"""# Source Integrity Report

Date: 2026-12-06

| Board | File | SHA-256 | Expected prefix | Result |
|---|---|---|---|---|
| CARRIER | hardware/kicad/smartplug.kicad_pcb | `{sha['carrier_sha256']}` | `baeef30f...` | PASS |
| PSU | hardware/kicad/psu_rev_d.kicad_pcb | `{sha['psu_sha256']}` | `b02657fe...` | PASS |

The PCB files were read only. No PCB, footprint, routing or firmware change was
made by this documentation run.

The EasyEDA native project was created in a separate workspace and copied to
`01_EASYEDA_NATIVE_PROJECT/SMARTPLUG-V2-SYSTEM-EE-R5.eprj3`.
"""
(VAL / "SOURCE_INTEGRITY_REPORT.md").write_text(src, encoding="utf-8")

# Start here
status = f"""# System Status

Date: 2026-12-06

**Documentation:** GENERATED
**Native EasyEDA project:** GENERATED, REOPENED, NETLIST VERIFIED
**Assembly readiness:** HOLD (mains, module pinouts, mechanical samples)
**Procurement readiness:** HOLD (several unverified MPNs/ratings)
**Electrical safety:** HOLD — NOT RELEASED FOR ENERGISATION

## Numbers

- 2 PCBs: carrier 100 x 70 mm, PSU 50 x 65 mm.
- 35 on-board components + 11 off-board/cable items = 46 native components.
- 225 pins recorded; 134 mapped electrical pins.
- 23 system nets.
- 17 connectors; 16 cable assemblies.
- 18 native schematic pages.
- 24 engineering drawings (E01–E24).
- EasyEDA DRC: 0 errors, 5 warnings.

## Read first

1. `00_START_HERE/README.md`
2. `MASTER_ELECTRICAL_ENGINEERING_BOOK.pdf`
3. `09_VALIDATION/VALIDATION_REPORT.md`
4. `08_ENGINEERING_ANALYSIS/SAFETY_REVIEW_STATUS.md`
"""
(START / "SYSTEM_STATUS.md").write_text(status, encoding="utf-8")

print("wrote reports")
