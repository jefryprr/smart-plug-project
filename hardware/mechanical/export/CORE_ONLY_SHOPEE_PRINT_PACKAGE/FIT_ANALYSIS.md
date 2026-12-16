# Fit Analysis - REV_D_CORE_ONLY / MECH_R2

**Status:** coarse digital fit check only. Dimensions are approximate; no physical fit validation.

## Preset: recommended (220 x 120 x 70)

- Status: **PASS**
- Modules checked: 13
- Enclosure internal bounds (mm): (-107.5, -57.5, 2.5, 107.5, 57.5, 67.5)

## Limitations
- All module dimensions are approximate envelopes, not measured samples.
- PZEM/socket/relay dimensions must be measured on the purchased parts.
- No tolerance stack, cable bend, or thermal expansion is modeled.
- A PASS here is only a coarse digital fit check; it is not a mechanical validation.
- Barrier crossing check is a simple AABB test, not a creepage/clearance calculation.
- PSU component heights are lumped into a 30 mm envelope; the BLX-A cover swing and fuse service access under the relay shelf are not modeled.

## Interpretation
- A `PASS` is not a safety or manufacturing release.
- Only the confirmed 220 x 120 x 70 preset is generated; 150 x 100 and 180 x 120 are rejected.
- Physical fit requires measured samples, tolerance stack, cable bend, and assembly trial.

## MECH_R2 changes (2026-11-27)
- Carrier outline (100 x 70 mm) and four mounting holes are unchanged; four 1.0 mm printed spacers are added under the M3x8 carrier screws so they do not bottom in the 5 mm inserts.
- PSU board outline (50 x 65 mm), H1/H3/H4, HLK, BLX-A F1, TCO, MOV, and terminals are unchanged. The board is shifted left to origin (44,-55) so the rear-right lid boss at (100,-50) clears the PCB; PZEM is shifted to x=20. BLX-A body y=-13.75..8.25 vs socket can y=11.8 gives ~3.55 mm clearance. No PSU electrical change.
- Relay shelf is now an L-bracket on the front wall: plate x=50..106, y=-49.5..11.0, z=34..37; tab x=64.5..94.5, y=-49.5..-47.5, z=34..50; two M3x8 at x=70/90, z=44. The rear-right lid boss at (100,-50) is relieved. The relay is cable-tie retained; module hole spacing is not required.
- USB cover is 40x26x3 mm with a 23.6x13.6x5 mm lip; opening 24x14; two M3x8 into M3x5 inserts at x=-58/-26. The old 30x20 opening and vertical boss are removed.
- Gasket is 3.0 mm wide (218x118 / 212x112) in a 3.2x0.6 mm groove on a 5 mm body land. Lid pressure ring remains 10 mm wide. Leak test is still required.
- PE stud is a through-floor M4 metal path: 12 mm boss, 9x2.5 mm recessed head, ring terminal + star/flat washer + M4 nut inside. PE is never switched or fused.
- DevKit key is a left-wall L-bracket on two M3x8 bosses; the arm at z=20..23 sits above the antenna end. The carrier inserts are no longer used for the key.
- Button plunger is 56.9 mm long, running in a 16/6.4 mm lid guide boss; the purchased 15 mm cap is a spare.
- Onboard RGB is visible through a 6 mm lid port at (-61.4,-19.2) with an 8.2x2 mm recess; the optional 5.8x47 mm light pipe reaches z=21 above the LED.
- Socket is modeled as a 45.4 mm round can in a 46.0 mm printed cutout at y=34.5; the old 40x40 square body and left-wall RGB window are removed.
- Open items: socket can diameter/depth, relay height, BLX-A cover swing, gasket leak, material/flame/thermal/IP, PE continuity, creepage, hipot. No safety claim.
