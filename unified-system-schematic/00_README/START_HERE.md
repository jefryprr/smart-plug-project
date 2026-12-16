# START HERE — UNIFIED SMART PLUG SYSTEM ELECTRICAL SCHEMATIC

**Status deliverable: `UNIFIED DOCUMENTATION GENERATED — ENGINEERING HOLD`**

> **Versi optimized tersedia.** Lihat `OPTIMIZED_README.md`. File optimized ada
> di `01_MASTER_DRAWING_OPTIMIZED/` dan project native optimized ada di
> `02_EASYEDA_NATIVE/PROJECT_OPTIMIZED/`. Versi A0 lama tetap disimpan sebagai
> backup.

Dokumen ini adalah titik masuk untuk paket unified single-sheet Smart Plug V2.
Paket lama `system-electrical-documentation/` **tidak diubah** dan tetap menjadi
referensi multi-sheet 18 halaman. Paket ini adalah deliverable tambahan.

## 1. File utama

| Deliverable | Path |
|---|---|
| Master PDF (1 halaman, vector) | `01_MASTER_DRAWING/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.pdf` |
| Master SVG (1 halaman, vector) | `01_MASTER_DRAWING/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.svg` |
| Master PNG (300 DPI) | `01_MASTER_DRAWING/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.png` |
| Preview PNG | `01_MASTER_DRAWING/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC_PREVIEW.png` |
| Monochrome PNG | `01_MASTER_DRAWING/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC_MONOCHROME.png` |
| Native EasyEDA project | `02_EASYEDA_NATIVE/PROJECT/SMART_PLUG_UNIFIED_SINGLE_SHEET/` |
| Native project index | `.../SMART-PLUG-UNIFIED-SINGLE-SHEET.eprj3` |
| Native netlist | `03_CONNECTIVITY_DATA/easyeda_unified_netlist_reopened.json` |
| Validation report | `04_VALIDATION/VALIDATION_REPORT.md` |
| Acceptance results | `04_VALIDATION/ACCEPTANCE_TESTS.json` |
| Engineering issue register | `04_VALIDATION/ENGINEERING_ISSUES.csv` |

## 2. Angka aktual

| Item | Nilai |
|---|---:|
| Halaman PDF | **1** |
| Schematic document EasyEDA | **1** (`UNIFIED`) |
| Schematic sheet EasyEDA | **1** (`SHEET_1`) |
| Canvas EasyEDA | 4676 × 3304 unit (A0 landscape) |
| Ukuran PDF | 1190.0 × 841.9 mm |
| Komponen | **46 / 46** |
| Pin simbol | **225** |
| Pin ter-map | **134 / 134** |
| Pin NC / tidak ter-map | 91 (diklasifikasikan) |
| Net | **23** |
| Konektor | 17 |
| Kabel / cable assembly | 16 |
| Native net label | 134 |
| Native wire (stub) | 134 |
| Native direct wire tambahan | 7 |
| Functional zone boundary | 13 |
| DRC EasyEDA | 0 error, 5 warning |
| Netlist mismatch | **0** |
| Reopen test | **PASS**, netlist identik |
| Equivalence vs project 18 halaman | **PASS**, endpoint map identik |
| Acceptance tests | **22 PASS, 0 FAIL, 2 HOLD** (external wiring, print readability) |

## 3. Yang sudah tervalidasi

- Seluruh 46 komponen dan 134 pin ter-map ada di satu sheet.
- Netlist unified identik dengan netlist project multi-sheet sebelumnya
  (225 endpoint, 134 ter-map, 23 net).
- Project native disimpan, ditutup, lalu dibuka ulang dari copy folder;
  jumlah schematic = 1, page = 1, komponen = 46, mismatch = 0.
- PDF tepat 1 halaman, vector, tanpa gambar raster di dalam PDF.
- SVG valid, viewBox 4697 × 3325, tidak ada asset eksternal.
- PNG 14055 × 9944 (300 DPI dari PDF vector).
- Source PCB tidak berubah:
  - carrier `baeef30f1bf0ff1bb7ddfb49a8c64d37312be24931f3f63243361bbc8676befe`
  - PSU `b02657feeb968879c1f470fd06be188e7b6bb1a174d19f154d1c0badc5f91f4e`

## 4. Yang masih HOLD

Deliverable ini **bukan approval keselamatan listrik** dan **bukan izin
energization**. HOLD utama yang tampil di schematic dan di register:

1. PZEM-004T V4 pin order, arah UART, dan isolasi batch belum diverifikasi.
2. Relay module K1 pinout, level aktif, dan rating kontak belum diverifikasi.
3. Type F plug/socket/PE stud belum diukur; PE continuity/bonding belum diuji.
4. CT1 ratio/orientasi/clamp position belum diverifikasi.
5. DS18B20/R9 off-board; kabel dan pull-up belum diuji.
6. JP1/USB backfeed policy belum diuji.
7. Konflik rating fuse holder 8 A vs 6.3 A / 6 A belum ditutup.
8. PSU tidak punya native designer schematic/ERC.
9. Creepage, clearance, hipot, leakage, thermal rise, PE bonding, dan load test
   belum dijalankan.

## 5. Batas direct wiring

Tujuh koneksi menggunakan **native direct wire**:

- `K1.6 → X1.1` (`LOAD_L`)
- `K1.8 → X1.2` (`LOAD_N`)
- `Q1.3 → J3.3` (`RELAY_IN`)
- `U9.3 → J2.2` (`PZEM_RX_5V`)
- `R4.1 → J2.3` (`PZEM_TX_5V`)
- `CT1.1 → U2.3` (`CT_P`)
- `CT1.2 → U2.4` (`CT_N`)

Sisanya menggunakan **native net label** dengan scope global pada satu sheet.
Ini keputusan keterbacaan dan pengendalian net, bukan pengganti konektivitas:
seluruh 134 pin ter-map tetap terbukti terhubung oleh netlist EasyEDA.
Keterbatasan ini dicatat sebagai **HOLD kualitas gambar**, bukan PASS.

## 6. Cara membuka

Lihat `02_EASYEDA_NATIVE/OPENING_INSTRUCTIONS.md`. Buka file
`SMART-PLUG-UNIFIED-SINGLE-SHEET.eprj3` dengan EasyEDA Pro 4.1.105 atau lebih
baru. Jangan menjalankan “Update PCB” dari schematic ini.

## 7. Preservasi

- `system-electrical-documentation/` tidak diubah.
- PCB, routing, footprint, dan firmware tidak diubah.
- Tidak ada commit/push yang dilakukan.
- Semua pekerjaan unified berada di `unified-system-schematic/`.
