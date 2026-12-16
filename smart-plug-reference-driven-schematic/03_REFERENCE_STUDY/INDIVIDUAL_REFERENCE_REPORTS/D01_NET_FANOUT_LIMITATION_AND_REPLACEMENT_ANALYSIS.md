# D01 — NET-FANOUT LIMITATION AND REPLACEMENT ANALYSIS

**Repository:** https://github.com/easyeda/easyeda-enhanced-schematic-skill  
**Commit:** `0c4b9a0ad94d532923dee5c828a6efa7444f4506`  
**License:** MIT (declared in `SKILL.md` front matter)  
**Local:** `engineering-reference-lab/03_OFFICIAL_DOCUMENTATION/D01_ENHANCED_SCHEMATIC_SKILL`

## 1. What the skill actually instructs

`SKILL.md` line 4–6 says:

> “Place components from LCSC parts with proper spacing, then fan out all pins
> to net flags (power/ground) or net ports (signals) with short connecting wires.”

Line 20–21 says:

> “The result is a clean, non-overlapping layout where every pin has a visible
> net label connected by a short wire — `ready for the user to route connections
> manually`.”

This is **not** a direct-wired schematic generator. It is a placement and
fanout generator whose final state requires manual routing.

## 2. Why this produced the previous failure

The previous Smart Plug generator used:

- 80-unit stub wire at every mapped pin;
- a net label at every stub end;
- fixed module boxes and fixed spacing;
- no global wire router;
- only 7 point-to-point links.

This matches the D01 fanout pattern exactly. The result is electrically valid
but visually a “collection of stubs”, because the main connection is the label
pair, not a continuous wire.

## 3. Specific D01 parameters that are unsuitable

| D01 guidance | Problem for Smart Plug |
|---|---|
| ~100-unit module margin | creates oversized empty boxes |
| ESP32 module box 700×900+ | consumes a large fraction of the page |
| “ready for the user to route manually” | violates the direct-wire requirement |
| net flags/ports for all pins | hides physical cable paths |
| fixed small/medium/large spacing | not based on actual pin anchors or net topology |

## 4. Techniques retained

- Native component creation and property handling.
- Pin retrieval and rotation handling (same coordinate family).
- Object readback and cleanup.
- Module grouping as a **visual** aid only.

## 5. Techniques rejected

- Fanout every pin to a label as the final connection.
- Fixed module boxes with 100+ unit padding.
- Manual routing as the expected user workflow.
- Net label as a substitute for external cable wiring.

## 6. Replacement method

Use a **native multi-segment WIRE per net branch** (A01/B01 evidence), with
shared endpoints or explicit junction records, and reserve net labels as
identity annotations on already-connected wires. Place components by local
circuit topology, not by a fixed module grid.

## 7. Evidence

- `SKILL.md` lines 4–6, 20–21, 41, 45–47, 71–73, 92–98.
- A01 `.esch`: 13 multi-segment `WIRE` records for 22 components, 0 junction
  records.
- B01 `add_wire` line 564, `add_junction` line 615, `get_pin_position` line 628.
