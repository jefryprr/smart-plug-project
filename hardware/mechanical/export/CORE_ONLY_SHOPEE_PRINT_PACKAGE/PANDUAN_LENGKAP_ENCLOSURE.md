# Panduan Lengkap Enclosure CORE_ONLY_SHOPEE — MECH_R2

## Fungsi Setiap Lubang, Boss, dan Bagian

**Revisi desain:** `REV_D_CORE_ONLY`  
**Revisi mekanik:** `MECH_R2_2026-11-27`  
**Status:** `PROTOTYPE_ONLY` / `UNVERIFIED_DIMENSIONS` / `NOT_FOR_MAINS_USE`  
**Pembaca:** orang yang belum pernah melihat project ini

> **Peringatan penting**
>
> Enclosure ini adalah **prototipe cetak 3D**, bukan enclosure listrik bersertifikat.
> Jangan menyambungkan 230 VAC ke perangkat ini. Dokumen ini bukan prosedur
> kelistrikan dan bukan izin untuk menyalakan mains. Pekerjaan mains hanya boleh
> dilakukan personel kompeten dengan prosedur lab dan pengawasan engineer.
>
> Status `PASS` di dokumen ini hanya berarti pemeriksaan digital yang terbatas.
> Itu bukan bukti bahwa alat aman, tahan panas, kedap air, atau siap dipakai.

---

## 1. Ringkasan satu menit

Enclosure ini adalah kotak plastik cetak 3D berukuran **220 × 120 × 70 mm**:

- **Body bawah:** 220 × 120 × 60 mm.
- **Lid atas:** 220 × 120 × 10 mm.
- **Dinding:** 2.5 mm; sudut radius 4 mm.

Di dalamnya ada dua area yang dipisahkan barrier mekanis:

- **Sisi SELV (kiri):** carrier PCB 100 × 70, ESP32-S3, tombol, kabel sinyal.
- **Sisi MAINS (kanan):** PZEM, PSU, relay, fuse, MOV, TCO, terminal, socket, PE.

Lubang dan fitur utama:

- Boss sekrup lid dan carrier dengan heat-set insert M3.
- Boss modul PZEM/PSU dengan pilot M3.
- **Socket DV DSMS-2P-16A** di dinding kanan: can bulat 45.4 mm, cutout cetak 46.0 mm, flange 50 × 50, fixing 38 × 38.
- **Cable gland M16** di dinding belakang.
- **USB servis** di dinding depan: bukaan 24 × 14 mm + cover dengan 2 sekrup M3.
- **PE stud** M4 menembus lantai, dengan mur/ring terminal di dalam.
- **Relay L-shelf** di dinding depan, modul diikat cable tie.
- **DevKit key** di dinding kiri untuk mencegah board terpasang terbalik.
- **Tombol** di lid dengan plunger cetak 56.9 mm.
- **RGB onboard** terlihat lewat light pipe di lid.
- **Tidak ada lubang vent** pada revisi ini.

File utama:

| File | Isi |
|---|---|
| `body_bottom_recommended.stl` | Body bawah |
| `body_top_recommended.stl` | Lid atas |
| `gasket.stl` | Frame seal 3 mm |
| `usb_cover.stl` | Penutup bukaan USB |
| `devkit_key.stl` | Penghalang DevKit terbalik |
| `button_plunger.stl` | Plunger tombol |
| `rgb_light_pipe.stl` | Light pipe RGB (opsional, clear) |
| `m3_spacer.stl` | Spacer 1 mm ×4 untuk sekrup carrier |
| `pzem_bracket.stl` | Dudukan PZEM |
| `psu_bracket.stl` | Dudukan PSU |
| `relay_shelf.stl` | Rak relay L-bracket |
| `assembly_recommended.step` | Model rakitan untuk CAD |

---

## 2. Peta koordinat

Bayangkan melihat enclosure dari atas, sisi depan di bawah:

- **x** = panjang, −110 mm (kiri) sampai +110 mm (kanan).
- **y** = lebar, −60 mm (depan) sampai +60 mm (belakang).
- **z** = tinggi, 0 mm (lantai) sampai 70 mm (atas lid).

