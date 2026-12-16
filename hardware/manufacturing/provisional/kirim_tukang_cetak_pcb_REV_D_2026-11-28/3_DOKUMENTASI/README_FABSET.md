> **Catatan:** ini salinan README dari paket
> `fabset_REV_D_2026-11-27/`. Path `carrier/` dan `psu/` di dalam dokumen ini
> merujuk ke paket fabset asli, bukan ke struktur folder kirim ini. Untuk
> instruksi kirim, lihat `BACA_INI_DULU.md`.

# Fabset Gerber — REV_D_CORE_ONLY (2026-11-27)

**Status:** `PROVISIONAL / ENGINEERING_REVIEW_REQUIRED / NOT_FOR_FABRICATION`

Paket ini berisi **Gerber 7 layer + drill PTH/NPTH** untuk dua board pada revisi
`REV_D_CORE_ONLY`. Paket ini bukan release fabrikasi dan tidak mengubah status
`hardware/manufacturing/released/`.

## Board

| Board | Ukuran | Layer | File |
|---|---|---|---|
| Carrier SELV | 100 × 70 mm | 2 layer, 1 oz | `carrier/` |
| PSU mains | 50 × 65 mm | 2 layer, 2 oz target | `psu/` |

Keduanya memakai solder mask dan silkscreen dua sisi. Carrier tidak memakai
sisi mains; PSU memuat jalur mains dan slot routed 2 mm.

## Sumber yang dikunci

Ekspor dibuat dari snapshot board, bukan dari file yang bisa berubah saat proses
berjalan.

| Source | SHA-256 |
|---|---|
| `hardware/kicad/smartplug.kicad_pcb` | `572F8A7DC8EB41B5B965E4AA2573E4A78EF78F3560FDB1D9AFC741BE0BE547F2` |
| `hardware/kicad/psu_rev_d.kicad_pcb` | `B02657FEEB968879C1F470FD06BE188E7B6BB1A174D19F154D1C0BADC5F91F4E` |

Toolchain: **KiCad 10.0.8** (`tools/kicad/bin/kicad-cli.exe`).
Waktu ekspor: 2026-11-27 (Asia/Jakarta).

## Isi paket

- `carrier/Gerber/` — 7 layer + `smartplug-job.gbrjob`
- `carrier/Drill/` — PTH, NPTH, drill map PDF, drill report
- `psu/Gerber/` — 7 layer + `psu_rev_d-job.gbrjob`
- `psu/Drill/` — PTH, NPTH, drill map PDF, drill report
- `preview/` — render depan/belakang dari Gerber aktual
- `FAB_ORDER_SPEC.md` — parameter yang harus ditulis di PO fabrikasi
- `VERIFICATION.md` — perintah, hasil, dan batas pemeriksaan
- `verification.json` — hasil verifikasi mesin
- `SOURCE_HASHES.txt` — hash source dan toolchain
- `checksums.sha256` — checksum seluruh file paket
- `zips/` — ZIP siap kirim (carrier, PSU, dan paket gabungan)

## Hasil verifikasi

| Pemeriksaan | Carrier | PSU |
|---|---|---|
| DRC violations / unconnected | 0 / 0 | 0 / 0 |
| Layer count | 2 | 2 |
| Gerber layer set | 7/7 | 7/7 |
| Outline tertutup | PASS | PASS |
| Drill match pad/via | 89 PTH + 4 NPTH, max 0.0005 mm | 28 PTH + 3 NPTH, max 0.0000 mm |
| Mask opening tiap pad | PASS | PASS |
| Copper/mask di luar outline | tidak ada | tidak ada |
| Silk overlap opening mask | 0 px | 0 px |
| Slot routed PSU bersih | — | PASS |
| Verifikasi keseluruhan | `WARN` | `WARN` |

Tidak ada `FAIL` pada pemeriksaan geometri. Status `WARN` berasal dari catatan
metadata/DFM di bawah, bukan dari file Gerber yang hilang atau drill yang salah.

