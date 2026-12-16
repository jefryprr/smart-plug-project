# Assembly Handoff

**Package status:** PROVISIONAL â€” MEASUREMENT REQUIRED  
**Digital status:** drawings, tables, CAD, and PDF generated and validated  
**Physical status:** no measured samples, no print validation, no mains safety test

## 1. Read in this order

1. `FINAL_MECHANICAL_ENGINEERING_REPORT.md` â€” summary and status.
2. `07_PDF_GUIDE/SMART_PLUG_MECHANICAL_ASSEMBLY_AND_PLACEMENT_GUIDE.pdf` â€” main guide.
3. `ENGINEERING_ISSUES_AND_BLOCKERS.md` â€” what is blocked.
4. `11_ENGINEER_HANDOFF/MEASUREMENT_REQUEST.md` â€” what to measure.
5. `ENGINEER_ASSEMBLY_INSTRUCTIONS.md` â€” mechanical assembly steps.
6. `3D_PRINTING_AND_DIMENSIONAL_INSPECTION.md` â€” print and inspect.
7. `MECHANICAL_COORDINATE_REFERENCE.md` and `COMPONENT_PLACEMENT_TABLE.csv` â€” coordinates.
8. The 16 A3 sheets in `05_TECHNICAL_DRAWINGS/`.

## 2. What is already done

- Parametric CadQuery source for the 220 Ã— 120 Ã— 70 enclosure and printed parts.
- 21 placement entries, 32 holes/features, 9 fastener lines, 20 dimension-source entries.
- 16 A3 drawing sheets, each with title block and revision.
- Main 35-page PDF: 19 A4 text pages + 16 A3 vector drawings.
- STEP assembly, body/lid STEP, 12 STL print files, PNG previews.
- Digital validation: 0 blank PDF pages, 0 clipped text blocks, 0 raster images in the PDF, 12/12 STL watertight, CSV counts match the data model.
- Coarse AABB clearance: 0 FAIL, 3 MARGINAL, 4 REVIEW, 9 exempt.

## 3. What is not done

- Socket can/flange/depth measurement.
- Relay, PZEM, BLX-A, gland, gasket, PCB thickness measurements.
- Material/flame/thermal/IP/impact testing.
- PE continuity/fault current and hipot/leakage.
- Physical print and fit trial.
- Mains safety review.

## 4. Engineer next actions

1. Measure the samples and fill `MEASUREMENT_REQUEST.md`.
2. Update `parameters.yaml` / `components.py`.
3. Regenerate the package (commands in `03_CADQUERY_SOURCE/README.md`).
4. Print the socket coupon; test fit.
5. Print the body/lid/parts; perform the dimensional inspection.
6. Assemble mechanically per `ENGINEER_ASSEMBLY_INSTRUCTIONS.md`.
7. Competent-person review: PE, creepage/clearance, hipot/leakage, thermal, material/flame.
8. Reissue the document with measured values and a new revision.

## 5. File locations

- Main PDF: `07_PDF_GUIDE/SMART_PLUG_MECHANICAL_ASSEMBLY_AND_PLACEMENT_GUIDE.pdf`
- Drawings: `05_TECHNICAL_DRAWINGS/` (16 PDF/SVG/PNG triplets)
- Coordinates: `06_COORDINATE_TABLES/` and the root CSV files
- CAD: `04_ASSEMBLY_CAD/` and `03_CADQUERY_SOURCE/`
- Print files: `09_3D_PRINTING/`
- Validation: `10_VALIDATION_REPORTS/`

## 6. Safety

This handoff is for mechanical fit work only. Do not energize 230 VAC, do not
assemble for mains use, and do not release for fabrication. The printed
enclosure is not a certified electrical enclosure.