| Istilah | Posisi |
|---|---|
| Dinding kiri | x = −110 |
| Dinding kanan | x = +110 |
| Dinding depan | y = −60 |
| Dinding belakang | y = +60 |
| Lantai | z = 0 |
| Rim body | z = 60 |
| Atas lid | z = 70 |

---

## 3. Fitur pada body bawah

### 3.1 Shell body

- Kotak 220 × 120 × 60 mm, dinding 2.5 mm, radius sudut 4 mm.
- Menahan semua komponen dan menjadi pemisah fisik area mains/SELV.
- Kekuatan, ketahanan panas, dan sifat api material **belum diuji**.

### 3.2 Empat boss sekrup lid

- Lokasi: `(±100, ±50)`, OD 8 mm, dari lantai sampai rim z=60.
- Lubang insert M3: 4.2 × 5.5 mm dari atas.
- Lid disekrup dengan **M3×16** (4 pcs).

### 3.3 Empat boss carrier

- Mengikuti lubang PCB carrier 100 × 70:
  - `(−101.5, −31.5)`, `(−8.5, −31.5)`, `(−101.5, +31.5)`, `(−8.5, +31.5)`.
- OD 8 mm, tinggi 5.5 mm (z=2.5..8.0), insert M3 4.2 × 5.5 mm.
- Carrier disekrup dengan **M3×8 + spacer cetak 1.0 mm**.
  - Tanpa spacer, M3×8 (8 mm) menembus PCB 1.6 mm + insert 5 mm = 6.6 mm, jadi 1.4 mm terlalu panjang dan bisa bottoming.

### 3.4 Empat boss PZEM

- Lokasi: `(8.5, ±32.5)` dan `(31.5, ±32.5)`.
- OD 6 mm, tinggi 5.5 mm; pilot 2.5 × 5.5 mm.
- Bracket PZEM 37 × 80 mm disekrup **M3×8** (4 pcs).

### 3.5 Tiga boss PSU

- Lokasi: `(47, −52)`, `(91, −52)`, `(60, −13)`.
- OD 6 mm, tinggi 5.5 mm; pilot 2.5 × 5.5 mm.
- Bracket PSU 50 × 65 mm disekrup **M3×8** (3 pcs).

### 3.6 PE stud menembus lantai

- Lokasi: `(45, 50)`.
- Boss OD 12 mm, tinggi 6 mm (z=2.5..8.5).
- Lubang tembus 4.3 mm; counterbore 9 × 2.5 mm dari bawah.
- Urutan: **M4×12 truss dari bawah** → silicone washer → boss → ring terminal → star/flat washer → M4 nut di dalam.
- Kepala sekrup masuk ke counterbore, tidak menonjol di lantai.
- **PE tidak boleh diputus relay, fuse, atau sakelar.**
- Kontinuitas dan fault-current **wajib diuji**.

### 3.7 Barrier isolasi dan dua grommet

- Dinding tipis di x=−4, tebal 2 mm, tinggi 50 mm (z=2.5..52.5), y=−50..50.
- Dua lubang 10 mm di `(y=−20, z=20)` dan `(y=15, z=20)`.
- Grommet karet 10 mm harus dipasang; kabel tidak boleh melompati barrier di luar grommet.
- Ini barrier **mekanis**, bukan hitungan creepage/clearance.

### 3.8 Socket DV DSMS-2P-16A

- Dinding kanan, pusat `(y=34.5, z=35)`.
- **Can bulat 45.4 mm** (bukan kotak 40 × 40).
- **Cutout cetak 46.0 mm** (45.6 nominal + 0.2 mm clearance radial).
- Flange 50 × 50, recess 0.8 mm; fixing 38 × 38.
- 4 boss M4, OD 10 mm, depth 12 mm; pilot 3.3 mm; clearance 4.5 mm.
- Boss dipotong ulang setelah lubang socket supaya crescent boss tidak masuk ke can.
- Socket y=34.5 memberi clearance ~0.3 mm ke dinding belakang.
- **Ukur can asli**; kalau can >45.6 mm, cutout/posisi harus direvisi.

