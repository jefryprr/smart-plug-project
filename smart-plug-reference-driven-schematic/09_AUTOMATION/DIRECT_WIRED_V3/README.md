# DIRECT_WIRED_V3 — no-socket reproducible pipeline

This folder contains the executable pipeline for the no-socket revision:

- removes carrier sockets `J1A` and `J1B`;
- keeps the ESP32-S3 DevKitC `U1` as the direct connection point;
- rebuilds all native wires for the remaining 44 components;
- verifies 122/122 mapped pins and 23 nets with 0 mismatches.

## Result

| Item | Result |
|---|---|
| Components | 44 |
| Total pins / mapped pins | 181 / 122 |
| Mapped pins with exact native wire endpoint | 122 / 122 |
| External pins with exact native wire endpoint | 32 / 32 |
| Nets | 23 |
| Netlist mismatches / missing / extra | 0 / 0 / 0 |
| Cross-net geometric conflicts | 0 |
| Native wire groups / line segments | 250 / 344 |
| Power/ground symbols | 12 |
| DRC | 0 errors, 3 warnings |
| Reopen | PASS (work and delivered project) |
| PDF | 1 page, 789.69 × 447.21 mm |

## Pipeline

Run from the repository root. Replace `<SESSION>` with the CLI session id.

1. Copy the V2 project to a work folder, rename the manifest, and open it:

   ```powershell
   Copy-Item smart-plug-reference-driven-schematic/02_NATIVE_EASYEDA/SMART_PLUG_DIRECT_WIRED_V2 `
     unified-system-schematic/05_AUTOMATION/work/DIRECT_V3_NO_SOCKET -Recurse
   Rename-Item .../SMART_PLUG_DIRECT_WIRED_V2.eprj3 SMART_PLUG_DIRECT_WIRED_V3.eprj3
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" open `
     --path "<repo>\unified-system-schematic\05_AUTOMATION\work\DIRECT_V3_NO_SOCKET\SMART_PLUG_DIRECT_WIRED_V3.eprj3" `
     --headless
   ```

2. Remove `J1A`/`J1B`, all old wires, and texts. The 12 power/ground symbols
   are kept:

   ```powershell
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/remove_sockets_v3.js --ext-uuid eda
   ```

3. Dump exact pin geometry for the 44 components:

   ```powershell
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/dump_v3_geometry.js --ext-uuid eda
   ```

4. Generate the no-socket plan and net/rail partition:

   ```powershell
   python unified-system-schematic/05_AUTOMATION/scripts/make_direct_v3_nets.py
   ```

5. Route all 23 nets:

   ```powershell
   python unified-system-schematic/05_AUTOMATION/scripts/route_direct_v3.py
   ```

   Expected: `routes: 134`, `errors: 0`, `conflicts: 0`.

6. Add the 134 wire polylines (no new symbols; the 12 symbols already exist):

   ```powershell
   python unified-system-schematic/05_AUTOMATION/scripts/make_add_direct_v3_wires.py
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/add_direct_v3_wires.js --ext-uuid eda
   ```

7. Verify the netlist after opening the page:

   ```powershell
   python unified-system-schematic/05_AUTOMATION/scripts/make_verify_direct_v3.py
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/verify_direct_v3.js --ext-uuid eda
   ```

8. Apply typography and labels, then separate the PZEM RX/TX labels:

   ```powershell
   python unified-system-schematic/05_AUTOMATION/scripts/make_style_v3.py
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/style_v3.js --ext-uuid eda
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/fix_v3_labels.js --ext-uuid eda
   ```

9. DRC and export:

   ```powershell
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/drc_v3.js --ext-uuid eda
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/export_v3_final.js --ext-uuid eda
   ```

10. Close, reopen the delivered project, and repeat step 7. The delivered
    project was reopened and produced 0 mismatches.

## Safety

This is a digital schematic result. It does not validate physical 230 VAC
isolation, creepage, thermal behavior, or mains safety.
`HARDWARE_VALIDATION_REQUIRED` and the safety HOLD remain in force.
