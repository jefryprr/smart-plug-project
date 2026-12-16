# CORE_ONLY_SHOPEE Print Package — MECH_R2

**Status:** `PROTOTYPE_ONLY` / `UNVERIFIED_DIMENSIONS` / `NOT_FOR_MAINS_USE`  
**Mechanical revision:** `MECH_R2_2026-11-27`  
**Printer:** 300 × 300 mm bed or larger  
**Material:** ABS/PC flame-retardant target (UL94 V-0 not verified)  
**Model date:** 2026-11-27

> **Need fewer prints?** The 5-print variant is in `MINIMAL_PRINT_README.md` / `export/MINIMAL_PRINT_PACKAGE.zip`. It removes the USB opening, RGB port, PZEM/PSU brackets, and printed spacers.

## Files

| File | Qty | Notes |
|---|---:|---|
| `body_bottom_recommended.stl` | 1 | 220 × 120 × 60 mm; open-top up; supports for socket, gland and USB openings |
| `body_top_recommended.stl` | 1 | 220 × 120 × 10 mm; top face up; button guide and RGB light-pipe port |
| `gasket.stl` | 1 | 218 × 118 / 212 × 112 mm, 3.0 mm wide, 1.0 mm thick; cut from 1 mm silicone sheet if preferred |
| `usb_cover.stl` | 1 | 40 × 26 × 3 mm plate + 23.6 × 13.6 × 5 mm lip; 2× M3×8 |
| `devkit_key.stl` | 1 | left-wall reverse-insertion key; 2× M3×8; arm above the antenna end |
| `button_plunger.stl` | 1 | 56.9 mm printed plunger; replaces the purchased 15 mm cap |
| `rgb_light_pipe.stl` | 1 | optional but needed for the onboard RGB; print in clear/natural PETG or translucent PLA |
| `m3_spacer.stl` | 4 | 7 mm OD × 3.2 mm ID × 1.0 mm; under the four carrier screws |
| `pzem_bracket.stl` | 1 | 37 × 80 × 2 mm, 4× M3, holes 65 × 23 |
| `psu_bracket.stl` | 1 | 50 × 65 × 2 mm, 3× M3 at board holes |
| `relay_shelf.stl` | 1 | 56 × 60.5 × 3 mm L-bracket; 2× M3×8 to the front wall; 4 cable-tie slots |

Optional: `relay_module_bracket.stl` is **not needed** when the L-shelf is used.

## What changed in MECH_R2

- **Relay shelf:** re-mounted to the **front wall** with an accessible 30 mm tab and two M3×8 screws; plate at z=34. The old right-wall screw tunnels had no screw-head access and the plate clashed with the wall bosses. The module is held with cable ties, so unknown HW-383 hole spacing is not a blocker.
- **USB cover:** the old 30×20 opening left no wall for screws and the boss axis was wrong. The new opening is 24×14, the lip axis is Y, and two M3×8 screws enter M3×5 inserts at x = −58 / −26. The plate is 40×26×3 mm.
- **Gasket:** the old 216×116 frame touched the 2.5 mm rim by only ~0.5 mm and was pinched by the lid ring. The new 3.0 mm frame sits in a 3.2 × 0.6 mm groove on a 5 mm land. Target compression 0.4 mm; leak test still required.
- **PE stud:** the blind plastic hole is replaced by a through-floor M4 metal path. M4×12 screw from below (9 × 2.5 mm recessed head), 12 mm boss, ring terminal + star/flat washer + M4 nut inside. PE is never switched or fused. Continuity/fault-current test required.
- **DevKit key:** the old holes were 2.5 mm off the carrier inserts and the screw heads were covered by the arm. The new key mounts to the **left wall** on two M3×8 screws; the arm sits above the antenna end and only blocks the USB-C bodies if the board is reversed.
- **Socket:** the DV DSMS-2P-16A is modeled as a **round 45.4 mm can**, not a square 40×40 box. The printed cutout is **46.0 mm** (45.6 nominal + 0.2 mm radial clearance); a square cutout would remove the 38×38 fixing bosses. Socket center y=34.5 clears the back wall; the boss crescents are trimmed after the bore.
- **Button:** the tactile switch is 45 mm below the lid; a 15 mm cap cannot reach it. A printed 56.9 mm plunger runs in a lid guide boss. The purchased 15 mm cap becomes a spare.
- **RGB:** the old 5 mm left-wall window could not see the onboard WS2812 (it is at x≈−61.4, y≈−19.2, near mid-board). The window is replaced by a **lid light-pipe port** at the mapped LED position.

