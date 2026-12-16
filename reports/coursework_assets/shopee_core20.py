import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/core20")
OUT.mkdir(parents=True, exist_ok=True)

PICKS = [
    ("ESP32-S3 N16R8", "https://shopee.co.id/product/1555409167/53807075175", "361024104189", 1),
    ("PZEM-004T V4 100A", "https://shopee.co.id/product/62956347/41901420529", "186087885060", 1),
    ("HLK-5M05", "https://shopee.co.id/product/1346118344/42560600997", None, 1),
    ("Relay HW-383", "https://shopee.co.id/product/65450634/6712855562", "31163099479", 1),
    ("Fuse 6.3A", "https://shopee.co.id/product/134242419/6257848313", "22285536684", 5),
    ("Holder BLX-A", "https://shopee.co.id/product/188895115/42400057795", "258399161076", 2),
    ("TCO 96C", "https://shopee.co.id/product/51364444/16542509113", "215056826571", 2),
    ("Terminal KF301", "https://shopee.co.id/product/62956347/1060542269", "61159095054", 2),
    ("74HCT125D", "https://shopee.co.id/product/88911101/20111970400", None, 1),
    ("SOP14 adapter", "https://shopee.co.id/product/710946707/29438739259", None, 1),
    ("MOV 10D271K", "https://shopee.co.id/product/49834414/10800423849", None, 1),
    ("PTC 1A 1206", "https://shopee.co.id/product/9011098/43874361283", "296976311201", 2),
    ("TVS SMBJ5.0A", "https://shopee.co.id/product/9011098/45700185815", "340014225462", 2),
    ("Header 1x40", "https://shopee.co.id/product/70136393/27944265252", "390568469511", 2),
    ("JST 2P PCB", "https://shopee.co.id/product/147804825/12393968788", "157021626241", 5),
    ("JST 4P PCB", "https://shopee.co.id/product/147804825/12393968788", "157021626243", 2),
    ("2P cable Rudi 5 set", "https://shopee.co.id/product/147804825/23455158888", "194590526583", 5),
    ("4P female cable", "https://shopee.co.id/product/62956347/23700082559", "49121904954", 4),
    ("Tactile 6x6x5", "https://shopee.co.id/product/18550476/5875717042", "63303048680", 2),
    ("AO3400A", "https://shopee.co.id/product/9011098/5116010755", "281748328564", 3),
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
                print(f"{label}: {response.replace(chr(10), ' ')[:160]}", flush=True)
                await asyncio.sleep(2)
            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart.txt").write_text(cart, encoding="utf-8")
            print("\nCART\n", cart[:1500])


if __name__ == "__main__":
    asyncio.run(main())
