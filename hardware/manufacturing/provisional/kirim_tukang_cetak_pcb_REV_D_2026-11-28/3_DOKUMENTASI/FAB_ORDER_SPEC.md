# Fabrication Order Spec — REV_D_CORE_ONLY

**Status:** `PROVISIONAL / ENGINEERING_REVIEW_REQUIRED / NOT_FOR_FABRICATION`

Dokumen ini adalah parameter yang harus ditulis di PO fabrikasi. Jika ada
perbedaan dengan file `.gbrjob` dari KiCad, **dokumen ini dan PO yang menang**.

## Ringkasan

| Parameter | Carrier SELV | PSU |
|---|---|---|
| Board | `smartplug.kicad_pcb` | `psu_rev_d.kicad_pcb` |
| Ukuran | 100 × 70 mm | 50 × 65 mm |
| Layer | 2 layer, through-hole via | 2 layer, through-hole via |
| Material | FR4, UL94 V-0 | FR4, UL94 V-0; minta datasheet CTI/UL |
| Tebal | 1.6 mm ±10% | 1.6 mm ±10% |
| Copper | 1 oz kedua sisi | **2 oz target** kedua sisi |
| Solder mask | dua sisi | dua sisi |
| Silkscreen | dua sisi (bottom kosong) | dua sisi |
| Surface finish | **TBD** — LF-HASL/ENIG | **TBD** — LF-HASL/ENIG |
| Min trace/space | 0.30 / 0.15 mm | 1.00 / 0.20 mm |
| Via | tented, not plugged/filled | tented, not plugged/filled |
| Mounting hole | 4 × 3.2 mm NPTH | 3 × 3.2 mm NPTH |
| Fiducial | 3 × top | 3 × top |
| E-test | 100% flying probe | 100% flying probe |
| Impedance control | tidak perlu | tidak perlu |
| Edge plating/castellation | tidak | tidak |
| Paste/stencil | tidak termasuk (bare board) | tidak termasuk (bare board) |

Catatan: `GeneralSpecs.Size` di `.gbrjob` tertulis 100.1 × 70.1 mm dan
50.1 × 65.1 mm karena stroke outline 0.1 mm. Ukuran board sebenarnya adalah
**100 × 70 mm** dan **50 × 65 mm**.

## Override terhadap `.gbrjob`

| Item | Isi `.gbrjob` | Yang harus ditulis di PO |
|---|---|---|
| Finish | `None` | LF-HASL atau ENIG |
| Revision | `rev?` | `REV_D_CORE_ONLY`, 2026-11-27 |
| Copper PSU | 0.035 mm (1 oz default) | **2 oz / 0.070 mm** target |
| Ukuran | 100.1 / 50.1 mm | 100 / 50 mm (stroke 0.1 mm) |

## Instruksi khusus PSU

- Ada **slot routed 2 mm, non-plated**, di `x = 19..21`, `y = 0..45`
  (koordinat KiCad, terbuka di tepi atas). Modul HLK-5M05 menjembatani slot.
  Pastikan tidak ada copper, plating, atau burr yang menyambung melintasi slot.
- Jalur L/N utama memakai trace **4 mm**; target copper **2 oz**.
- **PE tidak ada di PCB.** PE memakai stud chassis terpisah; jangan menambahkan
  fitur PE ke board tanpa review.
- **Solder mask bukan pengganti creepage/clearance.** Jangan mengandalkan mask
  sebagai isolasi.
- Minta fab mengonfirmasi kemampuan **2 oz pada FR4 1.6 mm 2-layer** dan
  memberikan datasheet laminate (CTI, TG, UL94 V-0).
- **TB1/TB2: pin 1 = N, pin 2 = L** (untuk wiring, bukan fabrikasi).

## Copy-paste PO

```text
PCB FABRICATION ORDER — SMART-PLUG-V2 REV_D_CORE_ONLY
Revision/date: REV_D_CORE_ONLY, 2026-11-27
Toolchain: KiCad 10.0.8

BOARD 1 — SELV CARRIER
Size: 100 x 70 mm
Layers: 2 (double-sided, through-hole vias only)
Material: FR4, UL94 V-0
Thickness: 1.6 mm +/- 10%
Copper: 1 oz both sides
Surface finish: LF-HASL (or ENIG — confirm)
Solder mask: both sides, green
Silkscreen: both sides, white (bottom layer is empty by design)
Min trace/space: 0.30 / 0.15 mm
Vias: tented both sides, not plugged/filled
Mounting holes: 4 x 3.2 mm NPTH
Fiducials: 3 x 1 mm top, 2 mm mask opening
Electrical test: 100% flying probe / e-test
Impedance control: not required
Edge plating / castellation: none
Paste/stencil: not included (bare board)

BOARD 2 — PSU
Size: 50 x 65 mm
Layers: 2 (double-sided, through-hole vias only)
Material: FR4, UL94 V-0; provide laminate CTI/UL datasheet
Thickness: 1.6 mm +/- 10%
Copper: 2 oz both sides (confirm capability)
Surface finish: LF-HASL (or ENIG — confirm)
Solder mask: both sides, green
Silkscreen: both sides, white
Min trace/space: 1.00 / 0.20 mm
Vias: tented both sides, not plugged/filled
Mounting holes: 3 x 3.2 mm NPTH
Fiducials: 3 x 1 mm top, 2 mm mask opening
Special: 2 mm non-plated routed slot at x=19..21, y=0..45;
         no copper/plating across the slot; 4 mm L/N traces
Electrical test: 100% flying probe / e-test
Impedance control: not required
Edge plating / castellation: none
Paste/stencil: not included (bare board)

Quantity: [isi sendiri] pcs per board
Panelization: [single / panel with rails — isi sendiri]
Shipping: [alamat]
```

## Sebelum mengirim

1. Pastikan source hash masih sama dengan `SOURCE_HASHES.txt`. Jika board
   berubah, ekspor ulang; jangan memakai paket ini.
2. Buka preview `preview/*.png` dan cocokkan dengan board yang diharapkan.
3. Minta fab melakukan DFM review; jangan hanya mengandalkan exit code.
4. Setelah board datang, lakukan inspeksi visual, continuity, dan uji sesuai
   rencana keselamatan. PSU mains tetap `HARDWARE_VALIDATION_REQUIRED`.
