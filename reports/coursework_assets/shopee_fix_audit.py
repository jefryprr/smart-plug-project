import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/audit_fixes")
OUT.mkdir(parents=True, exist_ok=True)

PICKS = [
    ("M3x16 pan head", "https://shopee.co.id/product/1015397545/40802993107", "108694861841", 6),
    ("M4x12 truss", "https://shopee.co.id/product/1015397545/29087157845", "290247546445", 4),
    ("100k 1% 25pcs", "https://shopee.co.id/product/65450634/26812843603", "241700106912", 1),
    ("Gland KSS M16 5-10mm", "https://shopee.co.id/product/1516257047/56521724885", "361745648490", 1),
    ("Tactile cap 15mm", "https://shopee.co.id/product/1925606545/28895681927", "282919242263", 1),
    ("Nylon washer M3", "https://shopee.co.id/product/1335597266/27458728182", "147429928335", 20),
    ("M3x8 10pcs pack 2", "https://shopee.co.id/product/31343959/20129412228", None, 1),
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
                try:
                    response = await add(session, url, model, qty)
                except Exception as exc:
                    response = f"ERROR {exc}"
                if "Added to your Shopee cart" not in response and qty > 1:
                    print(f"{label}: split retry", flush=True)
                    added = 0
                    for _ in range(qty):
                        await asyncio.sleep(1)
                        try:
                            retry = await add(session, url, model, 1)
                        except Exception as exc:
                            retry = f"ERROR {exc}"
                        if "Added to your Shopee cart" in retry:
                            added += 1
                        else:
                            print(f"  retry fail: {retry.replace(chr(10), ' ')[:120]}", flush=True)
                            break
                    response = f"split retry done ({added}/{qty})"
                print(f"{label}: {response.replace(chr(10), ' ')[:180]}", flush=True)
                await asyncio.sleep(2)
            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart_tool.txt").write_text(cart, encoding="utf-8")
            print("\nCART HEAD\n", cart[:800])


if __name__ == "__main__":
    asyncio.run(main())
