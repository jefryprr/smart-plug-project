# PSU Board — KiCad Native

**Board:** `psu_rev_d.kicad_pcb`
**Size:** 50 × 65 mm
**Layers:** 2, through-hole vias only
**Copper:** 2 oz target both sides
**Thickness:** 1.6 mm
**Mains board — prototype only**

## Files

| File | Content |
|---|---|
| `psu_rev_d.kicad_pro` | Standalone board project (no schematic sheet references) |
| `psu_rev_d.kicad_pcb` | Routed board |

There is **no native PSU schematic** in this folder. The functional PSU
schematic is in `hardware/psu/` as PNG/SVG and is not a fabrication input.

## Source hash

`psu_rev_d.kicad_pcb`:

`B02657FEEB968879C1F470FD06BE188E7B6BB1A174D19F154D1C0BADC5F91F4E`

The same hash is used in the verified Gerber package
`hardware/manufacturing/provisional/fabset_REV_D_2026-11-27/`.

## How to open

1. Use **KiCad 10.0.8 or newer**.
2. Open `psu_rev_d.kicad_pro`.
3. Open the PCB editor; the board is `psu_rev_d.kicad_pcb`.
4. Do not re-save with an older KiCad version.

## Important

- This is a **mains board**. Creepage/clearance, hipot, leakage, thermal, PE,
  and load tests are still `BLOCKED/UNVERIFIED`.
- The 2 mm routed slot at `x = 19..21`, `y = 0..45` is part of the board outline.
  It must be non-plated; no copper/plating may bridge it.
- PE is not on this PCB; PE is a separate chassis stud.
- Solder mask is not a creepage/clearance substitute.
- Do not energize mains from this board without competent engineer review and
  lab testing.
- For the PCB shop, use the verified Gerber ZIP in `1_KIRIM_KE_TUKANG/` unless
  they explicitly ask for KiCad.
