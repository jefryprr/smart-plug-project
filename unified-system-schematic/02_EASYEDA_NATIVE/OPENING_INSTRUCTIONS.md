# OPENING INSTRUCTIONS — NATIVE EASYEDA PROJECT

## 1. What to open

Open this file with EasyEDA Pro 4.1.105 or newer:

```text
unified-system-schematic/02_EASYEDA_NATIVE/PROJECT/SMART_PLUG_UNIFIED_SINGLE_SHEET/SMART-PLUG-UNIFIED-SINGLE-SHEET.eprj3
```

The project is a folder project, not a single binary. Keep the whole
`SMART_PLUG_UNIFIED_SINGLE_SHEET/` folder together when copying it.

## 2. Expected structure after opening

- Project: `SMART-PLUG-UNIFIED-SINGLE-SHEET`
- Schematic document: **1** — `UNIFIED`
- Schematic page: **1** — `SHEET_1`
- Canvas: A0 landscape, 4676 × 3304 units
- Components: 46
- Symbol pins: 225
- Mapped pins: 134
- Nets: 23

If EasyEDA shows more than one schematic or page, stop and report it; the
delivered index declares exactly one.

## 3. How to inspect

1. Open the project index above.
2. Open `UNIFIED` → `SHEET_1`.
3. Use `Fit to page`, then zoom into the functional zones:
   `Z01` AC input, `Z02` protection/PSU, `Z03` DC distribution,
   `Z04` carrier input, `Z05` ESP32, `Z06` logic interface,
   `Z07` PZEM/CT, `Z08` relay driver, `Z09` relay/output,
   `Z10` input/sensor/test, `Z11`–`Z13` notes/legend.
4. Inspect a component: right-click → properties. The `Board`,
   `Original Reference`, `Verification Status`, and `Engineering Note`
   properties are populated.
5. Inspect connectivity: use the netlist/DRC panel. Expected result:
   23 nets, 0 mismatch against `03_CONNECTIVITY_DATA`.
6. Export if desired: PDF (current page), SVG, PNG. The delivered PDF/SVG/PNG
   were exported from this sheet.

## 4. What not to do

- Do **not** run “Update PCB” or “Import Changes” from this schematic. It is a
  documentation integration sheet, not a production PCB update source.
- Do **not** treat the drawing as a mains-safety approval.
- Do **not** modify `system-electrical-documentation/` or the source PCB files
  to make this project match.

## 5. Library dependency

All symbols are from the bundled EasyEDA system library:

```text
UUID: 0819f05c4eef4c71ace90d822a990e87
Name: EasyEDA Pro system library
```

No custom symbol or external library is required. If a symbol is missing on a
different EasyEDA installation, install/repair the system library; do not
replace symbols with graphical rectangles.

## 6. Reopen test note

Reopening a **copied** project folder assigns a new project UUID. This is
normal EasyEDA behaviour. The schematic UUID, page UUID, components, and
netlist are retained. The delivered `EASYEDA_REOPEN_REPORT.md` records the
source UUID and the reopened UUID.

## 7. Portable copy

The tested portable copy is:

```text
unified-system-schematic/02_EASYEDA_NATIVE/PROJECT/SMART_PLUG_UNIFIED_SINGLE_SHEET/
```

A second copy used for the reopen test is not shipped separately; the shipped
folder is the reopen-tested copy.
