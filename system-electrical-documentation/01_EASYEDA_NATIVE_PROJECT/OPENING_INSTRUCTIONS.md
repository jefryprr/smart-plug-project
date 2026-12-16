# Opening the Native EasyEDA Pro Project

## Requirements

- EasyEDA Pro desktop client **4.1.105** (the version used to create and verify this project).
- Windows desktop session. The project is local; no cloud login is required for offline opening.

## Open

1. Start EasyEDA Pro.
2. `File -> Open -> Project` and select the folder:

   `01_EASYEDA_NATIVE_PROJECT/SMARTPLUG-V2-SYSTEM-EE-R5.eprj3`

   The folder contains `SMARTPLUG-V2-SYSTEM-EE-R5.eprj3` and a `sch/` tree.
3. The schematic `Schematic1` opens with 18 pages, S00_MASTER through S17_PROPOSED_EXTENSIONS.

## What to check

- Page count: **18**.
- Component count: **46** (35 on-board + 11 off-board/cable items).
- Netlist: `Design -> Netlist` or the export command; compare with
  `EXPORTED_NETLIST/easyeda_netlist.csv`.
- DRC: 0 errors, 5 warnings. The warnings are intentional NC/mechanical pins
  plus one cosmetic `ATTRMATCHCODE` between C1 and C1_PSU.

## Known cosmetic issues

- The schematic name inside the project is `Schematic1`, not `SP_SYSTEM`.
  Rename it in the project tree if desired.
- A3 pages show `A4` in the title block text. The canvas is A3 (1655 x 1170);
  only the title block label is stale.
- Dense pages (S05 ESP32, S13/S14 tables) are best viewed zoomed.
- Module symbols (PZEM, relay, Type F plug/socket) use generic connector
  symbols with pin numbers; pin names are provided by net labels and the static
  drawings E08/E11/E14. This is a documented limitation, not a hidden one.

## Reopen test evidence

The project was closed and reopened from the copied deliverable folder. The
reopened netlist had **46/46 components** and **0 mismatches** on 134 mapped
pins. See `09_VALIDATION/VALIDATION_REPORT.md` and
`10_AUTOMATION/logs/reopen_verify_final.log`.

## Do not

- Do not treat the EasyEDA netlist as a safety approval.
- Do not energize mains from this project.
- Do not edit the copied `.esch2` files while the editor is running; use the
  editor or the official API.
