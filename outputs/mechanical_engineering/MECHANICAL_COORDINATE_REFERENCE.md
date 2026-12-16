# Mechanical Coordinate Reference

**Design revision:** REV_D_CORE_ONLY  
**Mechanical revision:** MECH_R2_2026-11-27  
**Status:** PROVISIONAL — MEASUREMENT REQUIRED

## 1. Global coordinate system

- Unit: millimetre (mm).
- Origin `(0,0,0)`: left-bottom-front outer corner of the enclosure, viewed from the front.
- X: left to right, 0..220.
- Y: front to rear, 0..120.
- Z: bottom to top, 0..70.
- Right-handed Cartesian system.

Datums:

- **A:** bottom outer plane, Z = 0.
- **B:** left outer plane, X = 0.
- **C:** front outer plane, Y = 0.

## 2. CAD-to-global transform

The CadQuery source is centred:

- `x_cad` in `[-110, +110]`
- `y_cad` in `[-60, +60]`
- `z_cad` in `[0, 70]`

Transform:

```
X_global = x_cad + 110
Y_global = y_cad + 60
Z_global = z_cad
```

The STEP/STL files in `04_ASSEMBLY_CAD/` and `09_3D_PRINTING/` are in the **CadQuery centred frame**. Apply the transform before comparing them with the global coordinate tables.

## 3. Key global coordinates

| Item | X | Y | Z | Note |
|---|---:|---:|---:|---|
| Enclosure outer | 0..220 | 0..120 | 0..70 | 220 x 120 x 70 |
| Carrier PCB centre | 55.0 | 60.0 | 8.8 | 100 x 70 x 1.6 |
| Carrier hole 1 | 8.5 | 28.5 | 2.5 | M3 insert |
| Carrier hole 2 | 101.5 | 28.5 | 2.5 | M3 insert |
| Carrier hole 3 | 8.5 | 91.5 | 2.5 | M3 insert |
| Carrier hole 4 | 101.5 | 91.5 | 2.5 | M3 insert |
| ESP32-S3 centre | 41.7 | 46.4 | 19.8 | 62.7 x 25.4 x 5.0 |
| PZEM centre | 130.0 | 60.0 | 19.0 | 31 x 74 x 18 |
| PSU centre | 179.0 | 37.5 | 25.0 | 50 x 65 x 30 envelope |
| Relay centre | 189.0 | 50.0 | 46.25 | 50 x 41 x 18.5 |
| Socket centre | 196.25 | 94.5 | 35.0 | 45.4 can x 45 deep |
| Cable gland | 130.0 | 120.0 | 18.0 | M16, 5-10 mm |
| PE stud | 155.0 | 110.0 | 0..6 | M4 through-floor |
| Barrier | 105..107 | 10..110 | 2.5..52.5 | mechanical only |
| Button | 48.0 | 88.0 | 60..70 | 12 mm lid hole |
| RGB port | 48.6 | 40.8 | 60..70 | 6 mm hole |
| USB cover | 48..88 | -4..4 | 17..43 | 40 x 26 x 3 + lip |

## 4. Full tables

- `COMPONENT_PLACEMENT_TABLE.csv` — 21 placement entries.
- `COMPONENT_PLACEMENT_TABLE.md` — readable table.
- `MOUNTING_HOLE_COORDINATES.csv` — 32 holes/features.
- `FASTENER_SCHEDULE.csv` — 9 fastener lines.
- `06_COORDINATE_TABLES/component_placement.json` — full bounding boxes and rotations.
- `06_COORDINATE_TABLES/dimension_sources.csv` — provenance and status.
- `06_COORDINATE_TABLES/clearance_report.csv` — AABB results.

## 5. Status vocabulary

- `DESIGN_DEFINED` — parametric design value; not physically measured.
- `DATASHEET` — vendor drawing/datasheet value.
- `ESTIMATED` — approximate envelope; measure the sample.
- `UNVERIFIED` — no sufficient evidence.
- `BLOCKED` — cannot proceed without a decision/measurement/review.
- `PROVISIONAL` — usable for prototype work only.
- `PASS` — only for the defined digital check, not for physical safety.

## 6. Important limitations

- The socket, relay, PZEM, BLX-A, gland, and gasket dimensions are not all measured.
- The PSU envelope is a 30 mm lump; actual component heights are not individually modelled.
- The AABB clearance is not electrical clearance/creepage.
- The printed enclosure is not a certified electrical enclosure.
- Do not use these coordinates for mains work without measurement and engineering review.
