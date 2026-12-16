import asyncio
import os
import re
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/shops")
OUT.mkdir(parents=True, exist_ok=True)

SHOPS = {
    "easyware": "65450634",
    "lisu": "9011098",
    "rudi": "147804825",
    "kyware": "70136393",
    "abd": "1015397545",
    "cnc": "62956347",
    "toko_bahagia": "1863108264",
    "setiadi": "1061565224",
}

KEYWORDS = ["74hct", "varistor", "mov", "terminal", "header", "100k", "heatshrink", "heat shrink",
            "gland", "socket", "plug", "gasket", "insert", "m3", "m4", "tactile", "4 pin", "4pin",
            "cable", "ties", "label", "nyyhy", "hookup", "silicone", "hlk"]


def payload(result):
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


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
            for name, shop_id in SHOPS.items():
                try:
                    text = payload(await session.call_tool("get_shop_products", {"shopId": shop_id, "limit": 60, "sort": "popular"}))
                except Exception as exc:
                    print("ERROR", name, exc)
                    continue
                (OUT / f"{name}.txt").write_text(text, encoding="utf-8")
                print(f"\n=== {name} ({shop_id})")
                for line in text.splitlines():
                    low = line.lower()
                    if any(k in low for k in KEYWORDS):
                        print(line.strip()[:200])


if __name__ == "__main__":
    asyncio.run(main())
