# A02 — ESP32-S3 USB DEVBOARD

**Repository:** https://github.com/11cookies11/esp32s3-usb-devboard  
**Commit:** `9b6cda28db622729026245b0ae54e2d63ee63d5d`  
**License:** MIT (`LICENSE`, 13,713 bytes)  
**Local:** `engineering-reference-lab/01_NATIVE_EASYEDA_PROJECTS/A02_ESP32S3_USB_DEVBOARD`

## 1. Files inspected

- `README.md`
- `design/ProPrj_ESP32S3_USB_2026-05-20.epro2` (312,836 bytes)
- `design/README.md`
- `LICENSE`

## 2. Native container

`.epro2` is a **ZIP** containing:

```text
IMAGE/87d68529660f4a39.webp
project2.json
ESP32S3_USB.epru        1,861,113 bytes
```

The `.epru` payload is line-oriented JSON with `||` separators. Record counts:

| Record | Count |
|---|---:|
| Total lines | 6,129 |
| `COMPONENT` | 119 |
| `WIRE` | 77 |
| `PIN` | 121 |
| `LINE` | 1,422 |
| `PAD` | 103 |
| `ATTR` | 1,996 |
| `DOCHEAD` | 83 |

The container mixes schematic and PCB/panel documents in one project payload.
`COMPONENT` and `WIRE` records are the schematic-relevant subset; PCB records
use `PAD`, `NET`, `VIA`, `POUR`, etc.

## 3. Findings

- The project demonstrates a **native project archive** with both schematic and
  PCB data; extracting only the schematic document requires filtering by
  `DOCHEAD.docType` and document UUID.
- Wire and component records use the same coordinate family as the installed
  EasyEDA Pro (10 mil grid).
- The project is larger than a single-sheet documentation target; multi-document
  packaging is present.

## 4. Limitations

- The native editor open test was **not executed**; the ZIP payload was parsed
  directly.
- The `.epru` mixes document types, so a naive “all COMPONENT records” count
  would include non-schematic objects.
- Not a direct-wire layout benchmark for Smart Plug; used for format study.

## 5. Applicable technique

The `.epro2`/`.epru` structure confirms that native projects can be inspected
and validated at record level. It also confirms that the editor's record format,
not screenshots, is the reliable source for object counts.
