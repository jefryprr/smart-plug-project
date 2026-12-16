# Print Prototype Guide — Mechanical Only (REV_D_CORE_ONLY / MECH_R2)

**Status:** `PROTOTYPE_ONLY`  
**Do not use this printed part with mains.** This guide is for checking fit, button access, onboard-RGB light pipe, cable routing, gasket, and assembly order with **no power**. OLED/RTC/external RGB are deferred and not fitted.

## 1. Files

Required:
- `export/body_bottom_recommended.stl`
- `export/body_top_recommended.stl`
- `export/gasket.stl` (or cut from 1 mm silicone sheet)
- `export/usb_cover.stl`
- `export/devkit_key.stl`
- `export/button_plunger.stl`
- `export/m3_spacer.stl` (print 4)
- `export/pzem_bracket.stl` / `.step`
- `export/psu_bracket.stl` / `.step`
- `export/relay_shelf.stl` / `.step`

Optional / not needed with the L-shelf:
- `export/rgb_light_pipe.stl` (needed only if the onboard RGB is used; clear/translucent)
- `export/relay_module_bracket.stl` / `.step` (superseded by the shelf)
- `export/assembly_recommended.step` (viewer/CAD only, not a print file)

## 2. Suggested FDM settings (prototype only)

| Setting | Value |
|---|---|
| Material | ABS/PC FR (selected); not certified |
| Layer height | 0.20 mm |
| Walls | 4-6 perimeters (>=1.6 mm; 2.5 mm wall) |
| Infill | 30–40% |
| Supports | Tree supports for socket, back-wall gland, and USB openings; no vent hole |
| Orientation | Body open-top up on 300×300 bed; lid top face up; gasket flat; plunger vertical; light pipe vertical |
| Post-processing | Deburr holes, test heat-set inserts, check gasket compression, check socket can clearance |

## 3. Assembly check (no power)

1. Print the body, lid, gasket, USB cover, DevKit key, button plunger, four M3 spacers, and module brackets.
2. Install **10× M3×5 heat-set inserts**: 4 lid bosses, 4 carrier bosses, 2 USB-cover bosses. The cart has no spare.
3. Test-fit the CORE-only carrier (100×70) with the four printed 1.0 mm spacers under the M3×8 screws, DevKitC-1 v1.0/v1.1, button plunger, PZEM on its 37×80 bracket, relay module on the L-shelf, HLK-5M05/PSU board, fuse/MOV/TCO, terminals, CT, and DV DSMS-2P-16A socket.
4. Verify the barrier, two grommet holes, 5 V/relay/PZEM cable routes, and bend radius.
5. Verify the button plunger travel in the lid guide boss and actuation of the 6×6 tactile switch.
6. Verify the round 46.0 mm socket cutout, 50×50 flange land, 38×38 M4 fixing, and the back-wall M16 gland. No M12 vent is present.
7. Verify the USB cover lip clears the 24×14 opening and the two M3×8 screws enter the inserts at x=−58/−26.
8. Verify the relay L-shelf tab screws at z=44 are accessible and the rear-right lid boss relief clears the lid screw boss.
9. Verify the DevKit key blocks a reversed board without touching the correct board; the arm should be above the antenna end.
10. Verify the RGB light pipe sits above the WS2812 LED and is flush with the lid.
11. Record measurements and clashes; update `parameters.yaml` and re-run `enclosure.py` and `render.py`.

## 4. Stop conditions

Stop and redesign if:
- the carrier or a module does not fit without force;
- the socket can rubs the back wall or the fuse holder;
- the barrier is bypassed by a cable or module;
- the socket flange/fixing does not match 38×38 or the round 46.0 cutout;
- the PE stud/terminal cannot be accessed or the screw head is not recessed;
- the USB cover can be opened while mains is connected;
- the DevKit key does not block reverse insertion or touches the correct board;
- the gasket does not compress evenly or the lid does not seat;
- the button plunger binds or does not actuate the switch;
- the enclosure material softens or deforms near the relay/PSU.

## 5. What this does not prove

- No electrical safety, dielectric strength, fire rating, IP rating, or thermal performance.
- No production tolerances, drop test, or gasket leakage test.
- No certification.

**Next step:** engineer review of material/enclosure and a **low-voltage** mechanical fit trial.
