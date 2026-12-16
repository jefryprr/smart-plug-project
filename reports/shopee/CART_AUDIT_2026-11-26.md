# Audit Cart Shopee vs BOM — Smart Plug ESP32-S3

**Tanggal audit:** 2026-11-26  
**Cart:** 55 produk, **Rp691.164** (halaman cart, sebelum ongkir, setelah diskon Rp25.380)  
**Metode:** BOM `bom/CORE_ONLY_SHOPEE_SHOPPING_LIST.csv`, `hardware/mechanical/BOM_FIT_VERIFICATION.md`, `hardware/mechanical/parameters.yaml`, lalu dicek satu per satu terhadap isi cart dan listing Shopee.

## 1. Perbaikan yang dilakukan pada audit ini

| Temuan | Sebelum | Tindakan | Sesudah |
|---|---|---|---|
| M3×8 kurang | 12 pcs (1 pack + 2) | Tambah 1 pack 10 pcs | **22 pcs** (13 dipakai + 9 cadangan) |
| M3×16 head salah | Countersunk (JFL) | Hapus, ganti **pan head** SS304 | 6 pcs pan head |
| Resistor 100 kΩ toleransi salah | 5% | Hapus, ganti **1%** YAGEO 25 pcs | 25 pcs 1% |
| Gland range kabel belum jelas | M16 IP68, range tidak tercantum | Tambah **KSS M16 IP68 5–10 mm** | 1 KSS + 1 gland lama (cadangan) |
| Cap tactile belum ada | — | Tambah cap 6×6×15 mm | 1 pcs |
| M4×12 contingency belum ada | — | Tambah 4 pcs truss head | 4 pcs |
| M3 nylon washer | — | Listing membatasi qty / gagal add | Belum ada (opsional) |

## 2. Audit per komponen

