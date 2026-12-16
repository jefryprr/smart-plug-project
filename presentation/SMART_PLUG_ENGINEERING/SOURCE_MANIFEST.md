# Source Manifest — Smart Plug ESP32-S3 Presentation

Semua artefak di bawah dibaca dari repository aktif. Tidak ada file sumber yang diubah.
Hierarki keputusan:

1. `system-electrical-documentation/` — kanonik untuk skematik, netlist, pin registry, dan status.
2. `firmware/main/board_config.h` — kanonik untuk definisi GPIO firmware.
3. `LAPORAN MATA KULIAH IOT/HASIL/VISIO/` — kanonik untuk diagram blok dan flowchart final.
4. `LAPORAN MATA KULIAH IOT/HASIL/Laporan Project - Smart Plug ESP32-S3.pdf` — konteks akademik, abstrak, dan angka uji host.

## 1. Diagram blok

| Item | Nilai |
|---|---|
| Lokasi | `LAPORAN MATA KULIAH IOT/HASIL/VISIO/02_Diagram_Blok.vsdx` dan `.png` |
| Jenis | Visio final, 1 halaman, 300 dpi PNG |
| Versi | Final paket laporan (`HASIL`) |
| Status | Final untuk presentasi; bukan bukti validasi fisik |
| Relevansi | Slide 02 |
| Alasan | File yang dipakai pada paket laporan final; PNG 300 dpi tajam |
| Konflik | `VISIO/02_Diagram_Blok_v4…v10.vsdx` adalah iterasi kerja. `02_Diagram_Blok_Mono2.vsdx` adalah versi kerja sebelum DS18B20. Final `HASIL/VISIO/02_Diagram_Blok.vsdx` sekarang memuat DS18B20 pada GPIO11; versi lama disimpan sebagai `02_Diagram_Blok_pre_ds18b20.vsdx`. |
| Catatan | Diagram memisahkan domain mains dan SELV dan sudah memuat DS18B20 pada GPIO11. Rincian fuse/TCO tidak dimuat; rincian itu diambil dari S01/S02. |

## 2. Flowchart

| Item | Nilai |
|---|---|
| Lokasi | `LAPORAN MATA KULIAH IOT/HASIL/VISIO/01_Flowchart_Perancangan.vsdx` dan `.png` |
| Jenis | Visio final, 1 halaman, 300 dpi PNG |
| Versi | Final paket laporan (`HASIL`) |
| Status | Final; flowchart **perancangan**, bukan runtime firmware |
| Relevansi | Slide 12 dan 13 |
| Alasan | Satu-satunya flowchart pada paket final; 8 tahap |
| Konflik | PNG final byte-identik dengan `VISIO/01_Flowchart_Mono3.png` (SHA-256 `a363d8ff…`). Tidak ada perbedaan semantik. |
| Catatan | Tidak diubah, tidak digambar ulang. Arah panah dan urutan dipertahankan. |

## 3. Skematik EasyEDA Pro R5

| Item | Nilai |
|---|---|
| Lokasi proyek | `system-electrical-documentation/01_EASYEDA_NATIVE_PROJECT/SMARTPLUG-V2-SYSTEM-EE-R5.eprj3/` |
| File proyek | `SMARTPLUG-V2-SYSTEM-EE-R5.eprj3` (deskriptor di dalam folder) |
| Halaman | 18: `sch/Schematic1/S00_MASTER.esch2` … `S17_PROPOSED_EXTENSIONS.esch2` |
| PDF | `PROJECT_EXPORT/PDF/SP_SYSTEM_EASYEDA.pdf` — 18 halaman, SHA-256 `9f9f20de…` |
| Netlist | `EXPORTED_NETLIST/easyeda_netlist.json` dan `.csv` |
| Versi | `REV_D_CORE_ONLY / DOC-A`, dibuat 2026-12-06 |
| Status | `GENERATED, REOPENED, NETLIST VERIFIED`; DRC 0 error / 5 warning; fisik HOLD |
| Relevansi | Slide 04–09, A1, A2 |
| Alasan | Proyek native kanonik dengan netlist yang dapat diverifikasi |
| Konflik | `unified-system-schematic/02_EASYEDA_NATIVE/PROJECT*` adalah varian single-sheet/optimized, bukan proyek R5. `unified-schematic-reconstructed/` berstatus PARTIAL/HOLD dan **tidak** dipakai. |

### Peta 18 halaman

