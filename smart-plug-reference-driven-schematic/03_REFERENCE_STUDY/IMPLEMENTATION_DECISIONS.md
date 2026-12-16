# IMPLEMENTATION DECISIONS

## 1. Chosen execution engine

- **Primary:** EasyEDA Pro 4.1.105 official CLI + `eda` extension API.
- **Reason:** installed, tested; can open/save project, place native symbols,
  read actual pin geometry, add native wires, add net labels, export netlist and
  PDF/SVG/PNG.
- **MCP:** none installed/tested; all four candidates are `NOT TESTED`. No MCP
  is used in the final pipeline.

## 2. Chosen layout model

- One sheet, custom wide canvas (4676 × 1900 units), functional clusters.
- Native symbols and native pins; no imported image.
- 7 direct native links (`LOAD_L`, `LOAD_N`, `RELAY_IN`, `PZEM_RX_5V`,
  `PZEM_TX_5V`, `CT_P`, `CT_N`) plus 134 net-label stubs.

## 3. Why the full direct-wire reconstruction is not completed

The reference format supports multi-segment `WIRE` records and branches at
shared endpoints (A01/A03 have 0 explicit junction records). The installed API
also supports `addWire` with point lists. The blocker is **not the wire
primitive**; it is the absence of a **net-aware orthogonal router** and the
10-unit pin pitch on multi-pin ICs.

Attempts to add direct wires to the dense label network produced:

- wire IDs merging across different nets;
- 20–74 netlist mismatches;
- GND merging with signal nets when routes touched adjacent pin stubs.

The electrically valid state was restored. A full 46-component direct route
requires one of:

1. a record-level writer that removes the old stubs/labels and writes a fresh
   wire net list with no legacy objects; or
2. a supervised EasyEDA GUI session with manual routing; or
3. a junction-capable/router-capable plugin.

## 4. Rejected approaches

| Approach | Reason |
|---|---|
| D01 net fanout | explicitly requires manual routing; caused the previous failure |
| MCP-only pipeline | untested in this environment |
| API `addWire` over existing label network | merged stubs/nets; broke netlist |
| Fixed A0 canvas first | caused excessive whitespace |
| Multi-sheet A03 layout | violates single-sheet requirement |

## 5. Next implementation step

Build a **record-level writer** that:

1. starts from a clean sheet with only components (no stubs/labels);
2. computes all pin anchors;
3. builds a net MST and routes orthogonal branches in reserved corridors;
4. writes one multi-segment `WIRE` per branch and explicit junction points only
   where needed;
5. exports netlist and compares endpoint sets;
6. repeats with collision feedback.

This is the only path likely to reach 100% direct coverage without manual GUI
routing. It is not implemented in this pass; the current deliverable remains
PARTIAL/HOLD.
