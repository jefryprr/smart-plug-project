# Source Register

Date: 2026-12-04

| File | Applies to | Source | Status / limit |
|---|---|---|---|
| `datasheets/blx-a_A-2584.pdf` | PSU F1 fuse holder | Tayda A-2584 BLX-A drawing | Reference; exact sample still to measure |
| `datasheets/hlk-5m05_distributor.pdf` | PSU PS1 | Hi-Link HLK-5M05 distributor copy | Batch certificate/isolation still unverified |
| `datasheets/hlk-5m05_distributor.txt` | PSU PS1 | Text extract of the distributor copy | Reference only |
| `datasheets/jst_xh.pdf` | Carrier/PSU JST connectors | JST XH series | Reference; exact housing/keying verify |
| `datasheets/handsontec_2ch_relay.pdf` | Off-board relay | Handsontec 2-channel relay drawing | Generic reference; purchased module may differ |
| `datasheets/handsontec_2ch_relay.txt` | Off-board relay | Text extract | Reference only |
| `datasheets/omron_b3f.pdf` | Off-board button | Omron B3F | Reference; purchased button may differ |
| `datasheets/sefuse_sf_e.pdf` | PSU TF1 | SEFUSE SF/E | Reference; purchased part is generic 96 C TCO |
| `datasheets/tdk_siov_standard.pdf` | PSU MOV1 | TDK SIOV standard | Reference; purchased part is generic 10D271K |
| `datasheets/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf` | Carrier ESP32 | Espressif WROOM-1 module | Module reference; DevKitC-1 board is an off-board module |
| `datasheets/pzem_004t_specification_archive.txt` | Off-board PZEM | Archived PZEM-004T specification | Archive may not match purchased V4 batch |
| `datasheets/pzem_004t_specification_archive.docx` | Off-board PZEM | Archived specification | Same limit as above |
| `datasheets/vishay_1n4007.pdf` | Conflicting BOM reference | Vishay 1N4007 | **Not used on PSU D1**; D1 is SMBJ5.0A. Kept to document the BOM conflict. |
| `datasheets/meanwell_irm-05.pdf` | Alternative PSU module | Mean Well IRM-05 | Not the purchased part; reference only |

## Not present locally

- Exact SMBJ5.0A datasheet/batch marking.
- Exact 74HCT125D quad-buffer datasheet (the local library has a different single-gate variant).
- Exact AO3400A batch datasheet.
- Exact 10D271K and 96 C TCO datasheets for the purchased generic parts.
- Exact KF129-2P body/retention drawing.
- Exact PSU radial 100 uF/10 V capacitor datasheet.
- Manufacturer STEP models for the exact purchased modules.

## Rule

Inclusion of a reference does not approve the purchased batch. See `audit/MISSING_INFORMATION_REPORT.md` and `audit/DISCREPANCY_REPORT.md`.