### 3.9 Cable gland M16

- Dinding belakang, `(x=20, z=18)`.
- Lubang 16.3 mm; boss OD 22 mm, depth 4 mm.
- Gland KSS M16 IP68 5–10 mm; kabel NYYHY 3×1.5.
- Gland menjepit kabel (strain relief), bukan PCB.

### 3.10 Bukaan USB servis

- Dinding depan, pusat `(x=−42, z=30)`.
- Bukaan **24 × 14 mm** (dulu 30 × 20; terlalu lebar untuk dua sekrup).
- Dua boss insert M3 di `x=−58` dan `x=−26`, axis **Y**, OD 8 mm, depth 8 mm.
- Insert M3 4.2 × 5.5 mm dari luar.
- Cover 40 × 26 × 3 mm + lip 23.6 × 13.6 × 5 mm, disekrup **2× M3×8**.
- **Jangan colok USB saat mains aktif.**

### 3.11 Boss relay L-shelf

- Dua boss di dinding depan, `(x=70, z=44)` dan `(x=90, z=44)`.
- OD 8 mm, depth 8 mm; pilot 2.5 × 5.5 mm.
- Shelf L-bracket disekrup **2× M3×8** dari dalam.
- Tidak ada lubang tembus dinding.

### 3.12 Boss DevKit key

- Dua boss di dinding kiri, `(y=±28.5, z=30)`.
- OD 8 mm, depth 10 mm; pilot 2.5 × 5.5 mm.
- Key L-bracket disekrup **2× M3×8** dari dalam.

### 3.13 Gasket land dan groove

- Ledge 5 mm di rim body, tebal 1.5 mm (z=58.5..60).
- Groove 3.2 × 0.6 mm di atas ledge.
- Gasket 3.0 mm wide, 1.0 mm thick; target kompresi 0.4 mm.
- Lid ring 10 mm menekan gasket.
- **Uji leak wajib** setelah body/lid jadi.

### 3.14 Recess label

- Dinding depan, `(x=18, z=45)`, 80 × 0.8 × 18 mm.
- Untuk stiker “PROTOTYPE / NOT FOR USE”.

---

## 4. Fitur pada lid

### 4.1 Shell lid

- 220 × 120 × 10 mm, dinding 2.5 mm.
- Ring 10 mm di bawah lid menekan gasket.

### 4.2 Empat lubang sekrup lid

- `(±100, ±50)`; clearance 3.2 mm; counterbore 6.5 × 1.8 mm.
- **M3×16**; jangan over-torque (ledge counterbore tipis).

### 4.3 Tombol dan guide boss

- Lubang 12 mm di `(−62, 28)`, menembus top skin 2.5 mm.
- Guide boss OD 16 / ID 6.4 mm, z=60..68.
- Plunger cetak 56.9 mm:
  - foot 8 × 3 mm di z=15.1 (di atas tactile switch),
  - shaft 6 mm,
  - stem 11.8 × 2.5 mm di lubang 12 mm,
  - cap 14 × 2 mm di atas lid.
- Cap beli 6×6×15 mm **tidak dipakai**; simpan sebagai spare.

### 4.4 Port light pipe RGB

- Lubang 6 mm di `(−61.4, −19.2)`.
- Recess 8.2 × 2 mm dari atas.
- Light pipe 5.8 × 47 mm + flange 8 mm; bottom z=21, di atas LED WS2812.
- Print clear/natural PETG atau translucent PLA; kalau tidak ada, lubang harus ditutup.

### 4.5 Tidak ada OLED/vent di lid

- Build CORE-only hanya memakai tombol dan RGB onboard.
- Tidak ada lubang OLED/RTC/vent.

---

## 5. Part cetak terpisah

### 5.1 Gasket (`gasket.stl`)

- Frame 218 × 118 / 212 × 112 mm, lebar 3.0 mm, tebal 1.0 mm.
- Bisa dicetak flexible, atau potong dari silicone sheet 1 mm.
- Tidak boleh dipaksa; kompresi harus merata.

### 5.2 USB cover (`usb_cover.stl`)