| BOM | Kebutuhan | Isi cart | Qty | Status | Catatan |
|---|---|---|---:|---|---|
| ESP32-S3-DevKitC-1 N16R8 | 1, 2×22 / 22,86 mm | Gery Super Shop, N16R8, **Belum Disolder** | 1 | **PROVISIONAL** | Deskripsi listing mengonfirmasi N16R8, 16 MB flash, 8 MB PSRAM, **dual USB-C**. Varian soldered habis; 2 header male 1×40 sudah dibeli; perlu solder 2×22 dan cek pin count. |
| PZEM-004T V4 | 1, 100 A close CT | CNC, V4 100 A close CT | 1 | **PASS** | Verifikasi pinout/level UART dan isolasi. |
| HLK-5M05 | 1, 5 V 1 A 5 W | Tokorytech, HLK-5M05 | 1 | **PASS** | Verifikasi keaslian/batch. |
| Relay HW-383 | 1, 2ch 5V optocoupler | EasyWare, HW-383 | 1 | **PASS** | Klaim 10 A/250 VAC belum diuji. |
| 74HCT125D | 1, SOP-14 | Jayatronik, 74HCT125D SMD | 1 | **PASS** | Butuh adapter. |
| Adapter SOP14→DIP14 | 1, 1,27 mm | INDAHAUDIO, 14-pin adapter 1,27/0,65→2,54 | 1 | **PASS** | — |
| AO3400A | 3, SOT-23 | Lisu, AO3400A SOT-23 | 3 | **PASS** | 1 pakai + 2 cadangan. |
| Tactile 6×6×5 | 10, 4-pin THT | IDOLA 10 pcs + nn_digital 2 pcs | 12 | **PASS + SPARE** | 1 pakai + cadangan. |
| Cap tactile 15 mm | 1 | otomata, cap 6×6×15 mm | 1 | **PASS** | Seller minta konfirmasi stok via chat. |
| Fuse 6,3 A 5×20 | 2, time-lag ceramic | TEKTRON, Littelfuse T 6,3 A | 5 | **PASS + SPARE** | 5 pcs untuk memenuhi minimum order Rp25.000; 2 pakai + 3 cadangan. |
| Fuse holder BLX-A | 2, 5×20, pitch 21,5 | MEMORY, BLX-A | 2 | **PASS** | 1 pakai + 1 cadangan. |
| MOV 10D271K | 1, 10 mm | Deinesuki, 10D271K | 1 | **PASS** | 1 pc cukup untuk 1 build. |
| TCO 96 °C 10 A | 2 | RUDY, thermofuse 96 °C 10 A 250 V | 2 | **UNVERIFIED** | Body/pitch tidak tercantum di listing; ukur fisik terhadap footprint 5,1 mm. |
| PTC 1 A 1206 | 2 | Lisu, JK-nSMD100-6 1 A 6 V 1206 | 2 | **PASS** | 6 V rating untuk rail 5 V; verifikasi hold/trip. |
| TVS SMBJ5.0A | 2 | Lisu, SMBJ5.0A 600 W SMB | 2 | **PASS** | 600 W ≥ 400 W BOM. |
| Header female 1×40 | 2, 2,54 mm | Kyware, female 1×40 | 2 | **PASS** | Potong 2×22. |
| Header male 1×40 | 2, 2,54 mm | Avicena, male 1×40 | 2 | **PASS** | Untuk ESP32 belum disolder. |
| Terminal 5,08 2-pin | 2, KF129 25 A | CNC, KF301-2P 5,08 **15 A** | 2 | **PROVISIONAL** | Tidak ada KF129/25 A pitch 5,08 di Shopee. KF301: 15 A/300 V, body 10,86×9×13 mm; beban desain 6 A. Review rating/creepage/body. |
| PE stud M4 | 1 set (M4×16, nut, ring, washer) | ABD M4×16 truss, M4 nut, spring + flat washer, ring M4 | 6/2/2/2/4 | **PASS** | Star washer diganti flat + spring; continuity/fault-current test wajib. |
| JST-XH 2P PCB | 5, male | Rudi, 2P male lurus | 5 | **PASS** | 3 pakai + 2 cadangan. |
| Kabel JST 2P 20 cm | 3 set | Rudi, male+female 2P 20 cm | 5 | **PASS + SPARE** | — |
| Kabel JST 4P 20 cm | 2, male-female | RumahCase 4P male-female **2 set** + CNC female 4 pc | 2 set + 4 | **PASS** | 2 set exact untuk PZEM/relay; 4 female pigtail cadangan. Pin 1 NC perlu dikustom. |
| JST-XH 4P PCB | 2, male | Rudi, 4P male lurus | 2 | **PASS** | Untuk sisi carrier. |
| Gland M16 IP68 | 1, range kabel 3×1,5 | KSS M16 IP68 **5–10 mm** + gland lama | 1+1 | **PASS** | KSS cocok untuk OD NYYHY ~8–10 mm; gland lama cadangan. |
| Socket DV DSMS-2P-16A | 1, flange 50×50, fixing 38×38 | Bintang Sukses, DV DSMS-2P-16A | 1 | **UNVERIFIED** | Model exact; body/depth dan cutout 45,6 harus diukur fisik. |
| Plug DV DIP-2P-16A | 1, 16 A 250 V | Bintang Sukses, DV DIP-2P+E-16A | 1 | **PASS** | 2P+E lebih baik (PE); verifikasi clamp 3×1,5. |
| Gasket 1 mm | 1, 216×116 | Setiadi, silicone 1 mm 300×300 | 1 | **PASS** | Potong frame 216×116; uji leak. |
| Cable ties 2,5×100 | 1 pack | Joeragan, 100 pcs hitam | 1 | **PASS** | — |
| Label vinyl | 1 | XpressPrint, A3+ vinyl Glossy + Dymo 9 mm | 1+1 | **PASS** | Vinyl **pre-order**; kirim desain “PROTOTYPE - NOT FOR USE” via chat. |
| Kabel NYYHY 3×1,5 | 1 m | Toko Maju Jaya, Eterna 3×1,5 | 1 m | **PASS** | 0,5 m dipakai + sisa. |
| Hookup 24AWG | 4 m | Aladin, 2 m merah + 2 m hitam | 4 m | **PASS** | — |
| Heat-shrink 5 mm | 2 m | EasyWare, 5 mm hitam | 2 m | **PASS** | — |
| M3×8 | 13 dipakai, 20 dibeli | Rajawali 2 pack (20) + ABD 2 | 22 | **PASS** | 4 carrier + 3 PSU + 4 PZEM + 2 relay = 13. |
| M3×16 lid | 4, pan head | ABD, JP pan head SS304 | 6 | **PASS** | 4 pakai + 2 cadangan. Catatan desain: counterbore 2 mm pada top 2,5 mm menyisakan ledge 0,5 mm — review sebelum print. |
| Heat-set insert M3 | 8, M3×5 OD 4,2 | Toko Barang Bahagia, M3-5*4,2 | 10 | **PASS** | 8 pakai + 2 cadangan. |
| M4×16 socket | 4 | ABD, JT truss M4×16 | 6 | **PASS** | 4 socket + 1 PE + 1 cadangan; cek panjang vs flange+boss. |
| M4×12 contingency | jika M4×16 bottom | ABD, JT truss M4×12 | 4 | **PASS** | Cadangan fit. |
| M4 nut/spring/flat | 1 set PE | ABD, 2 each | 2 each | **PASS** | — |
| Ring terminal M4 | 4 | Tokoibun, M4 | 4 | **PASS** | 2 pakai + 2 cadangan; crimp. |
| Grommet 10 mm | 2 | Sentral Alat, 10 mm | 2 | **PASS** | — |
| Thermal pad 10×10×1 | 1 | PUSATDIVX, 1 cm×1 cm×1 mm | 1 | **PASS** | Bukan pengganti barrier. |
| 1N4007 | 1 pack | EasyWare, 20 pcs | 20 | **PASS** | — |
| Resistor 1 kΩ 1% | 10 | Lisu, 1% 0805 | 10 | **PASS** | — |
| Resistor 10 kΩ 1% | 10 | Lisu, 1% 0805 | 10 | **PASS** | — |
| Resistor 20 kΩ 1% | 10 | Lisu, 1% 0805 | 10 | **PASS** | — |
| Resistor 100 kΩ 1% | 10 | EasyWare, YAGEO 1% 25 pcs | 25 | **PASS** | 10 dipakai + cadangan. |
| Kapasitor 100 µF 10 V | 2 | OSSERBA, 100 µF 10 V | 2 | **PASS** | Polaritas. |
| Kapasitor 100 nF 50 V | 20 | EasyWare, X7R 20 pcs | 20 | **PASS** | — |
| M3 nylon washer | 20 (DISARANKAN) | — | 0 | **OPTIONAL** | Listing membatasi qty/gagal add; tidak wajib. |
| M12 vent | 0 | — | 0 | **PASS** | Memang tidak dipakai. |
| Nylon standoff M3×12 | 0 | — | 0 | **PASS** | Direct insert. |

