# Carrier SELV — KiCad Native (Fab Rules Revision)

**Board:** `smartplug.kicad_pcb`
**Size:** 100 × 70 mm
**Layers:** 2, through-hole vias only
**Copper:** 1 oz both sides
**Thickness:** 1.6 mm
**SELV only — no mains on this PCB**

## Rules

- Track width: 0.40 mm signal, 0.60 mm power; minimum 0.30 mm
- Clearance: 0.50 mm
- Via: 1.10 mm diameter, 0.80 mm drill, annular 0.15 mm
- Minimum drill: 0.80 mm
- Hole clearance and hole-to-hole: 0.50 mm

## Files

| File | Content |
|---|---|
| `smartplug.kicad_pro` | KiCad project with the new rules |
| `smartplug.kicad_pcb` | Routed board |
| `smartplug.kicad_sch` | Root block schematic with 9 hierarchical sheets |
| `*.kicad_sch` | Child block sheets |
| `footprints/SmartPlug.pretty/Fuseholder_BLX-A_5x20mm.kicad_mod` | Project fuseholder footprint |

## Source hash

`smartplug.kicad_pcb`:

`BAEEF30F1BF0FF1BB7DDFB49A8C64D37312BE24931F3F63243361BBC8676BEFE`

The previous board (before this revision) is at
`hardware/manufacturing/provisional/source_backup_2026-11-28/`.

## How to open

1. Use **KiCad 10.0.8 or newer**.
2. Open `smartplug.kicad_pro`.
3. Open the PCB editor; the board is `smartplug.kicad_pcb`.
4. Do not re-save with an older KiCad version.

## Important

- The schematic is a **system block schematic**, not a symbol-level production
  schematic. The PCB is the fabrication source.
- DRC is **0 violations / 0 unconnected** at 0.5 mm clearance, 0.3 mm minimum
  track, 0.8 mm drill, and 0.5 mm hole clearance.
- ERC is **0 violations** on the block schematic.
- This is not a fabrication release. Use the verified Gerber in
  `KIRIM_KE_TUKANG/` for the PCB shop unless they explicitly ask for KiCad.
- No mains on this board; it receives 5 V from the PSU board.
