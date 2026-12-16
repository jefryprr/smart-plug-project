# MASTER INDEX — System Electrical Documentation

Date: 2026-12-06
Revision: DOC-A / hardware REV_D_CORE_ONLY
Status: PROVISIONAL / ENGINEERING HOLD

## Top level

| File | Status | Notes |
|---|---|---|
| `README.md` | — | Package overview |
| `MASTER_INDEX.md` | — | This index |
| `MASTER_ELECTRICAL_ENGINEERING_BOOK.pdf` | PASS | 30 pages, 24 drawings + reports |
| `COMPLETE_ASSEMBLY_MANUAL.pdf` | — | Previous PCB assembly package (separate) |

## 00_START_HERE

| File | Status | Notes |
|---|---|---|
| `SYSTEM_STATUS.md` | — | Status, counts, holds |
| `DOCUMENT_INDEX.pdf` | PASS | file index (PDF) |
| `SOURCE_MANIFEST.json` | PASS | SHA-256 of key source files |
| `TOOLCHAIN_REPORT.md` | — | Tools, versions, MCP decision |

## 01_EASYEDA_NATIVE_PROJECT

| File | Status | Notes |
|---|---|---|
| `SMARTPLUG-V2-SYSTEM-EE-R5.eprj3/` | PASS | Native EasyEDA Pro folder project, 18 pages |
| `PROJECT_EXPORT/PDF/SP_SYSTEM_EASYEDA.pdf` | PASS | 18-page EasyEDA PDF |
| `PROJECT_EXPORT/SVG/` | PASS | 18 SVG pages |
| `PROJECT_EXPORT/PNG/` | PASS | 18 PNG pages |
| `EXPORTED_NETLIST/easyeda_netlist.json` | PASS | Reopened project netlist |
| `EXPORTED_NETLIST/easyeda_netlist.csv` | PASS | Pin-level netlist |
| `OPENING_INSTRUCTIONS.md` | — | How to open and verify |
| `PROJECT_LIBRARIES/README.md` | — | Library notes |
| `CUSTOM_SYMBOLS/README.md` | — | No custom symbols; documented limitation |

## 02_ENGINEERING_SCHEMATICS

PDF, SVG and PNG for E01, E03–E12, E18–E24. E02, E13, E15–E17 are in
`03_WIRING_DIAGRAMS`; E14 is in `04_CONNECTOR_PINOUTS`.

| Drawing | Title | Status |
|---|---|---|
| E01 | Complete System Electrical Schematic | PASS |
| E03 | PSU Board Schematic | PASS |
| E04 | Carrier Board Schematic | PASS |
| E05 | AC Power Path | PASS |
| E06 | DC Power Distribution | PASS |
| E07 | ESP32-S3 Full Pin Mapping | PASS |
| E08 | PZEM Measurement System | PASS |
| E09 | UART Level Interface | PASS |
| E10 | Relay Driver | PASS |
| E11 | Relay Module and Output Interface | PASS |
| E12 | Input Button and Indicators | PASS |
| E18 | Signal Flow Engineering Diagram | PASS |
| E19 | Ground and Isolation Domain | PASS |
| E20 | Test Point Reference | PASS |
| E21 | Component and Connector Index | PASS |
| E22 | Electrical Integration Overview | PASS |
| E23 | Unresolved Connection Register | PASS |
| E24 | Proposed Modification Drawing | PASS (NOT AS-BUILT) |

## 03_WIRING_DIAGRAMS

| Drawing | Title | Status |
|---|---|---|
| E02 | Full System Point-to-Point Wiring Diagram | PASS |
| E13 | Inter-Board Connection Diagram | PASS |
| E15 | Individual Cable Assembly Drawings | PASS |
| E16 | Wire Termination Reference | PASS |
| E17 | Physical Wiring Overview | PASS |

## 04_CONNECTOR_PINOUTS

| File | Status |
|---|---|
| `PDF/E14_COMPLETE_CONNECTOR_PINOUT_BOOK.pdf` | PASS |
| `SVG/E14_...svg`, `PNG/E14_...png` | PASS |
| `CONNECTOR_REGISTRY.csv` (see 06_SYSTEM_DATA) | PASS |

