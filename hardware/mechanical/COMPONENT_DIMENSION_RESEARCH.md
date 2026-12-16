# Component Dimension Research — Enclosure MECH_R2

**Date:** 2026-11-27  
**Purpose:** establish the enclosure dimensions from the actual Shopee cart and the routed PCBs, not from arbitrary assumptions.  
**Status:** research + engineering estimate; every purchased part still needs a physical measurement before the final print.

## 1. Method

1. Read the final cart/audit files in `reports/shopee/` (`FINAL_CART_REPORT.md`, `CART_AUDIT_2026-11-26.md`, `cart_checkout_ready.txt`).
2. Read the routed PCB data: `hardware/psu/placement.json`, `hardware/psu/netlist.csv`, `hardware/carrier/placement.json`, `hardware/kicad/*.kicad_pcb`.
3. Read vendor datasheets/DXFs where available; otherwise use the product photo plus weight/volume estimates.
4. Mark every value `VERIFIED`, `DATASHEET`, `ESTIMATE`, or `UNVERIFIED`.
5. Where a dimension controls a fit, add clearance and a test-coupon step instead of claiming a fit.

## 2. Critical components

### 2.1 DV DSMS-2P-16A Schuko surface socket

- Cart: Bintang Sukses Listrik, item 40609914166, Rp45.999.
- Vendor datasheet: <https://dv-electric.id/wp-content/uploads/2023/10/SCHUKO-SURFACE-MOUNTING-SOCKET-IP44-16A-DSMS-2P-16A.pdf>
  - 16 A, 200–250 V, IP44, ABS, 80 g net.
  - The datasheet has **no dimension drawing**.
- Vendor product page photo: <https://www.dv-electric.id/en/product/schuko-surface-mounting-socket-ip44-16a-dsms-2p-16a/>
  - Clearly shows a **round can** behind a **square flange**, not a square body.
- User-confirmed values: flange 50×50 mm, fixing 38×38 mm, nominal cutout 45.6 mm.
- Depth estimate: 80 g ABS (≈1.05 g/cm³) ≈ 76 cm³. A Ø45×40 mm can (63.6 cm³) + 50×50×5 mm flange (12.5 cm³) = 76.1 cm³. This supports a **40–45 mm can depth**.
- Model values:
  - can envelope **45.4 mm dia × 45 mm deep** (conservative),
  - printed cutout **46.0 mm** (45.6 nominal + 0.2 mm radial FDM clearance),
  - flange land 50×50, fixing 38×38, boss depth 12 mm, M4 pilot 3.3 mm.
- Confidence: **shape HIGH** (photo), **fixing MEDIUM** (user-confirmed), **depth MEDIUM** (weight/photo estimate).
- Action: print a **socket test coupon** (46.0 hole + 50×50 land + 38×38 bosses) and measure the received socket before the final body. If the can is >45.6 mm, revise the cutout and the socket y position.

### 2.2 HW-383 2-channel relay module

- Cart: EasyWare Electronics, item 6712855562, Rp18.000.
- Vendor listing: 2-channel 5 V, optocoupler, 10 A/250 VAC, low-level trigger.
- Generic datasheet: 50.5 × 38.5 × 18.5 mm, 3.1 mm mounting holes (SunFounder 2-channel module).
- The cart variant may be 50 × 41 mm including the terminal block; the model uses **50 × 41 × 18.5 mm** as a conservative envelope.
- The module mounting-hole spacing is **not** used: the L-shelf has four 3×8 mm cable-tie slots, so an unknown hole pattern is not a blocker.
- Confidence: **MEDIUM**; measure the sample.

### 2.3 PZEM-004T V4 (100 A close CT)

- Cart: CNC Store Bandung, item 41901420529, Rp133.000.
- Generic V4 dimensions: **74 × 31 × 18 mm**; mounting holes ~**65 × 23 mm**, 3.0–3.2 mm.
- Model: body 31×74×18; bracket 37×80×2 with 4× M3 at 65×23.
- Confidence: **MEDIUM**; verify the batch and hole spacing.

### 2.4 HLK-5M05

- Cart: Tokorytech, item 42560600997, Rp40.000.
- Hi-Link datasheet: **38 × 23 × 18 mm**, 5 V/1 A, 5 W.
- PSU board placement: board (29, 21.5) → enclosure (85, −33.5); body fits inside the 50×65 PSU board.
- Model uses a conservative 30 mm PSU component envelope; the relay shelf bottom is z=34.
- Confidence: **HIGH** (datasheet).

### 2.5 ESP32-S3-DevKitC-1 v1.1

- Cart: Gery Super Shop, item 53807075175, Rp110.000; variant “Tanpa Port Antena, Belum Disolder” (N16R8, dual USB-C).
- Espressif DXF: <https://dl.espressif.com/dl/schematics/esp_idf/DXF_ESP32-S3-DevKitC-1_V1.1_20220429.dxf>
  - Board outline **25.4 × 62.7 mm**.
  - Header rows at X=1.27 and X=24.13 → **22.86 mm** row spacing; 22 pins at 2.54 mm.
  - USB ports at the Y≈6.4 mm end; antenna at the opposite end.
  - RGB LED D6 at approximately **(7.11, 29.07) mm** from the board origin.
- Carrier mapping: DevKit origin is rotated 90°; RGB maps to enclosure **(x=−61.4, y=−19.2)**.
  - The old left-wall window at (−110, −13.57) could not see this LED.
