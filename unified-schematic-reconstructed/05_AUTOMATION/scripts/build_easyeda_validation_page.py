from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from pathlib import Path
OUT=Path(r"unified-schematic-reconstructed/easyeda_validation_page.pdf")
W,H=A4
c=canvas.Canvas(str(OUT),pagesize=A4)
DARK=HexColor("#111111"); GREY=HexColor("#666666"); RED=HexColor("#8B0000"); LINE=HexColor("#D0D0D0")
def t(x,y,s,size=9,color=DARK,bold=False):
 c.setFillColor(color); c.setFont("Helvetica-Bold" if bold else "Helvetica",size); c.drawString(x,y,s)
t(42,H-60,"VALIDATION SUMMARY — NATIVE EASYEDA EDITION",16,DARK,True)
t(42,H-78,"Status: PROVISIONAL / ENGINEERING HOLD — NOT FOR ENERGISATION",9,RED,True)
rows=[
("Documentation status","GENERATED — ENGINEERING HOLD"),
("Native EasyEDA project","SMARTPLUG-V2-SYSTEM-EE-R5.eprj3 (EasyEDA Pro 4.1.105)"),
("Native schematic pages","18 pages (S00–S17), one schematic document, 18 sheets"),
("Components","46 / 46"),
("Pins","225 total; 134 mapped; 91 NC/unmapped"),
("Nets","23"),
("Netlist mismatch","0"),
("EasyEDA DRC","0 errors, 5 warnings (documented)"),
("Reopen test","PASS — 1 project, 1 schematic, 18 sheets, netlist unchanged"),
("This book","25 pages; 18 direct vector EasyEDA pages; 0 redrawn schematics"),
("Source integrity","Carrier and PSU PCB SHA-256 unchanged"),
]
y=H-112
for k,v in rows:
 t(42,y,k,8.5,GREY,True); t(200,y,v,8.5,DARK)
 c.setStrokeColor(LINE); c.setLineWidth(0.3); c.line(42,y-4,W-42,y-4); y-=24
t(42,y-14,"HOLD ITEMS",9,RED,True)
holds=[
"• Mains safety: creepage, clearance, hipot, leakage, PE continuity, thermal/load — NOT TESTED.",
"• PZEM module pin order, CT orientation, internal isolation — UNVERIFIED.",
"• Relay module pinout, active level, contact rating — UNVERIFIED.",
"• Type F plug/socket, PE stud, enclosure samples — NOT MEASURED.",
"• PSU native schematic/ERC — NOT AVAILABLE.",
"• 8 A product rating vs 6.3 A fuse holder — CONFLICT.",
"• Populated 3D model — NOT AVAILABLE.",
]
yy=y-32
for s in holds:
 t(42,yy,s,8,DARK); yy-=14
t(42,85,"Schematic pages are direct vector exports from the native EasyEDA project; no reconstructed drawing is used for those pages.",7.2,GREY)
t(42,65,"Page 22 of 25",8,GREY)
c.showPage(); c.save(); print(OUT)
