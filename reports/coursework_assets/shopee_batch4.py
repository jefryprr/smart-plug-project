import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/batch4")
OUT.mkdir(parents=True, exist_ok=True)

PICKS = [
    ("HLK-5M05 CNC", "https://shopee.co.id/product/62956347/22179177401", None, 1),
    ("Header 1x40 Kyware", "https://shopee.co.id/product/70136393/27944265252", None, 2),
    ("Tactile 6x6x5 Rudi", "https://shopee.co.id/product/147804825/6826692628", None, 10),
    ("M3x8 ABD", "https://shopee.co.id/product/1015397545/41552997947", None, 20),
    ("M4 nut ABD", "https://shopee.co.id/product/1015397545/24192451358", None, 2),
    ("M3x16 ABD", "https://shopee.co.id/product/1015397545/43403002583", None, 6),
    ("Insert M3 Toko Bahagia", "https://shopee.co.id/product/1863108264/41684326269", "401490026225", 6),
    ("Gasket 300x300 Setiadi", "https://shopee.co.id/product/1061565224/58151327319", None, 1),
]


def payload(result):
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


async def add(session, url, model, qty):
    args = {"url": url, "quantity": qty}
    if model:
        args["modelId"] = model
    return payload(await session.call_tool("add_to_cart", args))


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
                response = await add(session, url, model, qty)
                if "Added to your Shopee cart" not in response and qty > 1:
                    print(f"{label}: split retry", flush=True)
                    for _ in range(qty):
                        await asyncio.sleep(1)
                        retry = await add(session, url, model, 1)
                        if "Added to your Shopee cart" not in retry:
                            print(f"  retry fail: {retry[:100]}", flush=True)
                            break
                    response = "split retry done"
                print(f"{label}: {response.replace(chr(10), ' ')[:180]}", flush=True)
                await asyncio.sleep(2)
            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart.txt").write_text(cart, encoding="utf-8")
            print("\nCART\n", cart[:2000])


if __name__ == "__main__":
    asyncio.run(main())
