import json
from pathlib import Path
ROOT=Path(r"unified-system-schematic")
plan=json.loads((ROOT/"05_AUTOMATION/generated/direct_v2_plan.json").read_text(encoding="utf-8"))
# remove sockets
plan["pages"][0]["components"]=[c for c in plan["pages"][0]["components"] if c["ref"] not in ("J1A","J1B")]
plan["pages"][0]["size"]="CUSTOM 3100x1750"
(ROOT/"05_AUTOMATION/generated/direct_v3_plan.json").write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding="utf-8")
comps={c["ref"]:c for c in plan["pages"][0]["components"]}
nets={}
for c in comps.values():
    for pin,net in c["pins"].items():
        nets.setdefault(net,[]).append([c["ref"],str(pin)])
rails={
 "GND":[
  {"name":"GND_POWER","pins":[["D1_PSU","2"],["C1_PSU","2"],["C2_PSU","2"],["J5_PSU","2"],["J6_PSU","2"],["J7_PSU","2"],["C1","2"],["C2","2"],["J8","2"],["PS1","3"],["TP2","1"]],"symbol":{"type":"Ground","x":960,"y":1250,"rotation":180}},
  {"name":"GND_HEADER_LEFT","pins":[["U1","22"]],"symbol":{"type":"Ground","x":960,"y":875,"rotation":180}},
  {"name":"GND_HEADER_RIGHT","pins":[["U1","23"],["U1","24"],["U1","44"]],"symbol":{"type":"Ground","x":2000,"y":1125,"rotation":0}},
  {"name":"GND_PZEM_LEFT","pins":[["U2","6"],["K1","2"]],"symbol":{"type":"Ground","x":1180,"y":1400,"rotation":180}},
  {"name":"GND_PZEM_RIGHT","pins":[["J2","4"],["R5","2"],["U9","1"],["U9","4"],["U9","5"],["U9","7"],["U9","9"],["U9","10"],["U9","12"],["U9","13"],["C3","2"]],"symbol":{"type":"Ground","x":2550,"y":1055,"rotation":0}},
  {"name":"GND_RELAY_BUTTON","pins":[["R2","2"],["C4","2"],["Q1","2"],["J3","2"],["J6","2"],["SW1","2"],["U10","1"]],"symbol":{"type":"Ground","x":1135,"y":650,"rotation":0}},
 ],
 "+5V":[
  {"name":"P5V_POWER","pins":[["F2_PSU","1"],["D1_PSU","1"],["C1_PSU","1"],["C2_PSU","1"],["J5_PSU","1"],["J6_PSU","1"],["J7_PSU","1"],["C1","1"],["C2","1"],["JP1","2"],["W5V_CARRIER","1"],["TP1","1"]],"symbol":{"type":"Power","x":960,"y":1350,"rotation":0}},
  {"name":"P5V_HEADER","pins":[["U1","21"]],"symbol":{"type":"Power","x":960,"y":925,"rotation":180}},
  {"name":"P5V_PZEM_LEFT","pins":[["U2","5"],["K1","1"]],"symbol":{"type":"Power","x":1180,"y":1450,"rotation":0}},
  {"name":"P5V_PZEM_RIGHT","pins":[["U9","14"],["C3","1"]],"symbol":{"type":"Power","x":2730,"y":1030,"rotation":0}},
 ],
 "+3V3":[
  {"name":"P3V3_HEADER","pins":[["U1","1"],["U1","2"]],"symbol":{"type":"Power","x":960,"y":1125,"rotation":180}},
  {"name":"P3V3_BUTTON","pins":[["R8","1"],["U10","3"],["R9","1"]],"symbol":{"type":"Power","x":980,"y":430,"rotation":0}},
 ],
}
for net,groups in rails.items():
    allp=[tuple(p) for g in groups for p in g["pins"]]
    if sorted(allp)!=sorted(tuple(p) for p in nets[net]):
        print("MISMATCH",net,len(nets[net]),len(allp))
        print("missing",[p for p in nets[net] if tuple(p) not in allp])
        print("extra",[p for p in allp if list(p) not in nets[net]])
direct={net:pins for net,pins in nets.items() if net not in rails}
out={"rails":rails,"direct":direct}
(ROOT/"05_AUTOMATION/generated/direct_v3_nets.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print("components",len(comps),"mapped pins",sum(len(c["pins"]) for c in comps.values()),"nets",len(nets))
print("rail groups",sum(len(v) for v in rails.values()),"direct nets",len(direct),"direct pins",sum(len(v) for v in direct.values()))
