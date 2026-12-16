from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import re
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee")
OUT.mkdir(parents=True, exist_ok=True)

SEARCH = {
    "1": {"q": "ESP32-S3 DevKitC-1 N16R8", "req": ["esp32-s3", "n16r8"], "forb": []},
    "2": {"q": "PZEM-004T V4 100A", "req": ["pzem-004t", "100a"], "forb": []},
    "3": {"q": "HLK-5M05 Hi-Link", "req": ["hlk-5m05"], "forb": ["5m12", "5m24"]},
    "4": {"q": "modul relay 2 channel 5V optocoupler", "req": ["2 channel", "5v"], "forb": ["1 channel", "12v", "solid state"]},
    "5": {"q": "74HCT125 SOP14", "req": ["74hct125"], "forb": ["74hc125"]},
    "5a": {"q": "adapter SOP14 DIP14", "req": ["sop14"], "forb": []},
    "6": {"q": "AO3400A SOT-23", "req": ["ao3400"], "forb": ["ao3401"]},
    "7": {"q": "tactile switch 6x6x5", "req": ["6x6x5"], "forb": []},
    "9": {"q": "Littelfuse 6.3A 5x20 250V", "req": ["6.3a", "littelfuse"], "forb": ["10a"]},
    "10": {"q": "BLX-A 6.3A fuse holder", "req": ["blx-a", "6.3a"], "forb": ["10a"]},
    "11": {"q": "10D271K", "req": ["10d271k"], "forb": ["7d", "14d", "20d"]},
    "12": {"q": "thermal fuse 96C 10A", "req": ["96", "10a"], "forb": []},
    "13": {"q": "PTC fuse 1A 1206", "req": ["1a", "1206"], "forb": ["0.5a", "2a"]},
    "14": {"q": "SMBJ5.0A TVS", "req": ["smbj5.0a"], "forb": []},
    "17": {"q": "header female 2x22 2.54", "req": ["2x22"], "forb": ["male"]},
    "18": {"q": "KF129 5.08", "req": ["kf129"], "forb": []},
    "19": {"q": "PE stud", "req": ["pe"], "forb": []},
    "20": {"q": "JST-XH 2 pin connector", "req": ["jst-xh", "2"], "forb": ["4 pin"]},
    "21": {"q": "kabel JST-XH 2 pin 20cm", "req": ["jst-xh", "2"], "forb": ["4 pin"]},
    "23": {"q": "kabel JST-XH 4 pin", "req": ["jst-xh", "4"], "forb": ["2 pin"]},
    "27": {"q": "cable gland M16 IP68", "req": ["m16", "gland"], "forb": ["m12", "m20"]},
    "28": {"q": "DSMS-2P-16A", "req": ["dsms"], "forb": []},
    "29": {"q": "DIP-2P-16A steker schuko", "req": ["16a"], "forb": ["stopkontak"]},
    "30": {"q": "star washer M4 stainless", "req": ["m4", "washer"], "forb": []},
    "31": {"q": "ring terminal M4", "req": ["ring", "m4"], "forb": []},
    "32": {"q": "silicone sheet 1mm", "req": ["1mm"], "forb": ["2mm", "3mm"]},
    "40": {"q": "thermal pad 1mm", "req": ["1mm"], "forb": []},
    "41": {"q": "cable ties 100mm", "req": ["100mm"], "forb": []},
    "43": {"q": "label tape", "req": ["label"], "forb": []},
    "44": {"q": "kabel NYYHY 3x1.5", "req": ["nyyhy", "3x1.5"], "forb": []},
    "45": {"q": "kabel silikon 0.25mm", "req": ["0.25"], "forb": ["senar", "pancing"]},
    "46": {"q": "heat shrink 5mm", "req": ["5mm"], "forb": []},
    "47": {"q": "baut M3x8", "req": ["m3", "8mm"], "forb": ["16mm"]},
    "49": {"q": "baut M3x16", "req": ["m3", "16mm"], "forb": []},
    "50": {"q": "mur tanam M3x5", "req": ["m3", "5"], "forb": ["m2", "m4"]},
    "51": {"q": "nylon standoff M3x12", "req": ["m3", "12mm"], "forb": []},
    "52": {"q": "1N4007 diode", "req": ["1n4007"], "forb": []},
    "53": {"q": "resistor 1k 0805", "req": ["0805", "1k"], "forb": []},
    "54": {"q": "resistor 100k 0805", "req": ["0805", "100k"], "forb": []},
    "55": {"q": "resistor 10k 0805", "req": ["0805", "10k"], "forb": []},
    "56": {"q": "resistor 20k 0805", "req": ["0805", "20k"], "forb": []},
    "57": {"q": "elco 100uf 10v", "req": ["100uf", "10v"], "forb": []},
    "58": {"q": "capacitor 100nf 0805", "req": ["100nf", "0805"], "forb": []},
}


