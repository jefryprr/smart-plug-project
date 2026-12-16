import asyncio
import os
import re
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/final_search")
OUT.mkdir(parents=True, exist_ok=True)

QUERIES = {
    "ff2": "kabel JST XH female to female 2 pin 20cm",
    "ff4": "kabel JST XH female to female 4 pin 20cm",
    "gland": "cable gland M16 IP68 PA66",
    "kf129": "KF129-2P 5.08 terminal",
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
            out.append((name.group(1)[:85], price.group(1), rating.group(1) if rating else "?",
                        sold.group(1) if sold else "?", loc.group(1).strip() if loc else "?", url.group(0)))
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
                    print(f"  Rp{price:>8} | {rating} | {sold:>6} | {loc[:16]:16} | {url.split('/product/')[1]:20} | {name}")


if __name__ == "__main__":
    asyncio.run(main())
