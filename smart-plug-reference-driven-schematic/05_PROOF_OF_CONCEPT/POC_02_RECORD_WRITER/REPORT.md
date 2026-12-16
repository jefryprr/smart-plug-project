# POC_02 — record-level writer and junction semantics

**Status: PASS (sandbox).** This POC proves the native wire semantics used by
the full DIRECT_WIRED_V2 generator before the full project was routed.

## Sandbox

A fresh EasyEDA project page (`SANDBOX` / `TEST`) was created and three
resistors plus one 3-pin connector were placed with the native Source API:

- `RA` at (200, 200)
- `RB` at (400, 200)
- `RC` at (300, 300)
- `JX` (XH2.54-3P) at (600, 200)

Exact pin anchors were read with `sch_SourcePin.getGeometry`.

## Wires added

| Net | Native wire |
|---|---|
| A | `(180,200) → (160,200) → (160,210) → (585,210)` |
| B trunk | `(220,200) → (380,200)` |
| B branch to JX.2 | `(380,200) → (360,200) → (360,170) → (570,170) → (570,200) → (585,200)` |
| B T-branch to RC.1 | `(280,300) → (280,200) → (300,200)` |
| C | `(420,200) → (440,200) → (440,190) → (585,190)` |

The B branch to `RC.1` ends at `(300,200)`, which lies in the middle of the
B trunk `(220,200)–(380,200)`. Net C crosses the B branch at `(570,190)`
orthogonally; that point is a mid-segment crossing, not an endpoint.

## Netlist result

```json
{
  "RA.1": "A",
  "RA.2": "B",
  "RB.1": "B",
  "RB.2": "C",
  "JX.1": "A",
  "JX.2": "B",
  "JX.3": "C",
  "RC.1": "B"
}
```

- T-branch at `(300,200)` connected: PASS.
- Orthogonal crossing at `(570,190)` did not connect: PASS.
- No unexpected merge or split: PASS.
- API returned `ok: true` for every wire; repeated `add` calls for the same
  net merged into one wire group.

## Implication for the full project

The full generator uses the same native `WIRE` records, exact pin anchors,
shared-endpoint branches, and orthogonal mid-segment crossings. The full
project netlist was then verified at 134/134 mapped pins and 23/23 nets with
0 mismatches.
