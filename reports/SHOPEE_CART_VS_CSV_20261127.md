# Shopee Cart vs CSV — 2026-11-27

**Sumber CSV:** `bom/CORE_ONLY_SHOPEE_SHOPPING_LIST.csv`  
**Sumber cart:** `reports/shopee_cart_realtime_20261127.json` (Shopee MCP, cart real-time)  
**Status:** perbandingan, belum checkout.

## Ringkasan

| Metrik | CSV | Cart real-time |
|---|---:|---:|
| Baris/line | 45 priced | 25 line |
| Qty total | 141 | 755 |
| Subtotal | **Rp635,974** | **Rp530,058** |
| Tanpa PCB service RAFTECH | — | **Rp218,730** |

- **10 baris cocok** (9 exact model, 1 varian beda: 100 µF 10 V vs 25 V).
- **35 baris CSV tidak ada di cart**, nilai **Rp592,469**.
- **15 baris cart tidak ada di CSV**, nilai **Rp435,275**.
- Baris yang cocok: CSV Rp43,505 vs cart Rp94,783 — cart membeli qty lebih banyak sekitar **Rp51,278**.

## Baris yang cocok

| No | Ref | Nama | CSV qty × harga | Cart qty × harga | Beda |
|---:|---|---|---:|---:|---|
| 4 | K1 / E-010 | Modul relay 2 channel 5 V optocoupler | 1 × Rp13900 | 1 × Rp13900 | qty +0, harga +0  |
| 6 | Q1 / E-008 | AO3400A MOSFET | 3 × Rp2597 | 4 × Rp2597 | qty -1, harga +0  |
| 14 | D1 / E-051 | SMBJ5.0A TVS diode | 2 × Rp927 | 10 × Rp927 | qty -8, harga +0  |
| 46 | HS1 / E-043 | Heat-shrink tubing 5 mm | 2 × Rp2000 | 5 × Rp2000 | qty -3, harga +0  |
| 52 | D? / E-015 | 1N4007 diode | 1 × Rp4000 | 2 × Rp4000 | qty -1, harga +0  |
| 53 | R1 / E-016 | Resistor 1 kΩ 0805 | 10 × Rp125 | 75 × Rp125 | qty -65, harga +0  |
| 55 | R4, R8 / E-018A, E-018E | Resistor 10 kΩ 0805 | 10 × Rp107 | 100 × Rp107 | qty -90, harga +0  |
| 56 | R5 / E-018B | Resistor 20 kΩ 0805 | 10 × Rp114 | 100 × Rp114 | qty -90, harga +0  |
| 57 | C1 / E-019 | Kapasitor 100 µF 10 V | 2 × Rp250 | 15 × Rp250 | qty -13, harga +0 varian 25 V |
| 58 | C2, C3 / E-020, E-020A | Kapasitor 100 nF 50 V MLCC | 1 × Rp8000 | 1 × Rp8000 | qty +0, harga +0  |

## Baris CSV yang hilang dari cart

