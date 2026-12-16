import csv
import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / ".venv" / "Lib" / "site-packages"))
sys.path.append(str(Path(__file__).resolve().parent))
import drawing_lib as dl

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "assembly_documentation"
DATE = "2026-12-04"

CARRIER = {
    "C1": ["E-019"], "C2": ["E-020"], "C3": ["E-020A"], "C4": ["E-020B"],
    "R1": ["E-016"], "R2": ["E-017"], "R4": ["E-018A"], "R5": ["E-018B"], "R8": ["E-018E"],
    "Q1": ["E-008"], "U9": ["E-009", "E-009A"],
    "J1A": ["E-024"], "J1B": ["E-024"], "J2": ["E-025"], "J3": ["E-026"],
    "J6": ["E-047"], "J8": ["E-049"],
}
PSU = {
    "PS1": ["E-003"], "F1": ["E-012"], "F1-FUSE": ["E-011"], "F2": ["E-050"],
    "MOV1": ["E-013"], "TF1": ["E-014"], "D1": ["E-051"],
    "TB1": ["E-029"], "TB2": ["E-055"], "J5": ["E-053"], "J6": ["E-053"], "J7": ["E-053"],
    "C2": ["E-020"],
}
OFFBOARD = ["E-001", "E-002", "E-010", "E-023", "E-054", "E-010A", "E-010B", "E-037", "E-038", "E-044", "E-045", "E-046", "E-036", "E-039", "E-040", "E-042"]
QTY_OVERRIDE = {("CARRIER", "E-024"): 2, ("PSU", "E-053"): 3, ("PSU", "F1-FUSE"): 1}
STATUS_MAP = {
    "VERIFIED": "VERIFIED",
    "PROVISIONAL": "COMPATIBLE CANDIDATE",
    "PENDING_APPROVAL": "NEEDS CONFIRMATION",
    "DOCUMENTATION_DEFICIENT": "NEEDS CONFIRMATION",
    "UNVERIFIED": "NEEDS CONFIRMATION",
    "BLOCKED": "HOLD",
    "DEFERRED_CORE_ONLY": "DO NOT PURCHASE",
}
STATUS_RANK = {"VERIFIED": 0, "COMPATIBLE CANDIDATE": 1, "NEEDS CONFIRMATION": 2, "HOLD": 3, "DO NOT PURCHASE": 4, "NOT A PURCHASABLE COMPONENT": 5}


