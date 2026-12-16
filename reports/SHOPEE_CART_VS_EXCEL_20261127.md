# Shopee Cart vs Daftar Belanja — 2026-11-27

**Cart:** `reports/shopee_cart_after_removals_20261127.json` (setelah ESP32 & relay EasyWare dihapus)  
**Re-pull:** `reports/shopee_cart_final_20261127.json` — 23 line, 753 qty, Rp498.158 (identik).  
**Daftar:** `bom/CORE_ONLY_SHOPEE_SHOPPING_LIST.csv`  
**Status:** belum checkout.

## Ringkasan

| Metrik | Cart | Daftar Belanja |
|---|---:|---:|
| Line | 23 | 46 |
| Subtotal | Rp498,158 | Rp970,366 |
| Tanpa PCB carrier | Rp186,830 | Rp659,038 |

- **20 baris cocok** (termasuk 1 opsional Dymo); matched cart Rp476,818 vs daftar Rp424,274.
- **27 baris daftar belum ada di cart**, nilai **Rp559,592**.
- **3 baris cart tidak ada di daftar**, nilai **Rp21,340**.
- Rekonsiliasi: Rp559,592 (missing) - Rp21,340 (extra) - Rp52,544 (overbuy matched) - Rp13.500 (Dymo opsional) = **Rp472,208** = selisih total.

## Baris cocok

| No | Nama | Qty daftar | Qty cart | Beda | Model |
|---:|---|---:|---:|---:|---|
| 7 | AO3400A MOSFET | 4 | 4 | +0 | OK |
| 15 | SMBJ5.0A TVS diode | 10 | 10 | +0 | OK |
| 16 | Jasa fabrikasi PCB carrier 100 x 70 mm | 368 | 368 | +0 | OK |
| 28 | Cable ties PA66 2.5x100 mm | 1 | 3 | -2 | OK |
| 29 | Grommet karet 10 mm | 2 | 20 | -18 | OK |
| 34 | Heat-shrink tubing 5 mm | 5 | 5 | +0 | OK |
| 35 | M3 x 8 mm module screws | 20 | 2 | +18 | OK |
| 36 | M3 x 16 mm lid screws | 6 | 6 | +0 | OK |
| 38 | M4 x 12 mm PE stud screw | 2 | 4 | -2 | OK |
| 39 | M4 x 16 mm socket flange screws | 6 | 6 | +0 | OK |
| 40 | M4 hex nut SS304 | 5 | 5 | +0 | OK |
| 41 | M4 spring/lock washer SS304 | 5 | 5 | +0 | OK |
| 42 | M4 flat washer SS304 | 5 | 5 | +0 | OK |
| 44 | Resistor 1 kΩ 0805 1% | 75 | 75 | +0 | OK |
| 45 | Resistor 100 kΩ 0805 1% | 1 | 2 | -1 | OK |
| 46 | Resistor 10 kΩ 0805 1% | 100 | 100 | +0 | OK |
| 47 | Resistor 20 kΩ 0805 1% | 100 | 100 | +0 | OK |
| 48 | Kapasitor 100 µF 25 V | 15 | 15 | +0 | OK |
| 49 | Kapasitor 100 nF 50 V MLCC | 1 | 1 | +0 | OK |
| 51 | Dymo Motex label tape 9 mm | 1 | 4 | -3 | OK |

## Belum ada di cart

| No | Nama | Qty | Total | Status |
|---:|---|---:|---:|---|
| 2 | PZEM-004T V4.0 100 A CT | 1 | Rp150,000 | BELI |
| 3 | Hi-Link HLK-5M05 | 1 | Rp44,000 | BELI |
| 4 | Modul relay 2 channel 5 V optocoupler | 1 | Rp13,900 | BELI |
| 5 | 74HCT125D SMD (SOP-14) | 2 | Rp20,000 | BELI |
| 6 | Adapter SOP14 ke DIP14 | 1 | Rp3,113 | BELI |
| 8 | Tactile pushbutton 6x6x5 mm | 2 | Rp500 | BELI |
| 10 | Fuse 5x20 mm 6.3 A 250 VAC slow-blow | 2 | Rp5,400 | BELI |
| 11 | PCB fuse holder BLX-A 5x20 mm | 1 | Rp700 | BELI |
| 12 | MOV 10D271K / S10K275 | 1 | Rp10,000 | BELI |
| 13 | Thermal fuse 96 °C 10 A 250 V | 10 | Rp15,000 | BELI |
| 14 | PTC resettable fuse 1.0 A 1206 | 2 | Rp3,000 | BELI |
| 18 | Header female 1x40 2.54 mm | 2 | Rp3,000 | BELI |
| 19 | Terminal block KF129-2P 5.08 mm | 2 | Rp4,000 | BELI |
| 20 | JST-XH 2-pin PCB connector | 25 | Rp8,750 | BELI |
| 21 | Kabel JST-XH 2P 20 cm male+female | 6 | Rp10,800 | BELI |
| 22 | Kabel JST-XH 4P 20 cm male+female | 2 | Rp11,000 | BELI |
| 23 | M16 cable gland IP68 | 20 | Rp48,000 | BELI |
| 24 | Schuko panel socket 16 A | 1 | Rp45,999 | BELI |
| 25 | Schuko cord plug 16 A | 1 | Rp31,000 | BELI |
| 26 | Lid gasket 1 mm silicone/EPDM | 2 | Rp38,330 | BELI |
| 27 | Thermal pad / barrier 10x10x1 mm | 1 | Rp13,250 | BELI |
| 30 | Safety/rating label tape | 1 | Rp19,000 | BELI |
| 31 | Kabel mains NYYHY 3x1.5 mm² | 1 | Rp27,900 | BELI |
| 32 | Hookup wire 0.25 mm² merah | 2 | Rp10,000 | BELI |
| 33 | Hookup wire 0.25 mm² hitam | 2 | Rp10,000 | BELI |
| 37 | Heat-set insert M3 x 5 mm | 10 | Rp9,050 | BELI |
| 43 | Ring terminal PE M4 | 6 | Rp3,900 | BELI |

## Extra di cart

| Toko | Item | Qty | Subtotal | Rekomendasi |
|---|---|---:|---:|---|
| EELIC | EELIC PBT-2PIN isi 5pcs Switch Push Button Terdapat Pilihan Type 6X6X4.3MM, 6X6X5MM, 6X6X6 | 1 | Rp4,000 | Hapus |
| Lisu Instrument | JK-nSMD100-6 6V 1A 1.8A 1206 JH PTC Resettable Fuse Jinrui | 10 | Rp9,340 | Hapus |
| EasyWare Electronics | [20 PCS] DIODE 1A 1N4007 DO-41 MIC Diodes Dioda 1N4007 1N 4007 | 2 | Rp8,000 | Hapus |

## Catatan

- Cart belum lengkap; jangan checkout.
- Qty besar pada resistor/elco/TVS/TCO/gland adalah minimum order, bukan overbuy.
- PTC diganti 12 V 1 A 1206; button 6x6x5; 1N4007 tidak dipakai.
- RAFTECH 368 x Rp846 masih perlu konfirmasi; PSU PCB belum ada harga.
- Tidak ada checkout/pembayaran.