- Plate 40 × 26 × 3 mm, lip 23.6 × 13.6 × 5 mm.
- 2 lubang M3 dengan counterbore 6.5 × 1.0 mm.
- Bukan seal/isolasi; hanya penutup debu/sentuhan.

### 5.3 DevKit key (`devkit_key.stl`)

- L-bracket: plate 2 × 63 × 18.5 mm di dinding kiri; arm 2 × 63 × 3 mm di z=20..23.
- Arm berada di atas ujung antena; board benar clears, board terbalik (USB-C di ujung kiri) akan terhalang.
- **Cek dengan board asli**; ini keying mekanis, bukan jaminan polaritas listrik.

### 5.4 Button plunger (`button_plunger.stl`)

- 56.9 mm total; foot 8×3, shaft 6, stem 11.8×2.5, cap 14×2.
- Print vertikal; cap/foot di bed.
- Travel tactile 0.5 mm; jangan desain over-travel yang menekan switch terus-menerus.

### 5.5 RGB light pipe (`rgb_light_pipe.stl`)

- Shaft 5.8 × 47 mm + flange 8 × 2 mm.
- Bottom z=21, LED top ~20.5; gap 0.5 mm.
- Clear/translucent; 100% infill.

### 5.6 M3 spacer (`m3_spacer.stl`)

- 7 mm OD × 3.2 mm ID × 1.0 mm; print 4.
- Dipasang di bawah kepala sekrup carrier.

### 5.7 PZEM bracket (`pzem_bracket.stl`)

- 37 × 80 × 2 mm; 4× M3 (3.2 mm); holes 65 × 23 mm.
- Ukur PZEM asli.

### 5.8 PSU bracket (`psu_bracket.stl`)

- 50 × 65 × 2 mm; 3× M3 di board holes `(3,3)`, `(47,3)`, `(16,42)`.
- Ukur board PSU asli.

### 5.9 Relay L-shelf (`relay_shelf.stl`)

- Plate 56 × 60.5 × 3 mm di z=34; tab 30 × 2 × 16 mm di dinding depan.
- 2× M3×8 di x=70/90, z=44.
- 4 slot cable tie 3 × 8 mm; modul HW-383 diikat, bukan disekrup.
- Relief untuk lid boss di (100, −50).
- **Lepas shelf (2 sekrup) untuk servis fuse BLX-A.**

---

## 6. Peta sekrup

| Sekrup/part | Jumlah | Masuk ke | Catatan |
|---|---:|---|---|
| Heat-set insert M3×5 | 10 | 4 lid + 4 carrier + 2 USB cover | Cart 10, tanpa spare |
| M3×16 | 4 | Lid | Counterbore 1.8 mm |
| M3×8 | 17 | 4 carrier + 3 PSU + 4 PZEM + 2 shelf + 2 USB + 2 key | Cart 22 |
| M3 spacer 1.0 mm | 4 | Carrier | Mencegah bottoming |
| M4×16 | 4 | Socket flange 38×38 | Cek flange; fallback M4×12 |
| M4×12 + nut/washer | 1 set | PE stud | Through-floor; M4×16 terlalu panjang |
| Cable tie 2.5×100 | 4+ | Relay shelf | Modul tidak disekrup |
| M4×12 | 0–4 | Fallback socket | Cadangan |

---

## 7. Apa yang sudah dicek

- Semua 11 part cetak **watertight**.
- Body 220 × 120 × 60; lid 220 × 120 × 10; gasket 218 × 118 × 1.
- Solid intersection:
  - body/socket can = 0,
  - body/relay shelf = 0,
  - body/USB cover = 0,
  - body/key = 0,
  - lid/plunger = 0,
  - lid/light pipe = 0,
  - body/gasket = 0.
- Lid/gasket compression ~787 mm³ (0.4 mm target).
- Socket/F1 BLX-A clearance ~3.55 mm (box check).
- PSU DRC 0 violations / 0 unconnected (board tidak diubah).
- Coarse AABB fit: **PASS** 13 modules.