- Confidence: **HIGH** (official DXF) for board/rows/LED; **MEDIUM** for the third-party board's exact component height.

### 2.6 Tactile switch and button

- Cart: IDOLA 6×6×5 4-pin (10 pcs) + nn_digital 6×6×5 (2 pcs) + otomata 6×6×15 mm cap.
- Switch body 6×6×5 mm; actuator top ≈ z=15.1 when mounted on the carrier (PCB top z=9.6).
- Lid top z=70; old 15 mm cap reaches only z≈29.6 → **45 mm gap**.
- Fix: printed plunger 56.9 mm (foot 8×3 at z=15.1, shaft 6 mm, stem 11.8×2.5, cap 14×2) + lid guide boss 16/6.4 mm.
- Confidence: **HIGH** for the gap; **MEDIUM** for the actuator height (measure).

### 2.7 Fuse holder BLX-A

- Cart: MEMORY Electronic Parts, item 5x20 BLX-A, Rp540.
- KiCad footprint: body **22 × 9.5 mm**, 2 pins at 21.5 mm; height worst-case 18 mm above the board (cover swing).
- Board placement: F1 at board (43.5, 63), rotated 90°.
  - Pads: (43.5, 63) and (43.5, 41.5).
  - Body is **between the pads**: board y=41.25..63.25 → enclosure y=−13.75..8.25.
  - The socket can starts at enclosure y=11.8 → **~3.55 mm clearance**. The earlier “415 mm³ collision” was caused by using the wrong footprint origin.
- The fuse holder sits under the relay shelf; remove the shelf for fuse service. The cover swing is not modeled.
- Confidence: **MEDIUM**; measure the actual holder height and cover swing.

### 2.8 KF301-2P terminal

- Cart: CNC Store Bandung, KF301-2P, Rp700.
- Body **10.86 × 9 × 13 mm**, pitch 5.08 mm, 15 A/300 V.
- PSU placement TB1/TB2 at board (29, 62)/(29, 4) → enclosure (85, 7)/(85, −51).
- Confidence: **MEDIUM**; rating review is separate (`PROVISIONAL`).

### 2.9 M16 cable gland

- Cart: KSS AG-16 M16 IP68, 5–10 mm cable (Nusantara Electrical) + a spare M16 gland.
- Cutout **16.3 mm**, boss 22 mm, wall 2.5 mm.
- Confidence: **MEDIUM**; measure thread length and nut clearance.

### 2.10 Grommet and barrier

- Cart: 10 mm rubber grommet ×2.
- Barrier holes 10 mm at (y=−20, z=20) and (y=15, z=20); barrier 2 mm thick.
- Confidence: **MEDIUM**; the grommet groove must match the 2 mm barrier.

### 2.11 Heat-set inserts and screws

- Inserts: M3×5, OD 4.2 mm (cart 10 pcs).
- M3×8, M3×16, M4×16, M4×12, M4 nut/spring/flat, M4 ring terminal (cart).
- Carrier stack: PCB 1.6 + insert 5 = 6.6 mm; M3×8 is 1.4 mm too long → **printed 1.0 mm spacer** under each carrier screw.
- USB cover stack: plate 3 + insert 5 = 8.0 mm; M3×8 fits with a 1 mm counterbore (7.0 mm stack).
- Lid stack: 10 + insert 5 = 15 mm; M3×16 fits.
- PE stack: boss 6 + ring 1 + star 0.5 + nut 3.2 = 10.7 mm; M4×12 leaves ~1.3 mm protrusion. M4×16 would leave ~5.3 mm (too long).
- Confidence: **HIGH** (cart dimensions); insert installation is `PROVISIONAL`.

## 3. Errors found and corrected

1. **Relay shelf**: screw tunnels had no head access; plate clashed with right-wall bosses; relay top at z=61 hit the lid ring; shelf hit the rear-right lid boss.
2. **USB cover**: 30×20 opening left no wall for screws; boss axis vertical vs cover holes horizontal; lip overlapped the boss by 845.5 mm³; lip direction was outward.
3. **Gasket**: 216×116 frame touched the 2.5 mm rim by only ~0.5 mm; no groove; lid ring pinched it.
4. **PE stud**: 4.3 mm blind hole in a plastic boss; no metal path.
5. **DevKit key**: holes 2.5 mm off the carrier inserts; arm covered the screw heads.
6. **Socket**: modeled as a 40×40 square body; actual part is a round can; square cutout would remove the 38×38 fixing bosses.
7. **RGB**: left-wall window was 46 mm away from the actual LED; could never work.
8. **Button**: 15 mm cap could not reach a switch 45 mm below the lid.
9. **Carrier screws**: M3×8 bottomed in the 5 mm inserts.
10. **Fuse holder**: initial collision was a footprint-origin error; corrected by reading the BLX-A body between its pads. No PSU change is required.

## 4. Values that remain UNVERIFIED

- Socket can diameter/depth and flange thickness.
- Relay module body height and terminal-block position.
- PZEM V4 batch and hole spacing.
- BLX-A holder height/cover swing.
- KF301 body/rating.
- M16 gland thread/nut dimensions.
- Grommet groove for a 2 mm barrier.
- Gasket compression/leak.
- Material flame rating, thermal/impact/IP.
- Creepage/clearance, PE continuity/fault current, hipot/leakage.

**No value in this document is a safety certification. Measure the purchased samples before the final print and before any mains work.**
