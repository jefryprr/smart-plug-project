import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"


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
            for _ in range(12):
                await asyncio.sleep(2)
                if "get_cart" in [t.name for t in (await session.list_tools()).tools]:
                    break
            for label, url, model, qty in [
                ("Ring terminal M4", "https://shopee.co.id/product/71510012/42257876677", "275666947687", 4),
                ("M3x8 pack", "https://shopee.co.id/product/31343959/20129412228", None, 1),
                ("M3x8 ABD 1", "https://shopee.co.id/product/1015397545/41552997947", "295247447729", 1),
            ]:
                args = {"url": url, "quantity": qty}
                if model:
                    args["modelId"] = model
                response = payload(await session.call_tool("add_to_cart", args))
                print(label, response.replace("\n", " ")[:200], flush=True)
                await asyncio.sleep(2)
            cart = payload(await session.call_tool("get_cart", {}))
            Path("reports/shopee/final_cart_tool2.txt").write_text(cart, encoding="utf-8")
            print(cart[:1200])


if __name__ == "__main__":
    asyncio.run(main())
