# PRINT ORDER — SMART-PLUG-V2 enclosure (MECH_R2 minimal)

**For:** 3D printing service  
**Part set:** 5 enclosure parts + 1 socket test coupon  
**Units:** millimetres (STL is already in mm; do NOT scale)  
**Status:** mechanical prototype only — **NOT FOR 230 VAC USE**

> This is a plastic prototype. It is not a certified electrical enclosure.
> Do not install mains wiring or energize 230 VAC. The print shop is only
> responsible for printing the plastic parts to the dimensions in the STL.

## 1. Files and quantities

| # | File | Qty | Orientation | Supports |
|---|---|---:|---|---|
| 0 | `00_TEST_FIRST_socket_coupon.stl` | 1 | Flat, 70 x 70 face on bed | None |
| 1 | `01_body_bottom.stl` | 1 | Open top up (Z+ up) | Tree supports for socket bore and back-wall gland |
| 2 | `02_body_top.stl` | 1 | Top face up (Z+ up) | None; keep counterbores clean |
| 3 | `03_relay_shelf.stl` | 1 | Flat plate on bed, tab up | None; small rib overhangs are acceptable |
| 4 | `04_button_plunger.stl` | 1 | Vertical, foot/cap on bed | None; use a brim if the 6 mm shaft is tall |
| 5 | `05_devkit_key.stl` | 1 | Flat, plate on bed | None; 2 mm arm overhang |

**Print the test coupon first.** Try the actual DV DSMS-2P-16A socket can through
the 46.0 mm bore. If it does not pass, stop and report the measured can diameter.
Do not force it; do not ream the body before confirming the coupon.

## 2. Material and print settings

| Setting | Value |
|---|---|
| Material | ABS/ASA/PC-FR preferred (flame-retardant grade if available) |
| Acceptable for mechanical fit only | PETG |
| Not recommended | PLA (low heat deflection; not for mains-adjacent use) |
| Nozzle | 0.4 mm |
| Layer height | 0.20 mm |
| Walls/perimeters | 4–6 (at least 1.6 mm; body wall is 2.5 mm) |
| Infill | 30–40% |
| Bed | 300 x 300 mm or larger (body is 220 x 120 mm) |
| Supports | Tree/organic only where listed |
| Post-processing | Remove supports, deburr holes, do not drill vent holes |

**Tolerance target:** ±0.20 mm on holes. The socket bore is 46.0 mm; if the
printed coupon is tight, report it. Do not enlarge the body bore beyond 46.2 mm
without consulting the customer.

## 3. Part notes

### 00 — Socket test coupon (print first)
- 70 x 70 x 8 mm plate.
- 46.0 mm through-bore, 50 x 50 x 0.8 mm flange recess, 4 x 3.3 mm M4 pilots at 38 x 38.
- One 4.2 x 5.5 mm M3 insert test hole and one 2.5 x 5.5 mm M3 pilot.
- Purpose: confirm the actual socket can passes and the M4 fixing pattern fits.
- If the can does not pass, stop; the body may need a different socket interface.

### 01 — Body bottom
- 220 x 120 x 60 mm, wall 2.5 mm, corner R4.
- Open top must face up.
- Supports: socket bore (right wall, 46.0 mm), M16 gland boss (back wall), and the
  relay-shelf tab/boss area if your slicer needs it.
- No USB opening in this minimal variant; the front wall is closed.
- Keep the four lid bosses and four carrier bosses clean; insert holes are 4.2 mm.

### 02 — Body top / lid
- 220 x 120 x 10 mm.
- Top face up; the underside has a 10 mm gasket ring and a button guide boss.
- No RGB port in this minimal variant.
- Counterbores for M3 lid screws: 6.5 mm x 1.8 mm; keep them clean.

### 03 — Relay shelf
- 56 x 60.5 mm plate, 3 mm thick; front-wall tab 30 x 2 x 16 mm.
- Print flat with the tab up.
- Four 3 x 8 mm cable-tie slots; two 3.2 mm screw holes.
- A 10.5 mm relief for the rear-right lid boss; do not fill it.

### 04 — Button plunger
- 56.9 mm overall: 8 x 3 mm foot, 6 mm shaft, 11.8 x 2.5 mm stem, 14 x 2 mm cap.
- Print vertically; use a brim if needed. The 6 mm shaft must be smooth.
- Do not scale; it must fit the 6.4 mm lid guide.

### 05 — DevKit key
- 2 mm plate, 63 mm wide, 18.5 mm tall; arm 2 x 63 x 3 mm.
- Print flat; the 2 mm arm overhang is acceptable.
- Two 3.2 mm screw holes.

## 4. What is NOT in this folder

These are intentionally not printed in the minimal variant:

- **Gasket** — cut from 1 mm silicone sheet (218 x 118 / 212 x 112, 3 mm wide).
- **PZEM bracket** — direct-mount to the 4 bottom bosses with 2 mm insulating spacers.
- **PSU bracket** — direct-mount to the 3 bottom bosses with 2 mm insulating spacers.
- **USB cover** — USB opening is removed; access USB by opening the lid.
- **RGB light pipe** — RGB port is removed.
- **M3 carrier spacers** — use 1 mm M3 washers.

Do not add these parts unless the customer asks for the full 11-part variant.

`REFERENCE/` contains the assembly STEP and verification JSON for the customer/engineer. It is **not** a print file; do not slice it.

## 5. Packaging

- Label each part with its number and name.
- Keep the coupon with the set.
- Ship flat; protect the lid and body faces.
- Do not install heat-set inserts unless separately agreed; the holes are 4.2 mm.
- Include the print log/material batch if available.

## 6. Safety notice

This is a **mechanical prototype**. It is not a certified electrical enclosure.
Do not use it for 230 VAC, mains wiring, or a finished appliance. The customer
is responsible for engineering review, material verification, PE continuity,
hipot/leakage, thermal, IP, and all safety testing before any mains use.
