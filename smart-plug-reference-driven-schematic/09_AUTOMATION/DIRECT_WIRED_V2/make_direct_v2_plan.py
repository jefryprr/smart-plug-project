import json, copy
from pathlib import Path
ROOT=Path(r"unified-system-schematic")
src=ROOT/"05_AUTOMATION/generated/direct_wired_plan.json"
plan=json.loads(src.read_text(encoding="utf-8"))
pos={
 "P1":(200,1600),"PE1":(200,1450),"TB1":(400,1600),"F1_PSU":(600,1600),
 "MOV1_PSU":(600,1450),"TF1_PSU":(800,1600),"TB2":(800,1450),"PS1":(1000,1500),
 "U2":(1200,1500),"CT1":(1350,1500),"K1":(1500,1500),"X1":(1700,1500),
 "F2_PSU":(1000,1300),"D1_PSU":(1150,1300),"C1_PSU":(1300,1300),"C2_PSU":(1450,1300),
 "J5_PSU":(1600,1300),"J6_PSU":(1750,1300),"J7_PSU":(1900,1300),"C1":(2050,1300),
 "C2":(2200,1300),"J8":(2350,1300),"JP1":(2500,1300),"W5V_CARRIER":(2650,1300),
 "J1A":(870,1000),"U1":(1500,1000),"J1B":(2170,1000),
 "J2":(2350,1000),"R4":(2500,1050),"R5":(2500,950),"U9":(2650,1000),"C3":(2800,1000),
 "R1":(1000,700),"R2":(1150,700),"C4":(1300,700),"Q1":(1450,700),"J3":(1600,700),
 "R8":(1000,500),"J6":(1150,500),"SW1":(1300,500),"U10":(1450,500),"R9":(1600,500),
 "TP1":(2000,1200),"TP2":(2150,1200),"TP4":(1600,850),"TP5":(1450,600),
}
for c in plan["pages"][0]["components"]:
    if c["ref"] in pos:
        c["x"],c["y"]=pos[c["ref"]]
plan["pages"][0]["name"]="SHEET_1"
plan["pages"][0]["size"]="CUSTOM 3200x1900"
(ROOT/"05_AUTOMATION/generated/direct_v2_plan.json").write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding="utf-8")
# emit JS build
js="const PLAN = "+json.dumps(plan,ensure_ascii=False)+";\n"
js+="const SYS = '0819f05c4eef4c71ace90d822a990e87';\n"
js+="const projectId = PLAN.projectId, schematicName = PLAN.schematicName, pageName = PLAN.pages[0].name;\n"
js+="const out={components:[],errors:[]};\n"
js+="for (const c of PLAN.pages[0].components) {\n"
js+="  try {\n"
js+="    const r=await eda.sch_SourcePrimitiveComponent.add({projectId,schematicName,pageName,libraryUuid:SYS,name:c.device,x:c.x,y:c.y,designator:c.ref,rotation:c.rot||0,properties:{Value:c.value,Description:c.desc,'Original Reference':c.orig,'Board':c.board,'Verification Status':c.status,'Engineering Note':c.note}});\n"
js+="    if(!r||!r.ok) out.errors.push({ref:c.ref,result:r}); else out.components.push({ref:c.ref,id:r.value.primitiveId});\n"
js+="  } catch(e){out.errors.push({ref:c.ref,error:e.message});}\n"
js+="}\n"
js+="return out;\n"
(ROOT/"05_AUTOMATION/generated/build_direct_v2_components.js").write_text(js,encoding="utf-8")
print("wrote plan",len(plan["pages"][0]["components"]),"components")
