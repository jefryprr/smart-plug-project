# Permintaan Quote 3D Print Enclosure — REV_D_CORE_ONLY

**Tanggal:** 2026-11-27  
**Tujuan:** quote harga cetak enclosure 220 × 120 × 70 mm, material ABS/ASA, untuk prototipe.  
**Status:** `PROTOTYPE_ONLY` / `NOT_FOR_MAINS_USE` — bukan enclosure bersertifikat.

## File yang dicetak

Wajib:

- `hardware/mechanical/export/body_bottom_recommended.stl`
- `hardware/mechanical/export/body_top_recommended.stl`

Opsional (bisa quote terpisah):

- `hardware/mechanical/export/relay_shelf.stl`
- `hardware/mechanical/export/psu_bracket.stl`
- `hardware/mechanical/export/pzem_bracket.stl`
- `hardware/mechanical/export/usb_cover.stl`
- `hardware/mechanical/export/devkit_key.stl`

Jangan cetak `gasket.stl` dalam ABS; gasket memakai silicone sheet 1 mm.

## Spesifikasi cetak

- Material: **ABS** (utama) atau **ASA** (alternatif). Jangan PLA untuk enclosure mains.
- Layer: **0.20 mm**.
- Wall/perimeter: **3 lapis** (minimal 1.2 mm; target 2.5 mm wall sudah ada di model).
- Infill: **25–30%**.
- Support: hanya di luar rongga elektronik; hindari support di lubang heat-set dan boss.
- Orientasi: body bottom dengan sisi terbuka di atas; body top flat.
- Akurasi: lubang heat-set M3 nominal **4.2 mm**; minta cek shrinkage ABS dan ream/test fit.
- Warna: hitam/abu-abu gelap.

## Pertanyaan wajib ke penjual

1. Harga total untuk 2 file body + lid, termasuk support/raft.
2. Harga untuk paket kecil (relay shelf, PSU bracket, PZEM bracket, USB cover, DevKit key).
3. Ongkir ke **Banyumas, Jawa Tengah** dan estimasi waktu.
4. Apakah material benar-benar ABS/ASA, bukan PLA? Minta foto/spesifikasi.
5. Build volume printer minimal **220 × 120 × 70 mm**.
6. Bisa tidak mengecek hole 4.2 mm dan tolerance shrinkage ABS?
7. Packing: bubble wrap + karton, karena part besar dan tipis.

## Template pesan

> Halo, saya mau cetak enclosure 220 × 120 × 70 mm, 2 part STL (body bottom + top). Material ABS atau ASA, layer 0.2 mm, 3 perimeter, infill 25–30%. File sudah watertight. Mohon quote total termasuk support, ongkir ke Banyumas, dan estimasi waktu. Tolong konfirmasi material yang dipakai bukan PLA, build volume minimal 220 × 120 × 70 mm, dan cek lubang heat-set M3 4.2 mm terhadap shrinkage ABS. Terima kasih.

## Catatan keselamatan

- Enclosure ini prototipe, bukan enclosure bersertifikat.
- ABS standar belum tentu UL94 V-0; jangan mengklaim flame-retardant tanpa datasheet.
- Jangan energisasi mains sebelum review engineer, PE continuity, hipot, thermal, dan uji fisik.
