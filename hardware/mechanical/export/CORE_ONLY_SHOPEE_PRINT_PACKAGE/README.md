# Mechanical CAD — REV_D_CORE_ONLY / MECH_R2 (220 × 120 × 70)

**Status:** `MECHANICAL_CONCEPT` / `UNVERIFIED_DIMENSIONS` / `NOT_FOR_MAINS_USE`  
**Tool:** CadQuery 2.8.0 + OCP, Python 3.11 (`.venv`)  
**Mechanical revision:** `MECH_R2_2026-11-27`  
**Source of truth:** `source/enclosure.py`, `source/components.py`, `source/brackets.py`, `source/relay_shelf.py`, `parameters.yaml`.

## Build

```powershell
.venv\Scripts\python.exe hardware\mechanical\source\enclosure.py --variant full
.venv\Scripts\python.exe hardware\mechanical\source\enclosure.py --variant minimal
.venv\Scripts\python.exe hardware\mechanical\source\brackets.py
.venv\Scripts\python.exe hardware\mechanical\source\relay_shelf.py
.venv\Scripts\python.exe hardware\mechanical\source\render.py
.venv\Scripts\python.exe hardware\mechanical\verify_bom_fit.py
.venv\Scripts\python.exe hardware\mechanical\verify_minimal.py
```

## Enclosure design

- Outer **220 × 120 × 70 mm**; wall 2.5 mm; corner R4.
- **Deep body 60 mm + shallow lid 10 mm**. The lid joint sits above the socket and most modules.
- 4× M3×16 lid screws into **M3×5 heat-set inserts** (4.2 mm hole); 3.0 mm gasket in a 3.2 × 0.6 mm groove on a 5 mm land.
- 4× carrier bosses with **M3×5 heat-set inserts**; carrier bottom at **8.0 mm**. Four printed 1.0 mm spacers prevent M3×8 from bottoming in the 5 mm inserts.
- Printed bosses for PZEM, PSU, relay L-shelf, USB cover, and DevKit key. PZEM/PSU/relay/key use M3×8; USB cover uses M3×8 into inserts.
- Mechanical isolation barrier at **x = −4 mm**, height 50 mm, two 10 mm grommet holes.
- Right wall: DV DSMS-2P-16A surface socket, **round 45.4 mm can** in a **46.0 mm printed cutout** at y=34.5, z=35; flange 50×50, fixing 38×38, 4× M4×16 into 12 mm bosses. A square cutout would remove the fixing bosses.
- Back wall: M16 gland at x=20, z=18. **No vent hole** (M12 vent deferred).
- Front wall: USB service opening **24 × 14 mm** with a 40 × 26 × 3 mm cover; 2× M3×8 into inserts at x=−58/−26. Mains OFF only.
- Top lid: 12 mm button with a **printed 56.9 mm plunger** and a 16/6.4 mm guide boss; **6 mm RGB light-pipe port** at (−61.4, −19.2). The old left-wall RGB window is removed.
- Printed **relay L-shelf** on the front wall: 56 × 60.5 × 3 mm plate at z=34, 30 × 2 × 16 mm tab, 2× M3×8 at z=44, 4 cable-tie slots. The old right-wall cantilever had no screw-head access and hit the rear-right lid boss.
- Printed **DevKit reverse-insertion key** on the left wall: arm at z=20..23 above the antenna end; reverse insertion brings the USB-C bodies into the arm.
- Mains zone is right of the barrier; SELV carrier is left. The barrier is mechanical only, not a creepage calculation.

## Minimal print variant (5 prints)

A separate minimal package is generated with:

```powershell
.venv\Scripts\python.exe hardware\mechanical\source\enclosure.py --variant minimal
.venv\Scripts\python.exe hardware\mechanical\source\relay_shelf.py
.venv\Scripts\python.exe hardware\mechanical\verify_minimal.py
```

Printed: `body_bottom_minimal`, `body_top_minimal`, `relay_shelf`, `button_plunger`, `devkit_key`.
Not printed: gasket (cut from 1 mm sheet), PZEM/PSU brackets (direct mount + 2 mm spacers), USB cover (opening removed), RGB light pipe (port removed), M3 carrier spacers (use 1 mm washers).

Package: `export/MINIMAL_PRINT_PACKAGE.zip`. See `MINIMAL_PRINT_README.md`.

The PSU board is shifted to origin (44,-55) and the PZEM to x=20 so the rear-right lid boss at (100,-50) clears the PCB. PSU hole pattern is unchanged; only the printed boss positions move.

## Outputs

| Artifact | Status |
|---|---|
| `export/body_bottom_recommended.step/.stl` | generated |
| `export/body_top_recommended.step/.stl` | generated |
| `export/gasket.step/.stl` | generated |
| `export/usb_cover.step/.stl` | generated |
| `export/devkit_key.step/.stl` | generated |
| `export/button_plunger.step/.stl` | generated |
| `export/rgb_light_pipe.step/.stl` | generated |
| `export/m3_spacer.step/.stl` | generated |
| `export/relay_shelf.step/.stl` | generated |
| `export/pzem_bracket.step/.stl` | generated |
| `export/psu_bracket.step/.stl` | generated |
| `export/relay_module_bracket.step/.stl` | optional, not needed with the shelf |
| `export/assembly_recommended.step` | generated |
| `render/*.png` | generated from actual STL |
| `drawings/dimensions.svg`, `mounting_plan.svg`, `service_access.svg`, `assembly.pdf` | generated |
| `FIT_ANALYSIS.md`, `CLASH_REPORT.json` | generated |
| `MECHANICAL_BOM.csv`, `MECHANICAL_COST_ESTIMATE.md` | generated/manual |
| `BOM_FIT_VERIFICATION.md`, `COMPONENT_DIMENSION_RESEARCH.md` | verification/research |
| `export/CORE_ONLY_SHOPEE_PRINT_PACKAGE.zip` | STL/STEP + print README + guide |

## Important limitations

- Module dimensions are **approximate envelopes**, not measured samples.
- Fit analysis is a coarse AABB plus selected solid intersections; no tolerance stack, cable bend, thermal expansion, or tool access is modeled.
- Only the confirmed **220 × 120 × 70** target is generated; 150 × 100 and 180 × 120 are rejected.
- The enclosure is a mechanical concept. It is **not** a certified electrical enclosure and must not be used for mains until material, clearance, PE, thermal, and impact review are complete.
- `cutaway.png` is an approximate transparent render, not a true section view.
- The gasket, USB cover, button plunger, light pipe, and DevKit key are **prototype parts**; their sealing, strength, and flame rating are unverified. No vent is fitted.

## Review gates

1. Incoming inspection measures all modules and the enclosure.
2. Update `components.py` and `parameters.yaml` with measured values.
3. Re-run fit, render, bracket exports, and `verify_bom_fit.py`.
4. Engineer reviews barrier, PE, cable, service access, reverse-insertion key, and socket can.
5. Hipot/leakage, thermal, impact, and gasket tests.
6. Only then consider a fabrication release.
