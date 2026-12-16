from __future__ import annotations

import asyncio
import json
import os
import re
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee")


def payload(result):
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


def parse_variants(text):
    variants = []
    for block in re.split(r"\n(?=\d+\. \*\*)", text):
        name = re.search(r"\d+\. \*\*(.*?)\*\*", block, re.S)
        model = re.search(r"model_id:\s*`?(\d+)`?", block)
        if name and model:
            variants.append((re.sub(r"\s+", " ", name.group(1)).strip(), model.group(1)))
    return variants


async def add(session, url, model, qty):
    args = {"url": url, "quantity": qty}
    if model:
        args["modelId"] = model
    return payload(await session.call_tool("add_to_cart", args))


async def add_with_split(session, url, model, qty):
    response = await add(session, url, model, qty)
    if "Added to your Shopee cart" in response:
        return True, response
    print("  split retry:", response.replace("\n", " ")[:140], flush=True)
    ok = 0
    for _ in range(qty):
        await asyncio.sleep(2)
        retry = await add(session, url, model, 1)
        if "Added to your Shopee cart" in retry:
            ok += 1
        else:
            print("  retry fail:", retry.replace("\n", " ")[:140], flush=True)
            break
    return ok == qty, f"added {ok}/{qty} one-by-one"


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
            for _ in range(15):
                await asyncio.sleep(2)
                tools = [t.name for t in (await session.list_tools()).tools]
                if "get_cart" in tools:
                    break
            print("account tools:", "get_cart" in tools, flush=True)
            login = payload(await session.call_tool("check_login_status", {}))
            print("LOGIN:", login.replace("\n", " ")[:160], flush=True)
            if "Logged in" not in login:
                print("STOP: not logged in", flush=True)
                return

            jobs = [
                ("BLX-A holder", "https://shopee.co.id/product/92457567/1867338575", "52928117157", 2),
                ("Header 1x40", "https://shopee.co.id/product/92457567/4756568575", "22196449007", 2),
                ("M4x16 truss head", "https://shopee.co.id/product/1015397545/28987157853", "290247551498", 6),
                ("Star washer M4", "https://shopee.co.id/product/1015397545/27728979146", None, 2),
            ]
            for label, url, model, qty in jobs:
                await asyncio.sleep(2)
                ok, message = await add_with_split(session, url, model, qty)
                print(("OK  " if ok else "FAIL"), label, "-", message.replace("\n", " ")[:180], flush=True)
                results.append({"label": label, "ok": ok, "message": message})

            # 100k resistor: try the single-piece listing, then the 25 pcs pack.
            await asyncio.sleep(2)
            ok, message = await add_with_split(
                session, "https://shopee.co.id/product/27499686/18640936972", "145640921963", 10)
            if not ok:
                pack_url = "https://shopee.co.id/product/65450634/26812843603"
                variants_text = payload(await session.call_tool("get_product_variants", {"url": pack_url}))
                variants = parse_variants(variants_text)
                print("100k pack variants:", variants[:20], flush=True)
                match = next((m for n, m in variants if "100k" in n.lower()), None)
                if match:
                    ok, message = await add_with_split(session, pack_url, match, 1)
                    message = f"25pcs pack model {match}; {message}"
            print(("OK  " if ok else "FAIL"), "100k 0805", "-", message.replace("\n", " ")[:180], flush=True)
            results.append({"label": "100k 0805", "ok": ok, "message": message})

            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart_final.txt").write_text(cart, encoding="utf-8")
            print("\nCART\n", cart[:3000])
    (OUT / "cart_final_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print("done", sum(1 for r in results if r["ok"]), "/", len(results))


if __name__ == "__main__":
    asyncio.run(main())