| Hal. | Sheet | Isi | Dipakai |
|---:|---|---|---|
| 01 | S00_MASTER | Ringkasan sistem dan indeks | Slide 04 (konteks) |
| 02 | S01_AC_INPUT_PROTECTION | Plug, TB1, F1, MOV, TCO, TB2, X1 | Slide 05 |
| 03 | S02_PSU_BOARD | HLK-5M05, PTC, TVS, C1/C2 | Slide 06 |
| 04 | S03_DC_DISTRIBUTION | J5/J6/J7 5 V | Slide 06 |
| 05 | S04_CARRIER_POWER | J8, JP1, C1/C2 carrier | Tidak tampil; dirujuk di teks |
| 06 | S05_ESP32_MAPPING | J1A/J1B, U1 44 pin | Slide 09, 10 |
| 07 | S06_PZEM_MEASUREMENT | U2, CT1, J2, R4/R5 | Slide 07 |
| 08 | S07_UART_LEVEL_INTERFACE | 74HCT125, C3 | Slide 07 |
| 09 | S08_RELAY_DRIVER | R1/R2/C4/Q1, J3 | Slide 08 |
| 10 | S09_OUTPUT_SWITCHING | K1, kontak L/N | Slide 08 (pin map native) |
| 11 | S10_BUTTON_UI | R8, J6, SW1 | Tidak tampil; fakta slide 09 |
| 12 | S11_EXTERNAL_MODULES | DS18B20, R9 | Tidak tampil; fakta slide 09 |
| 13 | S12_INTERBOARD_CONNECTIVITY | J5/J8, kabel 5 V | Tidak tampil; A1 |
| 14 | S13_CONNECTOR_PINOUT | Daftar pin konektor | A2 |
| 15 | S14_CABLE_HARNESS | Wire schedule | Tidak tampil |
| 16 | S15_TEST_POINTS | TP1/TP2/TP4/TP5 | Tidak tampil |
| 17 | S16_UNRESOLVED_INTERFACES | U-01…U-10 | A3 |
| 18 | S17_PROPOSED_EXTENSIONS | Usulan, belum diimplementasikan | Tidak tampil |

> Halaman S16 dan S17 sengaja tidak divisualkan sebagai rangkaian. S17 adalah usulan, bukan fitur terpasang.

## 4. Mapping pin

| Item | Nilai |
|---|---|
| Lokasi | `system-electrical-documentation/06_SYSTEM_DATA/FIRMWARE_GPIO_MAPPING.csv`, `PIN_REGISTRY.csv`, `PIN_REGISTRY.json` |
| Jenis | Tabel firmware dan registry 225 pin |
| Status | Firmware map: v1.0 user-confirmed. Registry: 225 pin, 134 terpetakan |
| Relevansi | Slide 03, 09, 10, 11, A1, A2 |
| Alasan | Sumber terstruktur; netlist memverifikasi 134/134 pin |
| Konflik | `hardware/interfaces/gpio_map.md/.csv/.yaml` adalah era KiCad REV_D. Tidak dipakai sebagai acuan terbaru. |
| Visual | `E07_ESP32_S3_FULL_PIN_MAPPING.pdf` (tabel 44 pin + socket mapping) |
| Konflik pinout | Urutan pin PZEM (`U2`) dan modul relay (`K1`) adalah asumsi proyek; ditandai HOLD di slide 07/08 dan A3. |

## 5. Komponen, rating, dan status

| Item | Nilai |
|---|---|
| BOM PSU | `assembly_documentation/02_psu_pcb/11_bom/PSU_PURCHASING_BOM.csv` |
| BOM carrier | `assembly_documentation/01_carrier_pcb/11_bom/CARRIER_PURCHASING_BOM.csv` |
| Status sistem | `system-electrical-documentation/00_START_HERE/SYSTEM_STATUS.md` |
| Validasi | `system-electrical-documentation/09_VALIDATION/VALIDATION_REPORT.md` |
| Issue | `system-electrical-documentation/09_VALIDATION/ENGINEERING_ISSUES.csv`, S16 |
| Firmware | `firmware/main/board_config.h` |
| Relevansi | Rating fuse/TCO/PTC/TVS, GPIO, dan status HOLD |

### Konflik yang didokumentasikan

