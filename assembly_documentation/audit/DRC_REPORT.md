# DRC / ERC Report

Date: 2026-12-04

| Board | DRC | ERC | Notes |
|---|---|---|---|
| CARRIER | 0 violations / 0 unconnected | 0 violations | Geometry only; not creepage/hipot/thermal |
| PSU | 0 violations / 0 unconnected | NOT AVAILABLE (no native PSU schematic) | Geometry only; not creepage/hipot/thermal |

## Rule set used for carrier
- Clearance 0.50 mm; track minimum 0.30 mm (actual 0.40/0.60 mm); drill minimum 0.80 mm; via 1.10/0.80 mm; hole clearance and hole-to-hole 0.50 mm.
- DRC/ERC are digital checks. They do not prove physical function, isolation, or safety.

## PSU limit
- The PSU DRC report is from the existing REV_D project. There is no native PSU schematic in the package, so ERC is not available.
- PSU mains safety remains HOLD regardless of DRC.
