# Verification — Carrier Fab Rules Revision

**Status:** `PROVISIONAL / ENGINEERING_REVIEW_REQUIRED / NOT_FOR_FABRICATION`

## Source

| Item | Hash |
|---|---|
| New `smartplug.kicad_pcb` | `BAEEF30F1BF0FF1BB7DDFB49A8C64D37312BE24931F3F63243361BBC8676BEFE` |
| New `smartplug.kicad_pro` | `0ABEE55B7724E4AB75F9B767CEAD8E9907AEA98D4DA5E0B6305256A841DE435E` |
| Old board (backup) | `572F8A7DC8EB41B5B965E4AA2573E4A78EF78F3560FDB1D9AFC741BE0BE547F2` |

Backup board lama:
`hardware/manufacturing/provisional/source_backup_2026-11-28/smartplug_pre_fab_rules.kicad_pcb`.

## Aturan yang diverifikasi

| Aturan | Target | Aktual |
|---|---:|---:|
| Lebar jalur minimum | ≥ 0.30 mm | **0.40 mm** (72 track), **0.60 mm** (49 track) |
| Clearance minimum | ≥ 0.50 mm | DRC 0 pada 0.50 mm |
| Drill minimum | ≥ 0.80 mm | via 0.80; pad 0.80/0.95/1.00; NPTH 3.20 |
| Via | ≥ 0.80 drill | 14 × 1.10 mm / 0.80 mm, annular 0.15 |
| Hole clearance | 0.50 mm | DRC 0 pada 0.50 mm |
| Hole-to-hole | 0.50 mm | DRC 0 pada 0.50 mm |
| Copper edge | 0.50 mm | DRC 0 pada 0.50 mm |

## Perintah final

```powershell
# DRC dengan rules 0.5 / 0.3 / 0.8 / hole 0.5
tools\kicad\bin\kicad-cli.exe pcb drc --format json `
  --severity-error --severity-warning --exit-code-violations `
  --output carrier_final_live_drc.json hardware\kicad\smartplug.kicad_pcb

# ERC schematic blok
tools\kicad\bin\kicad-cli.exe sch erc --format json --exit-code-violations `
  --output carrier_final_live_erc.json hardware\kicad\smartplug.kicad_sch

# Gerber
tools\kicad\bin\kicad-cli.exe pcb export gerbers `
  --output KIRIM_KE_TUKANG\Gerber `
  --layers "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts" `
  --precision 6 --check-zones hardware\kicad\smartplug.kicad_pcb

# Drill
tools\kicad\bin\kicad-cli.exe pcb export drill `
  --output KIRIM_KE_TUKANG\Drill --format excellon --drill-origin absolute `
  --excellon-zeros-format decimal --excellon-oval-format route `
  --excellon-units mm --excellon-separate-th `
  --generate-map --map-format pdf --generate-report hardware\kicad\smartplug.kicad_pcb

# Verifikasi geometri
tools\kicad\bin\python.exe scripts\verify_fabset.py `
  --fabset <temp-carrier-verify> --carrier-board hardware\kicad\smartplug.kicad_pcb `
  --carrier-drc reports\fab_export_2026-11-27\carrier_final_live_drc.json `
  --out DOKUMENTASI\verification.json
```

Hasil: DRC **0 violations / 0 unconnected**, ERC **0 violations**,
verifikasi geometri **WARN, 0 FAIL**.

## Iterasi yang dilakukan

| Iterasi | Hasil | Catatan |
|---|---:|---|
| Awal, rules baru tanpa reroute | 112 clearance | Routing lama 0.15 tidak cukup |
| Reroute grid 0.25, via 1.2/0.8 | 54 clearance, 1 unconnected | Via keepout belum akurat |
| Router keepout via + GND via awal | 35 clearance, 2 unconnected | Pad overlap owner bug |
| Perbaikan owner `MIXED` | 5 clearance, 1 unconnected | Sisa 5 titik spesifik |
| Patch JP1 + nudge + stub | 1 clearance, 0 unconnected | Sisa 1 track dekat J1B |
| Nudge terakhir + via 1.1/0.8 + refill zone | **0 / 0** | Final |

## Hasil verifikasi Gerber

- 7 layer: F.Cu, B.Cu, F.Mask, B.Mask, F.Silkscreen, B.Silkscreen, Edge.Cuts
- Drill: **88 PTH + 4 NPTH**; tools PTH 0.8/0.95/1.0, NPTH 3.2
- Drill match pad/via: max **0.0005 mm**
- Semua pad punya mask opening
- Copper/mask di dalam outline
- Silk overlap opening mask: **0 px**
- Outline tertutup, 100 × 70 mm
- Job file: 2 layer, 1.6 mm

## WARN yang tersisa

1. `.gbrjob` finish `None` → isi LF-HASL/ENIG di PO.
2. `.gbrjob` revision `rev?` → isi `REV_D_CORE_ONLY / FAB_RULES_2026-11-28`.
3. Silkscreen keluar 1.22 mm di label H1/H2; fab CAM memotong di tepi.
4. Carrier B.Silkscreen kosong.
5. 7 via-in-pad terekspos; via tented, tidak plugged/filled. Catatan assembly.
6. Schematic parity belum dijalankan (schematic blok belum terannotasi).
7. DRC pada clearance 0.55 mm menemukan 95 titik dengan clearance 0.50–0.54 mm.
   Artinya minimum 0.5 mm terpenuhi, tetapi belum semuanya > 0.5 mm. Jika
   disyaratkan strictly > 0.5 mm, perlu reroute tambahan.

## Batas

- DRC/ERC adalah pemeriksaan digital, bukan jaminan fungsi fisik.
- Board ini SELV only; tidak ada mains.
- Status tetap `PROVISIONAL`, bukan `READY_FOR_FABRICATION` atau `READY_FOR_USE`.
