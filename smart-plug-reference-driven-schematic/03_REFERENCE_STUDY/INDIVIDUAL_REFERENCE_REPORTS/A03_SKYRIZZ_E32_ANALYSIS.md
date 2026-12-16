# A03 — SKYRIZZ E32

**Repository:** https://github.com/SkyRizzAI/SkyRizz-E32  
**Commit:** `86dca1830bf4f8db142571ff5587514a96e0f912`  
**License:** MIT (`LICENSE`, 35,746 bytes)  
**Local:** `engineering-reference-lab/01_NATIVE_EASYEDA_PROJECTS/A03_SKYRIZZ_E32`

## 1. Files inspected

- `README.md`
- `PCB/v1.0/SKYRIZZ-E32-Schematic-v1.0.pdf`
- `PCB/v1.0/skyrizz_e32_se050.epro`
- `PCB/v1.1/SKYRIZZ-E32-Schematic-v1.1.pdf`
- `PCB/v1.1/skyrizz_e32._se050-v1.1.epro` (394,355 bytes)
- `PCB/pinout/pin_map.md`, `pin_capabilities.md`

## 2. Native container

The v1.1 `.epro` is a ZIP with:

```text
SHEET/<uuid>/1.esch ... 6.esch
SYMBOL/*.esym
PCB/*.epcb
FOOTPRINT/*
```

Record counts across the six sheets:

| Record | Count |
|---|---:|
| Total lines | 4,011 |
| `COMPONENT` | 469 |
| `WIRE` | 357 |
| `ATTR` | 3,053 |
| `TEXT` | 2 |
| `JUNCTION` | 0 |

Each sheet is ~39–57 KB; the project is a **6-sheet** design. The schematic PDF
also has 6 pages, so the PDF corresponds to the native sheet count.

## 3. Layout observations

- ~78 components per sheet, 357 wire records across six sheets.
- Components are grouped by peripheral/function, not by reference order.
- Local wiring is direct-segment style; net labels are present but not the sole
  connection method.
- The PDF page renders show functional blocks with readable reference
  designators at A3/A4 scale.

## 4. Limitations

- Multi-sheet architecture is explicitly **not** acceptable for the Smart Plug
  single-sheet deliverable; only local layout techniques are reusable.
- Explicit junction records: 0 in the inspected sheets. Branches again appear to
  be shared endpoints.
- Native editor open test was **not executed**; ZIP and PDF were inspected.

## 5. Applicable technique

Use functional local clusters with direct wire segments, ~70–80 components per
A3/A4 sheet, and keep the PDF page count equal to the native sheet count. For
Smart Plug, merge the local clusters onto one large sheet rather than copying the
6-sheet split.
