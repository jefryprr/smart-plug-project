import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/audit_fixes3")
OUT.mkdir(parents=True, exist_ok=True)


def payload(result):
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


async def add(session, url, model, qty=1):
    args = {"url": url, "quantity": qty}
    if model:
        args["modelId"] = model
    return payload(await session.call_tool("add_to_cart", args))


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

            print("M4x12 extra", flush=True)
            for i in range(3):
                try:
                    response = await add(session, "https://shopee.co.id/product/1015397545/29087157845", "290247546445")
                except Exception as exc:
                    response = f"ERROR {exc}"
                print(f"  {i+1}: {response.replace(chr(10), ' ')[:140]}", flush=True)
                await asyncio.sleep(2)

            print("Nylon washer M3", flush=True)
            ok = 0
            for i in range(20):
                try:
                    response = await add(session, "https://shopee.co.id/product/7849796/26853279156", "178266718695")
                except Exception as exc:
                    response = f"ERROR {exc}"
                if "Added to your Shopee cart" in response:
                    ok += 1
                else:
                    print(f"  stop at {i+1}: {response.replace(chr(10), ' ')[:100]}", flush=True)
                    break
                await asyncio.sleep(1)
            print(f"  added {ok}/20", flush=True)

            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart_tool.txt").write_text(cart, encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