| No | Ref | Nama | Qty | Total CSV |
|---:|---|---|---:|---:|
| 1 | U1 / E-001 | ESP32-S3-DevKitC-1 N16R8 v1.0 | 1 | Rp117,114 |
| 2 | U2 / E-002 | PZEM-004T V4.0 100 A CT | 1 | Rp150,000 |
| 3 | PS1 / E-003 | Hi-Link HLK-5M05 | 1 | Rp30,000 |
| 5 | U9 / E-009 | 74HCT125D SMD (SOP-14) | 1 | Rp10,000 |
| 5a | AD1 / E-009A | Adapter SOP14 ke DIP14 | 1 | Rp3,113 |
| 7 | SW1 / E-023 | Tactile pushbutton 6x6x5 mm | 10 | Rp2,500 |
| 8 | SW1 cap | Cap tactile 6x6 tinggi 15 mm | 1 | Rp500 |
| 9 | F1 / E-011 | Fuse 5x20 mm 6.3 A 250 VAC slow-blow (Littelfuse 215) | 2 | Rp5,400 |
| 10 | FH1 / E-012 | PCB fuse holder BLX-A 5x20 mm | 2 | Rp1,400 |
| 11 | MOV1 / E-013 | MOV 10D271K / S10K275 | 1 | Rp10,000 |
| 12 | TF1 / E-014 | Thermal fuse 96 °C 10 A (generik) | 2 | Rp4,200 |
| 13 | F2 / E-050 | PTC resettable fuse 1.0 A 1206 | 2 | Rp7,000 |
| 17 | J1A/J1B / E-024 | Header female 2x22 / dua 1x22 | 2 | Rp3,000 |
| 18 | TB1, TB2 / E-029, E-055 | Terminal block 5.08 mm 2-pin | 2 | Rp4,000 |
| 19 | TB_PE / E-030 | PE terminal/stud 6 mm² | 2 | Rp1,578 |
| 20 | J5, J6, J7 / E-053 | JST-XH 2-pin PCB connector | 5 | Rp1,750 |
| 21 | W5V1-W5V3 / E-054 | Kabel JST-XH 2P 20 cm male+female (pasang) | 3 | Rp5,400 |
| 23 | J2 / E-025 | JST-XH 4-pin cable PZEM | 2 | Rp11,000 |
| 27 | CG1 / E-036 | M16 cable gland IP68 | 1 | Rp2,400 |
| 28 | X1 / E-034 | Schuko panel socket 16 A (DV DSMS-2P-16A) | 1 | Rp45,999 |
| 29 | P1 / E-035 | Schuko cord plug 16 A (DV DIP-2P-16A) | 1 | Rp31,000 |
| 30 | PE1 / E-038 | PE stud/screw/lock washer/nut kit | 2 | Rp950 |
| 31 | PE1 ring | Ring terminal PE M4/M5 | 4 | Rp2,600 |
| 32 | M-014 | Lid gasket 1 mm silicone/EPDM | 1 | Rp19,165 |
| 40 | M-009 | Thermal pad / barrier piece | 1 | Rp13,250 |
| 41 | M-018 | Cable ties / anchors PA66 100 mm | 1 | Rp5,400 |
| 42 | M-020 | Grommet karet 10 mm | 2 | Rp5,000 |
| 43 | LAB1 / E-042 / M-010 | Safety/rating label tape | 1 | Rp19,000 |
| 44 | W1 / E-039 | Kabel mains NYYHY 3x1.5 mm² | 1 | Rp27,900 |
| 45 | W2 / E-040 | Hookup wire 0.25 mm² assortment | 4 | Rp20,000 |
| 47 | SC1 / E-044 / M-004 | M3 x 8 mm screws | 2 | Rp12,000 |
| 49 | M-002 | M3 x 16 mm lid screws | 6 | Rp4,800 |
| 50 | INS1 / E-045 / M-003 | Heat-set insert M3 x 5 mm | 10 | Rp9,050 |
| 51 | ST1 / E-046 | Nylon standoff M3 x 12 mm female-female | 10 | Rp5,000 |
| 54 | R2 / E-017 | Resistor 100 kΩ 0805 | 10 | Rp1,000 |

## Baris cart yang tidak ada di CSV

