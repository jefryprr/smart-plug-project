import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/audit_fixes2")
OUT.mkdir(parents=True, exist_ok=True)

PICKS = [
    ("M4x12 truss", "https://shopee.co.id/product/1015397545/29087157845", "290247546445", 4),
    ("Gland KSS M16 5-10mm", "https://shopee.co.id/product/1516257047/56521724885", "361745648490", 1),
    ("Tactile cap 15mm", "https://shopee.co.id/product/1925606545/28895681927", "282919242263", 1),
    ("Nylon washer M3", "https://shopee.co.id/product/7849796/26853279156", "178266718695", 20),
]


def payload(result):
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


async def add_once(session, url, model, qty):
    args = {"url": url, "quantity": qty}
    if model:
        args["modelId"] = model
    return payload(await session.call_tool("add_to_cart", args))


async def add_with_retry(session, label, url, model, qty):
    for attempt in range(1, 4):
        try:
            response = await add_once(session, url, model, qty)
        except Exception as exc:
            response = f"ERROR {exc}"
        if "Added to your Shopee cart" in response:
            return response
        print(f"{label}: attempt {attempt} failed: {response.replace(chr(10), ' ')[:110]}", flush=True)
        await asyncio.sleep(2)
    if qty > 1:
        print(f"{label}: splitting", flush=True)
        ok = 0
        for _ in range(qty):
            try:
                resp = await add_once(session, url, model, 1)
            except Exception as exc:
                resp = f"ERROR {exc}"
            if "Added to your Shopee cart" in resp:
                ok += 1
            else:
                print(f"  split fail: {resp.replace(chr(10), ' ')[:100]}", flush=True)
                break
            await asyncio.sleep(1)
        return f"split done {ok}/{qty}"
    return response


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
                response = await add_with_retry(session, label, url, model, qty)
                print(f"{label}: {response.replace(chr(10), ' ')[:180]}", flush=True)
                await asyncio.sleep(2)
            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart_tool.txt").write_text(cart, encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
