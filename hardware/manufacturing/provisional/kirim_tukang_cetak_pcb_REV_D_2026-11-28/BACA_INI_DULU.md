# Kirim ke Tukang Cetak PCB — REV_D_CORE_ONLY

**Status:** `PROVISIONAL / ENGINEERING_REVIEW_REQUIRED / NOT_FOR_FABRICATION`

Folder ini disiapkan untuk dikirim ke tukang cetak PCB. Isinya dipisah antara
**file yang benar-benar dipakai tukang cetak** dan **file KiCad native** yang
hanya untuk referensi atau jika tukang memintanya.

## 1. Yang dikirim ke tukang cetak

Gunakan isi folder `1_KIRIM_KE_TUKANG/`.

| Board | ZIP | Folder mentah |
|---|---|---|
| Carrier SELV 100 × 70 mm | `SMARTPLUG_CARRIER_REV_D_2026-11-27.zip` | `CARRIER_GERBER/` |
| PSU 50 × 65 mm | `SMARTPLUG_PSU_REV_D_2026-11-27.zip` | `PSU_GERBER/` |

ZIP dan folder mentah isinya sama. Kirim salah satu saja:

- Kalau tukang menerima ZIP: kirim ZIP-nya.
- Kalau tukang minta file mentah: kirim folder `CARRIER_GERBER/` atau
  `PSU_GERBER/` (di dalamnya ada `Gerber/` dan `Drill/`).

**Jangan kirim paket gabungan.** Kirim per board. Carrier dan PSU punya
spesifikasi berbeda (1 oz vs 2 oz target, dan PSU punya slot routed 2 mm).

## 2. File KiCad native

Folder `2_FILE_KICAD_NATIVE/` **bukan format fabrikasi**. Sebagian besar tukang
cetak PCB meminta Gerber/drill, bukan `.kicad_pcb`. Kirim folder ini hanya jika
tukang secara eksplisit meminta file KiCad.

| Folder | Isi | Catatan |
|---|---|---|
| `CARRIER/` | `smartplug.kicad_pro`, `smartplug.kicad_pcb`, schematic blok, footprint fuseholder | Buka `smartplug.kicad_pro` dengan KiCad 10.0.8+ |
| `PSU/` | `psu_rev_d.kicad_pro`, `psu_rev_d.kicad_pcb` | Buka `psu_rev_d.kicad_pro`; tidak ada schematic native PSU di folder ini |

Catatan penting:

- File native membutuhkan **KiCad 10.0.8 atau lebih baru**. Jangan buka dengan
  versi lama lalu simpan ulang; format bisa berubah.
- Schematic carrier adalah **system block schematic**, bukan schematic
  symbol-level produksi. PCB adalah sumber fabrikasi yang sebenarnya.
- PSU tidak punya schematic native di folder ini; schematic fungsional PSU ada
  di `hardware/psu/` (PNG/SVG) dan bukan input fabrikasi.
- Jika tukang membuka `.kicad_pcb` sendiri, mereka tetap harus melakukan plot
  Gerber/drill dan DFM review. Jangan menganggap file native sebagai release.

## 3. Yang wajib diisi di PO

Sebelum kirim, isi di `ORDER_CARRIER.txt` / `ORDER_PSU.txt`:

1. **Surface finish** — LF-HASL atau ENIG. Rekomendasi prototipe: LF-HASL.
2. **Warna** — misalnya green mask + white silkscreen.
3. **Quantity** dan **panelisasi**.
4. **PSU 2 oz** — `.gbrjob` PSU masih default 1 oz; PO harus menulis
   **2 oz both sides** dan minta tukang konfirmasi.
5. **Alamat pengiriman**.

## 4. Peringatan

- Carrier adalah **SELV only**, tidak ada mains.
- PSU memuat jalur mains. Creepage/clearance, hipot, leakage, thermal, PE, dan
  load test masih `BLOCKED/UNVERIFIED`.
- Jangan energisasi mains dari board ini tanpa review engineer kompeten dan uji
  lab.
- Ini bukan `READY_FOR_FABRICATION` dan bukan `READY_FOR_USE`.
- Solder mask bukan pengganti creepage/clearance.

## 5. Verifikasi

Detail lengkap ada di `3_DOKUMENTASI/VERIFICATION.md`. Ringkasnya:

- DRC carrier/PSU: **0 violations / 0 unconnected**
- Gerber 7 layer per board (copper, mask, silk, edge)
- Drill PTH/NPTH terpisah dan cocok dengan pad/via
- Outline tertutup, ukuran sesuai
- Semua pad punya mask opening
- Tidak ada copper/mask di luar outline
- Slot PSU 2 mm bersih

Checksum semua file ada di `CHECKSUMS.sha256`.

## 6. Kalau tukang bertanya

| Pertanyaan | Jawaban |
|---|---|
| Layer berapa? | 2 layer |
| Solder mask dua sisi? | Ya |
| Silkscreen dua sisi? | Ya; carrier bottom kosong |
| Finish? | LF-HASL (atau ENIG) |
| PSU copper? | 2 oz target, konfirmasi kemampuan |
| Ada slot? | Ya, PSU 2 mm non-plated di x=19..21, y=0..45 |
| Perlu impedance control? | Tidak |
| Perlu edge plating/castellation? | Tidak |
| Bisa kirim file KiCad? | Bisa, tapi Gerber lebih aman |
