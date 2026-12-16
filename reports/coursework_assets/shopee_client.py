from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee")


def payload(result) -> str:
    parts = []
    for item in result.content:
        if hasattr(item, "text"):
            parts.append(item.text)
    return "\n".join(parts)


def server_params() -> StdioServerParameters:
    env = dict(os.environ)
    env.update({
        "SHOPEE_DOMAIN": "shopee.co.id",
        "SHOPEE_HEADLESS": "false",
        "SHOPEE_ACCOUNT_TOOLS": "auto",
        "CACHE_TTL_MS": "30000",
        "CLOAKBROWSER_CACHE_DIR": r"D:\opencode-tools\shopee-mcp\cloakbrowser",
        "SHOPEE_PROFILE_DIR": r"D:\opencode-tools\shopee-mcp\profile",
        "CLOAKBROWSER_AUTO_UPDATE": "false",
        "CLOAKBROWSER_SUPPRESS_FONT_WARNING": "1",
    })
    return StdioServerParameters(command=NODE, args=[SERVER], env=env)


def parse_cart(text: str) -> list[dict]:
    lines = text.splitlines()
    shop = None
    items = []
    for index, line in enumerate(lines):
        shop_match = re.match(r"🏪 \*\*(.+?)\*\*", line.strip())
        if shop_match:
            shop = shop_match.group(1).strip()
            continue
        if line.strip().startswith("•"):
            name = line.strip()[1:].strip()
            meta = ""
            for lookahead in lines[index + 1:index + 4]:
                if "/product/" in lookahead:
                    meta = lookahead
                    break
            url = re.search(r"https://shopee\.co\.id/product/(\d+)/(\d+)", meta)
            model = re.search(r"model_id:\s*`?(\d+)`?", meta)
            qty = re.search(r"(\d+)\s*×\s*Rp", meta)
            if url:
                items.append({
                    "shop": shop,
                    "name": name,
                    "shopId": url.group(1),
                    "itemId": url.group(2),
                    "modelId": model.group(1) if model else None,
                    "quantity": int(qty.group(1)) if qty else None,
                    "url": url.group(0),
                    "meta": meta.strip(),
                })
    return items


async def with_session(fn):
    async with stdio_client(server_params()) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for _ in range(10):
                await asyncio.sleep(2)
                tools = [t.name for t in (await session.list_tools()).tools]
                if "get_cart" in tools:
                    break
            return await fn(session, tools)


async def dump(session, _tools):
    OUT.mkdir(parents=True, exist_ok=True)
    result = await session.call_tool("get_cart", {})
    text = payload(result)
    (OUT / "cart_before.txt").write_text(text, encoding="utf-8")
    items = parse_cart(text)
    (OUT / "cart_before.json").write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"lines={len(items)} total_qty={sum(i['quantity'] or 0 for i in items)}")
    for item in items:
        print(f"{item['shop']} | {item['name'][:70]} | qty={item['quantity']} | model={item['modelId']} | {item['itemId']}")


async def clear(session, _tools):
    result = await session.call_tool("get_cart", {})
    text = payload(result)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "cart_before_clear.txt").write_text(text, encoding="utf-8")
    items = parse_cart(text)
    print(f"clearing {len(items)} lines / {sum(i['quantity'] or 0 for i in items)} units")
    failures = []
    for index, item in enumerate(items, start=1):
        args = {"itemId": item["itemId"], "quantity": 0}
        if item["modelId"]:
            args["modelId"] = item["modelId"]
        try:
            response = payload(await session.call_tool("update_cart_item", args))
        except Exception as exc:
            response = f"ERROR {exc}"
        print(f"[{index}/{len(items)}] {item['name'][:55]} -> {response[:180]}")
        if "Removed" not in response:
            failures.append(item)
    result = await session.call_tool("get_cart", {})
    after = payload(result)
    (OUT / "cart_after_clear.txt").write_text(after, encoding="utf-8")
    remaining = parse_cart(after)
    print(f"remaining lines={len(remaining)}")
    if remaining:
        for item in remaining:
            print("LEFT", item["itemId"], item["name"][:60])
    if failures:
        (OUT / "cart_clear_failures.json").write_text(json.dumps(failures, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"failures={len(failures)}")


async def add(session, _tools, url, model, qty):
    args = {"url": url, "quantity": qty}
    if model:
        args["modelId"] = model
    result = await session.call_tool("add_to_cart", args)
    print(payload(result))


async def detail(session, _tools, url):
    result = await session.call_tool("get_product_detail", {"url": url})
    print(payload(result))


async def search(session, _tools, query, limit):
    result = await session.call_tool("search_products", {"query": query, "limit": limit})
    print(payload(result))


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("dump")
    sub.add_parser("clear")
    add_parser = sub.add_parser("add")
    add_parser.add_argument("--url", required=True)
    add_parser.add_argument("--model", default=None)
    add_parser.add_argument("--qty", type=int, default=1)
    detail_parser = sub.add_parser("detail")
    detail_parser.add_argument("--url", required=True)
    search_parser = sub.add_parser("search")
    search_parser.add_argument("--query", required=True)
    search_parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()

    if args.command == "dump":
        asyncio.run(with_session(dump))
    elif args.command == "clear":
        asyncio.run(with_session(clear))
    elif args.command == "add":
        asyncio.run(with_session(lambda s, t: add(s, t, args.url, args.model, args.qty)))
    elif args.command == "detail":
        asyncio.run(with_session(lambda s, t: detail(s, t, args.url)))
    elif args.command == "search":
        asyncio.run(with_session(lambda s, t: search(s, t, args.query, args.limit)))


if __name__ == "__main__":
    main()
