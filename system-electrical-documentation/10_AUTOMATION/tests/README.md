# Tests and Validation Entry Points

These are deterministic checks over the generated package.

| Check | Command |
|---|---|
| Drawing coverage / blank pages / SVG / PNG DPI | `python 10_AUTOMATION/scripts/validate_drawings.py` |
| Netlist comparison | see `09_VALIDATION/NETLIST_COMPARISON.csv` |
| Pin coverage | see `09_VALIDATION/PIN_COVERAGE.csv` |
| Source integrity | see `09_VALIDATION/SOURCE_INTEGRITY_REPORT.md` |
| EasyEDA DRC | see `09_VALIDATION/ERC_REPORT/easyeda_drc.json` |

## Expected results

- 24/24 drawings, all PDF/SVG/PNG pass.
- 46/46 native components.
- 134/134 mapped pins match.
- 0 netlist mismatches.
- EasyEDA DRC: 0 errors, 5 warnings.
- Carrier/PSU PCB SHA-256 unchanged.

The tests do not prove mains safety, module pinouts or mechanical fit.
