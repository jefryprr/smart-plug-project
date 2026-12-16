# Drawing Validation Report

All drawings are A3 landscape, one sheet each. PDF/SVG/PNG generated from the same parametric data model.

| Drawing | PDF pages | Page size (pt) | PDF bytes | SVG bytes | PNG bytes | Files |
|---|---:|---|---:|---:|---:|---|
| GA-001_GENERAL_ASSEMBLY | 1 | [1190.55, 841.89] | 42777 | 260726 | 344516 | PASS |
| TV-002_TOP_VIEW | 1 | [1190.55, 841.89] | 38045 | 128779 | 317743 | PASS |
| BV-003_BOTTOM_VIEW | 1 | [1190.55, 841.89] | 45705 | 184945 | 416553 | PASS |
| FV-004_FRONT_VIEW | 1 | [1190.55, 841.89] | 34671 | 109905 | 203071 | PASS |
| RS-005_REAR_VIEW | 1 | [1190.55, 841.89] | 34445 | 107341 | 229583 | PASS |
| LS-006_LEFT_SIDE | 1 | [1190.55, 841.89] | 34715 | 115825 | 240340 | PASS |
| RS-007_RIGHT_SIDE | 1 | [1190.55, 841.89] | 35824 | 115605 | 270701 | PASS |
| SA-008_SECTION_AA | 1 | [1190.55, 841.89] | 35672 | 122422 | 229105 | PASS |
| SB-009_SECTION_BB | 1 | [1190.55, 841.89] | 36193 | 121035 | 329139 | PASS |
| EX-010_EXPLODED | 1 | [1190.55, 841.89] | 121733 | 1478438 | 629583 | PASS |
| PM-011_PCB_MOUNTING | 1 | [1190.55, 841.89] | 38104 | 146730 | 273776 | PASS |
| OD-012_OLED_DEFERRED | 1 | [1190.55, 841.89] | 39234 | 180442 | 273356 | PASS |
| CE-013_CABLE_ENTRY | 1 | [1190.55, 841.89] | 34526 | 112511 | 211376 | PASS |
| FL-014_FASTENERS | 1 | [1190.55, 841.89] | 43317 | 207789 | 406285 | PASS |
| CM-015_CLEARANCE | 1 | [1190.55, 841.89] | 41390 | 142417 | 360882 | PASS |
| CS-016_COORDINATE_MASTER | 1 | [1190.55, 841.89] | 47785 | 370613 | 487770 | PASS |

## Checks

- 16/16 drawing PDF/SVG/PNG triplets exist.
- 16/16 drawing PDFs are one page.
- 16/16 drawing PDFs are A3 landscape (1190.55 x 841.89 pt).
- The drawings use the same global coordinate model as the CSV tables.
- Title-block scale values are computed by `Sheet.fit()` from the actual fit scale, so they match the plotted geometry; do not scale dimensions from the page.
- GA-001 is a CAD projection of the solid external envelope with socket flange and M16 gland; internal modules are shown in EX-010/SA-008, not through the closed lid.
- OD-012 is a **scope-control sheet** for the deferred OLED, not a mounting drawing. No OLED geometry is invented.

## Limitations

- The drawings are parametric/CAD-envelope drawings, not certified production drawings.
- Socket, relay, PZEM, BLX-A, gland, and gasket dimensions remain ESTIMATED/UNVERIFIED until measured.
- The AABB clearance map is not an electrical clearance/creepage calculation.
