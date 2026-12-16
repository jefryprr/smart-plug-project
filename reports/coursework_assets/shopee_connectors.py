import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/connectors")
OUT.mkdir(parents=True, exist_ok=True)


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
            for key, query in [("b2b", "B2B-XH-A"), ("b4b", "B4B-XH-A")]:
                result = await session.call_tool("search_products", {"query": query, "limit": 8})
                text = payload(result)
                (OUT / f"search_{key}.txt").write_text(text, encoding="utf-8")
                print(f"\n=== SEARCH {query}")
                print(text[:3000])
            for key, url in [
                ("row20", "https://shopee.co.id/product/147804825/12393968788"),
                ("row23", "https://shopee.co.id/product/1201382/29513958183"),
            ]:
                result = await session.call_tool("get_product_detail", {"url": url})
                text = payload(result)
                (OUT / f"detail_{key}.txt").write_text(text, encoding="utf-8")
                print(f"\n=== DETAIL {key}")
                print(text[:2500])


if __name__ == "__main__":
    asyncio.run(main())
