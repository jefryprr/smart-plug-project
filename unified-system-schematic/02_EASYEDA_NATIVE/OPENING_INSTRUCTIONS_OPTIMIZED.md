# OPENING INSTRUCTIONS — OPTIMIZED NATIVE PROJECT

## 1. Open

```text
unified-system-schematic/02_EASYEDA_NATIVE/PROJECT_OPTIMIZED/SMART_PLUG_UNIFIED_OPTIMIZED/SMART-PLUG-UNIFIED-OPTIMIZED.eprj3
```

Keep the whole `SMART_PLUG_UNIFIED_OPTIMIZED/` folder together.

## 2. Expected

- Project: `SMART-PLUG-UNIFIED-OPTIMIZED`
- Schematic document: **1** — `UNIFIED_OPT`
- Schematic page: **1** — `SHEET_1`
- Canvas: **4676 × 1900** (custom wide format)
- Title block Size: `CUSTOM`
- Components: 46
- Symbol pins: 225
- Mapped pins: 134
- Nets: 23

## 3. Inspect

1. Fit page, then zoom into the left AC/PSU block, center ESP32 block, right
   PZEM/logic strip, relay/output column, and bottom notes.
2. Check native direct links:
   - `K1.6 → X1.1` / `K1.8 → X1.2`
   - `Q1.3 → J3.3`
   - `U9.3 → J2.2` / `R4.1 → J2.3`
   - `CT1.1 → U2.3` / `CT1.2 → U2.4`
3. Check netlist: 23 nets, 0 mismatch.
4. Do not run Update PCB; this is a documentation sheet.

## 4. Library

All symbols are from the bundled system library:

```text
UUID: 0819f05c4eef4c71ace90d822a990e87
```

No custom library is required.
