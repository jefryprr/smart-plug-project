#!/usr/bin/env python3
"""Build the Shopee shopping workbook and the cart-vs-list comparison."""
from __future__ import annotations

import csv
import json
from collections import OrderedDict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "bom" / "CORE_ONLY_SHOPEE_SHOPPING_LIST.csv"
CART_PATH = ROOT / "reports" / "shopee_cart_after_removals_20261127.json"
XLSX_PATH = ROOT / "bom" / "CORE_ONLY_SHOPEE_SHOPPING_LIST.xlsx"
REPORT_PATH = ROOT / "reports" / "SHOPEE_CART_VS_EXCEL_20261127.md"

# ── styles ──────────────────────────────────────────────────────────────────
NAVY = "1F4E78"
BLUE = "2F75B5"
LIGHT_BLUE = "D9E1F2"
PALE_BLUE = "DDEBF7"
GREEN = "C6EFCE"
ORANGE = "FFEB9C"
RED = "FFC7CE"
GRAY = "D9D9D9"
YELLOW = "FFF2CC"
PURPLE = "E4DFEC"
WHITE = "FFFFFF"

THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

STATUS_FILL = {
    "BELI": PatternFill("solid", fgColor=GREEN),
    "PERLU_KONFIRMASI": PatternFill("solid", fgColor=ORANGE),
    "BELUM_ADA_HARGA": PatternFill("solid", fgColor=RED),
    "DIMILIKI": PatternFill("solid", fgColor=PALE_BLUE),
    "TIDAK_DIPAKAI": PatternFill("solid", fgColor=GRAY),
    "OPSIONAL": PatternFill("solid", fgColor=YELLOW),
    "JASA": PatternFill("solid", fgColor=PURPLE),
    "TERCAKUP": PatternFill("solid", fgColor=GRAY),
    "CEK_SENDIRI": PatternFill("solid", fgColor=PALE_BLUE),
    "QUOTE": PatternFill("solid", fgColor=ORANGE),
    "JASA_LAB": PatternFill("solid", fgColor=PURPLE),
}

MONEY = '"Rp"#,##0'
CATEGORY_ORDER = {
    "MCU & METERING": 1,
    "POWER & SWITCHING": 2,
    "PROTEKSI MAINS": 3,
    "PCB & KONEKTOR": 4,
    "ENCLOSURE & MEKANIK": 5,
    "KABEL & FASTENER": 6,
    "PASSIVE & SEMI": 7,
}
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="top", wrap_text=True)
LEFT_CENTER = Alignment(horizontal="left", vertical="center", wrap_text=True)


def load_rows() -> list[dict]:
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def load_cart() -> dict:
    cart = json.loads(CART_PATH.read_text(encoding="utf-8-sig"))
    for item in cart["items"]:
        item["price_idr"] = round(item["price"] / 100000)
        item["modelid"] = str(item.get("modelid") or "")
        item["shopid"] = str(item.get("shopid") or "")
        item["itemid"] = str(item.get("itemid") or "")
        item["model_name"] = item.get("model_name") or ""
    return cart


def as_int(value: str | int | None) -> int | None:
    text = str(value or "").strip()
    if not text:
        return None
    try:
        return int(float(text))
    except ValueError:
        return None


