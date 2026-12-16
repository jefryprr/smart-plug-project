# Carrier SELV — KiCad Native

**Board:** `smartplug.kicad_pcb`
**Size:** 100 × 70 mm
**Layers:** 2, through-hole vias only
**Copper:** 1 oz both sides
**Thickness:** 1.6 mm
**SELV only — no mains on this PCB**

## Files

| File | Content |
|---|---|
| `smartplug.kicad_pro` | KiCad project |
| `smartplug.kicad_pcb` | Routed board |
| `smartplug.kicad_sch` | Root block schematic with 9 hierarchical sheets |
| `*.kicad_sch` | Child block sheets |
| `footprints/SmartPlug.pretty/Fuseholder_BLX-A_5x20mm.kicad_mod` | Project fuseholder footprint |

## Source hash

`smartplug.kicad_pcb`:

`572F8A7DC8EB41B5B965E4AA2573E4A78EF78F3560FDB1D9AFC741BE0BE547F2`

The same hash is used in the verified Gerber package
`hardware/manufacturing/provisional/fabset_REV_D_2026-11-27/`.

## How to open

1. Use **KiCad 10.0.8 or newer**.
2. Open `smartplug.kicad_pro`.
3. Open the PCB editor; the board is `smartplug.kicad_pcb`.
4. Do not re-save with an older KiCad version.

## Important

- The schematic is a **system block schematic** (text/labels), not a
  symbol-level production schematic. The PCB is the fabrication source.
- The board is routed and DRC is **0 violations / 0 unconnected** at 0.15 mm.
- This is not a fabrication release. Use the verified Gerber ZIP in
  `1_KIRIM_KE_TUKANG/` for the PCB shop unless they explicitly ask for KiCad.
- No mains on this board; it receives 5 V from the PSU board.