1. **TF1: TCO vs footprint fuse holder.** Simbol/footprint pada S01 memakai label `4A5X20保险管座` (fuse holder 5×20), sedangkan BOM E-014 mendefinisikan TF1 sebagai **TCO 96 °C**. Presentasi memakai penamaan BOM (TCO) dan menandai rating sebagai PROVISIONAL/HOLD. Perbedaan simbol-footprint ini tidak diubah.
2. **6 A vs 8 A.** Beberapa dokumen menyebut 8 A; BOM dan validasi menetapkan **6 A kontinu** karena holder BLX-A 6,3 A. Slide memakai 6 A.
3. **PZEM pin order.** Urutan `[L, N, CT, CT, 5V, GND, TX, RX]` adalah asumsi proyek dan belum diverifikasi pada modul fisik (S13, S16 U-01).
4. **K1 pin order.** Urutan `[VCC, GND, IN1, IN2, COM1, NO1, COM2, NO2]` adalah asumsi proyek (S16 U-02).
5. **Skematik net-label.** Halaman EasyEDA R5 mengandalkan net label, bukan kabel kontinu. Gambar pada slide adalah crop dari halaman asli; aliran pada slide 03 dijelaskan ulang secara native dari registry/netlist, bukan dengan mengubah halaman.
6. **Board v1.0 vs v1.1.** GPIO48 untuk RGB v1.0; v1.1 memakai GPIO38. Proyek memakai v1.0 (user-confirmed), clone/kompatibel dimungkinkan.
7. **Foto/3D enclosure.** Tidak ada render enclosure final yang dipakai; presentasi fokus pada empat materi yang diminta, bukan klaim mekanis.

## 6. Aset turunan

| Aset | Sumber | Metode |
|---|---|---|
| `assets/block_diagram/02_Diagram_Blok.png` | HASIL/VISIO | Salinan langsung, 300 dpi |
| `assets/flowchart/01_Flowchart_Perancangan.png` | HASIL/VISIO | Salinan langsung, 300 dpi |
| `assets/schematic/S01_input_row.png` | PDF hal. 2 | Render 400 dpi, clip baris atas, bersihkan grid |
| `assets/schematic/S01_protection_row.png` | PDF hal. 2 | Render 400 dpi, clip baris bawah |
| `assets/schematic/S02_top.png` | PDF hal. 3 | Render 400 dpi, clip PS1/F2/D1 |
| `assets/schematic/S03_dc_distribution.png` | PDF hal. 4 | Render 400 dpi, clip J5/J6/J7 |
| `assets/schematic/S05_esp32.png` | PDF hal. 6 | Render 400 dpi, clip J1A/U1/J1B |
| `assets/schematic/S06_top.png` | PDF hal. 7 | Render 400 dpi, clip U2/CT1/J2 |
| `assets/schematic/S07_uart.png` | PDF hal. 8 | Render 400 dpi, clip U9/C3 |
| `assets/schematic/S08_driver.png` | PDF hal. 9 | Render 400 dpi, clip R1/R2/C4/Q1 |
| `assets/schematic/S08_j3.png` | PDF hal. 9 | Render 400 dpi, clip J3 |
| `assets/pin_mapping/E07_socket_map.png` | E07 PDF | Render 450 dpi, clip panel socket mapping |

Semua crop mempertahankan label, pin, dan simbol asli. Grid EasyEDA yang sangat tipis dibersihkan dengan threshold agar tidak mengganggu proyeksi; tidak ada garis rangkaian yang dihapus.

## 7. Hasil build

| File | Ukuran | Catatan |
|---|---:|---|
| `SMART_PLUG_ESP32_S3_PRESENTATION.pptx` | ± 0,38 MB | 18 slide, gambar tertanam |
| `SMART_PLUG_ESP32_S3_PRESENTATION.pdf` | ± 0,83 MB | 18 halaman |
| `preview/slide_001.png` … | 1920 × 1080 | Render PowerPoint 16 |
| `build/configuration/qa_report.json` | — | 0 issue |

Hash file sumber yang dipakai untuk verifikasi kesetaraan:

```text
01_Flowchart_Perancangan.png  a363d8ff15f15fcf…  (identik dengan 01_Flowchart_Mono3.png)
02_Diagram_Blok.vsdx          554b8acaea013196…  (final, sudah memuat DS18B20)
SP_SYSTEM_EASYEDA.pdf         9f9f20de444f4c2a…
FIRMWARE_GPIO_MAPPING.csv     a7fd406efbb2fe07…
PIN_REGISTRY.csv              816897a30d419fb5…
```
