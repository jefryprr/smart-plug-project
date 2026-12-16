# LAPORAN AKHIR — UNIFIED SINGLE-SHEET SMART PLUG

**Status:** `UNIFIED DOCUMENTATION GENERATED — ENGINEERING HOLD`
**Status optimized:** `OPTIMIZED LAYOUT GENERATED — ENGINEERING HOLD`
**Tanggal:** 2026-12-06

> **Versi optimized:** PDF/SVG/PNG ada di `01_MASTER_DRAWING_OPTIMIZED/`;
> project native di `02_EASYEDA_NATIVE/PROJECT_OPTIMIZED/`. Ringkasan:
> canvas 4676 × 1900 (area -42.5%), density +73.9%, stub wire -31.2%,
> 7 direct link dipertahankan, netlist 0 mismatch, reopen PASS.
> Laporan: `04_VALIDATION/LAYOUT_OPTIMIZATION_REPORT.md` dan
> `04_VALIDATION/VALIDATION_REPORT_OPTIMIZED.md`.
**Revisi hardware:** REV_D_CORE_ONLY
**Revisi dokumentasi:** DOC-A

---

## 1. Source dan revision

| Item | Nilai |
|---|---|
| Source revision | REV_D_CORE_ONLY |
| Carrier PCB | `hardware/kicad/smartplug.kicad_pcb` |
| PSU PCB | `hardware/kicad/psu_rev_d.kicad_pcb` |
| Carrier SHA-256 | `baeef30f1bf0ff1bb7ddfb49a8c64d37312be24931f3f63243361bbc8676befe` |
| PSU SHA-256 | `b02657feeb968879c1f470fd06be188e7b6bb1a174d19f154d1c0badc5f91f4e` |
| Main harness | `hardware/wiring/main_harness.yaml` |
| Metering harness | `hardware/wiring/metering_harness.yaml` |
| Referensi multi-sheet | `system-electrical-documentation/` (18 halaman, tidak diubah) |

Checksum PCB **sama** dengan baseline sebelumnya. Tidak ada perubahan PCB,
routing, footprint, atau firmware.

## 2. Toolchain

| Item | Nilai |
|---|---|
| EasyEDA Pro | **4.1.105.0339a6cd** |
| EasyEDA API | `eda` 0.3.78 |
| EasyEDA MCP | **tidak digunakan** |
| Official CLI | `open`, `invoke`, `session close` |
| Native format | EasyEDA Pro folder project (`.eprj3` + `sch/*.esch2`) |
| Python | 3.11 (`.venv`) |
| Library | PyMuPDF, Pillow, ReportLab (inherited), csv/json/hashlib |

## 3. Deliverable aktual

### Master drawing

```text
C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2\unified-system-schematic\01_MASTER_DRAWING\SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.pdf
C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2\unified-system-schematic\01_MASTER_DRAWING\SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.svg
C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2\unified-system-schematic\01_MASTER_DRAWING\SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.png
C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2\unified-system-schematic\01_MASTER_DRAWING\SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC_PREVIEW.png
```

### Native EasyEDA

```text
C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2\unified-system-schematic\02_EASYEDA_NATIVE\PROJECT\SMART_PLUG_UNIFIED_SINGLE_SHEET\SMART-PLUG-UNIFIED-SINGLE-SHEET.eprj3
```

### Validasi

```text
C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2\unified-system-schematic\04_VALIDATION\VALIDATION_REPORT.md
C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2\unified-system-schematic\04_VALIDATION\VALIDATION_RESULTS.json
C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2\unified-system-schematic\04_VALIDATION\NETLIST_COMPARISON.csv
C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2\unified-system-schematic\04_VALIDATION\SINGLE_SHEET_EQUIVALENCE.json
C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2\unified-system-schematic\04_VALIDATION\ENGINEERING_ISSUES.csv
C:\Users\JEFRY PRATAMA\Zed\SMART-PLUG-V2\unified-system-schematic\04_VALIDATION\ACCEPTANCE_TESTS.json
```

## 4. Single-sheet result

| Item | Nilai |
|---|---:|
| PDF page count | **1** |
| PDF page size | **1190.0 × 841.9 mm** (A0 landscape) |
| EasyEDA schematic document | **1** (`UNIFIED`) |
| EasyEDA schematic sheet | **1** (`SHEET_1`) |
| Canvas | **4676 × 3304** unit (10 mil) |
| Total electrical components | **46** |
| Total devices | **21** |
| Total symbol pins | **225** |
| Total mapped pins | **134** |
| Pin NC / tidak ter-map | **91** (diklasifikasikan) |
| Total connectors | **17** |
| Total nets | **23** |
| Total native wire | **141** (134 stub + 7 direct) |
| Total native net label | **134** |
| External cable assemblies | **16** (17 conductor entries) |
| Unresolved HOLD items | **9** |
| Engineering issues register | **27** (18 inherited + 9 unified) |

