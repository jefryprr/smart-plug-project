# NATIVE REOPEN REPORT — REFERENCE-DRIVEN PROJECT

## Project

```text
smart-plug-reference-driven-schematic/02_NATIVE_EASYEDA/
  SMART_PLUG_REFERENCE_DRIVEN_UNIFIED_SCHEMATIC/
  SMART_PLUG_REFERENCE_DRIVEN_UNIFIED_SCHEMATIC.eprj3
```

- Project name: `SMART_PLUG_REFERENCE_DRIVEN_UNIFIED_SCHEMATIC`
- Project UUID after reopen: `64d64c3e574fc6e45f80de1ef3115ea944737c2cc98c1bfdd87d67934ea2e744`
- Schematic document: **1** (`UNIFIED_OPT`)
- Schematic sheet: **1** (`SHEET_1`)
- Components: **46**
- Pins: **225** total; **134 mapped**
- Nets: **23**
- Netlist mismatch: **0**

## Result

**PASS** for native project reopen and netlist preservation.

The project opens from the delivered folder, retains one document and one sheet,
and the netlist is unchanged. It remains a **partial direct-wiring** result:
7 nets have direct native wires; 48 pins remain label-only. See
`07_VALIDATION/VALIDATION_REPORT.md`.