**Arti PASS:** hanya geometri digital kasar. Bukan bukti assembly, thermal, IP, atau keselamatan.

---

## 8. Masalah yang masih ada

1. **Socket can belum diukur.** Model memakai 45.4 mm; can >45.6 mm tidak masuk cutout 46.0.
2. **Relay module belum diukur.** Model 50 × 41 × 18.5; terminal block bisa lebih tinggi.
3. **BLX-A cover swing** tidak dimodelkan; shelf harus dilepas untuk servis fuse.
4. **Gasket leak** belum diuji.
5. **PE continuity/fault current** belum diuji.
6. **Material flame rating/thermal/IP** belum diuji.
7. **Creepage/clearance** belum dihitung; barrier hanya mekanis.
8. **Hipot/leakage** belum diuji.
9. **M4 socket screw length** belum dicek terhadap flange asli.
10. **Regulasi/SNI/CE** belum diproses.

---

## 9. Urutan aman

1. **Ukur part asli:** socket can/flange, PZEM, relay, PSU, BLX-A, gland.
2. **Cetak test coupon:** area socket, boss insert, gasket land, USB cover.
3. **Perbaiki parameter** kalau ada dimensi yang meleset; regenerate STL.
4. **Cetak body/lid prototipe:** ABS/PC FR target, 0.20 mm, 4–6 perimeter, 30–40% infill.
5. **Fit test tanpa listrik:** carrier, DevKit, PZEM, PSU, relay, socket, gland, gasket, cover, key, plunger, light pipe.
6. **Berhenti.** Jangan energize 230 VAC. Bawa ke engineer/lab.

---

## 10. Cara memakai file cetak

| File | Orientasi |
|---|---|
| `body_bottom_recommended.stl` | Open-top up |
| `body_top_recommended.stl` | Top face up |
| `gasket.stl` | Flat |
| `usb_cover.stl` | Flat (plate down) |
| `devkit_key.stl` | Flat |
| `button_plunger.stl` | Vertikal (cap/foot di bed) |
| `rgb_light_pipe.stl` | Vertikal |
| `m3_spacer.stl` | Flat |
| `pzem_bracket.stl` | Flat |
| `psu_bracket.stl` | Flat |
| `relay_shelf.stl` | Flat / tab up |

Setelan awal: nozzle 0.4, layer 0.20, 4–6 perimeter, infill 30–40%, support tree untuk socket/gland/USB. Material ABS/PC FR target (sertifikat belum ada).

**Jangan:** cetak body final sebelum ukur sampel; paksa sekrup; menutup celah gasket dengan lem; mengebor vent tanpa review; menyambungkan 230 VAC.

---

## 11. FAQ

**Apakah STL watertight berarti siap pakai?** Tidak. Watertight hanya berarti mesh bisa dicetak.

**Apakah PASS berarti semua komponen muat?** Tidak. PASS hanya AABB/solid check terbatas; ukuran sampel tetap wajib.

**Kenapa socket bulat, bukan kotak?** Part asli memiliki can bulat; cutout kotak 45.6 akan memotong boss fixing 38×38.

**Kenapa relay tidak disekrup?** Hole spacing HW-383 tidak diketahui; cable tie membuat shelf tidak bergantung pada sampel.

**Kenapa tombol pakai plunger?** Switch berada 45 mm di bawah lid; cap 15 mm tidak sampai.

**Kenapa RGB pindah ke lid?** LED onboard berada di tengah board, bukan di dinding kiri.

**Apakah PE harus logam?** Ya. PE adalah jalur keselamatan; boss plastik saja tidak cukup.

**Apakah enclosure ini READY_FOR_USE?** Tidak. Statusnya `PROTOTYPE_ONLY` / `ENGINEERING_REVIEW_REQUIRED` / `HARDWARE_VALIDATION_REQUIRED`.

---

## 12. Status akhir

`PROTOTYPE_ONLY` / `ENGINEERING_REVIEW_REQUIRED` / `HARDWARE_VALIDATION_REQUIRED` / `NOT_FOR_MAINS_USE`.

Jangan menganggap dokumen ini sebagai sertifikasi atau izin mains.
