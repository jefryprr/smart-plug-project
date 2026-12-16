# POC 02 ? FUNCTIONAL CIRCUIT

**Result: NOT PASSED.**

The previous layout still has 48 label-only pins and 67 common-rail labels.
A compact local functional circuit with direct wires for every pin was not
achieved. The direct-wire attempts that added labels and wires together produced
20?74 netlist mismatches due to adjacent-pin label collisions.

## Blocker

- 10-unit pin pitch on U1/U2/connectors.
- No public junction API in `eda 0.3.78`.
- No net-aware orthogonal router.

Do not proceed to full reconstruction until this PoC is fixed.
