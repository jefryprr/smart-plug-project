# DIMENSION BASIS — final print set (MECH_R2)

This file records why the enclosure dimensions were chosen. It is a research
summary, not a safety certificate. The printed part is a mechanical prototype.

## 1. Final print set

5 enclosure parts + 1 test coupon:

1. `01_body_bottom.stl` — 220 x 120 x 60 mm
2. `02_body_top.stl` — 220 x 120 x 10 mm
3. `03_relay_shelf.stl` — 56 x 60.5 x 3 mm L-bracket
4. `04_button_plunger.stl` — 56.9 mm
5. `05_devkit_key.stl` — left-wall key
6. `00_TEST_FIRST_socket_coupon.stl` — 70 x 70 x 8 mm

## 2. Critical dimensions and sources

### DV DSMS-2P-16A socket
- Cart: Bintang Sukses Listrik, item 40609914166.
- Vendor datasheet: https://dv-electric.id/wp-content/uploads/2023/10/SCHUKO-SURFACE-MOUNTING-SOCKET-IP44-16A-DSMS-2P-16A.pdf
  - 16 A, 200–250 V, IP44, ABS, 80 g net.
  - No dimension drawing in the PDF; the product photo shows a round can on a
    square flange.
- User-confirmed: flange 50 x 50 mm, fixing 38 x 38 mm, nominal cutout 45.6 mm.
- Enclosure model: round can 45.4 mm diameter x 45 mm deep; printed bore 46.0 mm
  (45.6 nominal + 0.2 mm radial FDM clearance); flange land 50 x 50; four M4
  bosses at 38 x 38.
- Depth is an estimate from the 80 g ABS weight and the product photo (40–45 mm).
- Confidence: shape HIGH; fixing MEDIUM (user-confirmed); depth MEDIUM.
- Risk: if the actual can is >45.6 mm, the 46.0 mm bore is tight. The
  `00_TEST_FIRST_socket_coupon.stl` must be printed first. If the can does not
  pass, stop; do not force or ream the body.

### HW-383 2-channel relay
- Cart: EasyWare Electronics, item 6712855562.
- Generic 2-channel module datasheet: 50.5 x 38.5 x 18.5 mm, 3.1 mm holes.
- Enclosure model: 50 x 41 x 18.5 mm envelope including terminal block.
- Retention: four 3 x 8 mm cable-tie slots; no dependency on module hole spacing.
- Confidence: MEDIUM; measure the sample.

### PZEM-004T V4
- Cart: CNC Store Bandung, item 41901420529.
- Generic V4: 74 x 31 x 18 mm; mounting holes ~65 x 23 mm.
- Enclosure model: body 31 x 74 x 18; bottom bosses at 23 x 65 mm.
- Confidence: MEDIUM; verify the batch and hole spacing.

### HLK-5M05
- Cart: Tokorytech, item 42560600997.
- Hi-Link datasheet: 38 x 23 x 18 mm, 5 V/1 A, 5 W.
- Enclosure model: 38 x 23 x 18 at PSU board (29, 21.5); 30 mm PSU envelope is
  conservative.
- Confidence: HIGH.

### ESP32-S3-DevKitC-1 v1.1
- Cart: Gery Super Shop, item 53807075175 (N16R8, dual USB-C, unsoldered headers).
- Espressif DXF: https://dl.espressif.com/dl/schematics/esp_idf/DXF_ESP32-S3-DevKitC-1_V1.1_20220429.dxf
  - Board 25.4 x 62.7 mm; header rows at X=1.27/24.13 (22.86 mm); 22 pins at 2.54 mm.
  - USB at one end; RGB LED D6 at about (7.11, 29.07) mm from the board origin.
- Enclosure model: 25.4 x 62.7 board; carrier sockets at 22.86 mm; key at the
  antenna end.
- Confidence: HIGH for the board/rows; MEDIUM for the third-party board's
  component heights.

### Tactile switch and button
- Cart: 6 x 6 x 5 mm 4-pin tactile switches; 15 mm cap purchased but not used.
- Enclosure model: switch top ~14.6 mm; lid top 70 mm; printed plunger 56.9 mm.
- Plunger: 8 x 3 mm foot, 6 mm shaft, 11.8 x 2.5 mm stem, 14 x 2 mm cap.
- Confidence: HIGH for the gap; MEDIUM for the actuator height.

