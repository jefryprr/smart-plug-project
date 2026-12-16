# TOOLCHAIN REPORT — UNIFIED SINGLE-SHEET

## 1. Environment

| Item | Value |
|---|---|
| OS | Windows (win32) |
| Shell | PowerShell |
| Python | 3.11 (project `.venv`) |
| Node.js | available, not required for final build |
| EasyEDA Pro | **4.1.105.0339a6cd** |
| EasyEDA extension API | `eda` 0.3.78 (bundled `pro-api`) |
| MCP | **not used**; no EasyEDA MCP bridge was enabled for this run |
| Native format | EasyEDA Pro folder project (`.eprj3` index + `sch/*.esch2`) |

## 2. Official CLI yang dipakai

```text
easyeda-pro open --path <project.eprj3> --headless true
easyeda-pro invoke --session <id> --code-file <script.js> --ext-uuid eda
easyeda-pro session close --session <id>
```

The official extension API was used for all native objects:

- `eda.sch_SourcePrimitiveComponent.add/get/update`
- `eda.sch_SourcePin.getGeometry`
- `eda.sch_SourcePrimitiveWire.add`
- `eda.sch_SourcePrimitiveAttribute.addNetLabel`
- `eda.sch_SourcePrimitiveText.add/remove`
- `eda.sch_PrimitiveRectangle.create/remove`
- `eda.sch_Netlist.getNetlist('JLCEDA')`
- `eda.sch_Drc.check`
- `eda.sch_ManufactureData.getExportDocumentFile('PDF')`
- `eda.sch_ManufactureData.getSvgFile`
- `eda.sch_ManufactureData.getPngFile`
- `eda.dmt_Project.getCurrentProjectInfo`
- `eda.dmt_Schematic.getAllSchematicsInfo`
- `eda.dmt_Schematic.getAllSchematicPagesInfo`
- `eda.dmt_EditorControl.openDocument`

## 3. Page-size probe (actual)

| Requested | Readback |
|---|---:|
| A0 | 4676 × 3304 |
| A1 | 3304 × 2338 |
| A2 | 2338 × 1652 |

A0 landscape was selected for the original drawing. The page title-block
initially inherited the string `A4` in its `Page Size` field; it was corrected
to `A0` with `eda.dmt_Schematic.modifySchematicPageTitleBlock` and verified by
readback.

For the optimized version, the same API was used to set a **custom page
geometry**: `Width=4676`, `Height=1900`, with the `Page Size` field set to
`CUSTOM`. Readback confirmed 4676 × 1900, and the exported PDF is
1190 × 485 mm. This is a real custom canvas, not a crop of an A0 page.

The original A0 metadata records `Width=4676`, `Height=3304`, and the original
PDF is 1190 × 842 mm.

## 4. Python libraries

- `pymupdf` — PDF page count/size, vector render, 300 DPI PNG
- `Pillow` — PNG validation and monochrome variant
- `reportlab` — inherited drawing library only (previous package)
- `csv`, `json`, `hashlib`, `xml.etree` — validation and manifest

## 5. Native project structure

```text
SMART_PLUG_UNIFIED_SINGLE_SHEET/
  SMART-PLUG-UNIFIED-SINGLE-SHEET.eprj3   # project index
  sch/UNIFIED/SHEET_1.esch2               # one schematic, one sheet
  sch/UNIFIED/UNIFIED.ecfg
  pcb/PCB1.epcb2                          # empty placeholder, not used
  panel/Panel1.epan2                      # empty placeholder, not used
```

No custom symbol library is required. All symbols are from the bundled system
library `0819f05c4eef4c71ace90d822a990e87`. See
`02_EASYEDA_NATIVE/REQUIRED_LIBRARIES/README.md`.

## 6. Known tool limitations

1. Default native text is small at A0; it is readable when zoomed, not as a
   poster print. Full-size print readability is a **HOLD** in visual QA.
2. Adding `addNetFlag` on this A0 page used the title-block part
   `pid8a0e77bacb214e` and shorted nets. Net flags were therefore not used;
   native net labels were used instead.
3. Direct wires that overlap existing pin stubs can merge into the same wire
   object. The final build therefore keeps only seven carefully routed direct
   links; destructive deletion of merged wire IDs was avoided.
4. EasyEDA PNG export is capped at 4096 px. The 300 DPI master PNG is rendered
   from the vector PDF, not from the EasyEDA PNG.