## Print settings (starting point)

- 0.4 mm nozzle, 0.20 mm layers, 4–6 perimeters, 30–40% infill.
- Body: open-top up; tree supports for the socket, back-wall gland, and USB openings.
- Lid: top face up; counterbores and the light-pipe recess print cleanly.
- Gasket: print in flexible material, or cut from 1 mm silicone/EPDM sheet using the STL as a template.
- Button plunger: print vertically, flange or foot on the bed; no supports needed for the 6 mm shaft.
- Light pipe: print in clear/natural PETG or translucent PLA; 100% infill for light transmission.
- No vent hole is present. Do not drill unless a vent is selected and reviewed.

## Hardware mapping

- **10× M3×5 heat-set inserts** (OD 4.2 mm): 4 lid + 4 carrier + 2 USB cover. The cart has 10; there is **no spare** — buy a spare pack.
- **4× M3×16** lid screws.
- **17× M3×8**: 4 carrier + 3 PSU + 4 PZEM + 2 relay shelf + 2 USB cover + 2 DevKit key. The cart has 22; 5 spare.
- **4× printed M3×1.0 spacers** under the carrier screws. An M3×8 through a 1.6 mm PCB would bottom in a 5 mm insert without them.
- **4× M4×16** socket screws at 38 × 38 fixing. Verify the actual flange thickness; M4×12 is the fallback if the screw bottoms.
- **1 set M4** PE screw/nut/star/flat washer/ring terminal.
- Cable ties: 4 for the relay shelf, plus spares.

## Socket warning

The DV DSMS-2P-16A is a **surface mounting socket**, not a panel-mount socket. The model uses a **round 46.0 mm printed cutout** (45.6 nominal), a 50 × 50 flange land, and 4× M4 bosses at 38 × 38. A square 45.6 cutout would remove the fixing bosses. Measure the actual can diameter and depth before printing the final body: the model assumes a 45.4 mm can, 45 mm deep. If the can is larger, the cutout and/or the socket position must be revised.

## Assembly check (no power)

1. Test heat-set inserts in a scrap print; install 10 inserts.
2. Test-fit carrier + 4 spacers, DevKitC-1 v1.0/v1.1, PZEM, PSU board, relay L-shelf, button plunger, socket, gland, gasket, USB cover, DevKit key, light pipe.
3. Verify the relay shelf tab screws are accessible at z=44; verify the rear-right lid boss relief.
4. Verify the USB cover screws enter the inserts at x=−58/−26 and the lip clears the 24×14 opening.
5. Verify the PE stud is accessible, the screw head is recessed, and the ring terminal/nut sit on the 12 mm boss.
6. Verify the socket flange sits on the 50×50 land, the M4 screws engage the bosses, and the can clears the back wall by ≥0.2 mm.
7. Verify the button plunger moves freely in the lid guide and actuates the tactile switch; verify the light pipe sits above the RGB LED.
8. Do not energize. This is a mechanical fit trial only.

## Not proven

- ABS/PC FR grade, UL94, layer adhesion, heat deflection, impact, IP/sealing.
- Socket/PZEM/relay/fuse-holder/gland dimensions (measure purchased samples).
- Creepage/clearance, PE continuity/fault current, hipot/leakage, thermal rise at 6 A.
- Certification or production readiness.

**Do not use this printed enclosure for 230 VAC until a competent engineer and lab approve it.**
