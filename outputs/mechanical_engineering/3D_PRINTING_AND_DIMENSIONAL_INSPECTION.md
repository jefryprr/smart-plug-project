# 3D Printing and Dimensional Inspection

**Design:** REV_D_CORE_ONLY / MECH_R2  
**Process:** FDM prototype, 300 × 300 mm bed assumed  
**Material:** ABS/PC flame-retardant target, UL94 V-0 target — **not selected or verified**  
**Status:** PROVISIONAL — MEASUREMENT REQUIRED  
**Safety:** printed enclosure is not a certified electrical enclosure.

## 1. Files

| File | Use |
|---|---|
| `09_3D_PRINTING/body_bottom_recommended.stl` | Main body |
| `09_3D_PRINTING/body_top_recommended.stl` | Lid |
| `09_3D_PRINTING/relay_shelf.stl` | Relay L-shelf |
| `09_3D_PRINTING/button_plunger.stl` | Button plunger |
| `09_3D_PRINTING/devkit_key.stl` | DevKit reverse-insertion key |
| `09_3D_PRINTING/socket_test_coupon.stl` | **Print first** socket/insert coupon |
| `09_3D_PRINTING/usb_cover.stl` | USB service cover |
| `09_3D_PRINTING/gasket.stl` | Optional printed gasket (1 mm silicone sheet preferred) |
| `09_3D_PRINTING/rgb_light_pipe.stl` | Optional RGB light pipe |
| `09_3D_PRINTING/m3_spacer.stl` | Four carrier spacers |
| `09_3D_PRINTING/pzem_bracket.stl` | PZEM bracket |
| `09_3D_PRINTING/psu_bracket.stl` | PSU plate |

STEP equivalents are in the same folder. **The STL/STEP files are in the CadQuery centred frame.** Transform to global: `X = x_cad + 110`, `Y = y_cad + 60`, `Z = z_cad`.

## 2. Digital mesh validation

All 12 STL files were loaded with trimesh and checked:

| File | Watertight | Faces | Volume (mm³) |
|---|---:|---:|---:|
| body_bottom_recommended | PASS | 33,868 | 182,477.91 |
| body_top_recommended | PASS | 7,644 | 84,689.63 |
| button_plunger | PASS | 2,390 | 2,125.99 |
| devkit_key | PASS | 1,044 | 2,676.84 |
| gasket | PASS | 1,056 | 1,973.12 |
| m3_spacer | PASS | 1,056 | 30.76 |
| psu_bracket | PASS | 2,068 | 6,384.89 |
| pzem_bracket | PASS | 2,576 | 5,788.81 |
| relay_shelf | PASS | 1,396 | 10,670.95 |
| rgb_light_pipe | PASS | 1,508 | 1,339.60 |
| socket_test_coupon | PASS | — | — |
| usb_cover | PASS | 2,052 | 4,626.30 |

Watertight in the mesh is **not** a physical print validation.

## 3. Recommended print orientation (PROVISIONAL)

| Part | Orientation | Supports | Note |
|---|---|---|---|
| Body | Bottom on bed, Z up | Tree support for socket bore/bosses, cable boss, USB bosses | Keep the bottom flat; do not warp |
| Lid | Top face on bed or outer face up | Minimal; support button/RGB bosses if needed | Counterbores must stay round |
| Relay shelf | Plate on bed, tab up | None or minimal | Keep screw holes clear |
| Button plunger | Cap on bed, shaft up | None | 0.12 mm layer for the 6 mm shaft |
| DevKit key | Plate on bed, arm up | Minimal | Arm must stay straight |
| Socket coupon | Flat on bed | None | Print before body |
| USB cover | Plate on bed | None | Lip must fit the opening |
| Gasket | Flat on bed if printed | None | Silicone sheet preferred |

These orientations are **engineering recommendations**, not validated print settings. The actual printer, filament, nozzle, and enclosure must be qualified.

## 4. Slicing parameters that affect dimensions

- Layer height: 0.16–0.20 mm for the body; 0.12 mm for the plunger/key.
- Wall count: at least 3 perimeters; 4 for the body.
- Infill: 20–30% for the body; 100% for the plunger foot and key arm if strength is needed.
- Horizontal expansion: 0.0 mm starting point; calibrate with the socket coupon and a 20 mm test cube.
- Hole compensation: measure the coupon; do not assume a universal value.
- First layer: 0.2 mm; brim 5 mm for the body to reduce warp.
- Print speed: moderate; reduce for the socket bore and insert bosses.

## 5. Dimensional inspection after printing

Use a calibrated caliper. Record actual values.

| Check | Nominal | Tolerance / action |
|---|---|---|
| Outer length | 220.0 mm | ±0.5 mm; reject if >1.0 mm |
| Outer width | 120.0 mm | ±0.5 mm |
| Outer height | 70.0 mm | ±0.5 mm |
| Wall thickness | 2.5 mm | ≥2.2 mm; reject if <2.0 mm |
| Lid fit | 220 × 120 | No rocking; gap ≤0.3 mm |
| Lid screw pattern | 200 × 100 | ±0.3 mm |
| Carrier pattern | 93 × 63 | ±0.3 mm |
| PZEM pattern | 23 × 65 | ±0.3 mm |
| PSU pattern | 44 × 39 | ±0.3 mm |
| Socket bore | 46.0 mm | Socket must fit; if tight, ream to measured can +0.4 mm |
| Socket fixing | 38 × 38 | ±0.3 mm |
| Gland thread | 16.3 mm | Gland must thread by hand |
| Insert holes | 4.2 mm | Insert must seat; no melting |
| Carrier spacers | 1.0 mm | Four, flat |
| Button hole | 12.0 mm | Plunger moves freely |
| RGB port | 6.0 mm | Pipe fits without force |

## 6. Warping and fit checks

1. Place the body on a flat granite/glass surface. A 0.5 mm feeler gauge must not pass under the base.
2. Fit the lid without gasket. Check the gap at four corners; target ≤0.3 mm.
3. Fit the gasket and lid. The lid should compress the gasket evenly; no gap and no extrusion.
4. Fit the PCB on the four standoffs. The PCB must not rock; the USB opening must align.
5. Fit the socket coupon. If the socket can does not pass, do not force the body; revise the cutout.
6. Fit the relay shelf and relay. The relay top must be below Z=60; the shelf must not hit the socket can.

## 7. Rejection criteria

Reject and reprint if:

- The body is warped >0.5 mm at the lid land or bottom.
- The wall is <2.0 mm at any structural boss.
- A heat-set insert melts through or pulls out.
- The socket bore is oval or the flange land is not flat.
- The lid screw holes do not align within 0.3 mm.
- The PCB holes do not align within 0.3 mm.
- The relay shelf or key arm is cracked.
- The printed part smells of burning or shows layer separation.

## 8. Corrections

- Small hole error: ream with the measured drill size; do not use a hot screw to enlarge.
- Warped base: reprint with a brim and lower first-layer speed; do not heat-bend a structural body.
- Insert pull-out: increase boss wall or use a larger insert after engineering review; do not glue a mains-side insert.
- Socket tight: ream the coupon first, then the body; if the can is >45.6 mm, revise the model.
- Lid gap: check gasket thickness and land flatness; do not over-tighten screws.

## 9. Limitations

- Material flame rating, thermal performance, impact, IP, creepage, and PE fault performance are **UNVERIFIED**.
- The printed enclosure is a prototype; it is not a certified electrical enclosure.
- A successful print and fit check is not a mains safety approval.
