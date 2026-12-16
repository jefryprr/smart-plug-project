# Final Mechanical Engineering Report

**Project:** SMART-PLUG-V2 â€” ESP32-S3 IoT Smart Plug  
**Design revision:** REV_D_CORE_ONLY  
**Mechanical revision:** MECH_R2_2026-11-27  
**Document date:** 2026-12-09  
**Status:** PROVISIONAL â€” MEASUREMENT REQUIRED  
**Safety:** HARDWARE_VALIDATION_REQUIRED / HOLD

## 1. Summary

A complete digital mechanical package was generated for the actual REV_D_CORE_ONLY
hardware. The package contains the main PDF guide, 16 A3 drawing sheets, a
parametric CAD source, STEP/STL exports, coordinate tables, assembly instructions,
3D-printing guidance, and validation reports.

The package is **not** a fabrication release. Several purchased-module dimensions
are estimated, the enclosure material/flame rating is not selected, and no
physical fit, thermal, IP, PE, hipot, or leakage test has been performed.

## 2. Key numbers

| Item | Value |
|---|---:|
| Actual component placement entries | 21 |
| Functional modules / envelopes | 13 |
| Mounting/feature holes | 32 |
| Fastener lines | 9 |
| AABB clearance pairs | 105 |
| Known explicit clearances | 5 |
| Drawing sheets | 16 |
| Main PDF pages | 35 |
| A4 text pages | 19 |
| A3 drawing pages | 16 |
| STL print files | 12 |
| STEP assembly | 1 |
| Overall enclosure | 220 Ã— 120 Ã— 70 mm |
| Carrier PCB | 100 Ã— 70 Ã— 1.6 mm |
| Coordinate system | Global XYZ, mm, left-bottom-front origin |

## 3. Status of digital gates

| Gate | Result | Evidence |
|---|---|---|
| CAD source executes | PASS | CadQuery 2.8.0; body/lid/parts generated |
| Mesh watertight | PASS (digital) | 12/12 STL watertight in trimesh |
| Coordinate tables consistent | PASS | 21 components, 32 holes, 9 fasteners; CSV counts match data model |
| Drawing set complete | PASS | 16/16 A3 PDF/SVG/PNG triplets |
| Main PDF valid | PASS | 35 pages; 0 blank; 0 clipped text blocks; 0 raster images |
| Unintended AABB collision | PASS WITH NOTES | 0 FAIL; 3 MARGINAL; 4 REVIEW; 9 exempt |
| Measured physical samples | BLOCKED | socket/relay/PZEM/BLX-A/gland/gasket not measured |
| Material/flame/thermal | UNVERIFIED | no material selection or test |
| PE/hipot/leakage | BLOCKED | competent-person lab testing required |
| Mains readiness | HOLD | not a certified enclosure; no mains test |

## 4. Collision / clearance result

- 94 pairs `PASS_COARSE`
- 9 `EXEMPT_INTENDED_CONTACT`
- 3 `MARGINAL`
- 4 `REVIEW`
- 0 `FAIL_AABB_OVERLAP`

Critical findings:

- Socket can to internal rear wall: **0.3 mm** â€” MARGINAL. Measure the socket; the 46.0 mm cutout may need revision.
- Relay shelf to socket can: **0.55â€“0.8 mm** â€” MARGINAL.
- Relay to socket: **1.3 mm**; PSU to socket: **1.8 mm** â€” REVIEW.
- PSU 30 mm lumped envelope intersects the relay shelf z=34â€“37 in the AABB. Actual tall components are not individually modelled â€” UNVERIFIED.

This is a coarse AABB check, **not** electrical clearance or creepage.

## 5. Dimensional verification

The generated CSV/JSON tables, drawing annotations, and CAD data come from the
same parametric data model. Counts match. However, physical measurement is
**BLOCKED** because the purchased samples have not been measured.

Unverified/estimated dimensions include:

- Socket can diameter/depth/flange thickness.
- Relay module body/terminal height.
- PZEM V4 hole spacing/batch.
- BLX-A holder height/cover swing.
- M16 gland thread/nut.
- Gasket compression/leak.
- Material flame/thermal/impact/IP.
- PE continuity/fault current, hipot/leakage.

## 6. PDF quality

- Main PDF: `07_PDF_GUIDE/SMART_PLUG_MECHANICAL_ASSEMBLY_AND_PLACEMENT_GUIDE.pdf`
- 35 pages: 19 A4 text pages + 16 A3 drawing pages.
- 0 blank pages, 0 clipped text blocks, 0 raster images in the PDF.
- Drawings are vector SVG embedded through svglib; no HTML/browser print.
- TOC and page numbers are present.
- The PDF is readable but marked PROVISIONAL.

## 7. Deliverable map

| Folder | Contents |
|---|---|
| `01_SOURCE_AUDIT/` | Source audit and design basis |
| `02_COMPONENT_MODELS/` | Model source notes |
| `03_CADQUERY_SOURCE/` | Parametric source, data model, drawing/PDF/validation scripts |
| `04_ASSEMBLY_CAD/` | STEP assembly and body/lid STEP |
| `05_TECHNICAL_DRAWINGS/` | 16 A3 PDF/SVG/PNG sheets + legacy reference |
| `06_COORDINATE_TABLES/` | CSV/JSON coordinate, hole, fastener, clearance, dimension-source tables |
| `07_PDF_GUIDE/` | Main PDF guide |
| `08_RENDERED_IMAGES/` | PNG previews and CAD renders |
| `09_3D_PRINTING/` | STL/STEP print files and final print-ready package |
| `10_VALIDATION_REPORTS/` | Validation JSON and reports |
| `11_ENGINEER_HANDOFF/` | Measurement request and assembly handoff |

## 8. What the engineer must do next

1. Measure the socket, relay, PZEM, BLX-A, gland, gasket, and PCB samples.
2. Record values in `11_ENGINEER_HANDOFF/MEASUREMENT_REQUEST.md`.
3. Update `hardware/mechanical/parameters.yaml` and `source/components.py`.
4. Re-run the fit/collision script and regenerate drawings/PDF.
5. Print the socket coupon; test the socket, insert, and M3 pilot.
6. Print the final body only after the coupon and module measurements pass.
7. Competent-person review: PE continuity/fault current, creepage/clearance,
   hipot/leakage, thermal, material/flame, IP/impact.
8. Do not energize 230 VAC or release for fabrication until the safety gate is closed.

## 9. Residual risks

- Printed enclosure material/flame/thermal performance unknown.
- Socket can may be larger/deeper than estimated; rear-wall clearance is only 0.3 mm nominal.
- Relay shelf/socket clearance is 0.55â€“0.8 mm; tolerance stack may close it.
- PSU tall components may hit the relay shelf; the 30 mm envelope is lumped.
- Gasket leak/IP and lid flatness are unverified.
- PE path and fault current are unverified.
- The design is not a certified electrical enclosure.

## 10. Final status

**PROVISIONAL â€” MEASUREMENT REQUIRED.**  
**DIGITAL_COMPLETE for drawings/tables/CAD generation.**  
**ENGINEERING_REVIEW_REQUIRED.**  
**HARDWARE_VALIDATION_REQUIRED.**  
**NOT READY_FOR_FABRICATION. NOT READY_FOR_MAINS_OPERATION.**


