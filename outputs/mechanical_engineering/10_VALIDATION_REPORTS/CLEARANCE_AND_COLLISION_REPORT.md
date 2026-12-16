# Clearance and Collision Report

**Status:** COARSE AABB ONLY - not electrical clearance/creepage.

## Summary

- AABB pairs: 105
- Known explicit clearances: 5
- PASS_COARSE: 93
- EXEMPT_INTENDED_CONTACT: 9
- CONTACT_REVIEW: 0
- MARGINAL: 1
- REVIEW: 2
- FAIL_AABB_OVERLAP: 0

## MARGINAL / REVIEW / FAIL

| A | B | Min AABB (mm) | Verdict | Note |
|---|---|---:|---|---|
| PSU-BOARD | X1 | 1.80 | REVIEW | Coarse AABB only; not electrical clearance. |
| RLY-SHELF | X1 | 0.55 | MARGINAL | Coarse AABB only; not electrical clearance. |
| K1 | X1 | 1.30 | REVIEW | Coarse AABB only; not electrical clearance. |

## Known explicit clearances

| A | B | Min AABB (mm) | Verdict | Note |
|---|---|---:|---|---|
| X1 socket can | BLX-A fuse holder | 3.55 | REVIEW | From BOM_FIT_VERIFICATION.md; measure cover swing. |
| Relay top | Lid underside | 4.50 | PASS_COARSE | Relay top z=55.5; lid bottom z=60. |
| Relay shelf | BLX-A holder | 4.40 | REVIEW | Fuse service requires shelf removal. |
| Socket can | Internal rear wall | 0.30 | MARGINAL | Measure socket can; 46.0 cutout may need revision. |
| Relay shelf | Socket can | 0.80 | MARGINAL | Shelf y max 71.0; socket can y min 71.8. |

## Key findings

- Socket can to internal rear wall: **0.3 mm** - MARGINAL. Measure the can; the 46.0 cutout may need revision.
- Relay shelf to socket can: **0.55-0.8 mm** - MARGINAL. Verify before printing.
- Relay to socket: **1.3 mm**; PSU to socket: **1.8 mm** - REVIEW.
- PSU 30 mm lumped envelope intersects the relay shelf z=34..37 in the AABB. The actual component heights are not individually modelled -> UNVERIFIED.
- No non-exempt AABB penetration was found, but this is not a safety or tolerance-stack result.

Full table: `06_COORDINATE_TABLES/clearance_report.csv`.