## 05_CABLE_AND_HARNESS

| File | Status |
|---|---|
| `WIREVIZ_SOURCE/main_harness.yaml`, `metering_harness.yaml` | PASS |
| `PDF/main_harness.pdf`, `metering_harness.pdf` | PASS |
| `SVG/`, `PNG/` WireViz renders | PASS |
| `WIRE_SCHEDULE.csv` | PASS (design intent) |
| `CABLE_SCHEDULE.csv` | PASS |
| `CABLE_BOM.csv` | PASS |

## 06_SYSTEM_DATA

| File | Status |
|---|---|
| `DEVICE_REGISTRY.json` | PASS |
| `COMPONENT_REGISTRY.json` | PASS 46 components |
| `PIN_REGISTRY.json` / `.csv` | PASS 225 pins |
| `NET_REGISTRY.json` | PASS 23 nets |
| `CONNECTOR_REGISTRY.json` | PASS 17 connectors |
| `CABLE_REGISTRY.json` | PASS 16 cables |
| `CANONICAL_CONNECTIVITY.json` | PASS |
| `REFERENCE_MAPPING.csv` | PASS |
| `FIRMWARE_GPIO_MAPPING.csv` | PASS |
| `easyeda_netlist_reopened.json` | PASS |

## 07_PROCUREMENT

| File | Status |
|---|---|
| `COMPLETE_HARDWARE_BOM.csv` | PASS 46 rows |
| `OFF_BOARD_BOM.csv` | PASS |
| `CONNECTOR_BOM.csv` | PASS |
| `WIRING_BOM.csv` | PASS |
| `PROCUREMENT_REFERENCE.pdf` | PASS |

## 08_ENGINEERING_ANALYSIS

| File | Status |
|---|---|
| `INTERFACE_CONTROL_DOCUMENT.pdf` | PASS 12 interfaces |
| `POWER_DISTRIBUTION_REPORT.md` | PASS |
| `HARDWARE_FIRMWARE_COMPARISON.md` | PASS 5 external GPIO matched |
| `ENGINEERING_ISSUES.csv` | PASS 18 issues |
| `SAFETY_REVIEW_STATUS.md` | HOLD — not energised |
| `DATASHEET_INDEX.md` | — |

## 09_VALIDATION

| File | Status |
|---|---|
| `VALIDATION_REPORT.md` | PASS with holds |
| `VALIDATION_RESULTS.json` | PASS |
| `NETLIST_COMPARISON.csv` | PASS 134/134 |
| `PIN_COVERAGE.csv` | PASS |
| `CONNECTION_COVERAGE.csv` | PASS |
| `DRAWING_VALIDATION.md` / `.json` | PASS 24/24 |
| `FINAL_INVENTORY.json` | PASS 281 files, 0 HTML |
| `ERC_REPORT/ERC_REPORT.md`, `easyeda_drc.json` | PASS 0 errors / 5 warnings |
| `VISUAL_REVIEW/VISUAL_REVIEW.md` | PASS (print proof required) |
| `SOURCE_INTEGRITY_REPORT.md` | PASS |

## 10_AUTOMATION

| File | Notes |
|---|---|
| `scripts/` | Extraction, registries, drawings, reports, book |
| `config/toolchain.json` | Versions used |
| `requirements.txt` | Python dependencies |
| `REGENERATE.md` | Reproduce commands |
| `run_all.ps1` | Full pipeline entry point |
| `tests/` | Validation scripts/notes |
| `logs/` | Raw run logs |

## 11_PROPOSED_MODIFICATIONS

| File | Notes |
|---|---|
| `README.md` | Proposals are NOT as-built |
| `E24_PROPOSED_MODIFICATION_DRAWING.pdf` | Copy of E24 |

## Holds

See `08_ENGINEERING_ANALYSIS/ENGINEERING_ISSUES.csv` and
`09_VALIDATION/VALIDATION_REPORT.md`. The package is not a fabrication,
procurement or energisation release.
