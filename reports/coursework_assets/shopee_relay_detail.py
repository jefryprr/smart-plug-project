import asyncio
import os
import re
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/relay/details")
OUT.mkdir(parents=True, exist_ok=True)

URLS = {
    "hw383": "https://shopee.co.id/product/65450634/6712855562",
    "slim14": "https://shopee.co.id/product/173966459/3157447149",
    "hk4100": "https://shopee.co.id/product/38817979/7662509008",
    "light": "https://shopee.co.id/product/31343959/4975093867",
}


def payload(result):
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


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
            for key, url in URLS.items():
                text = payload(await session.call_tool("get_product_detail", {"url": url}))
                (OUT / f"{key}.txt").write_text(text, encoding="utf-8")
                print(f"\n=== {key}")
                for line in text.splitlines():
                    if re.search(r"(ukuran|size|dimensi|mm|tinggi|panjang|lebar|relay|trigger|channel|A /|10A|5V)", line, re.I):
                        print(line.strip()[:220])


if __name__ == "__main__":
    asyncio.run(main())
