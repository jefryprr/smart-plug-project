import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/batch1")
OUT.mkdir(parents=True, exist_ok=True)

PICKS = [
    ("HLK-5M05", "https://shopee.co.id/product/1346118344/42560600997", None, 1),
    ("TCO 96C 10A", "https://shopee.co.id/product/51364444/16542509113", "215056826571", 2),
    ("Fuse 6.3A 5x20", "https://shopee.co.id/product/134242419/6257848313", None, 2),
    ("BLX-A holder", "https://shopee.co.id/product/188895115/42400057795", None, 2),
    ("PTC 1A 1206", "https://shopee.co.id/product/9011098/43874361283", "296976311201", 2),
    ("TVS SMBJ5.0A", "https://shopee.co.id/product/9011098/45700185815", "340014225462", 2),
]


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
            for _ in range(12):
                await asyncio.sleep(2)
                if "get_cart" in [t.name for t in (await session.list_tools()).tools]:
                    break
            for label, url, model, qty in PICKS:
                args = {"url": url, "quantity": qty}
                if model:
                    args["modelId"] = model
                response = payload(await session.call_tool("add_to_cart", args))
                print(f"{label}: {response.replace(chr(10), ' ')[:220]}", flush=True)
                await asyncio.sleep(2)
            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart.txt").write_text(cart, encoding="utf-8")
            print("\nCART\n", cart[:2500])


if __name__ == "__main__":
    asyncio.run(main())