Ekspor repeat pass-7 dari snapshot yang sama menghasilkan **0 perbedaan**
setelah timestamp dinormalisasi; lihat `VERIFICATION.md`.

## Peringatan yang harus dibaca

1. **Finish belum ditetapkan.** `.gbrjob` menulis `Finish: None`. Tentukan
   **LF-HASL** atau **ENIG** di PO. Rekomendasi prototipe: LF-HASL.
2. **Revision masih `rev?`** di `.gbrjob`. PO harus menulis
   `REV_D_CORE_ONLY` dan tanggal ekspor.
3. **PSU 2 oz tidak tercermin di job file.** `.gbrjob` PSU masih memakai
   default 1 oz (0.035 mm). PO harus menulis **2 oz both sides** dan minta fab
   mengonfirmasi kemampuan serta menyesuaikan stackup.
4. **Silkscreen keluar sedikit dari outline** di label mounting hole:
   carrier sampai 1.22 mm, PSU sampai 1.72 mm di atas tepi. Tidak ada copper
   atau mask di luar outline; fab CAM umumnya memotong silkscreen di tepi board.
   Jika ingin benar-benar bersih, pindahkan label H1/H2/H3 ke dalam board.
5. **Carrier B.Silkscreen kosong** (tidak ada legenda bawah). File tetap
   disertakan agar set layer lengkap; fab boleh mengabaikannya.
6. **Via terekspos oleh opening pad.** Carrier: 7 via-in-pad + 4 via dekat pad;
   PSU: 1 via-in-pad. Via diset tented, tetapi tidak plugged/filled. Ini catatan
   assembly/DFM (risiko solder wicking), bukan error Gerber. Konfirmasi ke
   engineer/assembler sebelum PCBA.
7. **Schematic parity belum dijalankan.** `kicad-cli pcb drc --schematic-parity`
   gagal mengambil netlist karena schematic belum sepenuhnya terannotasi.
   DRC yang lulus adalah DRC geometri, bukan verifikasi creepage/hipot.
8. **PSU belum layak untuk mains.** Creepage/clearance IEC 60664-1, rating
   fuse/MOV/TCO/terminal, 2 oz thermal, hipot, leakage, PE, dan load test masih
   `BLOCKED`/`UNVERIFIED`. Jangan energisasi mains dari board ini tanpa review
   engineer kompeten dan uji lab.

## Batas keselamatan

- Ini bukan `READY_FOR_FABRICATION` dan bukan `READY_FOR_USE`.
- Solder mask bukan pengganti creepage/clearance.
- PE tidak ada di PCB PSU; PE memakai stud chassis terpisah.
- Jangan memakai paket ini untuk produksi mains sebelum gate F4 disetujui.

## Cara memakai

1. Baca `FAB_ORDER_SPEC.md`; isi quantity, warna, finish, dan alamat.
2. Kirim `zips/SMARTPLUG_CARRIER_REV_D_2026-11-27.zip` dan/atau
   `zips/SMARTPLUG_PSU_REV_D_2026-11-27.zip` ke fab.
3. Minta fab melakukan DFM review dan mengonfirmasi 2 oz untuk PSU.
4. Setelah board datang, lakukan inspeksi visual, continuity, dan uji sesuai
   rencana keselamatan. Jangan langsung energisasi mains.

## Verifikasi ulang

```powershell
tools\kicad\bin\python.exe scripts\verify_fabset.py `
  --fabset hardware\manufacturing\provisional\fabset_REV_D_2026-11-27 `
  --carrier-board hardware\kicad\smartplug.kicad_pcb `
  --psu-board hardware\kicad\psu_rev_d.kicad_pcb `
  --carrier-drc reports\fab_export_2026-11-27\carrier_drc_final.json `
  --psu-drc reports\fab_export_2026-11-27\psu_drc_final.json `
  --out reports\fab_export_2026-11-27\verification_recheck.json
```

Catatan: DRC report di atas harus dibuat dari source hash yang sama. Jika board
berubah, ekspor ulang dan jalankan verifikasi lagi.
