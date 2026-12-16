import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/extra")
OUT.mkdir(parents=True, exist_ok=True)

QUERIES = {
    "gasket300": "silicone sheet 300x300 1mm",
    "m4x16": "baut M4x16 stainless",
    "jst4pcb": "JST-XH 4 pin PCB connector",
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
            for name, query in QUERIES.items():
                result = await session.call_tool("search_products", {"query": query, "limit": 8})
                text = payload(result)
                (OUT / f"{name}.txt").write_text(text, encoding="utf-8")
                print(f"\n=== {name}: {query}")
                print(text[:3500])


if __name__ == "__main__":
    asyncio.run(main())
