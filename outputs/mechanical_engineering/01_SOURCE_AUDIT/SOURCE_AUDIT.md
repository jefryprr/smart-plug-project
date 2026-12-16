# SOURCE AUDIT ? MECHANICAL ASSEMBLY DOCUMENTATION

**Project:** SMART-PLUG-V2  
**Design revision:** REV_D_CORE_ONLY  
**Mechanical revision:** MECH_R2_2026-11-27  
**Audit date:** 2026-12-09  
**Status:** PROVISIONAL ? MEASUREMENT REQUIRED

## 1. Source files

| File | SHA-256 | Use |
|---|---|---|
| `PRD.md` | `dbddfe27cf8535f2732eff97d2e2d7db2ef5a885132c08b06dda1c49938dd984` | Product requirements; REV_D_CORE_ONLY scope |
| `bom/BOM_MASTER.csv` | `d7f66993845c62d1b458c8a7097a303d2937b1429ca1081958c5d2891182bce1` | Actual electrical BOM; CORE_ONLY |
| `bom/BOM_MECHANICAL.csv` | `d260cc0e847585afc09bed127899ff772860b88e937dfe51319bf9d73c7505ce` | Mechanical procurement lines; partial/BLOCKED |
| `hardware/mechanical/parameters.yaml` | `ec09da25d8617ca9ca7c91482b0ec7f986a1d87ca473cdd688d4f9b5e21438b2` | Primary parametric mechanical dimensions |
| `hardware/mechanical/source/enclosure.py` | `0545ac7f2d0b4e1eb8ba0568762ef18885693414e55c9361d178f039738b2a9d` | Enclosure/lid/gasket/covers |
| `hardware/mechanical/source/components.py` | `a87de13637afe8326219e17591a8adf57656e7c5066495db16594d64a63d2807` | Module envelopes and AABB fit |
| `hardware/mechanical/source/brackets.py` | `b851523da8d29fdb7cafad3fe484cff8723b5eb18553ce2ee5cdba5c4a39a00f` | PZEM/PSU/relay brackets |
| `hardware/mechanical/source/relay_shelf.py` | `2e490fcd1cedbd1a513c394d5217a80b28f09e4c50fa269fd15e23af30b66d84` | Relay L-shelf |
| `hardware/mechanical/BOM_FIT_VERIFICATION.md` | `c0f73c13f65ba2a76e1558da5a31fb8025632d2b8e3fe50e7ce33ea926df461d` | Fit findings and hardware counts |
| `hardware/mechanical/FIT_ANALYSIS.md` | `efb1f72ac8dca15e6d4fb236d296272d4138d179bc734a3623a50ee1d66f880d` | Coarse AABB fit report |
| `hardware/mechanical/COMPONENT_DIMENSION_RESEARCH.md` | `499c32e564cba0aeb8a90c40ad17332c14cbbf94bffcc5b12a9d924daf80f36a` | Dimension provenance/confidence |
| `hardware/kicad/smartplug.kicad_pcb` | `baeef30f1bf0ff1bb7ddfb49a8c64d37312be24931f3f63243361bbc8676befe` | Carrier PCB source (not modified) |
| `hardware/kicad/psu_rev_d.kicad_pcb` | `b02657feeb968879c1f470fd06be188e7b6bb1a174d19f154d1c0badc5f91f4e` | PSU PCB source (not modified) |

## 2. Data used

- Enclosure: 220 ? 120 ? 70 mm, wall 2.5 mm, body 60 mm + lid 10 mm.
- Carrier PCB: 100 ? 70 ? 1.6 mm; holes 93 ? 63 mm.
- Modules: PZEM-004T V4, HLK-5M05, HW-383-class 2-channel relay, ESP32-S3 DevKitC-1, tactile switch, onboard RGB.
- Socket: DV DSMS-2P-16A, 45.4 mm can ? 45 mm deep estimate, 50 ? 50 flange, 38 ? 38 fixing.
- Cable gland: M16, 5?10 mm cable, 16.3 thread, 22 ? 4 boss.
- PE: M4 through-floor, 12 mm boss, 9 ? 2.5 counterbore.
- Fasteners: M3?16 lid, M3?8 modules, M4?16 socket, M4?12 PE, M3?5 inserts.

## 3. Conflicts and decisions

1. **Insert quantity:** `BOM_MECHANICAL.csv` says 4; `parameters.yaml` and `BOM_FIT_VERIFICATION.md` use 10 (4 lid + 4 carrier + 2 USB). Decision: use 10 for placement; procurement must reconcile.
2. **Enclosure:** `BOM_MECHANICAL.csv` lists a purchased 220 ? 120 ? 70 ABS/IP65 box as BLOCKED; the CAD is a printed prototype. Decision: document the printed prototype; do not treat the purchased box as equivalent.
3. **Standoffs:** `BOM_MECHANICAL.csv` lists M3 nylon standoffs; CAD uses direct M3 inserts + 1 mm spacers. Decision: use the CAD/BOM_FIT stack.
4. **Size target:** the generic prompt suggests 10?15 cm; the actual socket/PZEM/PSU/relay require 220 mm. Decision: use the confirmed 220 ? 120 ? 70 target; record the trade-off.
5. **Component scope:** the generic prompt lists OLED, HLW8012, HLK-10M05, ISO7742, NTC. The actual REV_D BOM does not. Decision: do not invent placement; record as DEFERRED/NOT_IN_CURRENT_BOM. OLED drawing OD-012 is a scope-control sheet.

## 4. What this audit does not establish

- Physical dimensions of purchased samples.
- Material/flame/thermal/IP/impact performance.
- Electrical clearance/creepage.
- PE continuity/fault current.
- Hipot/leakage.
- Mains safety.

## 5. Source hierarchy

For placement, the order is:

1. `parameters.yaml` + `enclosure.py` (design-defined geometry).
2. `COMPONENT_DIMENSION_RESEARCH.md` + vendor datasheets (datasheet/estimated dimensions).
3. `components.py` (module envelopes).
4. `BOM_FIT_VERIFICATION.md` / `FIT_ANALYSIS.md` (coarse fit).
5. `BOM_MASTER.csv` (actual component scope).
6. `BOM_MECHANICAL.csv` (procurement, conflicts noted).

**Do not use the legacy `assembly_documentation/COMPLETE_ASSEMBLY_MANUAL.pdf` as the
current mechanical source.** It is retained as a reference; this package is the
current coordinate/assembly documentation.
