import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/batch7")
OUT.mkdir(parents=True, exist_ok=True)

REMOVE = [
    ("Java.Tech ESP32 duplicate", "57114746304", "316268348825"),
    ("CNC HLK duplicate", "22179177401", "194556604186"),
]

PICKS = [
    ("74HCT125D", "https://shopee.co.id/product/88911101/20111970400", None, 1),
    ("SOP14 adapter", "https://shopee.co.id/product/46203672/12583684218", None, 1),
    ("MOV 10D271K", "https://shopee.co.id/product/49834414/10800423849", None, 1),
    ("JST 4P cable CNC", "https://shopee.co.id/product/62956347/23700082559", None, 2),
    ("Gland M16", "https://shopee.co.id/product/33675540/9784306819", None, 1),
    ("Socket DV", "https://shopee.co.id/product/1256135134/40609914166", None, 1),
    ("Plug DV", "https://shopee.co.id/product/14942994/43260333760", None, 1),
    ("100k 0805", "https://shopee.co.id/product/977290666/22481992678", "217071907906", 10),
    ("M3x8 flat", "https://shopee.co.id/product/232627275/44303233242", "275268841456", 20),
    ("Cable ties", "https://shopee.co.id/product/120599375/23348439336", None, 1),
    ("Label tape", "https://shopee.co.id/product/1205136263/25323781459", None, 1),
    ("Mains NYYHY", "https://shopee.co.id/product/43765942/8344509400", None, 1),
    ("Hookup 24AWG", "https://shopee.co.id/product/7849796/2234450857", None, 4),
    ("Heat shrink black", "https://shopee.co.id/product/65450634/43011801019", "305988698891", 2),
    ("Tactile 6x6x5", "https://shopee.co.id/product/18550476/5875717042", None, 2),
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
            for label, item, model in REMOVE:
                args = {"itemId": item, "modelId": model, "quantity": 0}
                response = payload(await session.call_tool("update_cart_item", args))
                print(f"REMOVE {label}: {response.replace(chr(10), ' ')[:160]}", flush=True)
                await asyncio.sleep(2)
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
            print("\nCART\n", cart[:1800])


if __name__ == "__main__":
    asyncio.run(main())
