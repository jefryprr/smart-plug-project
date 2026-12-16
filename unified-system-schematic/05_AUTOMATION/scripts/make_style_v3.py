import json
from pathlib import Path
ROOT=Path(r"unified-system-schematic")
geom=json.loads((ROOT/"05_AUTOMATION/work/direct_v3_geometry.json").read_text(encoding="utf-8"))
plan=json.loads((ROOT/"05_AUTOMATION/generated/direct_v3_plan.json").read_text(encoding="utf-8"))
vals={c["ref"]:c["value"] for c in plan["pages"][0]["components"]}
pos={}
for ref,g in geom.items():
    if ref.startswith("_") or "bbox" not in g: continue
    b=g["bbox"]; w=b["maxX"]-b["minX"]; h=b["maxY"]-b["minY"]
    # manual overrides for dense/vertical parts
    if ref in ("J1A",):
        pos[ref]={"d":[852,1105],"v":[852,1088],"align":2}
    elif ref in ("J1B",):
        pos[ref]={"d":[2188,1105],"v":[2188,1088],"align":3}
    elif ref=="U2":
        pos[ref]={"d":[1218,1540],"v":[1218,1450],"align":3}
    elif ref=="K1":
        pos[ref]={"d":[1518,1540],"v":[1518,1450],"align":3}
    elif ref=="CT1":
        pos[ref]={"d":[1080,1532],"v":[1080,1462],"align":3}
    elif ref=="U1":
        pos[ref]={"d":[1080,1130],"v":[1080,870],"align":3}
    elif ref=="PS1":
        pos[ref]={"d":[965,1530],"v":[965,1468],"align":3}
    elif ref=="X1":
        pos[ref]={"d":[1695,1535],"v":[1695,1460],"align":3}
    elif ref=="P1":
        pos[ref]={"d":[195,1645],"v":[195,1565],"align":3}
    elif ref=="PE1":
        pos[ref]={"d":[190,1470],"v":[190,1425],"align":3}
    elif ref=="J2":
        pos[ref]={"d":[2345,1042],"v":[2345,958],"align":3}
    elif ref=="U9":
        pos[ref]={"d":[2615,1052],"v":[2615,948],"align":3}
    elif ref=="J3":
        pos[ref]={"d":[1595,742],"v":[1595,658],"align":3}
    elif ref=="U10":
        pos[ref]={"d":[1435,535],"v":[1435,468],"align":3}
    elif ref=="J6":
        pos[ref]={"d":[1145,532],"v":[1145,468],"align":3}
    elif ref in ("TP1","TP2","TP4","TP5"):
        pos[ref]={"d":[b["minX"],b["maxY"]+14],"v":[b["minX"],b["minY"]-20],"align":3}
    elif h>w*2:
        # vertical connector: place above/below
        pos[ref]={"d":[b["minX"],b["maxY"]+14],"v":[b["minX"],b["minY"]-20],"align":3}
    else:
        pos[ref]={"d":[b["minX"],b["maxY"]+14],"v":[b["minX"],b["minY"]-20],"align":3}
