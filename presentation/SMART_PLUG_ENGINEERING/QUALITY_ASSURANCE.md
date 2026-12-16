# Quality Assurance — Academic Presentation

## Ringkasan

| Pemeriksaan | Hasil |
|---|---|
| Slide PPTX | 18 (14 utama, 4 appendix) |
| Render preview | 18 / 18, 1920 × 1080 |
| PDF | 18 halaman |
| Gambar tertanam | 12 |
| Tabel native | 6 (slide 4, 11, 13, 14, A1, A2) |
| Speaker notes | 18 / 18, 328–448 karakter |
| Objek keluar kanvas | 0 |
| QA programatik | 0 issue |
| Validasi teknis | 160 PASS / 0 FAIL |

Render memakai Microsoft PowerPoint 16 melalui `build/source_code/render.ps1`.
Setiap slide diperiksa pada resolusi penuh, bukan hanya dari contact sheet.

## Perubahan dari versi sebelumnya

Versi ini mengganti desain dan seluruh teks.

**Desain**

1. Warna dipangkas menjadi putih, hitam, dan navy. Hijau, amber, dan cyan dihapus.
2. Kartu, chip, dan bilangan besar dihapus. Informasi disampaikan lewat paragraf,
   garis, dan tabel.
3. Judul memakai Georgia; isi memakai Segoe UI; nilai teknis memakai Consolas.
4. Tabel diubah ke gaya booktabs: tanpa garis vertikal, tanpa isian sel.
5. Cover tidak lagi memakai render PCB. Cover sekarang hanya tipografi.
6. Slide penutup tidak lagi memakai latar gelap.

**Teks**

Seluruh teks slide dan speaker notes ditulis ulang. Pemeriksaan yang dipakai:

- tidak ada em dash atau en dash;
- tidak ada pola "bukan X, melainkan Y" yang menambah bobot tanpa fakta;
- tidak ada triad paksa;
- tidak ada klaim "penting", "krusial", atau "komprehensif" tanpa angka;
- tidak ada daftar dengan label tebal dan titik dua;
- tidak ada kalimat penutup satu baris yang mengulang poin sebelumnya;
- istilah teknis tetap dipakai: GPIO, relay, netlist, firmware, PSU.

Contoh penggantian:

| Sebelum | Sesudah |
|---|---|
| "Digital lengkap. Fisik belum." | "Dokumentasi digital sudah selesai. Validasi fisik belum." |
| "Empat artefak inti konsisten..." | "Empat artefak yang dibahas saling konsisten..." |
| "Yang belum: pinout modul, creepage/hipot, termal 6 A..." | "Yang belum diselesaikan adalah pinout modul, creepage dan hipot, kenaikan suhu pada 6 A..." |
| "Jangan energisasi 230 VAC..." | "Perangkat belum boleh diberi tegangan 230 VAC sampai review engineer dan pengujian laboratorium selesai." |

## Temuan dan perbaikan

| # | Temuan | Slide | Perbaikan |
|---:|---|---|---|
| 1 | Blok "Kontak relay" menimpa strip S08 | 08 | Blok dipindah ke bawah strip, mulai y = 2,72 in |
| 2 | Keterangan aliran terlalu jauh dari baris aliran | 03 | Jarak diubah dari 0,86 in menjadi 0,52 in |
| 3 | Catatan DS18B20 menggantung di bawah kolom kanan | 02 | Catatan dipindah ke 5,30 in |
| 4 | Catatan status S01 terlalu jauh dari keterangan | 05 | Catatan dipindah ke 5,60 in |
| 5 | Catatan urutan pin PZEM terlalu jauh | 07 | Catatan dipindah ke 5,66 in |
| 6 | Tabel GPIO menimpa catatan registry | 11 | Tinggi baris dikurangi menjadi 0,52 in |
| 7 | Warna status hijau dan amber keluar dari batas tiga warna | Semua | Status ditulis sebagai kata, bukan warna |
| 8 | Cover terlalu ramai oleh render PCB | 01 | Render dihapus; cover menjadi tipografi |
| 9 | Tabel masih memakai garis vertikal dan isian sel | 04, 11, 13, 14, A1, A2 | Diganti booktabs |
| 10 | Label J3 terpotong sedikit di sisi kiri | 08 | Crop diperlebar; sisa potongan kecil diterima |

