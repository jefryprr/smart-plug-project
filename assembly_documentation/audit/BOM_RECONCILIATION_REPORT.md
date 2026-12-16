# BOM Reconciliation Report

Date: 2026-12-04

## Result

- Carrier BOM lines: 17
- PSU BOM lines: 12
- Combined purchasing lines: 44

## Known conflicts and HOLD items

- **PSU C1**: existing E-019 is the carrier SMD electrolytic; the PSU uses a radial 100 uF/10 V capacitor. No verified BOM row; status HOLD.
- **PSU D1**: board value/footprint is SMBJ5.0A (SMB). BOM also contains E-015 1N4007 (DO-41); E-015 is not used on this PCB. E-051 is used; status COMPATIBLE CANDIDATE/NEEDS CONFIRMATION.
- **PSU F1**: footprint is the BLX-A fuse holder (E-012); the 5x20 fuse itself is E-011 and must be purchased separately.
- **U9**: PCB is DIP-14 but the actual device is SOP-14; adapter E-009A is mandatory. Adapter pinout must be continuity-checked.
- **TB1/TB2**: BOM value is KF129-2P, but the PCB footprint is Phoenix MKDS 5.08 mm. Body/fit/rating are UNVERIFIED; status HOLD.
- **PS1/HLK-5M05**: pin mapping and isolation evidence are not fully verified; status PENDING_APPROVAL.
- **Carrier J1A/J1B**: use two 1x22 female strips at 22.86 mm row spacing, not a 2x22 IDC socket.
- **Fiducials, mounting holes, test pads, JP1**: PCB features, not purchasable components.

## Status meaning

- `VERIFIED`: evidence is sufficient for purchase.
- `COMPATIBLE CANDIDATE`: likely compatible but requires confirmation.
- `NEEDS CONFIRMATION`: datasheet/rating/batch must be checked.
- `HOLD`: do not purchase/assemble until resolved.
- `NOT A PURCHASABLE COMPONENT`: PCB feature.