def as_float(value: str | int | None) -> float | None:
    text = str(value or "").strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def style_header(ws, row: int, ncols: int) -> None:
    for col in range(1, ncols + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.font = Font(bold=True, color=WHITE, size=9)
        cell.alignment = CENTER
        cell.border = BORDER
    ws.row_dimensions[row].height = 32


def title_block(ws, title: str, subtitle: str, ncols: int) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c = ws.cell(row=1, column=1, value=title)
    c.font = Font(bold=True, size=16, color=NAVY)
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 26

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    c = ws.cell(row=2, column=1, value=subtitle)
    c.font = Font(size=9, color="595959")
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[2].height = 26

    ws.merge_cells(start_row=3, start_column=1, end_row=3, end_column=ncols)
    c = ws.cell(row=3, column=1, value="PROCUREMENT_DRAFT — bukan instruksi energisasi. Status: ENGINEERING_REVIEW_REQUIRED / HARDWARE_VALIDATION_REQUIRED / NOT_FOR_FABRICATION.")
    c.font = Font(size=9, bold=True, color="C00000")
    c.fill = PatternFill("solid", fgColor="FFF2CC")
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[3].height = 28


def set_widths(ws, widths: dict[int, int]) -> None:
    for idx, width in widths.items():
        ws.column_dimensions[get_column_letter(idx)].width = width


def money(cell) -> None:
    cell.number_format = MONEY
    cell.alignment = Alignment(horizontal="right", vertical="center")


def add_status_cell(cell, status: str) -> None:
    cell.value = status
    cell.fill = STATUS_FILL.get(status, PatternFill("solid", fgColor=WHITE))
    cell.font = Font(bold=True, size=9)
    cell.alignment = CENTER
    cell.border = BORDER


# ── comparison ──────────────────────────────────────────────────────────────
def compare(rows: list[dict], cart: dict) -> dict:
    cart_by_key: dict[tuple[str, str], dict] = {}
    for item in cart["items"]:
        cart_by_key[(item["shopid"], item["itemid"])] = item

    matched: list[dict] = []
    missing: list[dict] = []
    for row in rows:
        shop_id = row["shop_id"].strip()
        product_id = row["product_id"].strip()
        if not shop_id or not product_id:
            continue
        item = cart_by_key.get((shop_id, product_id))
        if item:
            matched.append({"row": row, "cart": item})
        elif row["status_beli"] in {"BELI", "PERLU_KONFIRMASI", "OPSIONAL"}:
            missing.append(row)

    matched_cart_ids = {id(m["cart"]) for m in matched}
    extra = [item for item in cart["items"] if id(item) not in matched_cart_ids]

    excel_total = sum(
        int(row["harga_total_idr"])
        for row in rows
        if row["status_beli"] in {"BELI", "PERLU_KONFIRMASI"} and row["harga_total_idr"]
    )
    excel_component = sum(
        int(row["harga_total_idr"])
        for row in rows
        if row["status_beli"] == "BELI" and row["harga_total_idr"]
    )
    cart_total = sum(item["price_idr"] * item["quantity"] for item in cart["items"])
    matched_excel = int(
        sum(
            (as_float(m["row"]["qty_beli"]) or 0) * m["cart"]["price_idr"]
            for m in matched
        )
    )
    matched_cart = sum(m["cart"]["price_idr"] * m["cart"]["quantity"] for m in matched)
    missing_total = sum(
        int(row["harga_total_idr"])
        for row in missing
        if row["status_beli"] in {"BELI", "PERLU_KONFIRMASI"} and row["harga_total_idr"]
    )
    extra_total = sum(item["price_idr"] * item["quantity"] for item in extra)
    return {
        "matched": matched,
        "missing": missing,
        "extra": extra,
        "excel_total": excel_total,
        "excel_component": excel_component,
        "cart_total": cart_total,
        "matched_excel": matched_excel,
        "matched_cart": matched_cart,
        "missing_total": missing_total,
        "extra_total": extra_total,
    }


def category_totals(rows: list[dict]) -> OrderedDict[str, int]:
    totals: OrderedDict[str, int] = OrderedDict()
    for row in rows:
        if row["status_beli"] == "BELI" and row["harga_total_idr"]:
            totals[row["kategori"]] = totals.get(row["kategori"], 0) + int(row["harga_total_idr"])
    return totals


# ── workbook sheets ─────────────────────────────────────────────────────────
def sheet_summary(wb: Workbook, rows: list[dict], comparison: dict) -> None:
    ws = wb.active
    ws.title = "Ringkasan"
    ws.sheet_view.showGridLines = False
    set_widths(ws, {1: 38, 2: 18, 3: 3, 4: 18, 5: 18, 6: 18, 7: 18, 8: 18, 9: 18})

    ws.merge_cells("A1:H1")
    c = ws["A1"]
    c.value = "SMART-PLUG V2 — DAFTAR BELANJA SHOPEE"
    c.font = Font(bold=True, size=18, color=NAVY)
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 30

    ws.merge_cells("A2:H2")
    c = ws["A2"]
    c.value = "REV_D_CORE_ONLY | 27 Nov 2026 | 1 unit prototipe | Harga listing sebelum voucher/ongkir"
    c.font = Font(size=10, color="595959")
    c.alignment = Alignment(horizontal="left", vertical="center")

    ws.merge_cells("A3:H3")
    c = ws["A3"]
    c.value = "PROCUREMENT_DRAFT — bukan instruksi energisasi. ENGINEERING_REVIEW_REQUIRED / HARDWARE_VALIDATION_REQUIRED / NOT_FOR_FABRICATION."
    c.font = Font(size=9, bold=True, color="C00000")
    c.fill = PatternFill("solid", fgColor="FFF2CC")
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[3].height = 28

    key_rows = [
        ("Jumlah baris belanja", len([r for r in rows if r["status_beli"] in {"BELI", "PERLU_KONFIRMASI"}]), None),
        ("Subtotal komponen (tanpa PCB)", comparison["excel_component"], MONEY),
        ("Jasa PCB carrier RAFTECH (perlu konfirmasi)", sum(int(r["harga_total_idr"]) for r in rows if r["status_beli"] == "PERLU_KONFIRMASI" and r["harga_total_idr"]), MONEY),
        ("TOTAL WAJIB (termasuk PCB carrier)", comparison["excel_total"], MONEY),
        ("Opsional (Dymo tape, tidak dihitung)", sum(int(r["harga_total_idr"]) for r in rows if r["status_beli"] == "OPSIONAL" and r["harga_total_idr"]), MONEY),
        ("Sudah dimiliki — ESP32-S3", "Tidak dibeli", None),
        ("PCB PSU 50x65", "Belum ada harga", None),
        ("Jasa 3D print", "Quote Rp175–215 rb", None),
    ]
    start = 5
    for i, (label, value, fmt) in enumerate(key_rows):
        r = start + i
        ws.cell(row=r, column=1, value=label).font = Font(bold=True, size=10)
        ws.cell(row=r, column=1).fill = PatternFill("solid", fgColor=LIGHT_BLUE)
        ws.cell(row=r, column=1).border = BORDER
        ws.cell(row=r, column=1).alignment = LEFT_CENTER
        cell = ws.cell(row=r, column=2, value=value)
        cell.border = BORDER
        cell.alignment = Alignment(horizontal="right", vertical="center")
        if fmt:
            cell.number_format = fmt
        if label.startswith("TOTAL"):
            ws.cell(row=r, column=1).font = Font(bold=True, size=11, color=NAVY)
            cell.font = Font(bold=True, size=11, color=NAVY)
        ws.row_dimensions[r].height = 22

    # category table
    cat = category_totals(rows)
    table_start = 15
    ws.cell(row=table_start - 1, column=1, value="Biaya komponen per kategori").font = Font(bold=True, size=11, color=NAVY)
    ws.cell(row=table_start, column=1, value="Kategori").font = Font(bold=True, color=WHITE)
    ws.cell(row=table_start, column=2, value="Subtotal").font = Font(bold=True, color=WHITE)
    for col in (1, 2):
        ws.cell(row=table_start, column=col).fill = PatternFill("solid", fgColor=BLUE)
        ws.cell(row=table_start, column=col).border = BORDER
        ws.cell(row=table_start, column=col).alignment = CENTER
    for i, (name, value) in enumerate(cat.items(), start=table_start + 1):
        ws.cell(row=i, column=1, value=name).border = BORDER
        ws.cell(row=i, column=1).alignment = LEFT_CENTER
        c = ws.cell(row=i, column=2, value=value)
        c.number_format = MONEY
        c.border = BORDER
        c.alignment = Alignment(horizontal="right", vertical="center")
    last_cat = table_start + len(cat)
    ws.cell(row=last_cat, column=1, value="Subtotal komponen").font = Font(bold=True)
    c = ws.cell(row=last_cat, column=2, value=sum(cat.values()))
    c.font = Font(bold=True)
    c.number_format = MONEY
    c.border = BORDER

    chart = BarChart()
    chart.type = "bar"
    chart.style = 10
    chart.title = "Biaya komponen per kategori"
    chart.y_axis.title = "Rp"
    chart.x_axis.title = None
    data = Reference(ws, min_col=2, min_row=table_start, max_row=last_cat - 1)
    cats = Reference(ws, min_col=1, min_row=table_start + 1, max_row=last_cat - 1)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.height = 8
    chart.width = 16
    chart.legend = None
    chart.y_axis.numFmt = '"Rp"#,##0'
    chart.dataLabels = DataLabelList()
    chart.dataLabels.showVal = True
    chart.dataLabels.numFmt = '"Rp"#,##0'
    ws.add_chart(chart, "D5")

    notes = [
        "Catatan penting:",
        "1. ESP32-S3 sudah dimiliki; dihapus dari cart dan tidak dihitung.",
        "2. Relay EasyWare dihapus; BEST A&Y yang dipakai, tetapi saat ini juga tidak ada di cart — tambahkan 1.",
        "3. Button 6x6x5 + plunger 3D. Cap 15 mm tidak dipakai; EELIC 6x6x8 tidak cocok.",
        "4. PTC 12 V 1 A 1206, bukan Lisu 6 V. 6 V terlalu mepet untuk rail 5 V + clamp TVS.",
        "5. 1N4007 tidak dipakai di REV_D; modul relay punya flyback sendiri.",
        "6. Qty besar pada resistor/elco/TVS/TCO/gland adalah minimum order, bukan overbuy.",
        "7. RAFTECH 368 x Rp846 = Rp311.328 masih perlu konfirmasi: 5 pcs carrier atau termasuk PSU?",
        "8. PCB PSU belum ada harga. Jasa 3D print masih quote; belum dihitung.",
        "9. Jangan checkout sebelum PCB, relay BEST A&Y, dan review engineer jelas.",
    ]
    note_start = last_cat + 3
    for i, text in enumerate(notes):
        r = note_start + i
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=9)
        c = ws.cell(row=r, column=1, value=text)
        c.font = Font(size=9, bold=(i == 0), color="C00000" if i == 0 else "404040")
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = 20 if i else 22