js="const TEXT_POS="+json.dumps(pos,sort_keys=True)+";\n"
js+="const VALUES="+json.dumps(vals,sort_keys=True)+";\n"
js+="""
const out={components:[],symbols:[],labels:[],errors:[]};
try{
 const projectId=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
 const schematicName='DIRECT_WIRED', pageName='SHEET_1';
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 await eda.dmt_EditorControl.openDocument(pages[0].uuid);
 await eda.dmt_EditorControl.waitForDocumentReady(pages[0].uuid,20000);
 await new Promise(r=>setTimeout(r,800));
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 for(const [ref,p] of Object.entries(TEXT_POS)){
   let c=null;
   try{ const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ref}); c=r&&r.ok?r.value:null; }catch(e){}
   if(!c){out.errors.push({ref,stage:'component'});continue;}
   const ca=attrs.filter(a=>a.parentPrimitiveId===c.primitiveId);
   const d=ca.find(a=>a.key==='Designator');
   const v=ca.find(a=>a.key==='Value');
   const n=ca.find(a=>a.key==='Name');
   if(d) await eda.sch_PrimitiveAttribute.modify(d.primitiveId,{x:p.d[0],y:p.d[1],fontSize:9.5,valueVisible:true,keyVisible:false,alignMode:p.align});
   if(v){ await eda.sch_PrimitiveAttribute.modify(v.primitiveId,{x:p.v[0],y:p.v[1],fontSize:9.5,valueVisible:true,keyVisible:false,alignMode:p.align,value:VALUES[ref]}); }
   if(n) await eda.sch_PrimitiveAttribute.modify(n.primitiveId,{valueVisible:false,keyVisible:false});
   out.components.push(ref);
 }
 // power symbols: hide duplicate Global Net Name/Designator, keep Name, small readable
 const gnetAttrs=attrs.filter(a=>a.key==='Global Net Name' && a.valueVisible);
 for(const a of gnetAttrs){
   const parent=a.parentPrimitiveId;
   await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{valueVisible:false,keyVisible:false});
   const nm=attrs.find(x=>x.parentPrimitiveId===parent && x.key==='Name');
   if(nm){
     const isGnd=(a.value==='GND');
     await eda.sch_PrimitiveAttribute.modify(nm.primitiveId,{x:a.x+6,y:isGnd?a.y-20:a.y+20,fontSize:8,valueVisible:true,keyVisible:false,alignMode:3});
   }
   const ds=attrs.find(x=>x.parentPrimitiveId===parent && x.key==='Designator');
   if(ds) await eda.sch_PrimitiveAttribute.modify(ds.primitiveId,{valueVisible:false,keyVisible:false});
   out.symbols.push(parent);
 }
 // wire labels: hide all, then show one per direct net at the longest segment midpoint
 const wires=await eda.sch_PrimitiveWire.getAll();
 const wireById={}; for(const w of wires) wireById[w.primitiveId]=w;
 const nameAttrs=attrs.filter(a=>a.key==='Name' && wireById[a.parentPrimitiveId]);
 for(const a of nameAttrs){ await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{valueVisible:false,keyVisible:false}); }
 const directNets=new Set(['L_IN','N_MAINS','PE','L_FUSED','L_LOAD','LOAD_L','LOAD_N','+5V_PRE','+5V_IN','RELAY_CTRL','BUTTON','PZEM_TX_3V3','PZEM_RX_3V3','DS18B20_DQ','CT_P','CT_N','PZEM_TX_5V','PZEM_RX_5V','RELAY_GATE','RELAY_IN']);
 const byNet={};
 for(const w of wires){ if(!directNets.has(w.net)) continue; (byNet[w.net]=byNet[w.net]||[]).push(w); }
 for(const [net,ws] of Object.entries(byNet)){
   let best=null;
   for(const w of ws){
     const line=w.line||[];
     for(let i=0;i+3<line.length;i+=2){
       const x1=line[i],y1=line[i+1],x2=line[i+2],y2=line[i+3];
       const len=Math.abs(x2-x1)+Math.abs(y2-y1);
       if(!best||len>best.len) best={w,x1,y1,x2,y2,len};
     }
   }
   if(!best) continue;
   const a=nameAttrs.find(a=>a.parentPrimitiveId===best.w.primitiveId);
   if(!a) continue;
   const horiz=best.y1===best.y2;
   const mx=(best.x1+best.x2)/2, my=(best.y1+best.y2)/2;
   const x=horiz?mx:mx+8;
   const y=horiz?my+12:my;
   await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{x,y,rotation:horiz?0:90,fontSize:8,valueVisible:true,keyVisible:false,alignMode:3});
   out.labels.push({net,x,y,rotation:horiz?0:90});
 }
 await new Promise(r=>setTimeout(r,1200));
 out.summary={components:out.components.length,symbols:out.symbols.length,labels:out.labels.length,errors:out.errors.length};
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
"""
(ROOT/"05_AUTOMATION/work/style_v3.js").write_text(js,encoding="ascii")
print("components",len(pos),"labels will be dynamic")