def payload(result) -> str:
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


def parse_number(text: str) -> int:
    if not text:
        return 0
    value = text.lower().replace(".", "").replace(",", ".")
    match = re.search(r"([\d.]+)", value)
    if not match:
        return 0
    number = float(match.group(1))
    if "rb" in value:
        number *= 1000
    return int(number)


def parse_candidates(text: str) -> list[dict]:
    blocks = re.split(r"\n(?=\d+\. \*\*)", text)
    results = []
    for block in blocks:
        name = re.search(r"\d+\. \*\*(.+?)\*\*", block, re.S)
        url = re.search(r"https://shopee\.co\.id/product/(\d+)/(\d+)", block)
        price = re.search(r"Rp([\d.]+)", block)
        rating = re.search(r"⭐\s*([\d.]+)", block)
        sold = re.search(r"📦\s*(.+?)\s*terjual", block)
        location = re.search(r"🏪\s*(.+?)\s*\|", block)
        if not (name and url and price):
            continue
        results.append({
            "name": re.sub(r"\s+", " ", name.group(1)).strip(),
            "shopId": url.group(1),
            "itemId": url.group(2),
            "url": url.group(0),
            "price": int(price.group(1).replace(".", "")),
            "rating": float(rating.group(1)) if rating else 0,
            "sold": parse_number(sold.group(1)) if sold else 0,
            "location": location.group(1).strip() if location else "",
        })
    return results


JAVA = ["jakarta", "jawa", "bandung", "surabaya", "semarang", "yogya", "bantul", "sleman", "bekasi", "depok", "tangerang", "banten", "malang", "solo", "sukoharjo", "klaten", "magelang", "purwokerto", "cirebon", "karawang", "bogor"]


def score(candidate: dict, spec: dict, unit_est: int) -> float:
    text = candidate["name"].lower()
    points = 0.0
    for token in spec["req"]:
        points += 25 if token in text else -35
    for token in spec["forb"]:
        if token in text:
            points -= 60
    points += max(0, candidate["rating"] - 4.5) * 15
    points += min(math.log10(candidate["sold"] + 1) * 9, 30)
    if any(city in candidate["location"].lower() for city in JAVA):
        points += 8
    if unit_est:
        ratio = candidate["price"] / unit_est
        if 0.7 <= ratio <= 1.25:
            points += 10
        elif ratio <= 1.6:
            points += 3
        elif ratio > 2.2:
            points -= 8
    return round(points, 1)


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="1")
    parser.add_argument("--end", default="10")
    parser.add_argument("--nos", default="")
    args = parser.parse_args()
    targets = json.loads((OUT / "targets.json").read_text(encoding="utf-8"))
    if args.nos:
        wanted = set(args.nos.split(","))
        selected = [t for t in targets if str(t["no"]) in wanted]
    else:
        selected = targets[int(args.start) - 1:int(args.end)]
    env = dict(os.environ)
    env.update({
        "SHOPEE_DOMAIN": "shopee.co.id", "SHOPEE_HEADLESS": "false",
        "SHOPEE_ACCOUNT_TOOLS": "auto", "CACHE_TTL_MS": "30000",
        "CLOAKBROWSER_CACHE_DIR": r"D:\opencode-tools\shopee-mcp\cloakbrowser",
        "SHOPEE_PROFILE_DIR": r"D:\opencode-tools\shopee-mcp\profile",
        "CLOAKBROWSER_AUTO_UPDATE": "false", "CLOAKBROWSER_SUPPRESS_FONT_WARNING": "1",
    })
    params = StdioServerParameters(command=NODE, args=[SERVER], env=env)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for t in selected:
                spec = SEARCH[str(t["no"])]
                try:
                    result = await session.call_tool("search_products", {
                        "query": spec["q"], "limit": 10,
                    })
                    text = payload(result)
                except Exception as exc:
                    print("ERROR", t["no"], exc)
                    continue
                (OUT / f"search_{t['no']}.txt").write_text(text, encoding="utf-8")
                candidates = parse_candidates(text)
                unit_est = t["harga_est"] / max(t["qty"], 1)
                for candidate in candidates:
                    candidate["score"] = score(candidate, spec, unit_est)
                candidates.sort(key=lambda c: c["score"], reverse=True)
                (OUT / f"candidates_{t['no']}.json").write_text(
                    json.dumps(candidates, indent=2, ensure_ascii=False), encoding="utf-8")
                print(f"\n=== {t['no']} {t['nama']} | qty {t['qty']} | target/unit Rp{unit_est:.0f}")
                for candidate in candidates[:3]:
                    print(f"  {candidate['score']:5.1f} | Rp{candidate['price']:>7} | {candidate['rating']} | {candidate['sold']:>5} | {candidate['location'][:18]:18} | {candidate['name'][:75]}")


if __name__ == "__main__":
    asyncio.run(main())
