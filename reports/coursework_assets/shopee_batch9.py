import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/batch9")
OUT.mkdir(parents=True, exist_ok=True)

PICKS = [
    ("2P female pigtail 10pcs", "https://shopee.co.id/product/65450634/15900121745", None, 1),
    ("4P female cable extra", "https://shopee.co.id/product/62956347/23700082559", None, 2),
    ("Gland M16 IP68", "https://shopee.co.id/product/83275056/4659955289", None, 1),
]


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
            for label, url, model, qty in PICKS:
                args = {"url": url, "quantity": qty}
                if model:
                    args["modelId"] = model
                response = payload(await session.call_tool("add_to_cart", args))
                print(label, response.replace("\n", " ")[:200], flush=True)
                await asyncio.sleep(2)
            cart = payload(await session.call_tool("get_cart", {}))
            Path("reports/shopee/final_cart_tool3.txt").write_text(cart, encoding="utf-8")
            print(cart[:1000])


if __name__ == "__main__":
    asyncio.run(main())
