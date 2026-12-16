# REGENERATE — UNIFIED SINGLE-SHEET

This pipeline is **not** a one-command regeneration. It is documented so the
result can be reproduced or audited. Read the warnings before running.

## 0. Preconditions

- EasyEDA Pro 4.1.105 or newer installed at
  `C:\Program Files\easyeda-pro\easyeda-pro.exe`.
- Project Python environment `.venv` with `pymupdf`, `Pillow`, `reportlab`.
- A backup copy of the current deliverable. The build resets the `UNIFIED`
  sheet and deletes its contents.

## 1. Source and plan

```powershell
python unified-system-schematic\05_AUTOMATION\scripts\make_unified_plan.py
python unified-system-schematic\05_AUTOMATION\scripts\make_unified_native.py
```

Outputs:

- `05_AUTOMATION/generated/unified_plan.json`
- `05_AUTOMATION/generated/build_unified_native.js`

The plan contains 46 components, their positions, mapped pins, NC pins, and
annotation texts. It is derived from the verified 46-component / 134-pin
model in `system-electrical-documentation/`.

## 2. Open the native project

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" open `
  --path "C:\Users\JEFRY PRATAMA\Documents\EasyEDA-Pro\projects\SMART-PLUG-UNIFIED-SINGLE-SHEET\SMART-PLUG-UNIFIED-SINGLE-SHEET.eprj3" `
  --headless true
```

Note the returned session id.

## 3. Reset to one A0 sheet

```powershell
$s = "<session-id>"
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\reset_unified_sheet.js `
  --ext-uuid eda --timeout 120000
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\set_a0_generic.js `
  --ext-uuid eda --timeout 60000
```

Expected: one schematic `UNIFIED`, one page `SHEET_1`, 4676 × 3304.

## 4. Build components, stubs, labels

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\generated\build_unified_native.js `
  --ext-uuid eda --timeout 480000
```

Expected: 46 components, 134 stub wires, 134 net labels, 0 placement errors.
This step can take several minutes; do not use a 60 s timeout.

## 5. Verify the labels-only netlist

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\generated\verify_unified.js `
  --ext-uuid eda --timeout 120000
```

Expected: 1 schematic, 1 page, 46 components, 134 mapped pins, 0 mismatches,
23 nets.

If this fails, **stop**. Do not add direct links.

## 6. Add the seven direct links

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\add_links_k1x1.js `
  --ext-uuid eda --timeout 60000
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\add_links_signal.js `
  --ext-uuid eda --timeout 60000
```

Expected nets: `LOAD_L`, `LOAD_N`, `RELAY_IN`, `PZEM_RX_5V`, `PZEM_TX_5V`,
`CT_P`, `CT_N`. Verify again; expected 0 mismatches.

**Do not add the power-rail batch**
(`05_AUTOMATION/scripts/negative_tests/add_links_power.js`). It was tried and
caused a +5V/GND merge because the routes touched existing stubs. It is kept
only as a negative-test record. The corresponding destructive cleanup script
is in the same folder and must not be run on the deliverable.

## 7. Add zones and notes

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\add_zones_notes.js `
  --ext-uuid eda --timeout 120000
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\fix_zones.js `
  --ext-uuid eda --timeout 60000
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\add_note_zones.js `
  --ext-uuid eda --timeout 60000
```

`add_zones_notes.js` creates rectangles with the wrong Y origin; `fix_zones.js`
deletes and recreates them with the correct top-left Y. This two-step sequence
is intentional and must be kept in this order.

Fix the inherited `A4` title-block size field to match the A0 page:

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\fix_titleblock_size.js `
  --ext-uuid eda --timeout 60000
```

Expected readback: `before.value = A4`, `after.value = A0`.

Verify the netlist again; graphics must not change connectivity.

## 8. DRC and export

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\unified_drc.js `
  --ext-uuid eda --timeout 120000
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\export_unified.js `
  --ext-uuid eda --timeout 300000
```

Expected DRC: 0 errors, 5 warnings. Expected exports: 1-page PDF, SVG, PNG.

## 9. 300 DPI PNG

EasyEDA caps its PNG at 4096 px. Render the final PNG from the vector PDF:

```powershell
@'
import pymupdf
from pathlib import Path
p=Path(r"unified-system-schematic/02_EASYEDA_NATIVE/EXPORT/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.pdf")
d=pymupdf.open(p)
d[0].get_pixmap(dpi=300, alpha=False).save(
    r"unified-system-schematic/02_EASYEDA_NATIVE/EXPORT/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC_300dpi.png")
'@ | .venv\Scripts\python.exe -
```

## 10. Reopen test

1. Save/close the project.
2. Copy the project folder to `02_EASYEDA_NATIVE/PROJECT/SMART_PLUG_UNIFIED_SINGLE_SHEET/`.
3. Open the copied `.eprj3` in a fresh session.
4. Run `generated/verify_unified.js`.
5. Compare `easyeda_unified_netlist_prereopen.json` and
   `easyeda_unified_netlist_reopened.json` endpoint-by-endpoint.

Expected: identical.

## 11. Validation and packaging

```powershell
.venv\Scripts\python.exe unified-system-schematic\05_AUTOMATION\scripts\build_unified_validation.py
.venv\Scripts\python.exe unified-system-schematic\05_AUTOMATION\tests\acceptance_tests.py
```

The acceptance test writes `04_VALIDATION/ACCEPTANCE_TESTS.json` and exits
non-zero only on **FAIL** (HOLD is allowed).


---

# OPTIMIZED PIPELINE (CUSTOM 4676 x 1900)

This is the pipeline used for the optimized deliverable. It runs on a separate
project, `SMART-PLUG-UNIFIED-OPTIMIZED`, and leaves the A0 project untouched.

## O1. Create or reset the optimized project

```powershell
# first time only
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\create_optimized_project.js `
  --ext-uuid eda --timeout 120000

# subsequent rebuilds (resets to one custom page)
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\reset_optimized_sheet.js `
  --ext-uuid eda --timeout 120000
```

Expected readback: width 4676, height 1900, one schematic `UNIFIED_OPT`, one
page `SHEET_1`.

## O2. Generate and build the compact plan

```powershell
.venv\Scripts\python.exe unified-system-schematic\05_AUTOMATION\scripts\make_optimized_plan.py
.venv\Scripts\python.exe unified-system-schematic\05_AUTOMATION\scripts\make_optimized_native.py
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\generated\build_optimized_native.js `
  --ext-uuid eda --timeout 180000
```

Expected: 46 components, 134 stub wires (55 units), 134 net labels.

## O3. Verify labels-only netlist

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\generated\verify_optimized.js `
  --ext-uuid eda --timeout 120000
```

Expected: 0 mismatches, 23 nets. Stop if not.

## O4. Add 7 direct links

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\add_optimized_links.js `
  --ext-uuid eda --timeout 60000
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\add_optimized_links2.js `
  --ext-uuid eda --timeout 60000
```

Verify again; expected 0 mismatches.

## O5. Add compact notes and section labels

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\add_optimized_annotations_v2.js `
  --ext-uuid eda --timeout 120000
```

The large dashed boxes were removed after visual review; the section labels
and compact tables remain.

## O6. DRC, export, 300 DPI

```powershell
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\optimized_drc.js `
  --ext-uuid eda --timeout 120000
& "C:\Program Files\easyeda-pro\easyeda-pro.exe" invoke --session $s `
  --code-file unified-system-schematic\05_AUTOMATION\scripts\export_optimized.js `
  --ext-uuid eda --timeout 300000
```

Then render the 300 DPI PNG from the exported PDF (same PyMuPDF snippet as
section 9, but with the `_OPTIMIZED` paths).

## O7. Reopen and validate

Copy the project to
`02_EASYEDA_NATIVE/PROJECT_OPTIMIZED/SMART_PLUG_UNIFIED_OPTIMIZED/`, open the
copied `.eprj3`, run `verify_optimized.js`, and compare the pre/post netlists.
Expected: 1 doc / 1 sheet / 46 components / 0 differences.

```powershell
.venv\Scripts\python.exe unified-system-schematic\05_AUTOMATION\scripts\build_optimized_validation.py
.venv\Scripts\python.exe unified-system-schematic\05_AUTOMATION\tests\acceptance_tests_optimized.py
```
