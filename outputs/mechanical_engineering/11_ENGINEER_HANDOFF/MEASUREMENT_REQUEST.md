# Measurement Request — Mechanical Fit

**For:** engineer with the purchased samples and a calibrated caliper  
**Purpose:** close the BLOCKED/UNVERIFIED dimensions before the final print  
**Status:** PROVISIONAL — MEASUREMENT REQUIRED

## 1. Tools

- Digital caliper 0–150 mm, resolution 0.01 mm.
- Steel rule 300 mm.
- Small square.
- Scale or balance for the socket weight (optional cross-check).
- Camera/phone for photos of the module markings and connector side.

## 2. Measurements

Record actual values in the “Actual” column. Attach a photo for each module.

| ID | Item | Measurement | Target / current model | Actual | Status |
|---|---|---|---|---|---|
| M-01 | DV socket | Can outer diameter | 45.4 mm (max 45.6) |  |  |
| M-02 | DV socket | Can depth from flange face | 45.0 mm estimate |  |  |
| M-03 | DV socket | Flange length × width | 50 × 50 mm |  |  |
| M-04 | DV socket | Flange thickness | 5.0 mm estimate |  |  |
| M-05 | DV socket | Fixing hole spacing | 38 × 38 mm |  |  |
| M-06 | Relay module | Body length × width | 50 × 41 mm |  |  |
| M-07 | Relay module | Height including terminals | 18.5 mm |  |  |
| M-08 | Relay module | Terminal block height/position | not modelled |  |  |
| M-09 | PZEM V4 | PCB length × width × height | 74 × 31 × 18 mm |  |  |
| M-10 | PZEM V4 | Mounting hole spacing | ~65 × 23 mm |  |  |
| M-11 | BLX-A holder | Body height | 18 mm worst case |  |  |
| M-12 | BLX-A holder | Fuse cover swing envelope | not modelled |  |  |
| M-13 | M16 gland | Thread diameter/length | 16.3 mm |  |  |
| M-14 | M16 gland | Nut across-flats/height | not modelled |  |  |
| M-15 | Cable | Outer diameter | 5–10 mm |  |  |
| M-16 | Gasket sheet | Thickness | 1.0 mm |  |  |
| M-17 | Carrier PCB | Thickness | 1.6 mm |  |  |
| M-18 | Carrier PCB | Hole pattern | 93 × 63 mm |  |  |
| M-19 | PSU board | Thickness/height of tallest part | 1.6 mm / 30 mm lump |  |  |
| M-20 | DevKit | Board thickness/component height | 1.6 mm / 5 mm estimate |  |  |
| M-21 | Tactile switch | Actuator top Z when mounted | ~15.1 mm |  |  |
| M-22 | Socket | Can-to-rear-wall clearance in body | 0.3 mm nominal |  |  |
| M-23 | Relay shelf | Shelf-to-socket clearance | 0.55–0.8 mm |  |  |
| M-24 | PSU | Tallest component vs shelf z=34 | overlap unverified |  |  |

## 3. Specific checks

1. **Socket coupon first.** Print `09_3D_PRINTING/socket_test_coupon.stl` and test the socket can, flange, 38 × 38 M4 pattern, one M3 insert, and one M3 pilot.
2. **Rear-wall clearance.** With the socket seated, measure from the can back face to the internal rear wall. Target ≥0.5 mm; the current model has 0.3 mm.
3. **Relay shelf/socket.** Measure from the shelf edge to the socket can. Target ≥1.0 mm; the current model has 0.55–0.8 mm.
4. **PSU tall parts.** Measure the tallest PSU component. It must be below the relay shelf underside (Z=34) or the shelf must move.
5. **Button.** Measure the tactile switch actuator top. The plunger bottom is at Z=15.1; adjust the plunger length if needed.
6. **Gasket.** Measure the silicone sheet thickness; the groove is 3.2 × 0.6 mm and the target compression is 0.4 mm.

## 4. After measuring

1. Update `hardware/mechanical/parameters.yaml` and `hardware/mechanical/source/components.py`.
2. Re-run `outputs/mechanical_engineering/03_CADQUERY_SOURCE/mechanical_data.py`.
3. Re-run `build_drawings.py`, `build_pdf.py`, and `validate_package.py`.
4. Update the status of the affected rows in this file to `MEASURED`.
5. Re-issue the PDF with a new revision. Do not overwrite this revision’s history.

## 5. Stop conditions

Do not print the final body if:

- The socket can is >45.6 mm or deeper than 45 mm without revising the body.
- The relay is taller than 18.5 mm or the shelf/socket clearance is <0.5 mm.
- The PSU tall part hits the shelf.
- The M16 gland thread/nut does not fit the 22 × 4 boss.
- The gasket does not compress evenly.

**Do not energize 230 VAC.** These measurements close mechanical fit only; they do not close electrical safety.
