import asyncio
import json
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"


def payload(result):
    for item in result.content:
        if hasattr(item, "text"):
            return item.text
    return str(result)


async def main():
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
        "DEBUG": "true",
    })
    params = StdioServerParameters(command=NODE, args=[SERVER], env=env)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            print("INIT", init.serverInfo)
            for delay in (2, 5, 10, 15):
                await asyncio.sleep(delay)
                tools = [t.name for t in (await session.list_tools()).tools]
                print("TOOLS", delay, tools)
                if "get_cart" in tools:
                    break
            result = await session.call_tool("check_login_status", {})
            print("LOGIN", payload(result)[:2000])
            tools = [t.name for t in (await session.list_tools()).tools]
            print("FINAL", tools)
            if "get_cart" in tools:
                result = await session.call_tool("get_cart", {})
                print("CART", payload(result)[:8000])


if __name__ == "__main__":
    asyncio.run(main())
