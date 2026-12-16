# Discrepancy Report

Date: 2026-12-04

| ID | Severity | Board / item | Description | Evidence | Impact | Action | Status |
|---|---|---|---|---|---|---|---|
| D-001 | Critical | PSU / mains | Creepage, clearance, isolation, hipot, leakage, PE, thermal, load, and enclosure are not verified. | Board + safety dossier | Mains energization is not safe to approve. | Competent engineer + lab tests. | HOLD |
| D-002 | High | PSU / D1 | Board value/footprint is SMBJ5.0A (SMB); BOM also contains E-015 1N4007 (DO-41). | PCB value vs BOM | Wrong diode/package could be installed. | Use E-051; verify cathode marking. | HOLD |
| D-003 | High | PSU / TB1,TB2 | BOM KF129-2P vs Phoenix MKDS 5.08 mm footprint. | BOM vs footprint | Body/retention/rating not proven. | Measure sample; revise footprint if needed. | HOLD |
| D-004 | High | PSU / C1 | Radial 100 uF/10 V capacitor has no verified BOM row; E-019 is the carrier SMD part. | BOM vs footprint | Wrong package could be purchased. | Select and verify radial part. | HOLD |
| D-005 | High | PSU / PS1 | HLK-5M05 pin identities, isolation, and batch certificate not verified. | Datasheet + board | Wrong insertion/isolation risk. | Measure/verify official datasheet. | HOLD |
| D-006 | Medium | Carrier / U9 | PCB is DIP-14, device is SOP-14; adapter E-009A required. | BOM + footprint | Wrong stack/orientation. | Continuity-check adapter pin 1-1. | HOLD |
| D-007 | Medium | PSU / F1 | Fuse holder and fuse are separate items. | BOM E-011/E-012 | Holder alone is not a fuse. | Purchase both; verify rating. | OPEN |
| D-008 | Medium | Both / 3D | KiCad 3D model library is not installed; populated STEP/STL contain no validated component models. | Export sizes + model list | 3D mechanical check incomplete. | Install/verify models; do not use populated 3D as proof. | HOLD |
| D-009 | Medium | Carrier / silk | Front silk extends 1.22 mm outside board at H1/H2; B.Silkscreen empty. | Gerber/board | Fab may clip silk; no copper/mask outside. | Accept or move labels. | OPEN |
| D-010 | Low | Carrier / clearance | Minimum 0.5 mm is met, but 95 points are 0.50-0.54 mm at 0.55 mm check. | DRC at 0.55 | Not all points exceed 0.5. | Accept min spec or reroute for margin. | OPEN |
| D-011 | Medium | PSU / schematic | No native PSU schematic; ERC unavailable. | Project files | Schematic-PCB parity not verified. | Create/recover native PSU schematic. | HOLD |
| D-012 | Medium | Procurement | Several BOM rows are PENDING_APPROVAL/PROVISIONAL/UNVERIFIED. | BOM | Purchase may be wrong. | Resolve BOM statuses. | HOLD |