def sheet_shopping(wb: Workbook, rows: list[dict]) -> None:
    ws = wb.create_sheet("Daftar Belanja")
    ws.sheet_view.showGridLines = False
    headers = [
        "No",
        "Kategori",
        "Nama Barang",
        "Spesifikasi",
        "Qty Pakai",
        "Qty Beli",
        "Satuan",
        "Min Order",
        "Harga Satuan",
        "Total",
        "Status",
        "Safety",
        "Toko",
        "Varian",
        "Rating",
        "Terjual",
        "Link",
        "Alasan Qty",
        "Catatan",
    ]
    widths = {1: 5, 2: 19, 3: 38, 4: 32, 5: 8, 6: 8, 7: 8, 8: 8, 9: 13, 10: 13, 11: 18, 12: 8, 13: 20, 14: 17, 15: 8, 16: 10, 17: 30, 18: 42, 19: 52}
    set_widths(ws, widths)
    title_block(ws, "DAFTAR BELANJA — KOMPONEN + JASA PCB", "Qty = kebutuhan + spare minimal, dinaikkan ke minimum order listing. Harga listing sebelum voucher/ongkir.", len(headers))
    for col, header in enumerate(headers, start=1):
        ws.cell(row=4, column=col, value=header)
    style_header(ws, 4, len(headers))

    shopping = [r for r in rows if r["status_beli"] in {"BELI", "PERLU_KONFIRMASI"}]
    shopping.sort(key=lambda r: (CATEGORY_ORDER.get(r["kategori"], 99), 1 if r["status_beli"] == "PERLU_KONFIRMASI" else 0, int(r["no"])))
    r = 5
    for row in shopping:
        values = [
            int(row["no"]),
            row["kategori"],
            row["nama_barang"],
            row["spesifikasi_singkat"],
            as_float(row["qty_pakai"]),
            as_float(row["qty_beli"]),
            row["satuan"],
            row["min_order"] if row["min_order"] not in {"", "0"} else "—",
            as_int(row["harga_satuan_idr"]),
            as_int(row["harga_total_idr"]),
            row["status_beli"],
            row["safety_critical"],
            row["shop_name"],
            row["variant"],
            as_float(row["rating"]) if row["rating"] and "baru" not in row["rating"] else row["rating"],
            row["sold"],
            row["link_pembelian"],
            row["alasan_qty"],
            row["catatan"],
        ]
        for col, value in enumerate(values, start=1):
            cell = ws.cell(row=r, column=col, value=value)
            cell.border = BORDER
            cell.font = Font(size=9)
            cell.alignment = LEFT if col in {3, 4, 13, 14, 17, 18, 19} else CENTER
        for col in (5, 6):
            ws.cell(row=r, column=col).number_format = "0.##"
        for col in (9, 10):
            money(ws.cell(row=r, column=col))
        add_status_cell(ws.cell(row=r, column=11), row["status_beli"])
        if row["safety_critical"] == "YA":
            ws.cell(row=r, column=12).font = Font(size=9, bold=True, color="C00000")
        link = row["link_pembelian"].strip()
        if link:
            cell = ws.cell(row=r, column=17)
            cell.hyperlink = link
            cell.style = "Hyperlink"
            cell.font = Font(size=8, color="0563C1", underline="single")
        ws.row_dimensions[r].height = 54
        r += 1

    last = r - 1
    ws.auto_filter.ref = f"A4:S{last}"
    ws.freeze_panes = "D5"

    # totals
    r += 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    c = ws.cell(row=r, column=1, value="SUBTOTAL KOMPONEN (tanpa jasa PCB)")
    c.font = Font(bold=True, size=10, color=NAVY)
    c.alignment = Alignment(horizontal="right", vertical="center")
    c = ws.cell(row=r, column=10, value=f"=SUMIF(K5:K{last},\"BELI\",J5:J{last})")
    c.font = Font(bold=True, size=10, color=NAVY)
    c.number_format = MONEY
    c.border = BORDER
    r += 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    c = ws.cell(row=r, column=1, value="JASA PCB CARRIER (perlu konfirmasi)")
    c.font = Font(bold=True, size=10, color="9C6500")
    c.alignment = Alignment(horizontal="right", vertical="center")
    c = ws.cell(row=r, column=10, value=f"=SUMIF(K5:K{last},\"PERLU_KONFIRMASI\",J5:J{last})")
    c.font = Font(bold=True, size=10, color="9C6500")
    c.number_format = MONEY
    c.border = BORDER
    r += 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    c = ws.cell(row=r, column=1, value="TOTAL WAJIB (termasuk PCB carrier)")
    c.font = Font(bold=True, size=11, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="right", vertical="center")
    c = ws.cell(row=r, column=10, value=f"=SUM(J5:J{last})")
    c.font = Font(bold=True, size=11, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.number_format = MONEY
    c.border = BORDER

    r += 2
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=19)
    c = ws.cell(row=r, column=1, value="Kolom Safety = YA berarti menyentuh jalur mains/PE/isolasi dan wajib review engineer. Jangan energisasi mains dari daftar ini.")
    c.font = Font(size=9, bold=True, color="C00000")
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[r].height = 24