def load_bom():
    rows = {}
    for name in ("BOM_ELECTRICAL.csv", "BOM_MECHANICAL.csv"):
        with (ROOT / "bom" / name).open(newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                rows[row["item_id"]] = row
    return rows


def status_of(row):
    raw = (row.get("approved_status") or "UNVERIFIED").strip()
    if raw == "DEFERRED_CORE_ONLY":
        return "DO NOT PURCHASE"
    return STATUS_MAP.get(raw, "NEEDS CONFIRMATION")


def bom_row(board, ref, item_ids, rows, qty=1, note=""):
    if not item_ids:
        return {
            "board": board, "item_id": "", "refs": ref, "description": "PCB feature / no purchase",
            "manufacturer": "", "mpn": "", "package": "", "footprint": "", "qty_required": 0,
            "status": "NOT A PURCHASABLE COMPONENT", "datasheet": "", "notes": note or "Do not purchase; PCB-integrated feature.",
        }
    row = rows.get(item_ids[0], {})
    q = QTY_OVERRIDE.get((board, item_ids[0]), qty)
    return {
        "board": board,
        "item_id": "+".join(item_ids),
        "refs": ref,
        "description": row.get("description", ""),
        "manufacturer": row.get("manufacturer", ""),
        "mpn": row.get("manufacturer_part_number", ""),
        "package": row.get("footprint_id", ""),
        "footprint": row.get("footprint_id", ""),
        "qty_required": q,
        "status": status_of(row),
        "datasheet": row.get("datasheet_url", ""),
        "notes": "; ".join(x for x in [note, row.get("notes", "")] if x),
    }


def write_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def draw_bom_pdf(path, title, rows, board_label):
    pages = []
    per_page = 22
    chunks = [rows[i:i + per_page] for i in range(0, len(rows), per_page)] or [[]]
    for pi, chunk in enumerate(chunks):
        sheet = dl.PDFSheet(path.with_name(path.stem + (f"_p{pi+1}" if len(chunks) > 1 else "") + ".pdf"), *dl.PAGE_A4)
        dl.draw_border(sheet)
        sheet.text(12, 16, "SMART-PLUG-V2  |  " + title, size=3.2, bold=True)
        header = ["ITEM", "REFS", "QTY", "DESCRIPTION", "MPN", "PACKAGE", "STATUS"]
        data = [header]
        for r in chunk:
            data.append([r["item_id"] or "-", r["refs"], r["qty_required"], r["description"], r["mpn"] or "UNKNOWN", r["package"] or "-", r["status"]])
        dl.draw_table(sheet, data, 12, 30, [20, 24, 10, 92, 38, 40, 30], row_height=5.5, font_size=1.55)
        dl.draw_title_block(sheet, {"project": "SMART-PLUG-V2", "board": board_label, "title": title, "drawing_no": "BOM", "pcb_rev": "REV_D_CORE_ONLY", "doc_rev": "A", "date": DATE, "scale": "NTS", "sheet": f"{pi+1} / {len(chunks)}", "size": "A4", "source_file": "BOM_ELECTRICAL.csv / BOM_MECHANICAL.csv", "source_sha": "SEE SOURCE_HASHES", "status": "PROVISIONAL"}, 160, 160, 125, 35)
        sheet.text(12, 195, f"Page {pi+1} of {len(chunks)}  |  Status HOLD/NEEDS CONFIRMATION must be resolved before purchase.  |  {DATE}", size=1.6)
        sheet.save()
        pages.append(Path(str(sheet.path)))
    if len(pages) > 1:
        import pymupdf
        merged = pymupdf.open()
        for p in pages:
            merged.insert_pdf(pymupdf.open(p))
        merged.save(path)
        merged.close()
        for p in pages:
            p.unlink(missing_ok=True)
    print("wrote", path, flush=True)


def main():
    rows = load_bom()
    inv_c = json.loads((DOC / "01_carrier_pcb/13_source_data/CARRIER_inventory.json").read_text())
    inv_p = json.loads((DOC / "02_psu_pcb/13_source_data/PSU_inventory.json").read_text())
    out = {
        "CARRIER": [],
        "PSU": [],
    }
    for rec in sorted(inv_c["footprints"], key=lambda r: dl.natural_key(r["ref"])):
        ref = rec["ref"]
        if ref in {"J1A", "J1B"}:
            continue
        if ref in CARRIER:
            out["CARRIER"].append(bom_row("CARRIER", ref, CARRIER[ref], rows))
        elif rec["classification"].startswith("PCB_FEATURE"):
            continue
    for rec in sorted(inv_p["footprints"], key=lambda r: dl.natural_key(r["ref"])):
        ref = rec["ref"]
        if ref in {"J5", "J6", "J7"}:
            continue
        if ref in PSU:
            out["PSU"].append(bom_row("PSU", ref, PSU[ref], rows))
        elif ref == "C1":
            out["PSU"].append({
                "board": "PSU", "item_id": "PSU-C1", "refs": "C1", "description": "Bulk electrolytic 100 uF 10 V radial, 6.3 mm, 2.5 mm pitch",
                "manufacturer": "UNKNOWN", "mpn": "UNKNOWN", "package": "CP_Radial_D6.3mm_P2.50mm", "footprint": "CP_Radial_D6.3mm_P2.50mm",
                "qty_required": 1, "status": "HOLD", "datasheet": "",
                "notes": "No verified BOM row for the PSU radial capacitor; existing E-019 is the carrier SMD electrolytic. Do not substitute without verification.",
            })
        elif rec["classification"].startswith("PCB_FEATURE"):
            continue
    out["CARRIER"].append(bom_row("CARRIER", "J1A,J1B", ["E-024"], rows, qty=2, note="Two 1x22 female strips; do not use a 2x22 IDC socket."))
    out["PSU"].append(bom_row("PSU", "J5,J6,J7", ["E-053"], rows, qty=3, note="Three 2-pin JST-XH 5 V outputs."))
    # Add separate fuse and adapter lines.
    out["PSU"].append(bom_row("PSU", "F1-FUSE", ["E-011"], rows, qty=1, note="Fuse is separate from the PCB fuse holder F1."))
    out["CARRIER"].append(bom_row("CARRIER", "AD1", ["E-009A"], rows, qty=1, note="SOP-14 to DIP-14 adapter for U9; not a PCB footprint."))
    fields = ["board", "item_id", "refs", "description", "manufacturer", "mpn", "package", "footprint", "qty_required", "status", "datasheet", "notes"]
    write_csv(DOC / "01_carrier_pcb/11_bom/CARRIER_PURCHASING_BOM.csv", out["CARRIER"], fields)
    write_csv(DOC / "02_psu_pcb/11_bom/PSU_PURCHASING_BOM.csv", out["PSU"], fields)
    draw_bom_pdf(DOC / "01_carrier_pcb/11_bom/CARRIER_PURCHASING_BOM.pdf", "CARRIER PURCHASING BOM", out["CARRIER"], "CARRIER")
    draw_bom_pdf(DOC / "02_psu_pcb/11_bom/PSU_PURCHASING_BOM.pdf", "PSU PURCHASING BOM", out["PSU"], "PSU")
    # Combined: merge by item_id + package, sum qty; keep worst status.
    combined = {}
    for r in out["CARRIER"] + out["PSU"]:
        if r["status"] == "NOT A PURCHASABLE COMPONENT":
            continue
        key = (r["item_id"], r["package"], r["mpn"])
        if key not in combined:
            combined[key] = dict(r, refs=r["refs"], board=r["board"])
        else:
            combined[key]["refs"] += "," + r["refs"]
            combined[key]["qty_required"] += r["qty_required"]
            if STATUS_RANK.get(r["status"], 9) > STATUS_RANK.get(combined[key]["status"], 9):
                combined[key]["status"] = r["status"]
    for item_id in OFFBOARD:
        row = rows.get(item_id)
        if not row:
            continue
        if row.get("approved_status") == "DEFERRED_CORE_ONLY":
            continue
        combined[(item_id, row.get("footprint_id", ""), row.get("manufacturer_part_number", ""))] = {
            "board": "OFFBOARD/MECH", "item_id": item_id, "refs": row.get("reference_designators", ""),
            "description": row.get("description", ""), "manufacturer": row.get("manufacturer", ""),
            "mpn": row.get("manufacturer_part_number", ""), "package": row.get("footprint_id", ""),
            "footprint": row.get("footprint_id", ""), "qty_required": float(row.get("qty_per_unit") or 1),
            "status": status_of(row), "datasheet": row.get("datasheet_url", ""), "notes": row.get("notes", ""),
        }
    combined_rows = sorted(combined.values(), key=lambda r: (r["item_id"], r["package"]))
    write_csv(DOC / "03_combined_documentation/combined_purchasing_bom.csv", combined_rows, fields)
    draw_bom_pdf(DOC / "03_combined_documentation/combined_purchasing_bom.pdf", "COMBINED PURCHASING BOM — CARRIER + PSU + OFF-BOARD", combined_rows, "COMBINED")
    # Reconciliation report
    lines = [
        "# BOM Reconciliation Report", "",
        f"Date: {DATE}", "",
        "## Result", "",
        f"- Carrier BOM lines: {len(out['CARRIER'])}",
        f"- PSU BOM lines: {len(out['PSU'])}",
        f"- Combined purchasing lines: {len(combined_rows)}", "",
        "## Known conflicts and HOLD items", "",
        "- **PSU C1**: existing E-019 is the carrier SMD electrolytic; the PSU uses a radial 100 uF/10 V capacitor. No verified BOM row; status HOLD.",
        "- **PSU D1**: board value/footprint is SMBJ5.0A (SMB). BOM also contains E-015 1N4007 (DO-41); E-015 is not used on this PCB. E-051 is used; status COMPATIBLE CANDIDATE/NEEDS CONFIRMATION.",
        "- **PSU F1**: footprint is the BLX-A fuse holder (E-012); the 5x20 fuse itself is E-011 and must be purchased separately.",
        "- **U9**: PCB is DIP-14 but the actual device is SOP-14; adapter E-009A is mandatory. Adapter pinout must be continuity-checked.",
        "- **TB1/TB2**: BOM value is KF129-2P, but the PCB footprint is Phoenix MKDS 5.08 mm. Body/fit/rating are UNVERIFIED; status HOLD.",
        "- **PS1/HLK-5M05**: pin mapping and isolation evidence are not fully verified; status PENDING_APPROVAL.",
        "- **Carrier J1A/J1B**: use two 1x22 female strips at 22.86 mm row spacing, not a 2x22 IDC socket.",
        "- **Fiducials, mounting holes, test pads, JP1**: PCB features, not purchasable components.",
        "", "## Status meaning", "",
        "- `VERIFIED`: evidence is sufficient for purchase.",
        "- `COMPATIBLE CANDIDATE`: likely compatible but requires confirmation.",
        "- `NEEDS CONFIRMATION`: datasheet/rating/batch must be checked.",
        "- `HOLD`: do not purchase/assemble until resolved.",
        "- `NOT A PURCHASABLE COMPONENT`: PCB feature.",
    ]
    (DOC / "audit/BOM_RECONCILIATION_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote BOM reports", flush=True)


if __name__ == "__main__":
    main()
