# Toolchain Report

Date: 2026-12-06

## Host

- Windows 10.0.26300, AMD64.
- Python (system) 3.11.15; KiCad Python 3.11.5 (for pcbnew).
- Node.js 24.15.0, npm 11.12.1.
- Git 2.54.0; base commit `d2b2397a10aec998c3614cefa18dbae8bd55cfce`.

## EDA

| Tool | Version | Use |
|---|---|---|
| KiCad CLI | 10.0.8 | Board read/export, DRC support, schematic read |
| pcbnew Python | 10.0.8 | Footprint/pad/net extraction |
| EasyEDA Pro | 4.1.105.0339a6cd | Native project, netlist, DRC, PDF/SVG/PNG export |

## Python libraries

- reportlab 5.1.0
- PyMuPDF 2.2
- lxml
- Pillow 13.0.0
- PyYAML
- NetworkX (available, not required for this run)

## MCP decision

No MCP server was enabled. The official EasyEDA Pro CLI (`open`, `invoke`,
`doc`, `session`) was used directly. It exposes the editor API and file format
without a third-party bridge, and it worked headless:

```
easyeda-pro open --headless true
easyeda-pro invoke --session <id> --code-file <script> --ext-uuid eda
easyeda-pro doc api ...
```

Candidate MCPs were not installed because the official CLI already provided
project creation, symbol placement, native wires, netlist, DRC, PDF/SVG/PNG
export, save and reopen. The MCP evaluation is recorded in
`08_ENGINEERING_ANALYSIS/` and the previous assembly package.

## Reproducibility

- All source files are read-only.
- All generated files are under `system-electrical-documentation/`.
- `10_AUTOMATION/run_all.ps1` runs the deterministic pipeline.
- EasyEDA project creation uses a fixed page/component plan in
  `10_AUTOMATION/generated/build_plan.json`.

## Limitations

- EasyEDA custom symbol update path returned false; library symbols were used.
- EasyEDA title block page-size text is stale on A3 pages.
- The PSU native schematic is not available; E03 is reconstructed from the PCB netlist.
- DRC is EasyEDA schematic DRC, not a mains safety ERC.