| Toko | Nama | Qty × harga | Subtotal |
|---|---|---:|---:|
| RAFTECH | Jasa Cetak PCB Custom Single Double Layer | PCB Prototype UV Masking CNC Silkscreen | 368 × Rp846 | Rp311,328 |
| EELIC | EELIC PBT-2PIN isi 5pcs Switch Push Button Terdapat Pilihan Type 6X6X4.3MM, 6X6X5MM, 6X6X6 | 1 × Rp4,000 | Rp4,000 |
| Joeragan Hardware | Kabel Ties 2.5x100mm isi 100pcs Nylon Cable Tie 10cm Insulock Tis 10 cm 2.5 x 100 mm Insul | 3 × Rp3,199 | Rp9,597 |
| LaTinta | Dymo Motex Cidy Tape Label Emboss 9mm x 3m Hitam Biru Merah Hijau Kuning | 4 × Rp13,500 | Rp54,000 |
| Lisu Instrument | JK-nSMD100-6 6V 1A 1.8A 1206 JH PTC Resettable Fuse Jinrui | 10 × Rp934 | Rp9,340 |
| Sentral┬áAlat | GROMMET KARET SEAL 3-4-5-6-7-8-10-12-14-16-18-20-22-25 mm - HITAM | 20 × Rp565 | Rp11,300 |
| EasyWare Electronics | [25 PCS] Resistor SMD 0805 1% YAGEO Original RC0805 2K2 4K7 5K1 10K 15K 27K 47K 100K Chip  | 2 × Rp3,750 | Rp7,500 |
| EasyWare Electronics | Modul Relay 2 Channel 5V HW-383 Optocoupler 10A 250VAC Arduino ESP32 Raspberry Pi Low Leve | 1 × Rp18,000 | Rp18,000 |
| ABD MANDIRI | SS304 Button L Stainless  M3 X 8 ( SUS304 A2-70 Socket Button Head ) M3x8 / 3x8 / L Button | 2 × Rp520 | Rp1,040 |
| ABD MANDIRI | SS304 Baut JP Stainless M3 X 16 ( SUS304 A2-70 Pan Head Machine Screw ) M3x16 / 3x16 / Bau | 6 × Rp226 | Rp1,356 |
| ABD MANDIRI | SS304 Baut JT Stainless M4 X 12 ( SUS304 A2-70 Truss Head Machine Screw ) M4x12 / 4x12 / B | 4 × Rp543 | Rp2,172 |
| ABD MANDIRI | SS304 Baut JT Stainless M4 X 16 ( SUS304 A2-70 Truss Head Machine Screw ) M4x16 / 4x16 / B | 6 × Rp622 | Rp3,732 |
| ABD MANDIRI | SS304 Ring Per Ver Stainless M4 ( SUS304 Spring Washer ) M 4 | 5 × Rp113 | Rp565 |
| ABD MANDIRI | SS304 Ring Plat WP Stainless M4 ( SUS304 Flat Washer ) M 4 | 5 × Rp113 | Rp565 |
| ABD MANDIRI | SS304 Mur Hexagon Stainless M4 ( SUS304 A2-70 Hex Nut ) M 4 - 0.7 | 5 × Rp156 | Rp780 |

## Temuan penting

1. **Cart belum berisi modul utama:** ESP32, PZEM, HLK-5M05, 74HCT125D + adapter, fuse 6.3 A, holder BLX-A, MOV, TCO, PTC Marnov, terminal KF129, PE stud, socket/plug, gland, gasket, kabel mains, dan fastener utama.
2. **Cart berisi dua relay:** BEST A&Y (Rp13.900) dan EasyWare HW-383 (Rp18.000). EasyWare duplikat; hapus jika A&Y dipakai.
3. **PCB service RAFTECH Rp311.328** (368 × Rp846) adalah 58,7% dari cart dan tidak ada di CSV. Konfirmasi apakah 368 unit = luas cm² untuk 5 pcs carrier; jika ya, tambahkan sebagai baris PCB di CSV. Jika bukan, jangan checkout.
4. **PTC berbeda:** CSV memakai Marnov 1.0 A 1206 (2 × Rp3.500); cart memakai Lisu JK-nSMD100 10 × Rp934. Pilih satu; jangan duplikasi.
5. **Button berbeda:** CSV memakai tactile jogja 6×6×5 (10 × Rp250); cart memakai EELIC PBT 1 × Rp4.000. Belum tentu cocok dengan cap/enclosure.
6. **Qty overbuy:** 100 µF 15 vs 2, TVS 10 vs 2, resistor 75–100 vs 10, heat-shrink 5 vs 2. Sebagian karena pack, tetapi CSV harus diperbarui agar total tidak menyesatkan.

## Rekomendasi

1. **Jangan checkout** sampai 35 baris WAJIB ditambahkan dan duplikat dihapus.
2. Tambahkan minimal: ESP32, PZEM, HLK, 74HCT125D+adapter, fuse 6.3 A, BLX-A holder, MOV 10D271K, TCO 96 °C, PTC Marnov, KF129, PE stud/ring, JST 2P/4P + kabel, socket DV, plug DV, gland M16, gasket, kabel mains, insert/standoff/screws.
3. Hapus EasyWare relay; pertahankan BEST A&Y.
4. Putuskan PTC dan button: samakan dengan BOM/PCB atau revisi BOM.
5. Konfirmasi RAFTECH PCB service; jika untuk 5 pcs carrier, masukkan ke CSV dan cek apakah PSU PCB juga sudah termasuk.

**Catatan:** perbandingan ini berdasarkan `shop_id + product_id`; varian dicek terpisah. Harga cart adalah harga listing sebelum voucher/ongkir.
