# 3D Model Status - PSU

Board: psu_rev_d.kicad_pcb
Revision: REV_D_CORE_ONLY

## Exports

- `PSU_3D_Bare.step` - board-only STEP.
- `PSU_3D_Populated.step` - populated STEP; validity depends on available 3D models.
- `PSU_3D_Bare.stl` - board-only STL.
- `PSU_3D_Populated.stl` - populated STL; available models only.
- `PSU_3D_Bare_Isometric.pdf/svg/png` - vector extrusion from Edge.Cuts (1.6 mm).

## Model coverage

- Footprints with a 3D model reference: 10/19
- Footprints without a 3D model reference: 9

- `TF1` () - no 3D model reference
- `H3` (MountingHole_3.2mm_M3) - no 3D model reference
- `FID2` (Fiducial_1mm_Mask2mm) - no 3D model reference
- `FID3` (Fiducial_1mm_Mask2mm) - no 3D model reference
- `H1` (MountingHole_3.2mm_M3) - no 3D model reference
- `F1` (Fuseholder_BLX-A_5x20mm) - no 3D model reference
- `H4` (MountingHole_3.2mm_M3) - no 3D model reference
- `PS1` () - no 3D model reference
- `FID1` (Fiducial_1mm_Mask2mm) - no 3D model reference

## Export observation

- Bare STEP size: 51387 bytes; populated STEP size: 51404 bytes.
- The populated STEP/STL are effectively the same as the bare board: the portable KiCad 3D model library is not installed. No component models were loaded.
- Therefore populated 3D is **NOT VERIFIED** and must not be used as mechanical proof.

## Limit

The isometric drawing is a geometric extrusion of the board outline, not a manufacturer STEP render.
Populated 3D is not claimed complete. Inspect the STEP/STL and verify component models before mechanical use.
No component height is inferred where a validated model is missing.
