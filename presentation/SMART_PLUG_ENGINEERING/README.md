# Smart Plug ESP32-S3 — Academic Presentation

Presentasi 16:9 untuk mata kuliah **Sistem Internet of Things**, Program Studi Teknik Elektro.
Isinya diagram blok, skematik EasyEDA Pro R5, pemetaan pin ESP32-S3, dan alur perancangan.

Desainnya dibuat seminimal mungkin: tiga warna, judul serif, tabel booktabs, dan gambar
tanpa bingkai. Teks slide ditulis dengan gaya laporan mahasiswa, bukan gaya presentasi
pemasaran.

## Output

| File | Keterangan |
|---|---|
| `SMART_PLUG_ESP32_S3_PRESENTATION.pptx` | 18 slide: 14 utama dan 4 appendix. Teks dan tabel dapat diedit. |
| `SMART_PLUG_ESP32_S3_PRESENTATION.pdf` | Ekspor PDF dari PowerPoint, 18 halaman. |
| `preview/slide_001.png` sampai `slide_018.png` | Render 1920 × 1080. |
| `preview/contact_sheet.png` | Contact sheet 3 × 6. |

## Struktur

```text
presentation/SMART_PLUG_ENGINEERING/
├── SMART_PLUG_ESP32_S3_PRESENTATION.pptx
├── SMART_PLUG_ESP32_S3_PRESENTATION.pdf
├── README.md
├── SOURCE_MANIFEST.md
├── TECHNICAL_VALIDATION.md
├── QUALITY_ASSURANCE.md
├── DESIGN_SYSTEM.md
├── build/
│   ├── source_code/
│   │   ├── validate.py              # cek silang GPIO dan netlist
│   │   ├── assets_prep.py           # render dan crop aset dari sumber
│   │   ├── build_deck.py            # generator PPTX
│   │   ├── render.ps1               # PPTX ke PDF dan PNG
│   │   ├── postprocess_preview.py   # rename dan contact sheet
│   │   └── qa_check.py              # QA programatik
│   └── configuration/
│       ├── asset_manifest.json
│       ├── design_tokens.json
│       └── qa_report.json
├── assets/
│   ├── block_diagram/
│   ├── flowchart/
│   ├── schematic/
│   └── pin_mapping/
└── preview/
```

## Peta slide

| # | Slide | Sumber utama |
|---|---|---|
| 01 | Cover | Laporan proyek |
| 02 | Diagram blok sistem | `02_Diagram_Blok.vsdx` (final) |
| 03 | Aliran energi, data, dan kendali | `PIN_REGISTRY.csv`, netlist, S01/S06/S07/S08 |
| 04 | Peta skematik EasyEDA Pro R5 | `SYSTEM_STATUS.md`, `VALIDATION_REPORT.md` |
| 05 | Input AC dan proteksi | S01, BOM PSU |
| 06 | Catu daya 5 V | S02, S03 |
| 07 | Pengukuran daya PZEM | S06, S07 |
| 08 | Kendali relay | S08, registry |
| 09 | ESP32-S3 dan periferal | S05, `board_config.h` |
| 10 | Pemetaan pin pada header | E07, S05, registry |
| 11 | Tabel pemetaan GPIO | `FIRMWARE_GPIO_MAPPING.csv`, registry |
| 12 | Alur perancangan | `01_Flowchart_Perancangan.vsdx` (final) |
| 13 | Hubungan tahapan dan artefak | Laporan proyek, validasi |
| 14 | Status dan kesimpulan | `SYSTEM_STATUS.md`, `VALIDATION_REPORT.md`, S16 |
| A1 | Ringkasan netlist | `easyeda_netlist.json` |
| A2 | Pinout konektor | `CONNECTOR_REGISTRY.csv`, S13 |
| A3 | Interface yang belum terselesaikan | S16, `ENGINEERING_ISSUES.csv` |
| A4 | Sumber artefak | Manifest proyek |

## Dependensi

Dibangun dan diuji pada Windows dengan:

- Python 3.11
- `python-pptx` 1.0.2
- PyMuPDF 1.28.6
- Pillow dan NumPy
- Microsoft PowerPoint 16 untuk ekspor PDF dan render PNG

Microsoft Visio tidak diperlukan untuk build ulang. Diagram blok dan flowchart memakai
ekspor PNG 300 dpi resmi dari folder `HASIL/VISIO`.

Tidak ada dependensi JavaScript tambahan. PptxGenJS tidak dipakai.

## Build ulang

Jalankan dari root repository:

```powershell
# 1. Validasi teknis (160 pemeriksaan)
& "$env:LOCALAPPDATA\hermes\hermes-agent\venv\Scripts\python.exe" presentation\SMART_PLUG_ENGINEERING\build\source_code\validate.py

# 2. Render dan crop aset dari sumber
& "$env:LOCALAPPDATA\hermes\hermes-agent\venv\Scripts\python.exe" presentation\SMART_PLUG_ENGINEERING\build\source_code\assets_prep.py

# 3. Bangun PPTX
& "$env:LOCALAPPDATA\hermes\hermes-agent\venv\Scripts\python.exe" presentation\SMART_PLUG_ENGINEERING\build\source_code\build_deck.py

# 4. Ekspor PDF dan preview 1920 x 1080
powershell -ExecutionPolicy Bypass -File presentation\SMART_PLUG_ENGINEERING\build\source_code\render.ps1

# 5. QA programatik
& "$env:LOCALAPPDATA\hermes\hermes-agent\venv\Scripts\python.exe" presentation\SMART_PLUG_ENGINEERING\build\source_code\qa_check.py
```

Jika `python` di PATH sudah memiliki `python-pptx`, PyMuPDF, Pillow, dan NumPy, perintah
dapat disederhanakan menjadi `python <script>`.

## Catatan

- File sumber `.vsdx`, `.eprj3`, CSV, dan JSON hanya dibaca. Tidak ada yang diubah.
- Desain memakai tiga warna: putih `#FFFFFF`, hitam `#141414`, dan navy `#1F3A5F`.
  Abu-abu yang muncul adalah tint hitam, bukan warna keempat.
- Font: Georgia untuk judul, Segoe UI untuk isi, Consolas untuk nilai teknis.
- Status validasi fisik 230 VAC adalah HOLD. Presentasi ini tidak menyatakan perangkat
  aman, siap produksi, atau siap diberi tegangan jaringan.
- Skematik berasal dari proyek EasyEDA Pro R5 (`REV_D_CORE_ONLY`), 18 halaman.
  Halaman S16 dan S17 tidak ditampilkan sebagai rangkaian yang sudah terpasang.
- Tabel pemetaan GPIO dan pinout konektor adalah tabel PowerPoint native yang dapat diedit.
