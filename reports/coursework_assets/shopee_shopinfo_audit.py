import asyncio
import os

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
SHOPS = {
    "KSS gland (Nusantara)": "1516257047",
    "Cap tactile (otomata)": "1925606545",
    "Vinyl sticker (XpressPrint)": "100902052",
    "KSS rated (Tehnik Panel)": "73683391",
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
            for name, shop_id in SHOPS.items():
                try:
                    text = payload(await session.call_tool("get_shop_info", {"shopId": shop_id}))
                except Exception as exc:
                    print(name, "ERROR", exc)
                    continue
                print(f"\n=== {name} ({shop_id})")
                for line in text.splitlines():
                    s = line.strip()
                    if s and any(k in s.lower() for k in ["rating", "last active", "vacation", "libur", "products", "joined", "chat response", "shop id", "followers"]):
                        print("  ", s[:180])


if __name__ == "__main__":
    asyncio.run(main())
