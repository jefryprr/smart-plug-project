import asyncio
import os
import re
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

NODE = r"C:\Program Files\nodejs\node.exe"
SERVER = r"C:\Users\JEFRY PRATAMA\AppData\Roaming\npm\node_modules\@bintangtimurlangit\shopee-mcp\build\index.js"
OUT = Path("reports/shopee/details")
OUT.mkdir(parents=True, exist_ok=True)

URLS = {
    "terminal_kf301": "https://shopee.co.id/product/62956347/1060542269",
    "gland_m16": "https://shopee.co.id/product/83275056/4659955289",
    "socket_dv": "https://shopee.co.id/product/1256135134/40609914166",
    "plug_dv": "https://shopee.co.id/product/1256135134/42709912456",
    "fuse_holder": "https://shopee.co.id/product/188895115/42400057795",
    "tco_96c": "https://shopee.co.id/product/51364444/16542509113",
    "insert_m3": "https://shopee.co.id/product/1863108264/41684326269",
    "m3x16_lid": "https://shopee.co.id/product/1015397545/43403002583",
    "m3x8_button": "https://shopee.co.id/product/31343959/20129412228",
    "m4x16_truss": "https://shopee.co.id/product/1015397545/28987157853",
    "ring_terminal": "https://shopee.co.id/product/71510012/42257876677",
    "esp32_gery": "https://shopee.co.id/product/1555409167/53807075175",
    "pzem_cnc": "https://shopee.co.id/product/62956347/41901420529",
    "hlk_tokory": "https://shopee.co.id/product/1346118344/42560600997",
    "relay_easyware": "https://shopee.co.id/product/65450634/6712855562",
    "hct125": "https://shopee.co.id/product/88911101/20111970400",
    "sop14_adapter": "https://shopee.co.id/product/710946707/29438739259",
    "ao3400": "https://shopee.co.id/product/9011098/5116010755",
    "mov_10d271k": "https://shopee.co.id/product/49834414/10800423849",
    "ptc_1a": "https://shopee.co.id/product/9011098/43874361283",
    "tvs_smbj": "https://shopee.co.id/product/9011098/45700185815",
    "fuse_6a3": "https://shopee.co.id/product/134242419/6257848313",
    "tactile_10pcs": "https://shopee.co.id/product/1107000397/22260082086",
    "res_100k": "https://shopee.co.id/product/977290666/22481992678",
    "res_1k": "https://shopee.co.id/product/9011098/25536852916",
    "res_10k": "https://shopee.co.id/product/9011098/43520748054",
    "res_20k": "https://shopee.co.id/product/9011098/40928813469",
    "cap_100uf": "https://shopee.co.id/product/10027179/146274095",
    "cap_100nf": "https://shopee.co.id/product/65450634/26463850078",
    "diode_1n4007": "https://shopee.co.id/product/65450634/26212982016",
    "nyyhy": "https://shopee.co.id/product/43765942/8344509400",
    "hookup": "https://shopee.co.id/product/7849796/2234450857",
    "heatshrink": "https://shopee.co.id/product/65450634/43011801019",
    "cable_ties": "https://shopee.co.id/product/120599375/23348439336",
    "vinyl_label": "https://shopee.co.id/product/100902052/5953954248",
    "dymo": "https://shopee.co.id/product/1205136263/25323781459",
    "grommet": "https://shopee.co.id/product/1404168650/29517974514",
    "thermal_pad": "https://shopee.co.id/product/1010960/28073128912",
    "flat_washer": "https://shopee.co.id/product/1015397545/26528984171",
    "header_male": "https://shopee.co.id/product/1135641763/24460784699",
    "header_female": "https://shopee.co.id/product/70136393/27944265252",
    "jst_2p_4p": "https://shopee.co.id/product/147804825/12393968788",
}

KEY = re.compile(r"(dimensi|ukuran|size|mm|pitch|rating|volt|ampere|amp|awg|ip[0-9]|pa66|nylon|material|bahan|toler|%|panjang|lebar|tinggi|diameter|hole|lubang|max|min|range|holder|fuse|sekring|terminal|kabel|cable|mount|flange|body|berat|stock|stok)", re.I)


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
            for key, url in URLS.items():
                try:
                    text = payload(await session.call_tool("get_product_detail", {"url": url}))
                except Exception as exc:
                    print(f"\n=== {key}: ERROR {exc}", flush=True)
                    continue
                (OUT / f"{key}.txt").write_text(text, encoding="utf-8")
                print(f"\n=== {key}", flush=True)
                shown = 0
                for line in text.splitlines():
                    s = line.strip()
                    if not s:
                        continue
                    if KEY.search(s) and len(s) < 220:
                        print("  ", s[:220], flush=True)
                        shown += 1
                        if shown >= 18:
                            break


if __name__ == "__main__":
    asyncio.run(main())
