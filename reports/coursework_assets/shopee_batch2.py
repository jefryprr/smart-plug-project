import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/batch2")
OUT.mkdir(parents=True, exist_ok=True)

PICKS = [
    ("ESP32-S3 N16R8", "https://shopee.co.id/product/1555409167/53807075175", "361024104189", 1),
    ("PZEM-004T V4 100A close CT", "https://shopee.co.id/product/62956347/41901420529", "186087885060", 1),
    ("Relay HW-383 2CH 5V", "https://shopee.co.id/product/65450634/6712855562", "31163099479", 1),
    ("AO3400A", "https://shopee.co.id/product/9011098/5116010755", "281748328564", 3),
    ("Tactile 6x6x5", "https://shopee.co.id/product/70136393/49356297377", "335568482897", 10),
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
                print(f"{label}: {response.replace(chr(10), ' ')[:220]}", flush=True)
                await asyncio.sleep(2)
            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart.txt").write_text(cart, encoding="utf-8")
            print("\nCART\n", cart[:2000])


if __name__ == "__main__":
    asyncio.run(main())
