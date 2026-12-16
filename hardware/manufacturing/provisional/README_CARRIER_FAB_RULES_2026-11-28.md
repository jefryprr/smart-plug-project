# Carrier fab-rule revision — 2026-11-28

Use **`carrier_fab_rules_2026-11-28/`** for the carrier PCB order.

That package meets the requested fabrication rules:

- track width ≥ 0.3 mm (actual 0.4/0.6 mm)
- clearance ≥ 0.5 mm
- drill ≥ 0.8 mm, including vias (via 1.1 mm / 0.8 mm drill)

DRC: **0 violations / 0 unconnected**. ERC: **0 violations**.

The older carrier files in `fabset_REV_D_2026-11-27/` and
`kirim_tukang_cetak_pcb_REV_D_2026-11-28/` are superseded. The PSU board is
unchanged by this revision.

Status remains `PROVISIONAL / ENGINEERING_REVIEW_REQUIRED / NOT_FOR_FABRICATION`.
The carrier is SELV only; it has no mains.
