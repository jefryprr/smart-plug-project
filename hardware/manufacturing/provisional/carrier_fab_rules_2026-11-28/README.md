# Carrier SELV — Fab Rules Revision (2026-11-28)

**Status:** `PROVISIONAL / ENGINEERING_REVIEW_REQUIRED / NOT_FOR_FABRICATION`

Revisi carrier 100 × 70 mm untuk memenuhi aturan tukang cetak PCB:

| Aturan | Nilai lama | Nilai baru |
|---|---:|---:|
| Lebar jalur minimum | 0.30 mm | **0.40 mm** (power 0.60 mm) |
| Clearance minimum | 0.15 mm | **0.50 mm** |
| Drill minimum | 0.40 mm via, 0.70 mm TP | **0.80 mm** semua |
| Via | 0.80 / 0.40 mm | **1.10 / 0.80 mm** (annular 0.15) |
| Hole clearance / hole-to-hole | 0.25 mm | **0.50 mm** |
| JP1 solder jumper | pad 1.0 × 1.5, gap 0.3 | **pad 0.7 × 1.5, gap 0.6** |
| Test point TP1/2/4/5 | drill 0.7 mm | **drill 0.8 mm** |

Hasil akhir: **DRC 0 violations / 0 unconnected**, **ERC 0 violations**.

## Sumber

| File | SHA-256 |
|---|---|
| `hardware/kicad/smartplug.kicad_pcb` | `BAEEF30F1BF0FF1BB7DDFB49A8C64D37312BE24931F3F63243361BBC8676BEFE` |
| `hardware/kicad/smartplug.kicad_pro` | `0ABEE55B7724E4AB75F9B767CEAD8E9907AEA98D4DA5E0B6305256A841DE435E` |

Board lama (sebelum revisi) disimpan di
`hardware/manufacturing/provisional/source_backup_2026-11-28/`.

## Isi paket

- `KIRIM_KE_TUKANG/Gerber/` — 7 layer + job file
- `KIRIM_KE_TUKANG/Drill/` — PTH/NPTH + map + report
- `KIRIM_KE_TUKANG/ORDER_CARRIER.txt` — PO yang harus diisi
- `KIRIM_KE_TUKANG/README_KIRIM.txt`
- `FILE_KICAD_NATIVE/` — board, project, schematic blok, footprint
- `DOKUMENTASI/` — verifikasi, hash, preview
- `SMARTPLUG_CARRIER_FAB_RULES_2026-11-28.zip` — ZIP siap kirim

## Hasil verifikasi

| Pemeriksaan | Hasil |
|---|---|
| DRC (clearance 0.5, track 0.3, drill 0.8, hole 0.5) | **0 / 0** |
| ERC schematic blok | **0** |
| Lebar track aktual | 0.40 mm (72 track), 0.60 mm (49 track) |
| Via | 14 × 1.10 mm, drill 0.80 mm, annular 0.15 |
| Drill pad | 0.8 / 0.95 / 1.0 mm; NPTH 3.2 mm |
| Drill count | 88 PTH + 4 NPTH |
| Mask opening tiap pad | PASS |
| Copper/mask di luar outline | tidak ada |
| Silk overlap opening mask | 0 px |
| Outline | tertutup, 100 × 70 mm |

## Peringatan

1. **Finish belum ditentukan.** `.gbrjob` menulis `Finish: None`. PO harus memilih
   LF-HASL atau ENIG.
2. **Revision masih `rev?`** di `.gbrjob`. PO harus menulis
   `REV_D_CORE_ONLY / FAB_RULES_2026-11-28`.
3. **Silkscreen keluar 1.22 mm** di label H1/H2. Copper/mask tetap di dalam
   outline; fab CAM memotong silk di tepi.
4. **Carrier B.Silkscreen kosong** memang tidak ada legenda bawah.
5. **7 via-in-pad terekspos** oleh opening pad. Via tented tapi tidak
   plugged/filled. Ini catatan assembly/DFM, bukan error Gerber.
6. **Schematic parity belum dijalankan** karena schematic belum sepenuhnya
   terannotasi. DRC yang lulus adalah DRC geometri.
7. **Clearance minimum 0.5 mm terpenuhi, tetapi belum semuanya > 0.5.** DRC
   pada 0.55 mm menemukan 95 titik dengan clearance 0.50–0.54 mm. Jika tukang
   mensyaratkan **strictly > 0.5 mm**, perlu iterasi routing tambahan.
8. **Board ini SELV only.** Tidak ada mains di carrier. Status keseluruhan tetap
   `PROVISIONAL`; bukan `READY_FOR_FABRICATION`.

## Cara kirim

Kirim `SMARTPLUG_CARRIER_FAB_RULES_2026-11-28.zip` atau isi
`KIRIM_KE_TUKANG/Gerber/` + `Drill/`. Isi dulu `ORDER_CARRIER.txt`.

Untuk PSU, gunakan paket PSU yang sudah ada; PSU tidak berubah pada revisi ini.
