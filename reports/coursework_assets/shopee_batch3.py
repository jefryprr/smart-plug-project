import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/batch3")
OUT.mkdir(parents=True, exist_ok=True)

PICKS = [
    ("JST 2P PCB", "https://shopee.co.id/product/147804825/12393968788", "157021626241", 5),
    ("JST 4P PCB", "https://shopee.co.id/product/147804825/12393968788", "157021626243", 2),
    ("JST 2P cable", "https://shopee.co.id/product/147804825/23455158888", "194590526583", 5),
    ("1k 0805", "https://shopee.co.id/product/9011098/25536852916", "215445186725", 10),
    ("10k 0805", "https://shopee.co.id/product/9011098/43520748054", "243938979030", 10),
    ("20k 0805", "https://shopee.co.id/product/9011098/40928813469", "410569394939", 10),
    ("100nF 0805", "https://shopee.co.id/product/65450634/26463850078", "158829616637", 1),
    ("1N4007", "https://shopee.co.id/product/65450634/26212982016", "246709267093", 1),
    ("100uF 10V", "https://shopee.co.id/product/10027179/146274095", "161991766667", 2),
    ("M3x5 insert", "https://shopee.co.id/product/1863108264/41684326269", "401490026225", 10),
    ("M4x16 truss", "https://shopee.co.id/product/1015397545/28987157853", "290247551498", 6),
    ("M4 star washer", "https://shopee.co.id/product/1015397545/27728979146", None, 2),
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
                    print(f"{label}: split retry ({response[:80]})", flush=True)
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
