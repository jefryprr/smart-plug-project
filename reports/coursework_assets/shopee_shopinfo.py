import asyncio
import os
import re
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
SHOPS = {
    "Gery (ESP32)": "1555409167",
    "CNC (PZEM/HLK)": "62956347",
    "EasyWare": "65450634",
    "jogja (BLX/header)": "92457567",
    "RUDY (TCO)": "51364444",
    "Tokorytech (HLK 40k)": "1346118344",
    "MEMORY (holder)": "188895115",
    "TEKTRON (fuse)": "134242419",
    "Rudi Story": "147804825",
    "Kyware": "70136393",
    "ABD": "1015397545",
}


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
                    text = payload(await session.call_tool("get_shop_info", {"shopId": shop_id}))
                except Exception as exc:
                    print(name, "ERROR", exc)
                    continue
                lines = [l.strip() for l in text.splitlines() if l.strip()]
                print(f"\n=== {name} ({shop_id})")
                for line in lines[:25]:
                    print(" ", line[:180])


if __name__ == "__main__":
    asyncio.run(main())