### BLX-A fuse holder
- Cart: MEMORY Electronic Parts, BLX-A 5 x 20.
- KiCad footprint: body 22 x 9.5 mm, pins at 21.5 mm; height worst-case 18 mm.
- Board placement: F1 at board (43.5, 63), rotated 90; body between pads.
- Enclosure: PSU board shifted to origin (44, -55); F1 body y = -13.75..8.25;
  socket can y_min = 11.8; clearance ~3.55 mm.
- Confidence: MEDIUM; measure the holder height/cover swing.

### KF301-2P terminal
- Cart: CNC Store Bandung, KF301-2P.
- Body 10.86 x 9 x 13 mm; 5.08 mm pitch; 15 A/300 V.
- Confidence: MEDIUM; rating review separate.

### M16 cable gland
- Cart: KSS AG-16 M16 IP68, 5–10 mm cable.
- Cutout 16.3 mm; boss 22 mm; wall 2.5 mm.
- Confidence: MEDIUM; measure thread/nut.

### PE stud
- Through-floor M4 metal path, not a blind plastic hole.
- Boss 12 mm OD x 6 mm; 4.3 mm through-hole; 9 x 2.5 mm counterbore from below.
- Stack: boss 6 + ring 1 + star 0.5 + nut 3.2 = 10.7 mm.
- **M4 x 12 preferred** (leaves ~1.3 mm). M4 x 16 leaves ~5.3 mm (too long).
- Confidence: HIGH for the stack; PE continuity/fault current still untested.

### Screw stacks
| Joint | Stack (mm) | Screw | Result |
|---|---:|---|---|
| Carrier | 1.0 spacer + 1.6 PCB + 5.0 insert = 7.6 | M3 x 8 | 0.4 mm spare |
| PZEM direct | 2.0 spacer + 1.6 PCB + 5.5 pilot = 9.1 | M3 x 8 | engages ~4.4 mm |
| PSU direct | 2.0 spacer + 1.6 PCB + 5.5 pilot = 9.1 | M3 x 8 | engages ~4.4 mm |
| Relay shelf | 2.0 tab + 5.5 pilot = 7.5 | M3 x 8 | 0.5 mm spare |
| DevKit key | 2.0 plate + 5.5 pilot = 7.5 | M3 x 8 | 0.5 mm spare |
| Lid | 10.0 lid + 5.0 insert = 15.0 | M3 x 16 | 1.0 mm spare |
| Socket | 5.0 flange + 2.5 wall + 2.0 clearance + 6.5 engagement = 16.0 | M4 x 16 | nominal |
| PE | 6.0 boss + 1.0 ring + 0.5 star + 3.2 nut = 10.7 | M4 x 12 | 1.3 mm spare |

M3 x 10 is preferred for PZEM/PSU direct mount if available; the cart has M3 x 8.

## 3. PCB/placement audit

The final enclosure was checked against the actual KiCad footprints, not just
the JSON:

- Carrier holes: (-101.5,-31.5), (-101.5,31.5), (-8.5,-31.5), (-8.5,31.5).
- PSU holes: (47,-52), (60,-13), (91,-52).
- Button: (-62,28).
- PSU right edge 94.0 vs rear-right lid-boss left edge 96.0 = 2.0 mm.
- F1 body y max 8.25 vs socket can y_min 11.8 = 3.55 mm.
- All JSON footprint positions match the KiCad PCB within 0.05 mm.
- The PSU board is shifted to origin (44,-55) and PZEM to x=20; the PCB hole
  patterns are unchanged. This clears the rear-right lid boss at (100,-50).

Audit file: `hardware/mechanical/PLACEMENT_AUDIT.json`.

## 4. Remaining unverified

- Actual socket can diameter/depth and flange thickness.
- Relay module height/terminal position.
- BLX-A holder height and cover swing.
- PZEM batch and hole spacing.
- Gland thread length/nut clearance.
- Gasket compression/leak.
- PSU board flex and creepage when direct-mounted on 2 mm spacers.
- Thermal, IP, PE continuity/fault current, hipot/leakage, flammability.
- Certification/regulatory compliance.

## 5. Safety

This is a mechanical prototype. It is not a certified electrical enclosure.
Do not use it for 230 VAC until a competent engineer and lab approve the
complete assembly and all safety tests.