def sheet_owned_tools(wb: Workbook) -> None:
    ws = wb.create_sheet("Dimiliki & Tools")
    ws.sheet_view.showGridLines = False
    set_widths(ws, {1: 6, 2: 30, 3: 45, 4: 12, 5: 16, 6: 50})
    title_block(ws, "SUDAH DIMILIKI & TOOLS", "Jangan beli ulang. Cek inventaris sebelum checkout.", 6)

    ws.cell(row=5, column=1, value="SUDAH DIMILIKI").font = Font(bold=True, size=11, color=NAVY)
    headers = ["No", "Item", "Spesifikasi", "Qty", "Nilai Pasar (referensi)", "Catatan"]
    for col, h in enumerate(headers, start=1):
        ws.cell(row=6, column=col, value=h)
    style_header(ws, 6, len(headers))
    owned = [
        (1, "ESP32-S3-DevKitC-1 N16R8", "Board N16R8, dual USB-C, dua header 1x22, 22.86 mm", 1, 117114, "Sudah dimiliki. Dihapus dari cart. Nilai pasar hanya referensi, bukan cash-out."),
    ]
    r = 7
    for row in owned:
        for col, value in enumerate(row, start=1):
            c = ws.cell(row=r, column=col, value=value)
            c.border = BORDER
            c.font = Font(size=9)
            c.alignment = LEFT if col in {2, 3, 6} else CENTER
        money(ws.cell(row=r, column=5))
        ws.row_dimensions[r].height = 40
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="TOOLS & CONSUMABLES — CEK SENDIRI").font = Font(bold=True, size=11, color=NAVY)
    r += 1
    headers = ["No", "Tool / Consumable", "Spesifikasi minimum", "Qty", "Status", "Catatan"]
    for col, h in enumerate(headers, start=1):
        ws.cell(row=r, column=col, value=h)
    style_header(ws, r, len(headers))
    r += 1
    tools = [
        ("Multimeter true-RMS CAT III", "CAT III 300 V minimum, probe sesuai", 1, "CEK_SENDIRI", "Wajib untuk verifikasi SELV dan mains oleh personel kompeten."),
        ("Isolated adjustable DC power supply", "0-30 V, 0-5 A, isolation jelas", 1, "CEK_SENDIRI", "Untuk uji low-voltage, bukan mains."),
        ("USB power meter / current logger", "USB-C, measurable 5 V", 1, "CEK_SENDIRI", "Cek konsumsi DevKit."),
        ("Low-voltage test fixture", "Fixture SELV, label jelas", 1, "CEK_SENDIRI", "Jangan dipakai untuk mains."),
        ("Thermocouple / temperature logger", "Tipe K atau setara", 1, "CEK_SENDIRI", "Untuk thermal test HLK/TCO."),
        ("Soldering iron + tips", "Suhu terkontrol, tip 0.5-1.0 mm", 1, "CEK_SENDIRI", "SMD 0805 dan SOP-14."),
        ("Wire stripper / crimper", "Untuk 0.25-1.5 mm² dan ferrule", 1, "CEK_SENDIRI", "Crimp PE ring terminal dengan tool yang benar."),
        ("Precision + torque screwdriver", "Torque kecil, bit M3/M4", 1, "CEK_SENDIRI", "Jangan over-torque insert/baut."),
        ("Heat gun", "Suhu adjustable", 1, "CEK_SENDIRI", "Heat-set insert dan heat-shrink."),
        ("Logic analyzer / oscilloscope", "Minimal 2 channel", 1, "CEK_SENDIRI", "UART PZEM, gate relay, boot waveform."),
        ("Solder lead-free SAC305 0.5 mm", "SAC305, flux no-clean", 1, "CEK_SENDIRI", "Jangan pakai solder asam."),
        ("Flux pen no-clean + IPA 99%", "No-clean, swab", 1, "CEK_SENDIRI", "Bersihkan residu."),
        ("Ferrule + crimp tool set", "0.5-1.5 mm²", 1, "CEK_SENDIRI", "Untuk kabel mains dan PE."),
        ("Kapton/polyimide tape", "10-20 mm", 1, "CEK_SENDIRI", "Bukan pengganti isolasi barrier."),
    ]
    for i, (name, spec, qty, status, note) in enumerate(tools, start=1):
        values = [i, name, spec, qty, status, note]
        for col, value in enumerate(values, start=1):
            c = ws.cell(row=r, column=col, value=value)
            c.border = BORDER
            c.font = Font(size=9)
            c.alignment = LEFT if col in {2, 3, 6} else CENTER
        c = ws.cell(row=r, column=5)
        c.fill = STATUS_FILL.get(status, PatternFill("solid", fgColor=WHITE))
        c.font = Font(bold=True, size=9)
        ws.row_dimensions[r].height = 34
        r += 1


