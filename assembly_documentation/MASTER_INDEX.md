# MASTER INDEX

**Package:** PCB ENGINEERING ASSEMBLY DOCUMENTATION PACKAGE  
**Project:** SMART-PLUG-V2  
**Date:** 2026-12-04  
**Status:** `PROVISIONAL / ENGINEERING_REVIEW_REQUIRED / NOT_FOR_FABRICATION`

## Top-level documents

| Document | Status | Purpose |
|---|---|---|
| `README.md` | PASS | Package overview, quick start, limits |
| `QUICK_START_ASSEMBLY.pdf` | PASS | 24-page condensed assembly reference |
| `COMPLETE_ASSEMBLY_MANUAL.pdf` | PASS | 80-page complete manual |
| `MASTER_INDEX.md` | PASS | This index |

## Carrier SELV (100 x 70 mm)

Base: `01_carrier_pcb/`

| Category | Key files | Status |
|---|---|---|
| Assembly drawings | `01_assembly_drawings/CARRIER_01_Front_Assembly_A3.pdf`, `..._Back_...pdf` (+ SVG/PNG) | PASS |
| Exploded/stack reference | `01_assembly_drawings/CARRIER_01_Exploded_Stack.pdf` | PASS (schematic; heights unverified) |
| Placement | `02_component_placement/CARRIER_02_Component_Placement_A3.pdf`, `..._Placement_Table_A3.pdf` | PASS |
| Silkscreen | `03_silkscreen/CARRIER_03_Front_Silkscreen_Sheet.pdf`, `..._Back_...pdf`, native SVG | PASS |
| Solder pad maps | `04_solder_pad_maps/CARRIER_04_front_smd.pdf`, `front_tht`, `back_tht`, `jumper_tp`, `Front_Pad_Map_1to1` | PASS |
| Orientation/polarity | `05_orientation_and_polarity/CARRIER_05_Orientation_Polarity.pdf` | PASS with HOLD notes |
| Mechanical | `06_mechanical_drawings/CARRIER_06_Mechanical_Dimensions.pdf/.svg/.dxf` | PASS |
| Component details | `07_component_details/CARRIER_07_Component_Catalog.pdf` | PASS |
| Step-by-step | `08_step_by_step_assembly/CARRIER_08_Stage_00...06...pdf` | PASS |
| 3D | `09_3d_assembly/CARRIER_3D_Bare_Isometric.pdf/.svg/.png`, STEP/STL, `3D_MODEL_STATUS.md` | Bare PASS; populated HOLD |
| Connectors | `10_connector_drawings/CARRIER_10_Connector_J1A...J8.pdf` | PASS |
| BOM | `11_bom/CARRIER_PURCHASING_BOM.csv/.pdf` | HOLD for unverified rows |
| Inspection | `12_inspection/CARRIER_12_Assembly_Inspection_Checklist.pdf` | PASS |
| Source data | `13_source_data/CARRIER_inventory.json`, `CARRIER_footprints.csv`, `CARRIER_pads.csv`, `CARRIER_nets.csv` | PASS |

## PSU REV D (50 x 65 mm)

Base: `02_psu_pcb/`

| Category | Key files | Status |
|---|---|---|
| Assembly drawings | `01_assembly_drawings/PSU_01_Front_Assembly_A3.pdf`, `..._Back_...pdf` | PASS |
| Exploded/stack reference | `01_assembly_drawings/PSU_01_Exploded_Stack.pdf` | PASS (schematic; heights unverified) |
| Placement | `02_component_placement/PSU_02_Component_Placement_A3.pdf`, `..._Placement_Table_A3.pdf` | PASS |
| Silkscreen | `03_silkscreen/PSU_03_Front_Silkscreen_Sheet.pdf`, `..._Back_...pdf`, native SVG | PASS |
| Solder pad maps | `04_solder_pad_maps/PSU_04_front_smd.pdf`, `front_tht`, `back_tht`, `jumper_tp`, `Front_Pad_Map_1to1` | PASS |
| Orientation/polarity | `05_orientation_and_polarity/PSU_05_Orientation_Polarity.pdf` | PASS with HOLD notes |
| Mechanical | `06_mechanical_drawings/PSU_06_Mechanical_Dimensions.pdf/.svg/.dxf` | PASS |
| Component details | `07_component_details/PSU_07_Component_Catalog.pdf` | PASS |
| Step-by-step | `08_step_by_step_assembly/PSU_08_Stage_00...06...pdf` | PASS |
| 3D | `09_3d_assembly/PSU_3D_Bare_Isometric.pdf/.svg/.png`, STEP/STL, `3D_MODEL_STATUS.md` | Bare PASS; populated HOLD |
| Connectors | `10_connector_drawings/PSU_10_Connector_TB1...J7.pdf` | PASS |
| BOM | `11_bom/PSU_PURCHASING_BOM.csv/.pdf` | HOLD for unverified rows |
| Inspection | `12_inspection/PSU_12_Assembly_Inspection_Checklist.pdf` | PASS |
| Source data | `13_source_data/PSU_inventory.json`, `PSU_footprints.csv`, `PSU_pads.csv`, `PSU_nets.csv` | PASS |

