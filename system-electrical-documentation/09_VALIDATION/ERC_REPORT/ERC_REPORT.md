# ERC / DRC Report — EasyEDA Pro

Date: 2026-12-06

- Tool: EasyEDA Pro 4.1.105, `sch_Drc.check(true, false, true)`
- Errors: 0
- Warnings: 5
- Total entries: 5

## Warning groups

1. `ATTRMATCHCODE`: C1_PSU and C1 share a matching code because they have the same value. Cosmetic.
2. `CHECKFLOATPIN` (4 groups): intentional NC/mechanical pins on P1, X1, J5/J6/J7, J8, J1A/J1B, U1, CT1, J2, U9, J3, J6, W5V_CARRIER.

No electrical error was reported. The warning set is documented in
`09_VALIDATION/ERC_REPORT/easyeda_drc.json`.

**This is not a safety ERC and does not prove mains isolation.**
