# EASYEDA-SOURCED MASTER BOOK — VALIDATION

**File:** `MASTER_ELECTRICAL_ENGINEERING_BOOK_EASYEDA.pdf`
**Status:** `PROVISIONAL / ENGINEERING HOLD — NOT FOR ENERGISATION`

## 1. What changed

The old 30-page master book used reconstructed/static schematic drawings. The
new edition replaces every schematic page with a **direct vector export** from
the native EasyEDA project:

```text
system-electrical-documentation/01_EASYEDA_NATIVE_PROJECT/SMARTPLUG-V2-SYSTEM-EE-R5.eprj3
```

The old book is preserved unchanged:

```text
system-electrical-documentation/MASTER_ELECTRICAL_ENGINEERING_BOOK.pdf
```

## 2. New book structure (25 pages)

| Book page | Content | Source |
|---:|---|---|
| 1 | Cover | New front matter |
| 2 | Index / status | New front matter |
| 3 | S00_MASTER | EasyEDA native page 1/18 |
| 4 | S01_AC_INPUT_PROTECTION | EasyEDA native page 2/18 |
| 5 | S02_PSU_BOARD | EasyEDA native page 3/18 |
| 6 | S03_DC_DISTRIBUTION | EasyEDA native page 4/18 |
| 7 | S04_CARRIER_POWER | EasyEDA native page 5/18 |
| 8 | S05_ESP32_MAPPING | EasyEDA native page 6/18 |
| 9 | S06_PZEM_MEASUREMENT | EasyEDA native page 7/18 |
| 10 | S07_UART_LEVEL_INTERFACE | EasyEDA native page 8/18 |
| 11 | S08_RELAY_DRIVER | EasyEDA native page 9/18 |
| 12 | S09_OUTPUT_SWITCHING | EasyEDA native page 10/18 |
| 13 | S10_BUTTON_UI | EasyEDA native page 11/18 |
| 14 | S11_EXTERNAL_MODULES | EasyEDA native page 12/18 |
| 15 | S12_INTERBOARD_CONNECTIVITY | EasyEDA native page 13/18 |
| 16 | S13_CONNECTOR_PINOUT | EasyEDA native page 14/18 |
| 17 | S14_CABLE_HARNESS | EasyEDA native page 15/18 |
| 18 | S15_TEST_POINTS | EasyEDA native page 16/18 |
| 19 | S16_UNRESOLVED_INTERFACES | EasyEDA native page 17/18 |
| 20 | S17_PROPOSED_EXTENSIONS | EasyEDA native page 18/18 |
| 21 | Component and connector reference index | Supporting table |
| 22 | Validation summary ? native EasyEDA edition | New page for this edition |
| 23 | Safety review status | Supporting report |
| 24 | Hardware BOM summary | Supporting table |
| 25 | Engineering issue register | Supporting table |

Dropped from the old book: static/reconstructed E01–E20 pages and the duplicate
integration/unresolved/proposed pages that are now covered by S00 and S16/S17.

## 3. Automated checks

| Check | Result |
|---|---|
| New PDF page count | **25** |
| EasyEDA schematic pages | **18 / 18** present |
| Old book modified | **No** |
| EasyEDA source pages | `SP_SYSTEM_EASYEDA.pdf`, 18 pages |
| Page sizes | Mixed as native: A3 (1198 × 850 pt) and A4 (849 × 602 pt); supporting pages A4/A2 |
| Vector content | Yes — pages inserted from vector PDF, no screenshots |
| Page-number overlays on supporting pages | Replaced `x of 30` with `x of 25` |
| Index | Updated to 25-page structure |
| Title/safety notice | Present on cover and index |

## 4. Known limitations

- The native EasyEDA pages are **mixed A3/A4**, so the book is not a uniform
  page size. This follows the native project.
- The native pages still carry EasyEDA's editor grid and native title block.
  They are not restyled or redrawn.
- S00_MASTER is a summary page; the detailed circuits are S01–S17.
- The supporting pages 21–25 retain their original content, only the footer
  page numbers were updated.
- This book is documentation, not an energization approval.

## 5. Safety

**HOLD — NOT RELEASED FOR ENERGISATION.**

All previous holds remain: PZEM pinout/isolation, relay module pinout/rating,
Type F/PE samples, CT orientation, DS18B20 wiring, JP1 backfeed, fuse rating,
PSU native ERC, and mains safety tests.