## Pemeriksaan per slide

| Slide | Status | Catatan |
|---|---|---|
| 01 Cover | PASS | Tipografi, tim, dosen, program studi, status HOLD |
| 02 Diagram blok | PASS | Gambar final termasuk DS18B20 pada GPIO11; keterangan tiga paragraf |
| 03 Aliran | PASS | Energi, data, kendali; PE dan asumsi pin |
| 04 Peta skematik | PASS | Tabel 8 baris dan ringkasan angka |
| 05 Input AC | PASS | Dua strip S01, catatan proteksi dan status review |
| 06 Catu daya | PASS | S02 dan S03, catatan PTC/TVS/JP1 |
| 07 PZEM | PASS | S06 dan S07, pembagi dan level shifter |
| 08 Relay | PASS | S08 dan J3, kontak K1 dan urutan pin |
| 09 ESP32 | PASS | S05, GPIO dan pin reserved |
| 10 Pemetaan header | PASS | Header J1A/J1B dan panel E07 |
| 11 Tabel GPIO | PASS | Enam sinyal, booktabs, catatan registry |
| 12 Alur perancangan | PASS | Flowchart final dan empat fase |
| 13 Tahapan dan artefak | PASS | Tabel fase, artefak, status |
| 14 Status | PASS | Tabel status dan tiga paragraf kesimpulan |
| A1 Netlist | PASS | 13 net kunci |
| A2 Pinout | PASS | 11 konektor |
| A3 Interface | PASS | U-01 sampai U-10 |
| A4 Sumber | PASS | Manifest berkas dan alat |

## Batas yang tersisa

1. **Label skematik kecil.** Halaman EasyEDA berukuran A3 dengan teks sekitar 8 pt.
   Pada slide, crop diperbesar sekitar 1,0 sampai 1,5 kali. Sebagian label tetap kecil
   bila diproyeksikan dari jarak jauh; PDF dapat di-zoom.
2. **Label X1 di S01.** Label `OFFBOARD:X1` menyentuh batas kanan halaman asli.
   Crop tidak dapat menambah ruang yang tidak ada.
3. **Label J3.** Sisi kiri gambar J3 masih memotong sedikit awal kata `RELAY_IN`.
   Simbol dan nomor pin tetap terbaca.
4. **Font.** Georgia, Segoe UI, dan Consolas tersedia di Windows. Di sistem lain,
   PowerPoint dapat melakukan substitusi dan metrik teks dapat bergeser.
5. **Status fisik.** Tidak ada uji 230 VAC, hipot, termal, kontinuitas PE, atau HIL.
   Semua slide yang relevan menyebut HOLD.
6. **Pinout modul.** Urutan pin PZEM dan K1 masih asumsi proyek.
7. **Tabel A2.** Sebelas baris pada 7,5 pt masih terbaca di 1920 × 1080, tetapi bukan
   tabel untuk dibaca dari jarak jauh.

## File QA

- `build/configuration/qa_report.json`
- `preview/slide_001.png` sampai `slide_018.png`
- `preview/contact_sheet.png`
- `TECHNICAL_VALIDATION.md`

## Reproduksi

```powershell
python presentation\SMART_PLUG_ENGINEERING\build\source_code\validate.py
python presentation\SMART_PLUG_ENGINEERING\build\source_code\assets_prep.py
python presentation\SMART_PLUG_ENGINEERING\build\source_code\build_deck.py
powershell -ExecutionPolicy Bypass -File presentation\SMART_PLUG_ENGINEERING\build\source_code\render.ps1
python presentation\SMART_PLUG_ENGINEERING\build\source_code\qa_check.py
```

QA ini tidak menyatakan perangkat aman atau siap fabrikasi. Status keselamatan tetap
HOLD sampai review engineer dan pengujian fisik di laboratorium.