def sheet_remove(wb: Workbook) -> None:
    ws = wb.create_sheet("Hapus dari Cart")
    ws.sheet_view.showGridLines = False
    set_widths(ws, {1: 5, 2: 38, 3: 10, 4: 48, 5: 40})
    title_block(ws, "YANG HARUS DIHAPUS / DIUBAH DI CART", "Cart saat ini masih berisi item salah, duplikat, atau overbuy. Jangan checkout sebelum dirapikan.", 5)
    headers = ["No", "Item di Cart", "Qty", "Alasan", "Aksi"]
    for col, h in enumerate(headers, start=1):
        ws.cell(row=5, column=col, value=h)
    style_header(ws, 5, len(headers))
    items = [
        ("ESP32-S3 DevKitC-1", "1", "Sudah dimiliki.", "Sudah dihapus. Jangan tambah lagi."),
        ("EasyWare HW-383 relay", "1", "Duplikat BEST A&Y.", "Sudah dihapus. Pertahankan BEST A&Y."),
        ("BEST A&Y relay 2-channel", "0 (hilang)", "Relay yang dipilih tidak ada di cart; kemungkinan ikut terhapus saat EasyWare dihapus.", "Tambahkan 1 x BEST A&Y (no. 4)."),
        ("EELIC PBT 6x6x8 (isi 5)", "1 pack", "Tinggi 8 mm tidak cocok dengan plunger/enclosure; cap 15 mm tidak menjangkau lid.", "Hapus. Ganti dengan tactile 6x6x5 qty 2 (no. 8)."),
        ("Lisu JK-nSMD100-6 PTC 6 V", "10", "6 V terlalu mepet untuk rail 5 V + clamp TVS. Bukan part yang dipilih.", "Hapus. Ganti PTC 12 V 1 A 1206 qty 2 (no. 14)."),
        ("1N4007 20 pcs pack", "2 pack", "Tidak ada di carrier REV_D; modul relay punya flyback sendiri.", "Hapus kedua pack."),
        ("Dymo Motex tape", "4 roll", "Hanya optional untuk label kabel; 1 roll cukup.", "Sisakan 1 atau hapus semua."),
        ("Kabel ties 2.5x100 (100 pcs)", "3 pack", "Butuh 8 pcs; 1 pack cukup.", "Sisakan 1 pack, hapus 2."),
        ("Grommet assorted 10 mm", "20 pcs", "Butuh 2 pcs.", "Sisakan 2, hapus 18."),
        ("EasyWare resistor 100K 25 pcs", "2 pack", "Butuh 1 pcs; 1 pack cukup.", "Sisakan 1 pack, hapus 1."),
        ("M4x12 truss screw", "4 pcs", "Butuh 1 PE + 1 spare.", "Sisakan 2, hapus 2."),
        ("100 µF 25 V", "15 pcs", "Minimum order 15; 2 dipakai (PSU + carrier).", "Pertahankan 15; bukan overbuy."),
        ("SMBJ5.0A TVS", "10 pcs", "Minimum order 10; 1 dipakai.", "Pertahankan 10; bukan overbuy."),
        ("Resistor 1k/10k/20k", "75/100/100", "Minimum order listing; bukan overbuy.", "Pertahankan; simpan sisa di strip berlabel."),
        ("Heat-shrink 5 mm", "5 m", "Minimum order 5 m; 1-2 m dipakai.", "Pertahankan 5 m."),
        ("RAFTECH PCB service", "368 unit", "311.328 = 58.7% cart; belum jelas 5 pcs carrier atau termasuk PSU.", "JANGAN checkout. Konfirmasi ke seller dulu."),
    ]
    r = 6
    for i, (name, qty, reason, action) in enumerate(items, start=1):
        values = [i, name, qty, reason, action]
        for col, value in enumerate(values, start=1):
            c = ws.cell(row=r, column=col, value=value)
            c.border = BORDER
            c.font = Font(size=9)
            c.alignment = LEFT if col in {2, 4, 5} else CENTER
        ws.row_dimensions[r].height = 40
        r += 1


