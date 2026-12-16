from __future__ import annotations

import argparse
import asyncio
import os
import re
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/inspect")
OUT.mkdir(parents=True, exist_ok=True)


def payload(result) -> str:
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--urls", nargs="+", required=True)
    args = parser.parse_args()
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
            for url in args.urls:
                match = re.search(r"/product/(\d+)/(\d+)", url)
                if not match:
                    print("BAD_URL", url)
                    continue
                key = f"{match.group(1)}_{match.group(2)}"
                try:
                    detail = payload(await session.call_tool("get_product_detail", {"url": url}))
                    (OUT / f"detail_{key}.txt").write_text(detail, encoding="utf-8")
                    variants = payload(await session.call_tool("get_product_variants", {"url": url}))
                    (OUT / f"variants_{key}.txt").write_text(variants, encoding="utf-8")
                except Exception as exc:
                    print("ERROR", url, exc)
                    continue
                print("\n=== ", key)
                for line in detail.splitlines():
                    if re.search(r"(Rp|terjual|rating|stok|Stock|Shop|Toko|Berat|Dikirim|variant|Variasi)", line, re.I):
                        print("D", line.strip()[:180])
                print("--- VARIANTS ---")
                print(variants[:2200])


if __name__ == "__main__":
    asyncio.run(main())
