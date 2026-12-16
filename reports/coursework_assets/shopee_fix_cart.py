from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee")

FIXES = [
    ("ESP32 N16R8 no antenna, unsoldered", "https://shopee.co.id/product/1555409167/53807075175", "361024104189", 1),
    ("PZEM-004T V4 100A close CT", "https://shopee.co.id/product/62956347/41901420529", "186087885060", 1),
    ("Tactile 6x6x5", "https://shopee.co.id/product/70136393/49356297377", "335568482897", 10),
    ("BLX-A holder", "https://shopee.co.id/product/92457567/1867338575", "52928117157", 2),
    ("PTC 1A 1206", "https://shopee.co.id/product/9011098/43874361283", "296976311201", 2),
    ("Header 1x40", "https://shopee.co.id/product/92457567/4756568575", "22196449007", 2),
    ("Ring terminal M4", "https://shopee.co.id/product/71510012/42257876677", "275666947687", 4),
    ("Heat shrink 5mm blue", "https://shopee.co.id/product/465287797/16998131148", "146935157242", 2),
    ("Resistor 100k 0805", "https://shopee.co.id/product/27499686/18640936972", "145640921963", 10),
    ("M4x16 truss head", "https://shopee.co.id/product/1015397545/28987157853", "290247551498", 6),
    ("Star washer M4", "https://shopee.co.id/product/1015397545/27728979146", None, 2),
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
    results = []
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = []
            for _ in range(12):
                await asyncio.sleep(2)
                tools = [t.name for t in (await session.list_tools()).tools]
                if "get_cart" in tools:
                    break
            print("account tools:", "get_cart" in tools, flush=True)
            for label, url, model, qty in FIXES:
                response = await add(session, url, model, qty)
                if "Added to your Shopee cart" in response:
                    print(f"OK   {label} x{qty}", flush=True)
                    results.append({"label": label, "qty": qty, "ok": True, "response": response[:300]})
                    continue
                print(f"FAIL {label} x{qty}: {response[:160]}", flush=True)
                ok_count = 0
                for _ in range(qty):
                    retry = await add(session, url, model, 1)
                    if "Added to your Shopee cart" in retry:
                        ok_count += 1
                    else:
                        print(f"  retry fail: {retry[:120]}", flush=True)
                        break
                results.append({"label": label, "qty": qty, "ok": ok_count == qty, "added_one_by_one": ok_count, "response": response[:300]})
            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart_after_fix.txt").write_text(cart, encoding="utf-8")
            print("\nCART\n", cart[:2200])
    (OUT / "cart_fix_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print("done", sum(1 for r in results if r["ok"]), "/", len(results))


if __name__ == "__main__":
    asyncio.run(main())
