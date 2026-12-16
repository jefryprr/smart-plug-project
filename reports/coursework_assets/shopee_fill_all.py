import asyncio
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/fill_all")
OUT.mkdir(parents=True, exist_ok=True)

PICKS = [
    ("Relay HW-383", "65450634/6712855562", "31163099479", 1),
    ("Fuse 6.3A", "134242419/6257848313", "22285536684", 2),
    ("Terminal KF301", "62956347/1060542269", "61159095054", 2),
    ("74HCT125D", "88911101/20111970400", None, 1),
    ("MOV 10D271K", "49834414/10800423849", None, 1),
    ("PTC 1A", "9011098/43874361283", "296976311201", 2),
    ("Header 1x40", "70136393/27944265252", "390568469511", 2),
    ("Tactile 6x6x5", "18550476/5875717042", "63303048680", 2),
    ("AO3400A", "9011098/5116010755", "281748328564", 3),
    ("Socket DV", "1256135134/40609914166", None, 1),
    ("Plug DV", "14942994/43260333760", None, 1),
    ("Gland IP68", "83275056/4659955289", "250291590079", 1),
    ("Gasket 300x300", "1061565224/58151327319", None, 1),
    ("M4x16", "1015397545/28987157853", "290247551498", 6),
    ("M4 nut", "1015397545/24192451358", "227485905879", 2),
    ("Star washer M4", "1015397545/27728979146", "218291381843", 2),
    ("Ring M4", "71510012/42257876677", "275666947687", 4),
    ("M3x8 pack 10", "31343959/20129412228", None, 1),
    ("M3x8 ABD", "1015397545/41552997947", "295247447729", 2),
    ("M3x16", "1015397545/43403002583", "295247476383", 6),
    ("Insert M3", "1863108264/41684326269", "401490026225", 8),
    ("Mains NYYHY", "43765942/8344509400", None, 1),
    ("Hookup red", "7849796/2234450857", "4237378753", 2),
    ("Hookup black", "7849796/2234450857", "4237378754", 2),
    ("Heat shrink black", "65450634/43011801019", "305988698891", 2),
    ("Cable ties", "120599375/23348439336", "39679081774", 1),
    ("Label black", "1205136263/25323781459", "222679400604", 1),
    ("1k 0805", "9011098/25536852916", "215445186725", 10),
    ("10k 0805", "9011098/43520748054", "243938979030", 10),
    ("20k 0805", "9011098/40928813469", "410569394939", 10),
    ("100k 0805", "977290666/22481992678", "217071907906", 10),
    ("100uF 10V", "10027179/146274095", "161991766667", 2),
    ("100nF 0805", "65450634/26463850078", "158829616637", 1),
    ("1N4007", "65450634/26212982016", "246709267093", 1),
]


def payload(result):
    return "\n".join(item.text for item in result.content if hasattr(item, "text"))


async def add(session, url, model, qty):
    args = {"url": "https://shopee.co.id/product/" + url, "quantity": qty}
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
            failures = []
            for label, ids, model, qty in PICKS:
                response = await add(session, ids, model, qty)
                if "Added to your Shopee cart" not in response and qty > 1:
                    print(f"{label}: split retry", flush=True)
                    for _ in range(qty):
                        await asyncio.sleep(1)
                        retry = await add(session, ids, model, 1)
                        if "Added to your Shopee cart" not in retry:
                            print(f"  retry fail: {retry[:100]}", flush=True)
                            break
                    response = "split retry done"
                print(f"{label}: {response.replace(chr(10), ' ')[:150]}", flush=True)
                if "Added" not in response and "split retry done" not in response:
                    failures.append(label)
                await asyncio.sleep(2)
            cart = payload(await session.call_tool("get_cart", {}))
            (OUT / "cart.txt").write_text(cart, encoding="utf-8")
            print("\nFAILURES", failures)
            print(cart[:1200])


if __name__ == "__main__":
    asyncio.run(main())
