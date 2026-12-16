# DIRECT_WIRED_V2 — reproducible native schematic pipeline

This folder contains the executable pipeline that produced
`02_NATIVE_EASYEDA/SMART_PLUG_DIRECT_WIRED_V2` and the one-page drawing in
`01_MASTER_ENGINEERING_DRAWING/DIRECT_WIRED_V2`.

The starting point is the verified optimized EasyEDA project
`unified-system-schematic/02_EASYEDA_NATIVE/PROJECT_OPTIMIZED/SMART_PLUG_UNIFIED_OPTIMIZED`.
The pipeline does **not** rebuild symbols or change the canonical connectivity.
It moves the existing native component instances, removes the old fanout
wires/labels, routes every verified net with native `WIRE` polylines, and
verifies the resulting netlist.

## Result

| Item | Result |
|---|---|
| Components | 46 |
| Total pins / mapped pins | 225 / 134 |
| Mapped pins with an exact native wire endpoint | 134 / 134 |
| External pins with an exact native wire endpoint | 32 / 32 |
| Nets | 23 |
| Netlist mismatches / missing / extra | 0 / 0 / 0 |
| Cross-net geometric conflicts | 0 |
| Native wire groups / line segments | 193 / 359 |
| Power/ground symbols | 12 |
| DRC | 0 errors, 5 warnings |
| Reopen test | PASS (pre/post netlist identical) |
| PDF | 1 page, 789.69 × 447.21 mm |

The 5 DRC warnings are the expected `ATTRMATCHCODE` warning plus four
`CHECKFLOATPIN` warnings for intentionally unconnected pins. They are not
electrical errors.

## Pipeline

All commands are run from the repository root. Replace `<SESSION>` with the
session id returned by `easyeda-pro open`.

1. Copy the optimized project to a work folder and open it:

   ```powershell
   Copy-Item unified-system-schematic/02_EASYEDA_NATIVE/PROJECT_OPTIMIZED/SMART_PLUG_UNIFIED_OPTIMIZED `
     unified-system-schematic/05_AUTOMATION/work/DIRECT_V2 -Recurse
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" open `
     --path "<repo>\unified-system-schematic\05_AUTOMATION\work\DIRECT_V2\SMART-PLUG-UNIFIED-OPTIMIZED.eprj3" `
     --headless
   ```

2. Move the 46 native components to the new compact placement, delete the old
   wires/texts, rename the schematic to `DIRECT_WIRED`, and set the page to
   `3100 × 1750` units:

   ```powershell
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/move_clean_v2.js --ext-uuid eda
   ```

3. Dump the exact native pin geometry:

   ```powershell
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/dump_v2_geometry.js --ext-uuid eda
   ```

4. Generate the net/rail partition (12 local power/ground groups + 20 direct nets):

   ```powershell
   python unified-system-schematic/05_AUTOMATION/scripts/make_direct_v2_nets.py
   ```

5. Route every net with the net-aware orthogonal router:

   ```powershell
   python unified-system-schematic/05_AUTOMATION/scripts/route_direct_v2.py
   ```

   Expected output: `routes: 146`, `errors: 0`, `conflicts: 0`.

6. Generate and run the native writer. The writer adds the 12 power/ground
   symbols first, then the 146 wire polylines, and compares the resulting
   netlist with the canonical expected map:

   ```powershell
   python unified-system-schematic/05_AUTOMATION/scripts/make_add_direct_v2_wires.py
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/add_direct_v2_wires.js --ext-uuid eda
   ```

7. Verify the netlist after opening the page:

   ```powershell
   python unified-system-schematic/05_AUTOMATION/scripts/make_verify_direct_v2.py
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/verify_direct_v2.js --ext-uuid eda
   ```

8. Apply visual typography (designators/values at ~2.4 mm, net labels, power
   symbol labels):

   ```powershell
   python unified-system-schematic/05_AUTOMATION/scripts/make_style_v2.py
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/style_v2.js --ext-uuid eda
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/fix_labels_v2.js --ext-uuid eda
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/fix_labels2_v2.js --ext-uuid eda
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/fix_title_v2.js --ext-uuid eda
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/hide_title_text.js --ext-uuid eda
   ```

9. Run DRC and export:

   ```powershell
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/drc_v2.js --ext-uuid eda
   & "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session <SESSION> `
     --code-file unified-system-schematic/05_AUTOMATION/work/export_final.js --ext-uuid eda
   ```

10. Close and reopen the saved project, then repeat step 7. The deliverable was
    reopened from
    `02_NATIVE_EASYEDA/SMART_PLUG_DIRECT_WIRED_V2/SMART_PLUG_DIRECT_WIRED_V2.eprj3`
    and still produced 0 mismatches.

## Router notes

`route_direct_v2.py` is a grid router with:

- exact native pin anchors and pin-side escape corridors;
- component-body obstacles;
- reserved pin-escape corridors for other nets;
- orthogonal A* with bend, length, and crossing costs;
- a prohibition on co-linear overlap and endpoint-on-segment T-connections;
- per-net tree growth with shared endpoints for branches;
- incremental geometric conflict validation.

Crossings at mid-segment are allowed because EasyEDA treats an orthogonal
mid-segment crossing as non-connecting. Different nets may not share an
endpoint or overlap co-linearly; the router forbids both.

## Safety

This is a digital schematic-generation result. It does not validate the
physical 230 VAC design, isolation, creepage, thermal behavior, or mains
safety. `HARDWARE_VALIDATION_REQUIRED` and the safety HOLD remain in force.