## 5. Hasil validasi

| Validasi | Hasil |
|---|---|
| Component coverage | **PASS** 46/46 |
| Pin coverage | **PASS** 225/225 classified |
| Netlist mismatch | **PASS** 0 / 134 mapped |
| Net count | **PASS** 23 |
| Equivalence vs project 18 halaman | **PASS** 225 endpoint identik |
| Reopen native project | **PASS** 1 doc / 1 sheet / 46 komponen |
| Netlist setelah reopen | **PASS** 0 perbedaan |
| PDF vector | **PASS** 0 embedded raster, 1679 vector drawing |
| SVG | **PASS** valid XML, viewBox 4697 × 3325 |
| PNG | **PASS** 14055 × 9944 (300 DPI) |
| PDF clipping | **PASS** seluruh text di dalam halaman |
| DRC EasyEDA | **0 error, 5 warning** |
| PSU native ERC | **NOT EXECUTED / NOT AVAILABLE** |
| Source integrity | **PASS** checksum PCB tidak berubah |
| Visual print readability | **HOLD** (zoom-readable; cetak A0 penuh belum diverifikasi) |
| Direct wiring density | **HOLD** (7 direct link; sisanya net label) |
| Safety | **HOLD** |

## 6. Direct wiring dan batasannya

Tujuh koneksi memakai native direct wire:

1. `K1.6 → X1.1` — `LOAD_L`
2. `K1.8 → X1.2` — `LOAD_N`
3. `Q1.3 → J3.3` — `RELAY_IN`
4. `U9.3 → J2.2` — `PZEM_RX_5V`
5. `R4.1 → J2.3` — `PZEM_TX_5V`
6. `CT1.1 → U2.3` — `CT_P`
7. `CT1.2 → U2.4` — `CT_N`

Sisanya memakai native net label. Ini bukan koneksi grafis: netlist EasyEDA
membuktikan seluruh 134 pin ter-map. Namun untuk kepatuhan penuh terhadap
prioritas direct wiring, statusnya tetap **HOLD**, bukan PASS.

## 7. ERC / DRC

- EasyEDA DRC: **0 error, 5 warning**.
- Warning: 1 `ATTRMATCHCODE` (`C1_PSU` vs `C1`) dan 4 grup
  `CHECKFLOATPIN` untuk pin NC/mechanical yang memang disengaja.
- Tidak ada warning yang dihapus atau diubah menjadi no-connect marker untuk
  memaksa PASS.
- PSU tidak memiliki native designer schematic/ERC; ini tetap HOLD.

## 8. Reopen dan editability

- Project disimpan, ditutup, lalu dibuka ulang dari copy folder.
- Hasil: 1 schematic, 1 page, 46 komponen, 225 pin, 134 mapped, 23 net.
- Netlist sebelum vs sesudah reopen: **identik** (0 diff).
- Editability: update property `TB1` → readback → revert **PASS**;
  add/remove text **PASS**.
- Catatan: copy folder mendapat **project UUID baru** dari EasyEDA; schematic
  UUID, page UUID, dan netlist tetap.

## 9. Visual QA

- Full-canvas dan 4 tile (160 dpi) diperiksa.
- Tidak ada komponen atau teks yang terpotong di tepi halaman.
- Defect kosmetik:
  - Komposisi A0 sparse.
  - Nama pin panjang `U1`/`U9` dapat overlap dengan label saat zoom normal.
- Title-block `Size` sudah diperbaiki menjadi `A0` dan diverifikasi readback.
- **HOLD:** readability cetak A0 penuh belum diverifikasi.

## 10. Safety

**HOLD — QUALIFIED ELECTRICAL ENGINEERING REVIEW REQUIRED.**

Tidak ada approval energization, tidak ada approval perakitan, dan tidak ada
klaim keselamatan mains. HOLD yang masih terbuka:

1. PZEM-004T V4 pin order / UART direction / isolasi batch.
2. Relay module K1 pinout / level / rating kontak.
3. Type F plug/socket/PE stud dan PE continuity.
4. CT ratio / orientasi / clamp position.
5. DS18B20/R9 off-board dan kabel.
6. JP1/USB backfeed.
7. Rating fuse holder 8 A vs 6.3 A / 6 A.
8. PSU native ERC.
9. Creepage/clearance/hipot/leakage/thermal/PE bonding/load test.

## 11. Preservasi

- `system-electrical-documentation/` tidak diubah.
- 18-page native project, 24 engineering drawings, 30-page master book,
  BOM, connector pinout, cable schedule, dan validation sebelumnya tetap ada.
- Tidak ada commit/push.
- Deliverable unified berada sepenuhnya di `unified-system-schematic/`.
