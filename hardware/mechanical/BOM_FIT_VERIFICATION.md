# Mechanical BOM Fit Verification — CORE_ONLY_SHOPEE / MECH_R2

**Date:** 2026-11-27  
**Source BOM:** `bom/CORE_ONLY_SHOPEE_SHOPPING_LIST.csv`, `hardware/mechanical/MECHANICAL_BOM.csv`  
**Design:** `hardware/mechanical/parameters.yaml`, `source/enclosure.py`, `source/relay_shelf.py`  
**Status:** `PROTOTYPE_ONLY` / `UNVERIFIED_DIMENSIONS` / `NOT_FOR_MAINS_USE`

## 1. Findings that changed the model

| Item | Old model | Cart/PCB evidence | Action |
|---|---|---|---|
| Socket | 40×40×45 square body, 45.6 round cutout | DV DSMS-2P-16A datasheet photo shows a round can on a 50×50 flange; 80 g; fixing 38×38 | Model as a **45.4 mm round can, 45 mm deep**; printed cutout **46.0 mm** (45.6 + 0.2 radial); trim M4 bosses after the bore; socket y=34.5 to clear the back wall |
| Relay shelf | 55×43 plate at z=41.5 on right-wall bosses | HW-383 class 50×41×18.5; old screw tunnels had no head access; relay top hit the lid ring; shelf also hit the rear-right lid boss | **L-bracket on the front wall**, plate 56×60.5 at z=34, tab 30×2×16 with 2× M3×8 at z=44; cable-tie retention; lid-boss relief |
| USB cover | 36×26 plate, 30×20 opening, vertical bosses, horizontal cover holes | Old opening left no wall for screws; boss/lip overlap 845.5 mm³; DevKit USB faces +X | Opening **24×14**; plate **40×26×3**; lip **23.6×13.6×5**; two **Y-axis** M3×5 inserts at x=−58/−26; 2× M3×8 |
| Gasket | 216×116 frame on flat rim, no groove; contact ~0.5 mm | 1 mm silicone sheet 300×300 | **3.0 mm wide frame 218×118 / 212×112** in a **3.2×0.6 mm groove** on a 5 mm land; target 0.4 mm compression |
| PE stud | 10 mm boss, 4.3 mm blind hole | M4×12 preferred + nut/washers/ring terminal in cart (M4×16 too long for the 6 mm boss) | **Through-floor M4 metal path**: 12 mm boss, 9×2.5 mm recessed head, nut/star washer/ring terminal inside |
| DevKit key | Arm at x=−99, holes 2.5 mm off carrier inserts; screw heads covered | Carrier inserts at x=−101.5; DevKit DXF edge x=−99.83, RGB D6 at (7.11,29.07) | **Left-wall L-bracket** on two M3×8 bosses; arm at z=20..23 above the antenna end; correct board clears, reversed USB-C bodies hit |
| Button | 12 mm lid hole with 15 mm purchased cap | Tactile 6×6×5 at carrier z≈14.6; lid at z=60 → 45 mm gap | **Printed 56.9 mm plunger** + 16/6.4 mm lid guide boss; cap flange 14 mm; purchased cap becomes spare |
| RGB | 5 mm left-wall window at y=−13.57 | DevKit DXF RGB D6 at (7.11,29.07) → enclosure **(−61.4,−19.2)** | Remove left-wall window; add **lid 6 mm port + 8.2×2 mm recess** at the LED; optional 5.8×47 mm light pipe |
| Carrier screws | M3×8 direct into 5 mm insert | PCB 1.6 mm + insert 5 mm = 6.6 mm; M3×8 is 1.4 mm too long | Add four **printed 1.0 mm M3 spacers**; 1.0+1.6+5=7.6 mm, 0.4 mm clearance |
| Fuse holder | Assumed to collide with the socket can | BLX-A body is **between its pads** (board y=41.25..63.25 → enclosure y=−13.75..8.25); socket can starts y=11.8 | **No collision**; clearance ~3.55 mm. The earlier 415 mm³ blocker was a footprint-origin mistake. |

## 2. Hardware count mapping

| Hardware | Qty | Use |
|---|---:|---|
| M3×5 heat-set inserts | **10** | 4 lid + 4 carrier + 2 USB cover (cart has 10, no spare) |
| M3×16 lid screws | 4 | Lid |
| M3×8 module screws | **17** | 4 carrier + 3 PSU + 4 PZEM + 2 shelf + 2 USB + 2 key (cart has 22) |
| M4×16 socket screws | 4 | DV socket flange 38×38 |
| M4 PE screw/nut/ring | 1 set | Through-floor PE stud |
| Printed M3 spacer | 4 | Under carrier screws |
| Cable ties 2.5×100 | 4+ | Relay module retention |
| M12 vent | 0 | Not fitted |
| Nylon standoff M3×12 | 0 | Direct insert mounting |

## 3. Geometry verification

- Body: 220×120×60 mm, watertight; lid 220×120×10 mm, watertight.
- Gasket: 218×118 / 212×112, 3.0 mm wide, watertight.
- All 11 print parts watertight: body, lid, gasket, USB cover, key, plunger, light pipe, spacer, PZEM bracket, PSU bracket, relay shelf.
- Solid intersections (target 0):
  - body ∩ socket can = **0.0 mm³**
  - body ∩ relay shelf = **0.0 mm³**
  - body ∩ USB cover = **0.0 mm³**
  - body ∩ DevKit key = **0.0 mm³**
  - top ∩ button plunger = **0.0 mm³**
  - top ∩ RGB light pipe = **0.0 mm³**
  - body ∩ gasket = **0.0 mm³**
- Lid ∩ gasket = **~787 mm³**, consistent with 0.4 mm compression over the 3 mm frame.
- Socket/F1 BLX-A clearance ≈ **3.55 mm** (coarse box).
- PSU board is mounted at origin (44,−55) with bosses at (47,−52), (91,−52), (60,−13); the rear-right lid boss at (100,−50) is 2 mm outside the PCB. PZEM is at x=20 with bosses at (8.5,±32.5) and (31.5,±32.5). Board hole patterns are unchanged.
- PSU DRC after the review: **0 violations / 0 unconnected** (board restored; no functional change).
- No vent hole; no through-wall relay-shelf holes.

## 4. Open items / do not claim safe

- **Measure the received parts:** socket can diameter/depth and flange thickness, PZEM hole spacing, relay module height, BLX-A holder height/cover swing, M16 gland thread length, gasket sheet thickness.
- The socket can is modeled at 45.4 mm; a can larger than ~45.6 mm will not pass the 46.0 mm cutout and may hit the back wall.
- M4×16 socket screw length must be checked against the actual flange + 2.5 mm wall + 12 mm boss. If it bottoms, use M4×12 or a washer.
- The BLX-A fuse holder sits under the relay shelf; remove the shelf (2 screws) for fuse service. The cover swing is not modeled.
- Gasket compression/leak, IP rating, impact, thermal rise, creepage/clearance, PE continuity/fault current, hipot/leakage are all unverified.
- The printed enclosure is **not** a certified electrical enclosure. Do not energize 230 VAC without engineer review and lab tests.
- No claim of `READY_FOR_FABRICATION` or `READY_FOR_USE`.

## 5. Evidence files

- `BOM_FIT_CHECK.json` — machine-readable check result.
- `CLASH_REPORT.json` / `FIT_ANALYSIS.md` — coarse AABB report.
- `COMPONENT_DIMENSION_RESEARCH.md` — sources and confidence for each dimension.
- `hardware/mechanical/drawings/` — mounting plan, service access, assembly PDF.
