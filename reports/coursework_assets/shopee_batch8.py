import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/batch8")
OUT.mkdir(parents=True, exist_ok=True)

PICKS = [
    ("Cable ties hitam", "https://shopee.co.id/product/120599375/23348439336", "39679081774", 1),
    ("Label tape black", "https://shopee.co.id/product/1205136263/25323781459", "222679400604", 1),
    ("Hookup red 24AWG", "https://shopee.co.id/product/7849796/2234450857", "4237378753", 2),
    ("Hookup black 24AWG", "https://shopee.co.id/product/7849796/2234450857", "4237378754", 2),
    ("M3x8 10pcs pack", "https://shopee.co.id/product/31343959/20129412228", None, 2),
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
                print(f"{label}: {response.replace(chr(10), ' ')[:200]}", flush=True)
                await asyncio.sleep(2)
            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart.txt").write_text(cart, encoding="utf-8")
            print("\nCART\n", cart[:1200])


if __name__ == "__main__":
    asyncio.run(main())