## 3. Status ringkas

- **PASS:** mayoritas baris (spesifikasi dan jumlah sesuai).
- **PASS + SPARE:** fuse, tactile, kabel 2P/4P, M3×8, insert, ring terminal, dll.
- **PROVISIONAL:** 2 (ESP32 unsoldered, terminal KF301 15 A).
- **UNVERIFIED dimensi:** 2 (TCO, socket).
- **OPTIONAL belum dibeli:** 1 (M3 nylon washer).
- **Tidak di cart (bukan Shopee):** PCB carrier/PSU, enclosure/bracket 3D print, tool/consumable/lab test.

## 4. Ketersediaan & checkout

- Halaman cart: **55 produk**, tidak ada “Toko sedang libur”, tidak ada “Stok habis”.
- Tombol **Checkout aktif**; belum checkout/bayar.
- Minimum order:
  - TEKTRON: 5 fuse × Rp5.000 = **Rp25.000** (pas).
  - Jayatronik: 74HCT125D = **Rp10.000** (pas).
  - Rudi Story: total ±**Rp11.570** (> Rp10.000).
- **Pre-order:** sticker vinyl XpressPrint (1 baris). Bisa checkout, tapi perlu desain/konfirmasi seller.
- **Perlu chat konfirmasi stok:** KSS gland (Nusantara Electrical) dan cap tactile (otomata), sesuai catatan seller.
- **Status toko kunci:** Nusantara Electrical 5,00 / aktif 17 menit lalu; otomata 4,94 / aktif 1 jam lalu; XpressPrint 4,92 / aktif 16 menit lalu; Tehnik Panel (KSS cadangan) 4,85 / aktif 4 menit lalu. Tidak ada toko libur.

## 5. Yang belum bisa diverifikasi dari Shopee

1. **TCO 96 °C**: body/pitch tidak tercantum. Ukur fisik; footprint PCB 5,1 mm.
2. **Socket DV DSMS-2P-16A**: model exact, tetapi body cross-section/depth dan cutout 45,6 mm harus diukur; BOM_FIT masih open item.
3. **M4×16 socket screw**: panjang vs flange + wall + boss; M4×12 sudah disiapkan sebagai fallback.
4. **ESP32 pin count/row spacing**: verifikasi 2×22 dan 22,86 mm saat barang datang.
5. **KF301 terminal**: pitch 5,08 cocok; rating **15 A/300 V** (bukan 25 A KF129) dan body 10,86×9×13 mm perlu review; beban 6 A masih dalam margin.
6. **Kabel NYYHY OD**: KSS gland 5–10 mm cocok untuk OD ~8–10 mm; ukur OD aktual sebelum crimp.

## 6. Safety

Cart lengkap bukan berarti assembly 230 VAC siap dipakai. Sebelum energisasi: review engineer, PE continuity/fault-current, hipot/insulation, thermal/load, creepage/clearance, dan prosedur lab. Tidak untuk personel awam.
