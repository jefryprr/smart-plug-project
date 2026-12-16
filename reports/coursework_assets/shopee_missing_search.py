import asyncio
import os
import re
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/missing")
OUT.mkdir(parents=True, exist_ok=True)

QUERIES = {
    "74hct": "74HCT125D SOP14",
    "adapter": "SOP14 DIP14 adapter",
    "mov": "10D271K varistor",
    "cable4": "kabel JST XH 4 pin 20cm",
    "gland": "cable gland M16 IP68",
    "socket": "DV DSMS-2P-16A",
    "plug": "DV DIP-2P-16A",
    "100k": "100k 0805 resistor",
    "m3x8": "baut M3x8 10pcs stainless",
    "ties": "cable ties 100mm 100pcs",
    "label": "label tape 9mm",
    "mains": "kabel NYYHY 3x1.5 meter",
    "hookup": "kabel silikon 24AWG",
    "heatshrink": "heat shrink 5mm",
    "tactile": "tactile switch 6x6x5",
}


def payload(result):
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


def parse(text):
    out = []
    for block in re.split(r"\n(?=\d+\. \*\*)", text):
        name = re.search(r"\d+\. \*\*(.+?)\*\*", block, re.S)
        url = re.search(r"https://shopee\.co\.id/product/(\d+)/(\d+)", block)
        price = re.search(r"Rp([\d.]+)", block)
        rating = re.search(r"⭐\s*([\d.]+)", block)
        sold = re.search(r"📦\s*(.+?)\s*terjual", block)
        loc = re.search(r"🏪\s*(.+?)\s*\|", block)
        if name and url and price:
            out.append((name.group(1)[:80], int(price.group(1).replace(".", "")),
                        rating.group(1) if rating else "?", sold.group(1) if sold else "?",
                        loc.group(1).strip() if loc else "?", url.group(0)))
    return out


async def main():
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
            for key, query in QUERIES.items():
                text = payload(await session.call_tool("search_products", {"query": query, "limit": 8}))
                (OUT / f"{key}.txt").write_text(text, encoding="utf-8")
                print(f"\n=== {key}: {query}")
                for name, price, rating, sold, loc, url in parse(text)[:4]:
                    print(f"  Rp{price:>7} | {rating} | {sold:>6} | {loc[:16]:16} | {url.split('/product/')[1]:20} | {name}")


if __name__ == "__main__":
    asyncio.run(main())
