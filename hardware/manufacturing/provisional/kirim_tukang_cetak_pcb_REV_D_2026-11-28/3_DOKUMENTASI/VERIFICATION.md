# Verification — Fabset REV_D_CORE_ONLY (2026-11-27)

**Status:** `PROVISIONAL / ENGINEERING_REVIEW_REQUIRED / NOT_FOR_FABRICATION`

Dokumen ini mencatat pemeriksaan yang benar-benar dijalankan, termasuk
kesalahan yang ditemukan dan ekspor yang dibuang. Tujuannya agar hasil akhir
bisa diaudit, bukan hanya dipercaya.

## Source yang diverifikasi

| Source | SHA-256 |
|---|---|
| `hardware/kicad/smartplug.kicad_pcb` | `572F8A7DC8EB41B5B965E4AA2573E4A78EF78F3560FDB1D9AFC741BE0BE547F2` |
| `hardware/kicad/psu_rev_d.kicad_pcb` | `B02657FEEB968879C1F470FD06BE188E7B6BB1A174D19F154D1C0BADC5F91F4E` |

Hash live dicek sebelum dan sesudah copy ke snapshot. Snapshot konsisten:
`SNAPSHOT_CONSISTENT=YES`. Board PSU sempat berubah beberapa kali selama
pengerjaan (11:31, 11:32, 11:35); ekspor yang lebih awal dibuang.

## Perintah final

Semua dijalankan dari root repo, dengan KiCad 10.0.8.

### 1. DRC

```powershell
kicad-cli pcb drc --format json --severity-error --severity-warning `
  --exit-code-violations --output carrier_drc.json smartplug.kicad_pcb

kicad-cli pcb drc --format json --severity-error --severity-warning `
  --exit-code-violations --output psu_drc.json psu_rev_d.kicad_pcb
```

Hasil: **0 violations, 0 unconnected** untuk keduanya; exit code **0**.
Audit `--severity-all` juga 0 violations.

### 2. Gerber

```powershell
kicad-cli pcb export gerbers `
  --output carrier\Gerber `
  --layers "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts" `
  --precision 6 --check-zones smartplug.kicad_pcb

kicad-cli pcb export gerbers `
  --output psu\Gerber `
  --layers "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts" `
  --precision 6 --check-zones psu_rev_d.kicad_pcb
```

Exit code **0** untuk keduanya. `--subtract-soldermask` **tidak** dipakai:
pengujian menunjukkan silkscreen asli sudah 0 px overlap dengan opening mask,
sedangkan opsi subtract justru menambah fragmen di tepi opening.

### 3. Drill

```powershell
kicad-cli pcb export drill `
  --output carrier\Drill --format excellon --drill-origin absolute `
  --excellon-zeros-format decimal --excellon-oval-format route `
  --excellon-units mm --excellon-separate-th `
  --generate-map --map-format pdf --generate-report smartplug.kicad_pcb

kicad-cli pcb export drill `
  --output psu\Drill --format excellon --drill-origin absolute `
  --excellon-zeros-format decimal --excellon-oval-format route `
  --excellon-units mm --excellon-separate-th `
  --generate-map --map-format pdf --generate-report psu_rev_d.kicad_pcb
```

Exit code **0** untuk keduanya.

### 4. Verifikasi geometri

```powershell
tools\kicad\bin\python.exe scripts\verify_fabset.py `
  --fabset hardware\manufacturing\provisional\fabset_REV_D_2026-11-27 `
  --carrier-board <snapshot>\smartplug.kicad_pcb `
  --psu-board <snapshot>\psu_rev_d.kicad_pcb `
  --carrier-drc <pass6>\carrier_drc.json `
  --psu-drc <pass6>\psu_drc.json `
  --out verification.json
```

Exit code **0**; hasil keseluruhan **WARN** (0 FAIL).

## Hasil