def sheet_comparison(wb: Workbook, comparison: dict, cart: dict, rows: list[dict]) -> None:
    ws = wb.create_sheet("Cart vs Excel")
    ws.sheet_view.showGridLines = False
    set_widths(ws, {1: 5, 2: 42, 3: 12, 4: 12, 5: 10, 6: 20, 7: 50})
    title_block(ws, "CART SHOPEE vs DAFTAR BELANJA", "Snapshot cart 27 Nov 2026 setelah ESP32 & relay EasyWare dihapus. Belum checkout.", 7)

    summary = [
        ("Metrik", "Cart", "Daftar Belanja"),
        ("Jumlah line", len(cart["items"]), len([r for r in rows if r["status_beli"] in {"BELI", "PERLU_KONFIRMASI"}])),
        ("Qty total", cart["total_quantity"], ""),
        ("Subtotal", comparison["cart_total"], comparison["excel_total"]),
        ("Tanpa PCB carrier", comparison["cart_total"] - sum(i["price_idr"] * i["quantity"] for i in cart["items"] if i["shopname"] == "RAFTECH"), comparison["excel_component"]),
    ]
    r = 5
    for i, row in enumerate(summary):
        for col, value in enumerate(row, start=1):
            c = ws.cell(row=r, column=col, value=value)
            c.border = BORDER
            c.font = Font(bold=(i == 0), size=9, color=WHITE if i == 0 else "000000")
            c.alignment = LEFT if col == 1 else Alignment(horizontal="right", vertical="center")
            if i == 0:
                c.fill = PatternFill("solid", fgColor=NAVY)
        if i > 0 and row[0] in {"Subtotal", "Tanpa PCB carrier"}:
            for col in (2, 3):
                if isinstance(ws.cell(row=r, column=col).value, int):
                    ws.cell(row=r, column=col).number_format = MONEY
        ws.row_dimensions[r].height = 20
        r += 1

    r += 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
    c = ws.cell(row=r, column=1, value="Catatan: 20 baris cocok termasuk 1 baris opsional (Dymo). Daftar belanja utama = 46 baris.")
    c.font = Font(size=9, italic=True, color="595959")
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    r += 1
    ws.cell(row=r, column=1, value="MATCHED").font = Font(bold=True, size=11, color=NAVY)
    r += 1
    headers = ["No", "Nama", "Qty Excel", "Qty Cart", "Beda", "Model", "Catatan"]
    for col, h in enumerate(headers, start=1):
        ws.cell(row=r, column=col, value=h)
    style_header(ws, r, len(headers))
    r += 1
    for m in comparison["matched"]:
        row = m["row"]
        item = m["cart"]
        qty_excel = as_float(row["qty_beli"]) or 0
        qty_cart = item["quantity"]
        diff = qty_excel - qty_cart
        model_note = "OK" if row["model_id"].strip() == item["modelid"] else f"model: cart {item['modelid']} / list {row['model_id']}"
        note = ""
        if abs(diff) > 0:
            note = "Cart lebih banyak" if diff < 0 else "Cart kurang"
        values = [int(row["no"]), row["nama_barang"], qty_excel, qty_cart, diff, model_note, note]
        for col, value in enumerate(values, start=1):
            c = ws.cell(row=r, column=col, value=value)
            c.border = BORDER
            c.font = Font(size=9)
            c.alignment = LEFT if col in {2, 6, 7} else CENTER
        if model_note != "OK":
            ws.cell(row=r, column=6).font = Font(size=9, color="C00000")
        if diff != 0:
            ws.cell(row=r, column=5).font = Font(size=9, bold=True, color="9C6500")
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="MISSING — ADA DI DAFTAR, BELUM DI CART").font = Font(bold=True, size=11, color="C00000")
    r += 1
    headers = ["No", "Nama", "Qty", "Total", "Status", "Toko", "Catatan"]
    for col, h in enumerate(headers, start=1):
        ws.cell(row=r, column=col, value=h)
    style_header(ws, r, len(headers))
    r += 1
    for row in comparison["missing"]:
        values = [int(row["no"]), row["nama_barang"], as_float(row["qty_beli"]), as_int(row["harga_total_idr"]), row["status_beli"], row["shop_name"], row["catatan"][:120]]
        for col, value in enumerate(values, start=1):
            c = ws.cell(row=r, column=col, value=value)
            c.border = BORDER
            c.font = Font(size=9)
            c.alignment = LEFT if col in {2, 6, 7} else CENTER
        money(ws.cell(row=r, column=4))
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="EXTRA — ADA DI CART, TIDAK ADA DI DAFTAR").font = Font(bold=True, size=11, color="9C6500")
    r += 1
    headers = ["No", "Item Cart", "Qty", "Subtotal", "Toko", "Model", "Rekomendasi"]
    for col, h in enumerate(headers, start=1):
        ws.cell(row=r, column=col, value=h)
    style_header(ws, r, len(headers))
    r += 1
    for i, item in enumerate(comparison["extra"], start=1):
        rec = "Hapus" if item["shopname"] in {"EELIC", "Lisu Instrument", "EasyWare Electronics"} and ("PBT" in item["name"] or "JK-nSMD" in item["name"] or "1N4007" in item["name"]) else "Periksa"
        values = [i, item["name"][:100], item["quantity"], item["price_idr"] * item["quantity"], item["shopname"], item["modelid"], rec]
        for col, value in enumerate(values, start=1):
            c = ws.cell(row=r, column=col, value=value)
            c.border = BORDER
            c.font = Font(size=9)
            c.alignment = LEFT if col in {2, 5, 6, 7} else CENTER
        money(ws.cell(row=r, column=4))
        if rec == "Hapus":
            ws.cell(row=r, column=7).font = Font(size=9, bold=True, color="C00000")
        r += 1

    r += 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
    c = ws.cell(row=r, column=1, value="Cart belum lengkap. Jangan checkout sampai item MISSING ditambahkan, item EXTRA dihapus, dan RAFTECH dikonfirmasi.")
    c.font = Font(size=10, bold=True, color="C00000")
    c.fill = PatternFill("solid", fgColor="FFF2CC")
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[r].height = 30


