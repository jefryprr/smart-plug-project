# 3D Model Status - CARRIER

Board: smartplug.kicad_pcb
Revision: REV_D_CORE_ONLY / FAB_RULES_2026-11-28

## Exports

- `CARRIER_3D_Bare.step` - board-only STEP.
- `CARRIER_3D_Populated.step` - populated STEP; validity depends on available 3D models.
- `CARRIER_3D_Bare.stl` - board-only STL.
- `CARRIER_3D_Populated.stl` - populated STL; available models only.
- `CARRIER_3D_Bare_Isometric.pdf/svg/png` - vector extrusion from Edge.Cuts (1.6 mm).

## Model coverage

- Footprints with a 3D model reference: 17/29
- Footprints without a 3D model reference: 12

- `H1` (MountingHole_3.2mm_M3) - no 3D model reference
- `JP1` (SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm) - no 3D model reference
- `TP1` (TestPoint_THTPad_D1.5mm_Drill0.7mm) - no 3D model reference
- `H3` (MountingHole_3.2mm_M3) - no 3D model reference
- `H2` (MountingHole_3.2mm_M3) - no 3D model reference
- `FID3` (Fiducial_1mm_Mask2mm) - no 3D model reference
- `TP4` (TestPoint_THTPad_D1.5mm_Drill0.7mm) - no 3D model reference
- `TP2` (TestPoint_THTPad_D1.5mm_Drill0.7mm) - no 3D model reference
- `FID1` (Fiducial_1mm_Mask2mm) - no 3D model reference
- `FID2` (Fiducial_1mm_Mask2mm) - no 3D model reference
- `H4` (MountingHole_3.2mm_M3) - no 3D model reference
- `TP5` (TestPoint_THTPad_D1.5mm_Drill0.7mm) - no 3D model reference

## Export observation

- Bare STEP size: 130113 bytes; populated STEP size: 130128 bytes.
- The populated STEP/STL are effectively the same as the bare board: the portable KiCad 3D model library is not installed. No component models were loaded.
- Therefore populated 3D is **NOT VERIFIED** and must not be used as mechanical proof.

## Limit

The isometric drawing is a geometric extrusion of the board outline, not a manufacturer STEP render.
Populated 3D is not claimed complete. Inspect the STEP/STL and verify component models before mechanical use.
No component height is inferred where a validated model is missing.
