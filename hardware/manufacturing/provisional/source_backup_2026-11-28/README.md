# Source backup — carrier before FAB_RULES_2026-11-28

This folder preserves the carrier files before the 0.5 mm clearance / 0.8 mm
drill revision.

| File | SHA-256 |
|---|---|
| `smartplug_pre_fab_rules.kicad_pcb` | `572F8A7DC8EB41B5B965E4AA2573E4A78EF78F3560FDB1D9AFC741BE0BE547F2` |
| `smartplug_pre_fab_rules.kicad_pro` | `B233F4F93F48DA8CBA3CC11E7A29F670C02220BA8CEC1026B98F7A7F242D1C21` |

The current carrier source is `hardware/kicad/smartplug.kicad_pcb` with hash
`BAEEF30F1BF0FF1BB7DDFB49A8C64D37312BE24931F3F63243361BBC8676BEFE`.

The old board used 0.15 mm clearance and 0.4 mm via drills; it does not meet
the current fab rules. Do not send the old files to the PCB shop.