## Combined documentation

Base: `03_combined_documentation/`

| File | Status |
|---|---|
| `combined_purchasing_bom.csv/.pdf` | HOLD for unverified rows |
| `component_identification_catalog.pdf` | PASS |
| `interboard_connection_reference.pdf` | PASS |
| `final_assembly_checklist.pdf` | PASS |
| `electrical_safety_review.pdf` | HOLD - not released for energization |
| `connector_reference_all.pdf` | PASS |
| `references.pdf` | PASS |
| `outstanding_discrepancies.pdf` | PASS as a report |

## Audit

Base: `audit/`

| File | Status |
|---|---|
| `ENVIRONMENT_REPORT.md` | PASS |
| `MCP_SETUP_REPORT.md` | PASS (documented fallback) |
| `SOURCE_INTEGRITY_REPORT.md` | PASS |
| `COMPONENT_COVERAGE_REPORT.md` | PASS 48/48 |
| `COMPONENT_COVERAGE.csv` | PASS 48/48 |
| `BOM_RECONCILIATION_REPORT.md` | PASS as a report; procurement holds remain |
| `GEOMETRY_VALIDATION_REPORT.md` | PASS |
| `DRAWING_VISUAL_AUDIT.md` | PASS automated; print proof required |
| `SVG_VALIDATION.md` | PASS 36/36 SVG valid XML |
| `DRC_REPORT.md` | PASS digital; safety not verified |
| `DISCREPANCY_REPORT.md` | PASS as a report |
| `MISSING_INFORMATION_REPORT.md` | PASS as a report |
| `FINAL_VALIDATION_REPORT.md` | DOCUMENTATION COMPLETE WITH HOLDS |
| `validation_results.json` | PASS |

## Automation

| File | Purpose |
|---|---|
| `automation/run.ps1` | One entry point for the pipeline |
| `automation/requirements/requirements.txt` | Python dependency versions |
| `automation/scripts/extract_inventory.py` | Board inventory JSON/CSV |
| `automation/scripts/build_core.py` | Assembly, placement, pad maps, mechanical, orientation, silkscreen |
| `automation/scripts/build_exploded.py` | Exploded/stack reference panels |
| `automation/scripts/build_bom.py` | Per-board and combined BOM |
| `automation/scripts/build_assembly_docs.py` | Steps, catalog, connectors, inspection, interboard, safety |
| `automation/scripts/build_3d.py` | STEP/STL and bare-board isometric |
| `automation/scripts/build_manual.py` | Manual and quick start |
| `automation/scripts/build_audit.py` | Coverage, geometry, visual, DRC, reports |
| `automation/scripts/drawing_lib.py` | Shared PDF/SVG drawing engine |

## References

Base: `references/`

| File | Purpose |
|---|---|
| `SOURCE_REGISTER.md` | Local datasheet register and limits |
| `datasheets/` | Local reference datasheets (see register) |
| `manufacturer_drawings/README.md` | Missing manufacturer drawings |
| `component_models/README.md` | 3D model limitation |

## Status summary

| Category | Status |
|---|---|
| Documentation generation | PASS |
| Footprint coverage | PASS 48/48 |
| Drawing geometry | PASS |
| Visual quality | PASS (automated) + manual spot checks; print proof required |
| Procurement verification | HOLD |
| Electrical design verification | HOLD |
| Mechanical compatibility | HOLD |
| Safety readiness | HOLD - NOT RELEASED FOR ENERGIZATION |

**Do not use this package as a mains energization release.**