def sheet_services(wb: Workbook) -> None:
    ws = wb.create_sheet("Jasa & Lab")
    ws.sheet_view.showGridLines = False
    set_widths(ws, {1: 5, 2: 36, 3: 50, 4: 18, 5: 18, 6: 50})
    title_block(ws, "JASA, PCB, 3D PRINT & LAB", "Biaya jasa tidak semuanya masuk total komponen. Jangan checkout jasa PCB/3D sebelum quote jelas.", 6)
    headers = ["No", "Layanan", "Spesifikasi / Scope", "Estimasi", "Status", "Catatan"]
    for col, h in enumerate(headers, start=1):
        ws.cell(row=5, column=col, value=h)
    style_header(ws, 5, len(headers))
    items = [
        ("PCB carrier RAFTECH", "2-layer FR4 1.6 mm, 5 pcs, 100 x 70 mm; cart 368 x Rp846", 311328, "PERLU_KONFIRMASI", "Konfirmasi 368 unit = 5 pcs carrier. Jika PSU PCB belum termasuk, minta quote terpisah."),
        ("PCB PSU 50 x 65 mm", "2-layer FR4 1.6 mm, 2 oz Cu target, 5 pcs", None, "BELUM_ADA_HARGA", "Belum ada quote. Jangan isi harga rekaan."),
        ("3D print enclosure + parts", "Body, lid, gasket, plunger, key, relay shelf, bracket, light pipe; ABS/ASA", None, "QUOTE", "SeiGij Custom (https://shopee.co.id/product/53254374/26622905938) ~Rp500/g ABS; ~350 g = Rp175.000; ongkir 20-40k; total ~195-215k. Bukan PLA."),
        ("Hipot / insulation / leakage", "PSU board + SELV boundary, sesuai lab", None, "JASA_LAB", "Wajib sebelum klaim isolasi. Mains hanya personel kompeten."),
        ("PE continuity / fault-current", "PE stud ke socket/plug, uji arus gangguan", None, "JASA_LAB", "PE tidak boleh diputus relay/fuse/sakelar."),
        ("Thermal / load 6 A", "Load test 6 A provisional, thermal rise HLK/fuse/TCO", None, "JASA_LAB", "Rating 6 A dibatasi holder BLX-A 6.3 A, bukan 8/16 A."),
        ("EMC pre-scan", "Pre-scan, bukan sertifikasi", None, "JASA_LAB", "Jangan klaim CE/SNI/UL."),
        ("Regulatory / SNI / CE / UL", "Konsultasi, bukan sertifikat", None, "JASA_LAB", "Prototype only; label belum final."),
    ]
    r = 6
    for i, (name, scope, estimate, status, note) in enumerate(items, start=1):
        values = [i, name, scope, estimate, status, note]
        for col, value in enumerate(values, start=1):
            c = ws.cell(row=r, column=col, value=value)
            c.border = BORDER
            c.font = Font(size=9)
            c.alignment = LEFT if col in {2, 3, 6} else CENTER
        if estimate:
            money(ws.cell(row=r, column=4))
        add_status_cell(ws.cell(row=r, column=5), status if status in STATUS_FILL else "BELUM_ADA_HARGA")
        ws.row_dimensions[r].height = 44
        r += 1


def sheet_notes(wb: Workbook, rows: list[dict], comparison: dict) -> None:
    ws = wb.create_sheet("Catatan")
    ws.sheet_view.showGridLines = False
    set_widths(ws, {1: 4, 2: 30, 3: 110})
    title_block(ws, "CATATAN, SUMBER & METODOLOGI", "Dokumen kerja; bukan instruksi produksi atau energisasi.", 3)
    notes = [
        ("Tanggal", "2026-11-27"),
        ("Revisi desain", "REV_D_CORE_ONLY"),
        ("Sumber harga", "Shopee product page + cart snapshot 27 Nov 2026; harga listing sebelum voucher/ongkir."),
        ("Sumber BOM", "bom/BOM_MASTER.csv, bom/BOM_ELECTRICAL.csv, hardware/mechanical/MECHANICAL_BOM.csv, hardware/carrier/placement.json, hardware/psu/placement.json."),
        ("Metode qty", "qty_pakai = jumlah komponen per 1 unit + spare minimal. qty_beli dinaikkan ke minimum order listing jika minimum > kebutuhan."),
        ("Minimum order", "Beberapa qty besar bukan overbuy: resistor 1k 75, 10k 100, 20k 100; elco 15; TVS 10; TCO 10; gland 20; JST 2P PCB 25; JST 2P cable 6; gasket 2; ring terminal 6."),
        ("ESP32", "Sudah dimiliki; qty beli 0; nilai pasar Rp117.114 hanya referensi."),
        ("Relay", "BEST A&Y 2-channel, qty 1. EasyWare dihapus."),
        ("Button", "Tactile 6x6x5 qty 2. Cap 15 mm tidak dipakai karena plunger 3D 56.9 mm. EELIC 6x6x8 di cart tidak cocok."),
        ("PTC", "12 V 1 A 1206 qty 2. Lisu 6 V 10 pcs di cart salah; 6 V terlalu mepet untuk 5 V + clamp TVS."),
        ("1N4007", "Tidak dipakai di REV_D; flyback ada di modul relay. Cart 2 pack harus dihapus."),
        ("PCB", "RAFTECH 368 x Rp846 = Rp311.328; konfirmasi 5 pcs carrier vs termasuk PSU. PSU PCB belum ada harga."),
        ("3D print", "Quote SeiGij ~Rp175-215k; belum dihitung di total. ABS/ASA, bukan PLA."),
        ("Cart", f"{len(comparison['matched'])} matched, {len(comparison['missing'])} missing, {len(comparison['extra'])} extra. Cart total Rp{comparison['cart_total']:,}; daftar total Rp{comparison['excel_total']:,}."),
        ("Status safety", "ENGINEERING_REVIEW_REQUIRED / HARDWARE_VALIDATION_REQUIRED / NOT_FOR_FABRICATION. Jangan nyatakan 230 VAC siap produksi atau aman."),
        ("Checkout", "Tidak ada checkout/pembayaran. Jangan checkout sebelum PCB, PTC, button, dan review engineer jelas."),
        ("File", "bom/CORE_ONLY_SHOPEE_SHOPPING_LIST.csv; bom/CORE_ONLY_SHOPEE_SHOPPING_LIST.xlsx; reports/SHOPEE_CART_VS_EXCEL_20261127.md."),
    ]
    r = 5
    for key, value in notes:
        c = ws.cell(row=r, column=2, value=key)
        c.font = Font(bold=True, size=10, color=NAVY)
        c.alignment = LEFT
        c.fill = PatternFill("solid", fgColor=LIGHT_BLUE)
        c.border = BORDER
        c = ws.cell(row=r, column=3, value=value)
        c.font = Font(size=9)
        c.alignment = LEFT
        c.border = BORDER
        ws.row_dimensions[r].height = 36
        r += 1


