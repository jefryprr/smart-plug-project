# MCP Setup Report

Date: 2026-12-04

## Decision
No MCP server was enabled for this documentation run. The work was completed with the native KiCad CLI and pcbnew Python API, which are the primary geometry sources required by the task.

## Candidates evaluated

| Candidate | Repository | Observed | Decision |
|---|---|---|---|
| lucatib/kicad-mcp | https://github.com/lucatib/kicad-mcp | Supports KiCad 10; file-based PCB tools can work with KiCad closed; install needs a venv built from KiCad Python plus MCP client config | Not installed; pcbnew/KiCad CLI already covered inventory, DRC, exports, and drawings; avoided MCP restart/config dependency |
| HackInvent/kicad-mcp | https://github.com/HackInvent/kicad-mcp | KiCad 10+ plugin using official IPC; requires a running KiCad GUI and PCB editor | Not installed; headless session, GUI/IPC not available |
| Seeed-Studio/kicad-mcp-server | https://github.com/Seeed-Studio/kicad-mcp-server | repo reachable (feature branches observed) | Not installed; compatibility/benefit not demonstrated |
| mixelpixx/KiCAD-MCP-Server | https://github.com/mixelpixx/KiCAD-MCP-Server | repo reachable | Not installed; duplicate of CLI pipeline |
| INTI-CMNB/KiBot | https://github.com/INTI-CMNB/KiBot | repo reachable | Not used; custom ReportLab/SVG pipeline produced the required drawings |

## Why fallback is valid
- The task requires actual PCB geometry; pcbnew read both boards directly and KiCad CLI exported SVG/PDF/DXF/STEP.
- No MCP handshake or tool discovery was available in the headless session; installing an MCP server would add a restart/configuration dependency without adding geometry capability.
- No credentials, API keys, or provider configuration were read or changed.

## Activation notes
If an MCP server is later required, add it to the OpenCode configuration without overwriting existing provider/auth settings, then restart OpenCode and verify tool discovery. This package does not depend on MCP.