| Pemeriksaan | Carrier | PSU |
|---|---|---|
| DRC violations / unconnected | 0 / 0 | 0 / 0 |
| Ukuran board (dengan stroke) | 100.10 × 70.10 mm | 50.10 × 65.10 mm |
| Tebal / layer | 1.6 mm / 2 | 1.6 mm / 2 |
| Via non-through | 0 | 0 |
| Gerber layer set | 7/7 | 7/7 |
| Header Gerber (X2, mm, 4.6, M02) | PASS | PASS |
| Outline tertutup, 1 komponen | PASS (4 segmen) | PASS (8 segmen) |
| Edge extents = board bbox | PASS | PASS |
| Copper/mask di luar outline | tidak ada | tidak ada |
| Drill PTH | 89 hit, max 0.0005 mm | 28 hit, max 0.0000 mm |
| Drill NPTH | 4 × 3.2 mm, max 0.0000 mm | 3 × 3.2 mm, max 0.0000 mm |
| Drill di luar board | 0 | 0 |
| Mask opening tiap pad | PASS | PASS |
| Silk overlap opening mask | 0 px | 0 px |
| Slot routed 2 mm | — | PASS, tidak ada copper/mask di dalam |
| Verifikasi keseluruhan | WARN | WARN |

## WARN yang tersisa

1. `.gbrjob` finish `None` → tentukan LF-HASL/ENIG di PO.
2. `.gbrjob` revision `rev?` → tulis `REV_D_CORE_ONLY` di PO.
3. `.gbrjob` PSU copper 0.035 mm (1 oz default) → PO harus menulis 2 oz.
4. Silkscreen keluar outline di label mounting hole: carrier 1.22 mm, PSU
   1.72 mm. Copper/mask tetap di dalam outline; fab CAM memotong silk di tepi.
5. Carrier `B.Silkscreen` kosong; file tetap ada agar set 7 layer lengkap.
6. Via terekspos oleh opening pad: carrier 7 via-in-pad + 4 via dekat pad;
   PSU 1 via-in-pad. Via tented, tidak plugged/filled. Ini catatan assembly.
7. Schematic parity tidak dijalankan: `kicad-cli pcb drc --schematic-parity`
   gagal mengambil netlist karena schematic belum sepenuhnya terannotasi.
   DRC yang lulus adalah DRC geometri, bukan creepage/hipot.

## Riwayat pemeriksaan dan ekspor yang dibuang

| Pass | Waktu | Hasil | Alasan dibuang |
|---|---|---|---|
| pass-1 | 11:23 | Carrier/Psu 7 layer | PSU berubah 11:31; F1/FID1 belum ada |
| pass-2 | 11:26 | Tanpa subtract | Pembanding silk; PSU masih versi lama |
| pass-3 | 11:32 | Snapshot 6838 | PSU berubah lagi 11:35 |
| pass-4 | 11:35 | Uji repeat | Menangkap typo `Edge_Cuts` vs `Edge.Cuts`; PSU berubah |
| pass-5 | 11:37 | Snapshot 6838 | PSU berubah 11:35:52 |
| **pass-6** | **11:39** | **Snapshot B026** | **Final** |

## Reproducibility

Pass-7 adalah ekspor ulang penuh dari snapshot final yang sama, dengan opsi
identik. Setelah timestamp di file Gerber/drill dinormalisasi, **0 perbedaan**
antara pass-6 dan pass-7. Ini menguji bahwa hasil bukan kebetulan satu run.

Kesalahan yang ditemukan dan diperbaiki:

- Pass-4 menulis `Edge_Cuts` (garis bawah). KiCad memberi pesan
  `Invalid layer name 'Edge_Cuts'` tetapi **exit code tetap 0** dan outline
  tidak diekspor. Ini menunjukkan exit code saja tidak cukup; verifikasi layer
  dan extents wajib.
- Pass-1 sampai pass-5 memakai board yang berubah. Semua dibuang; final
  memakai snapshot dengan hash yang dikunci.
- `--subtract-soldermask` diuji dan ditolak karena menambah fragmen silk di
  tepi opening; versi tanpa subtract memiliki 0 px overlap.

## Batas

- DRC adalah pemeriksaan geometri, bukan verifikasi creepage/clearance IEC
  60664-1, hipot, leakage, thermal, atau load.
- Verifikasi ini tidak membuktikan board aman untuk mains.
- PSU tetap `HARDWARE_VALIDATION_REQUIRED`; jangan energisasi tanpa review
  engineer kompeten dan prosedur lab.
