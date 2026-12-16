import json
from pathlib import Path
ROOT=Path(r"unified-system-schematic")
plan=json.loads((ROOT/"05_AUTOMATION/generated/direct_v3_plan.json").read_text(encoding="utf-8"))
expected={}
for c in plan["pages"][0]["components"]:
    for pin,net in c["pins"].items():
        expected[f"{c['ref']}.{pin}"]=net
js="const EXPECTED="+json.dumps(expected,sort_keys=True)+";\n"
js+="""
const out={mismatches:[],extra:[],missing:[],nets:{}};
try{
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 const page=pages[0].uuid;
 await eda.dmt_EditorControl.openDocument(page);
 await eda.dmt_EditorControl.waitForDocumentReady(page,20000);
 await new Promise(r=>setTimeout(r,1500));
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
 for(const [k,v] of Object.entries(actual)){
   if(v && !(k in EXPECTED)) out.extra.push({key:k,actual:v});
 }
 const byNet={};
 for(const [k,v] of Object.entries(actual)){ if(!v) continue; (byNet[v]=byNet[v]||[]).push(k); }
 out.nets=byNet;
 const blob=new Blob([raw],{type:'application/json'});
 out.saved=await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/unified-system-schematic/05_AUTOMATION/work/direct_v3_netlist.json',blob);
 out.summary={mismatches:out.mismatches.length,missing:out.missing.length,extra:out.extra.length,nets:Object.keys(byNet).length};
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
"""
(ROOT/"05_AUTOMATION/work/verify_direct_v3.js").write_text(js,encoding="ascii")
print("expected",len(expected))