def write_report(rows: list[dict], comparison: dict) -> None:
    lines = [
        "# Shopee Cart vs Daftar Belanja — 2026-11-27",
        "",
        "**Cart:** `reports/shopee_cart_after_removals_20261127.json` (setelah ESP32 & relay EasyWare dihapus)  ",
        "**Re-pull:** `reports/shopee_cart_final_20261127.json` — 23 line, 753 qty, Rp498.158 (identik).  ",
        "**Daftar:** `bom/CORE_ONLY_SHOPEE_SHOPPING_LIST.csv`  ",
        "**Status:** belum checkout.",
        "",
        "## Ringkasan",
        "",
        "| Metrik | Cart | Daftar Belanja |",
        "|---|---:|---:|",
        f"| Line | {len(comparison['matched']) + len(comparison['extra'])} | {len([r for r in rows if r['status_beli'] in {'BELI', 'PERLU_KONFIRMASI'}])} |",
        f"| Subtotal | Rp{comparison['cart_total']:,} | Rp{comparison['excel_total']:,} |",
        f"| Tanpa PCB carrier | Rp{comparison['cart_total'] - sum(i['price_idr'] * i['quantity'] for i in load_cart()['items'] if i['shopname'] == 'RAFTECH'):,} | Rp{comparison['excel_component']:,} |",
        "",
        f"- **{len(comparison['matched'])} baris cocok** (termasuk 1 opsional Dymo); matched cart Rp{comparison['matched_cart']:,} vs daftar Rp{comparison['matched_excel']:,}.",
        f"- **{len(comparison['missing'])} baris daftar belum ada di cart**, nilai **Rp{comparison['missing_total']:,}**.",
        f"- **{len(comparison['extra'])} baris cart tidak ada di daftar**, nilai **Rp{comparison['extra_total']:,}**.",
        f"- Rekonsiliasi: Rp{comparison['missing_total']:,} (missing) - Rp{comparison['extra_total']:,} (extra) - Rp{comparison['matched_cart'] - comparison['matched_excel']:,} (overbuy matched) - Rp13.500 (Dymo opsional) = **Rp{comparison['excel_total'] - comparison['cart_total']:,}** = selisih total.",
        "",
        "## Baris cocok",
        "",
        "| No | Nama | Qty daftar | Qty cart | Beda | Model |",
        "|---:|---|---:|---:|---:|---|",
    ]
    for m in comparison["matched"]:
        row, item = m["row"], m["cart"]
        qty_excel = as_float(row["qty_beli"]) or 0
        diff = qty_excel - item["quantity"]
        model = "OK" if row["model_id"].strip() == item["modelid"] else "BEDA"
        lines.append(f"| {row['no']} | {row['nama_barang']} | {qty_excel:g} | {item['quantity']} | {diff:+g} | {model} |")

    lines += [
        "",
        "## Belum ada di cart",
        "",
        "| No | Nama | Qty | Total | Status |",
        "|---:|---|---:|---:|---|",
    ]
    for row in comparison["missing"]:
        lines.append(f"| {row['no']} | {row['nama_barang']} | {row['qty_beli']} | Rp{int(row['harga_total_idr']):,} | {row['status_beli']} |")

    lines += [
        "",
        "## Extra di cart",
        "",
        "| Toko | Item | Qty | Subtotal | Rekomendasi |",
        "|---|---|---:|---:|---|",
    ]
    for item in comparison["extra"]:
        rec = "Hapus" if ("PBT" in item["name"] or "JK-nSMD" in item["name"] or "1N4007" in item["name"]) else "Periksa"
        lines.append(f"| {item['shopname']} | {item['name'][:90]} | {item['quantity']} | Rp{item['price_idr'] * item['quantity']:,} | {rec} |")

    lines += [
        "",
        "## Catatan",
        "",
        "- Cart belum lengkap; jangan checkout.",
        "- Qty besar pada resistor/elco/TVS/TCO/gland adalah minimum order, bukan overbuy.",
        "- PTC diganti 12 V 1 A 1206; button 6x6x5; 1N4007 tidak dipakai.",
        "- RAFTECH 368 x Rp846 masih perlu konfirmasi; PSU PCB belum ada harga.",
        "- Tidak ada checkout/pembayaran.",
        "",
    ]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    rows = load_rows()
    cart = load_cart()
    comparison = compare(rows, cart)

    wb = Workbook()
    sheet_summary(wb, rows, comparison)
    sheet_shopping(wb, rows)
    sheet_owned_tools(wb)
    sheet_remove(wb)
    sheet_comparison(wb, comparison, cart, rows)
    sheet_services(wb)
    sheet_notes(wb, rows, comparison)

    wb.save(XLSX_PATH)
    write_report(rows, comparison)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in comparison.items()}, indent=2))
    print(f"wrote {XLSX_PATH}")
    print(f"wrote {REPORT_PATH}")


if __name__ == "__main__":
    main()
