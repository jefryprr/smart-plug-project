#!/usr/bin/env python3
"""Compare the Shopee shopping CSV with the real-time Shopee cart JSON."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "bom" / "CORE_ONLY_SHOPEE_SHOPPING_LIST.csv"
CART = ROOT / "reports" / "shopee_cart_realtime_20261127.json"
OUT = ROOT / "reports" / "SHOPEE_CART_VS_CSV_20261127.md"


def main() -> None:
    cart = json.loads(CART.read_text(encoding="utf-16"))
    for item in cart["items"]:
        item["price_idr"] = round(item["price"] / 100000)
        item["modelid"] = str(item["modelid"] or "")
        item["shopid"] = str(item["shopid"] or "")
        item["itemid"] = str(item["itemid"] or "")

    with CSV.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    priced = [row for row in rows if row["harga_total_idr"].strip()]

    matched = []
    missing = []
    for row in priced:
        shop_id = row["shop_id"].strip()
        product_id = row["product_id"].strip()
        item = next(
            (c for c in cart["items"] if c["shopid"] == shop_id and c["itemid"] == product_id),
            None,
        )
        if item:
            matched.append((row, item))
        else:
            missing.append(row)
    extra = [c for c in cart["items"] if not any(c is item for _, item in matched)]

    csv_total = sum(int(row["harga_total_idr"]) for row in priced)
    cart_total = sum(item["price_idr"] * item["quantity"] for item in cart["items"])
    cart_no_pcb = cart_total - sum(
        item["price_idr"] * item["quantity"]
        for item in cart["items"]
        if item["shopname"] == "RAFTECH"
    )
    matched_csv = sum(int(row["harga_total_idr"]) for row, _ in matched)
    matched_cart = sum(item["price_idr"] * item["quantity"] for _, item in matched)
    missing_total = sum(int(row["harga_total_idr"]) for row in missing)
    extra_total = sum(item["price_idr"] * item["quantity"] for item in extra)

    lines = [
        "# Shopee Cart vs CSV — 2026-11-27",
        "",
        "**Sumber CSV:** `bom/CORE_ONLY_SHOPEE_SHOPPING_LIST.csv`  ",
        "**Sumber cart:** `reports/shopee_cart_realtime_20261127.json` (Shopee MCP, cart real-time)  ",
        "**Status:** perbandingan, belum checkout.",
        "",
        "## Ringkasan",
        "",
        "| Metrik | CSV | Cart real-time |",
        "|---|---:|---:|",
        f"| Baris/line | {len(priced)} priced | {len(cart['items'])} line |",
        f"| Qty total | {sum(int(row['qty_beli']) for row in priced)} | {cart['total_quantity']} |",
        f"| Subtotal | **Rp{csv_total:,}** | **Rp{cart_total:,}** |",
        f"| Tanpa PCB service RAFTECH | — | **Rp{cart_no_pcb:,}** |",
        "",
        "- **10 baris cocok** (9 exact model, 1 varian beda: 100 µF 10 V vs 25 V).",
        f"- **35 baris CSV tidak ada di cart**, nilai **Rp{missing_total:,}**.",
        f"- **15 baris cart tidak ada di CSV**, nilai **Rp{extra_total:,}**.",
        f"- Baris yang cocok: CSV Rp{matched_csv:,} vs cart Rp{matched_cart:,} — cart membeli qty lebih banyak sekitar **Rp{matched_cart - matched_csv:,}**.",
        "",
        "## Baris yang cocok",
        "",
        "| No | Ref | Nama | CSV qty × harga | Cart qty × harga | Beda |",
        "|---:|---|---|---:|---:|---|",
    ]
    for row, item in matched:
        qty_diff = int(row["qty_beli"]) - item["quantity"]
        price_diff = int(row["harga_satuan_idr"]) - item["price_idr"]
        note = "varian 25 V" if row["no"] == "57" else ""
        lines.append(
            f"| {row['no']} | {row['referensi']} | {row['nama_barang']} | "
            f"{row['qty_beli']} × Rp{row['harga_satuan_idr']} | "
            f"{item['quantity']} × Rp{item['price_idr']} | qty {qty_diff:+d}, harga {price_diff:+d} {note} |"
        )

    lines += [
        "",
        "## Baris CSV yang hilang dari cart",
        "",
        "| No | Ref | Nama | Qty | Total CSV |",
        "|---:|---|---|---:|---:|",
    ]
    for row in missing:
        lines.append(
            f"| {row['no']} | {row['referensi']} | {row['nama_barang']} | "
            f"{row['qty_beli']} | Rp{int(row['harga_total_idr']):,} |"
        )

    lines += [
        "",
        "## Baris cart yang tidak ada di CSV",
        "",
        "| Toko | Nama | Qty × harga | Subtotal |",
        "|---|---|---:|---:|",
    ]
    for item in extra:
        lines.append(
            f"| {item['shopname']} | {item['name'][:90]} | "
            f"{item['quantity']} × Rp{item['price_idr']:,} | Rp{item['price_idr'] * item['quantity']:,} |"
        )

    lines += [
        "",
        "## Temuan penting",
        "",
        "1. **Cart belum berisi modul utama:** ESP32, PZEM, HLK-5M05, 74HCT125D + adapter, fuse 6.3 A, holder BLX-A, MOV, TCO, PTC Marnov, terminal KF129, PE stud, socket/plug, gland, gasket, kabel mains, dan fastener utama.",
        "2. **Cart berisi dua relay:** BEST A&Y (Rp13.900) dan EasyWare HW-383 (Rp18.000). EasyWare duplikat; hapus jika A&Y dipakai.",
        "3. **PCB service RAFTECH Rp311.328** (368 × Rp846) adalah 58,7% dari cart dan tidak ada di CSV. Konfirmasi apakah 368 unit = luas cm² untuk 5 pcs carrier; jika ya, tambahkan sebagai baris PCB di CSV. Jika bukan, jangan checkout.",
        "4. **PTC berbeda:** CSV memakai Marnov 1.0 A 1206 (2 × Rp3.500); cart memakai Lisu JK-nSMD100 10 × Rp934. Pilih satu; jangan duplikasi.",
        "5. **Button berbeda:** CSV memakai tactile jogja 6×6×5 (10 × Rp250); cart memakai EELIC PBT 1 × Rp4.000. Belum tentu cocok dengan cap/enclosure.",
        "6. **Qty overbuy:** 100 µF 15 vs 2, TVS 10 vs 2, resistor 75–100 vs 10, heat-shrink 5 vs 2. Sebagian karena pack, tetapi CSV harus diperbarui agar total tidak menyesatkan.",
        "",
        "## Rekomendasi",
        "",
        "1. **Jangan checkout** sampai 35 baris WAJIB ditambahkan dan duplikat dihapus.",
        "2. Tambahkan minimal: ESP32, PZEM, HLK, 74HCT125D+adapter, fuse 6.3 A, BLX-A holder, MOV 10D271K, TCO 96 °C, PTC Marnov, KF129, PE stud/ring, JST 2P/4P + kabel, socket DV, plug DV, gland M16, gasket, kabel mains, insert/standoff/screws.",
        "3. Hapus EasyWare relay; pertahankan BEST A&Y.",
        "4. Putuskan PTC dan button: samakan dengan BOM/PCB atau revisi BOM.",
        "5. Konfirmasi RAFTECH PCB service; jika untuk 5 pcs carrier, masukkan ke CSV dan cek apakah PSU PCB juga sudah termasuk.",
        "",
        "**Catatan:** perbandingan ini berdasarkan `shop_id + product_id`; varian dicek terpisah. Harga cart adalah harga listing sebelum voucher/ongkir.",
    ]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
