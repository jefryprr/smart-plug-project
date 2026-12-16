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
OUT.mkdir(parents=True, exist_ok=True)

SKIP = {"19", "32", "40", "51"}  # PE bolt replaced by M4x16, gasket replaced, thermal TBD, standoff unused
QTY = {"21": 5}
EXTRA = [
    {"label": "JST 4-pin PCB header", "url": "https://shopee.co.id/product/147804825/12393968788", "model": "157021626243", "qty": 2},
    {"label": "Gasket silicone 300x300x1", "url": "https://shopee.co.id/product/1061565224/58151327319", "model": None, "qty": 1},
    {"label": "M4x16 flat head SS304", "url": "https://shopee.co.id/product/1293427543/24138467276", "model": None, "qty": 6},
    {"label": "M4 star washer SS304", "url": "https://shopee.co.id/product/1015397545/27728979146", "model": None, "qty": 2},
]


def payload(result):
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


async def main():
    targets = {str(t["no"]): t for t in json.loads((OUT / "targets.json").read_text(encoding="utf-8"))}
    picks = []
    for no, target in targets.items():
        if no in SKIP:
            continue
        picks.append({
            "label": f"{no} {target['nama']}",
            "url": target["link"],
            "model": target.get("model_id") or None,
            "qty": QTY.get(no, target["qty"]),
        })
    picks.extend(EXTRA)
    (OUT / "picks_final.json").write_text(json.dumps(picks, indent=2, ensure_ascii=False), encoding="utf-8")

    env = dict(os.environ)
    env.update({
        "SHOPEE_DOMAIN": "shopee.co.id", "SHOPEE_HEADLESS": "false",
        "SHOPEE_ACCOUNT_TOOLS": "auto", "CACHE_TTL_MS": "30000",
        "CLOAKBROWSER_CACHE_DIR": r"D:\opencode-tools\shopee-mcp\cloakbrowser",
        "SHOPEE_PROFILE_DIR": r"D:\opencode-tools\shopee-mcp\profile",
        "CLOAKBROWSER_AUTO_UPDATE": "false", "CLOAKBROWSER_SUPPRESS_FONT_WARNING": "1",
    })
    params = StdioServerParameters(command=NODE, args=[SERVER], env=env)
    failures = []
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for _ in range(12):
                await asyncio.sleep(2)
                tools = [t.name for t in (await session.list_tools()).tools]
                if "get_cart" in tools:
                    break
            print("account tools:", "get_cart" in tools, flush=True)
            for index, pick in enumerate(picks, start=1):
                args = {"url": pick["url"], "quantity": pick["qty"]}
                if pick["model"]:
                    args["modelId"] = pick["model"]
                try:
                    response = payload(await session.call_tool("add_to_cart", args))
                except Exception as exc:
                    response = f"ERROR {exc}"
                short = response.replace("\n", " ")[:180]
                print(f"[{index}/{len(picks)}] {pick['label'][:55]} qty={pick['qty']} -> {short}", flush=True)
                if "Added to your Shopee cart" not in response:
                    failures.append({**pick, "response": response})
            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart_after_fill.txt").write_text(cart, encoding="utf-8")
            print("\nCART SUMMARY\n", cart[:1500])
    (OUT / "cart_fill_failures.json").write_text(json.dumps(failures, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nfailures={len(failures)} of {len(picks)}")


if __name__ == "__main__":
    asyncio.run(main())
