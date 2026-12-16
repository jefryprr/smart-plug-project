# Carrier Source Manifest

| Item | Path / hash |
|---|---|
| Board | `hardware/kicad/smartplug.kicad_pcb` |
| Board SHA-256 | `BAEEF30F1BF0FF1BB7DDFB49A8C64D37312BE24931F3F63243361BBC8676BEFE` |
| Project | `hardware/kicad/smartplug.kicad_pro` |
| Project SHA-256 | `0ABEE55B7724E4AB75F9B767CEAD8E9907AEA98D4DA5E0B6305256A841DE435E` |
| Schematic | `hardware/kicad/smartplug.kicad_sch` + child sheets (block-level, not production symbol-level) |
| Verified Gerber/drill | `hardware/manufacturing/provisional/carrier_fab_rules_2026-11-28/` |
| Inventory | `CARRIER_inventory.json`, `CARRIER_footprints.csv`, `CARRIER_pads.csv`, `CARRIER_nets.csv` in this folder |
| Revision | `REV_D_CORE_ONLY / FAB_RULES_2026-11-28` |
| DRC | 0 violations / 0 unconnected at 0.50 mm clearance, 0.80 mm drill |
| ERC | 0 violations on the block schematic |
| Previous board | `hardware/manufacturing/provisional/source_backup_2026-11-28/` |

The documentation workflow did not modify the board.
