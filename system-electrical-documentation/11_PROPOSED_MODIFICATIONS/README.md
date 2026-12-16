# Proposed Modifications — NOT AS-BUILT

Date: 2026-12-06

This folder contains engineering proposals only. They are **not** part of the
REV_D_CORE_ONLY design, BOM, native EasyEDA netlist or PCB.

| ID | Proposal | Reason |
|---|---|---|
| P-01 | Independent N-channel switching | Current two relay channels are driven together, not a linked DPST |
| P-02 | External isolation barrier | PZEM internal optocouplers are the only barrier |
| P-03 | PE stud and strain relief in enclosure | PE bonding and mains strain relief need a proper terminal |
| P-04 | 6 A breaker or higher-rated holder | 8 A rating is unsupported by the 6.3 A holder |
| P-05 | USB/service interlock | Prevent USB + mains backfeed |
| P-06 | Relay feedback input | Observed output state is not measured |

The drawing is available as:

- `E24_PROPOSED_MODIFICATION_DRAWING.pdf`
- `E24_PROPOSED_MODIFICATION_DRAWING.svg`
- `E24_PROPOSED_MODIFICATION_DRAWING.png`

Adopting any proposal requires a new design revision, schematic, PCB, BOM and
safety review.
