# Component Models

The portable KiCad 10.0.8 toolchain in this workspace does not include the
KiCad 3D model library. As a result:

- Board-only STEP/STL exports are valid.
- Populated STEP/STL exports contain the board but no validated component
  models.
- The bare-board isometric drawing is a geometric extrusion from Edge.Cuts,
  not a manufacturer STEP render.

Do not use the populated 3D export as mechanical proof until the exact
component models are installed and verified.
