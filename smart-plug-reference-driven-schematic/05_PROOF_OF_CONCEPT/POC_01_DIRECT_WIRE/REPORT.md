# POC 01 ? DIRECT NATIVE WIRE

**Result: PASS for 7 point-to-point links; FAIL for full coverage.**

## Evidence

- `add_optimized_links.log`: 4 links (`LOAD_L`, `LOAD_N`, `CT_P`, `RELAY_IN`).
- `add_optimized_links2.log`: 3 links (`PZEM_RX_5V`, `PZEM_TX_5V`, `CT_N`).
- `verify_optimized_links2.log`: 0 netlist mismatches, 23 nets.

The native `addWire` primitive works with actual pin anchors. The failure is not
the wire primitive; it is the absence of a global net router and the dense
10-unit pin pitch on multi-pin ICs.

## Not proven

- A full 46-component direct route.
- External cable pin-to-pin direct wires.
- Junction-heavy bus routing.
