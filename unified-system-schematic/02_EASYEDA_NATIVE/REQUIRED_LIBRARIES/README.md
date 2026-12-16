# REQUIRED LIBRARIES

## System library

```text
Name: EasyEDA Pro system library
UUID: 0819f05c4eef4c71ace90d822a990e87
```

This library is bundled with EasyEDA Pro. The project uses it for all 46
symbols. No external library file is shipped because the symbols are part of
the editor installation.

## If symbols are missing

1. Open EasyEDA Pro → Library.
2. Repair/update the system library for the installed version.
3. Reopen the project and check that `UNIFIED` still has 46 components.

Do not replace a missing symbol with a graphical rectangle; that would remove
its electrical pins and break the netlist.

## Footprint / PCB

No PCB, footprint, or routing change is part of this deliverable. The
`pcb/PCB1.epcb2` placeholder in the project is empty and is not a production
board. Do not use it to update the source PCBs.
