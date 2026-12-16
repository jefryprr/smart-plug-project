# Dimension Verification Report

**Status:** PROVISIONAL - MEASUREMENT REQUIRED

## Data consistency

| Check | Result |
|---|---|
| Components in data model / CSV | 21 / 21 |
| Holes in data model / CSV | 32 / 32 |
| Fasteners in data model / CSV | 9 / 9 |
| Dimension source entries | 21 |
| Numeric tolerance check | PASS for generated tables (same source) |
| Physical measurement | BLOCKED |

## Dimension source register

| Parameter | Value | Unit | Status | Source |
|---|---:|---|---|---|
| enclosure_length_mm | 220.0 | mm | DESIGN_DEFINED | parameters.yaml |
| width_mm | 120.0 | mm | DESIGN_DEFINED | parameters.yaml |
| height_mm | 70.0 | mm | DESIGN_DEFINED | parameters.yaml |
| wall_thickness_mm | 2.5 | mm | DESIGN_DEFINED | parameters.yaml |
| pcb_outline | 100 x 70 x 1.6 | mm | DESIGN_DEFINED | parameters.yaml + PCB design |
| pcb_bottom_z_mm | 8.0 | mm | DESIGN_DEFINED | parameters.yaml |
| socket_body_diameter_mm | 45.4 | mm | ESTIMATED | COMPONENT_DIMENSION_RESEARCH.md 2.1 |
| socket_body_depth_mm | 45.0 | mm | ESTIMATED | COMPONENT_DIMENSION_RESEARCH.md 2.1 |
| socket_flange_mm | 50 x 50 | mm | DESIGN_DEFINED | User-confirmed + datasheet photo |
| socket_cutout_mm | 46.0 round | mm | ESTIMATED | parameters.yaml |
| relay_module_size_mm | 50 x 41 x 18.5 | mm | ESTIMATED | COMPONENT_DIMENSION_RESEARCH.md 2.2 |
| pzem_size_mm | 31 x 74 x 18 | mm | ESTIMATED | COMPONENT_DIMENSION_RESEARCH.md 2.3 |
| hlk_5m05_size_mm | 38 x 23 x 18 | mm | DATASHEET | Hi-Link datasheet |
| esp32_board_mm | 62.7 x 25.4 | mm | DATASHEET | Espressif DXF v1.1 |
| button_plunger_length_mm | 56.9 | mm | ENGINEERING_CALCULATION | parameters.yaml |
| gasket_compression_mm | 0.4 | mm | UNVERIFIED | parameters.yaml |
| material | ABS/PC FR UL94 V-0 target | - | BLOCKED | parameters.yaml |
| insert_qty | 10 | pcs | PROVISIONAL | parameters.yaml + BOM_FIT_VERIFICATION.md |
| socket_clearance_to_back_wall | 0.3 | mm | MARGINAL | computed AABB |
| relay_shelf_to_socket | 0.8 | mm | MARGINAL | computed AABB |
| psu_envelope_to_relay_shelf | overlap | mm | UNVERIFIED | components.py AABB |

## Conflicts

1. Inserts: BOM_MECHANICAL.csv says 4; design/BOM_FIT uses 10 (4 lid + 4 carrier + 2 USB). Placement uses 10.
2. Enclosure: BOM_MECHANICAL.csv lists a purchased ABS enclosure as BLOCKED; CAD is a printed prototype.
3. Standoffs: BOM_MECHANICAL.csv lists M3 nylon standoffs; CAD uses direct inserts + 1 mm spacers.
4. Size target: generic prompt 10-15 cm; actual socket/PZEM/PSU/relay require 220 mm.

**Do not treat this report as physical dimensional verification.** Measure the purchased samples and update `parameters.yaml` before the final print.
