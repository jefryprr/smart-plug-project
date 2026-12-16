# MINIMAL PRINT VARIANT — CORE_ONLY_SHOPEE / MECH_R2

**Status:** `PROTOTYPE_ONLY` / `UNVERIFIED_DIMENSIONS` / `NOT_FOR_MAINS_USE`  
**Mechanical revision:** `MECH_R2_2026-11-27`  
**Print count:** **5 enclosure parts + 1 socket test coupon** (down from 11 in the full package)

This variant keeps the relay shelf, the local button, and the DevKit reverse-insertion key, but removes the USB service opening, the RGB port, the PZEM/PSU brackets, and the printed carrier spacers.

## 1. Files to print

| File | Qty | Notes |
|---|---:|---|
| `body_bottom_minimal.stl` | 1 | 220 × 120 × 60 mm; **no USB opening / no USB-cover bosses** |
| `body_top_minimal.stl` | 1 | 220 × 120 × 10 mm; **no RGB port**; button guide remains |
| `relay_shelf.stl` | 1 | 56 × 60.5 L-bracket, front wall, 2× M3×8, cable-tie slots |
| `button_plunger.stl` | 1 | 56.9 mm; connects lid button to the tactile switch |
| `devkit_key.stl` | 1 | left-wall reverse-insertion key |
| `socket_test_coupon.stl` | 1 | 70 x 70 x 8 mm; **print this first**; tests 46.0 mm socket bore, 50 x 50 land, 38 x 38 M4, M3 insert/pilot |

**Print the coupon first.** If the actual socket can does not pass the 46.0 mm bore, stop and report the measured can diameter; do not force it or ream the body.

Optional / viewer only:
- `assembly_minimal.step` — CAD assembly, not a print file.

## 2. What is NOT printed

| Part | Replacement | Consequence |
|---|---|---|
| `gasket.stl` | Cut from 1 mm silicone sheet: 218×118 / 212×112, 3.0 mm wide | Same seal; leak test still required |
| `pzem_bracket.stl` | **Direct mount** to the 4 bottom bosses + **4× 2 mm insulating spacers** | Boss pattern is 23×65 mm, matching the PZEM holes; check bottom-side solder joints |
| `psu_bracket.stl` | **Direct mount** to the 3 bottom bosses + **3× 2 mm insulating spacers** | Board is supported at 3 points; flex/creepage review required for the mains board |
| `usb_cover.stl` | USB opening removed from the body | USB is accessible only by opening the lid; no USB while mains is energized |
| `rgb_light_pipe.stl` | RGB port removed from the lid | Onboard RGB is not visible from outside |
| `m3_spacer.stl` | **1 mm M3 washers** under the four carrier screws | Prevents M3×8 from bottoming in the 5 mm inserts |

## 3. Hardware for the minimal build

- **8× M3×5 heat-set inserts**: 4 lid + 4 carrier. Cart has 10 → 2 spare.
- **4× M3×16** lid screws.
- **15× M3×8**: 4 carrier + 3 PSU + 4 PZEM + 2 relay shelf + 2 DevKit key. Cart has 22 → 7 spare.
- **4× M4×16** socket screws.
- **1× M4×12** PE stud preferred. Cart has 4 × M4×12; 3 spare.
  - PE stack: boss 6 + ring 1 + star 0.5 + nut 3.2 = 10.7 mm; M4×12 leaves ~1.3 mm. M4×16 would leave ~5.3 mm (too long).
- **7× 2 mm insulating spacers** for PZEM (4) and PSU (3).
- **4× 1 mm M3 washers** for the carrier.
- **4+ cable ties** for the relay.
- Gasket: 1 mm silicone sheet.

## 4. Direct-mount details (critical)

The bottom bosses are not arbitrary:

- **Carrier:** 4 holes at board (3.5,3.5), (96.5,3.5), (3.5,66.5), (96.5,66.5) → enclosure (−101.5,−31.5), (−8.5,−31.5), (−101.5,31.5), (−8.5,31.5).
- **PZEM:** 4 bosses at (8.5,−32.5), (31.5,−32.5), (8.5,32.5), (31.5,32.5) = 23 × 65 mm, matching the PZEM 65 × 23 holes.
- **PSU:** 3 bosses at (47,−52), (91,−52), (60,−13), matching PSU H1/H3/H4 at board (3,3), (47,3), (16,42). The board is shifted left to origin (44,−55) so the rear-right lid boss at (100,−50) clears the PCB.

With a **2 mm spacer**, the PZEM/PSU PCB sits at z=10, the same height as the old bracket top. Screw stack: spacer 2 + PCB 1.6 + pilot 5.5 = 9.1 mm. An M3×8 screw is 1.1 mm shorter than the pilot bottom, so it does **not** bottom, but engagement is only ~4.4 mm. M3×10 would be better if available.

**Do not** direct-mount the PSU without checking:
- board flex when TB1/TB2 are tightened;
- creepage/clearance from bottom-side pads/traces to the plastic floor;
- that no solder joint or component on the underside contacts a boss top.

For a mains board, the printed PSU bracket is still the more conservative choice.

## 5. What is lost

- **No USB service opening:** flash/connect USB before closing the lid, or remove the 4 lid screws.
- **No RGB status indication:** use the web/API/Telegram status instead.
- **No PZEM/PSU flat mounting plate:** direct mount relies on 2 mm spacers and PCB stiffness.
- **No printed carrier spacers:** use 1 mm washers; without them, M3×8 can bottom in the insert.

## 6. Print settings

Same as the full package:

- 0.4 mm nozzle, 0.20 mm layers, 4–6 perimeters, 30–40% infill.
- Body open-top up; tree supports for the socket, back-wall gland; no USB opening to support.
- Lid top face up; button guide and counterbores.
- Relay shelf flat/tab up; button plunger vertical; key flat.
- Material target ABS/PC FR; not certified.

## 7. Verification

Run:

```powershell
.venv\Scripts\python.exe hardware\mechanical\source\enclosure.py --variant minimal
.venv\Scripts\python.exe hardware\mechanical\source\relay_shelf.py
.venv\Scripts\python.exe hardware\mechanical\verify_minimal.py
```

Expected: `BOM_FIT_CHECK_MINIMAL.json` status **PASS**, with notes on PZEM/PSU screw engagement and the PE M4×12 recommendation.

This is a **digital** check. Physical fit, socket can dimensions, relay height, BLX-A cover swing, gasket leak, thermal, IP, PE continuity, hipot, creepage, and flammability are still unverified.

**Do not use this printed enclosure for 230 VAC until a competent engineer and lab approve it.**
