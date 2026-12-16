import json
from pathlib import Path
ROOT=Path(r"unified-system-schematic")
routes=json.loads((ROOT/"05_AUTOMATION/work/direct_v2_routes.json").read_text(encoding="utf-8"))
nets=json.loads((ROOT/"05_AUTOMATION/generated/direct_v2_nets.json").read_text(encoding="utf-8"))
plan=json.loads((ROOT/"05_AUTOMATION/generated/direct_v2_plan.json").read_text(encoding="utf-8"))
expected={}
for c in plan["pages"][0]["components"]:
    for pin,net in c["pins"].items():
        expected[f"{c['ref']}.{pin}"]=net
symbols=[]
for net,groups in nets["rails"].items():
    for g in groups:
        s=g["symbol"]
        symbols.append({"type":s["type"],"net":net,"x":s["x"],"y":s["y"],"rotation":s.get("rotation",0)})
wires=[]
for r in routes["routes"]:
    wires.append({"net":r["net"],"group":r["group"],"pin":r["pin"],"kind":r["kind"],"line":r["line"]})
wires.sort(key=lambda w:(0 if w["kind"]=="root" else 1, w["group"], str(w["pin"])))
js="const SYMBOLS="+json.dumps(symbols)+";\n"
js+="const WIRES="+json.dumps(wires)+";\n"
js+="const EXPECTED="+json.dumps(expected,sort_keys=True)+";\n"
js+="""
const out={symbols:[],wires:[],errors:[],mismatches:[],extra:[],missing:[]};
try{
 const projectId=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
 const schematicName='DIRECT_WIRED', pageName='SHEET_1';
 for(const s of SYMBOLS){
   try{
     const r=await eda.sch_SourcePrimitiveComponent.addNetFlag({projectId,schematicName,pageName,type:s.type,net:s.net,x:s.x,y:s.y,rotation:s.rotation});
     if(r.ok) out.symbols.push({net:s.net,x:s.x,y:s.y,id:r.value.primitiveId});
     else out.errors.push({stage:'symbol',s,r});
   }catch(e){out.errors.push({stage:'symbol',s,message:e.message});}
 }
 await new Promise(r=>setTimeout(r,1000));
 for(const w of WIRES){
   try{
     const r=await eda.sch_SourcePrimitiveWire.add({projectId,schematicName,pageName,line:w.line,net:w.net});
     if(r.ok) out.wires.push({net:w.net,group:w.group,pin:w.pin,kind:w.kind,id:r.value.primitiveId,resultNet:r.value.net});
     else out.errors.push({stage:'wire',w,r});
   }catch(e){out.errors.push({stage:'wire',w,message:e.message});}
   await new Promise(r=>setTimeout(r,30));
 }
 await new Promise(r=>setTimeout(r,2500));
 const raw=await eda.sch_Netlist.getNetlist('JLCEDA');
 const nl=JSON.parse(raw);
 const actual={};
 for(const [uid,comp] of Object.entries(nl.components||{})){
   const ref=comp.props&&comp.props.Designator;
   for(const [pin,inf] of Object.entries(comp.pinInfoMap||{})) actual[ref+'.'+pin]=inf.net||'';
 }
 for(const [k,v] of Object.entries(EXPECTED)){
   const a=actual[k];
   if(a===undefined) out.missing.push(k);
   else if((a||'')!==v) out.mismatches.push({key:k,expected:v,actual:a});
 }
 // extra mapped pins (actual net but not expected)
 for(const [k,v] of Object.entries(actual)){
   if(v && !(k in EXPECTED)) out.extra.push({key:k,actual:v});
 }
 const blob=new Blob([raw],{type:'application/json'});
 out.saved=await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/unified-system-schematic/05_AUTOMATION/work/direct_v2_netlist.json',blob);
 out.summary={symbols:out.symbols.length,wires:out.wires.length,errors:out.errors.length,mismatches:out.mismatches.length,missing:out.missing.length,extra:out.extra.length};
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
"""
(ROOT/"05_AUTOMATION/work/add_direct_v2_wires.js").write_text(js,encoding="ascii")
print("symbols",len(symbols),"wires",len(wires),"expected",len(expected))
