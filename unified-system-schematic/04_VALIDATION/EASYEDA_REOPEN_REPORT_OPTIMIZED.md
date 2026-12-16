# EASYEDA REOPEN REPORT — OPTIMIZED PROJECT

## 1. Project

```text
02_EASYEDA_NATIVE/PROJECT_OPTIMIZED/SMART_PLUG_UNIFIED_OPTIMIZED/SMART-PLUG-UNIFIED-OPTIMIZED.eprj3
```

- Schematic document: **1** — `UNIFIED_OPT`
- Schematic page: **1** — `SHEET_1`
- Canvas: **4676 × 1900** (custom wide format)
- Page Size field: **CUSTOM**
- Project UUID: `aab12dd2aed2cbc9d880a80bc904d5df43ee885f0e5b61f2da7aab4b63ff7681`
- Schematic UUID: `9d5a79606741841c`
- Page UUID: `1bb5a6e5ce1d8541`

## 2. Readback after reopen

| Item | Value |
|---|---:|
| Schematic documents | 1 |
| Schematic sheets | 1 |
| Components | 46 |
| Symbol pins | 225 |
| Mapped pins | 134 |
| Nets | 23 |
| Netlist mismatches | **0** |

## 3. Netlist comparison

```
pre-reopen  : 225 pins, 134 mapped, 23 nets
post-reopen : 225 pins, 134 mapped, 23 nets
differences : 0
```

Stored at:

- `03_CONNECTIVITY_DATA/easyeda_optimized_netlist_prereopen.json`
- `03_CONNECTIVITY_DATA/easyeda_optimized_netlist_reopened.json`

## 4. Equivalence with previous 18-page project

- Previous netlist: 225 pins, 134 mapped, 23 nets.
- Optimized netlist: 225 pins, 134 mapped, 23 nets.
- Endpoint map: **IDENTICAL**.
- Differences: **0**.

## 5. Direct links preserved

`LOAD_L`, `LOAD_N`, `RELAY_IN`, `PZEM_RX_5V`, `PZEM_TX_5V`, `CT_P`, `CT_N`
(7 native direct wires), plus 134 native net labels.

## 6. Editability

- `TB1` property update → readback `OPT EDITABILITY TEST` → revert to
  `KF129 fit/rating unverified.` → **PASS**.
- Netlist after revert: **0 mismatch**.

## 7. Result

**PASS.** The optimized native project opens from the delivered folder,
retains exactly one schematic and one sheet, and preserves the verified
electrical topology.
