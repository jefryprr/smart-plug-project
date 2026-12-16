import json
from pathlib import Path
root=Path(r"unified-system-schematic/05_AUTOMATION/generated")
routes=json.loads((root/"direct_routes.json").read_text(encoding="utf-8"))["routes"]
plan=json.loads((root/"direct_wired_plan.json").read_text(encoding="utf-8"))
geo=json.loads((root/"direct_geometry.json").read_text(encoding="utf-8"))
rails=[]
for c in plan["pages"][0]["components"]:
 for pin,net in c.get("pins",{}).items():
  if net not in ("GND","+5V","+3V3","+5V_IN"): continue
  p=next(x for x in geo[c["ref"]]["pins"] if x["n"]==str(pin))
  if p["side"]=="left": ex,ey=p["x"]-40,p["y"]; lx,ly=ex,ey; rot=180
  elif p["side"]=="right": ex,ey=p["x"]+40,p["y"]; lx,ly=ex,ey; rot=0
  elif p["side"]=="top": ex,ey=p["x"],p["y"]+40; lx,ly=p["x"],ey; rot=270
  else: ex,ey=p["x"],p["y"]-40; lx,ly=p["x"],ey; rot=90
  rails.append({"ref":c["ref"],"pin":str(pin),"net":net,"x":p["x"],"y":p["y"],"ex":ex,"ey":ey,"lx":lx,"ly":ly,"rot":rot})
js='''const projectId='85f8b26b0af6ae2d6286bcd46ece350d1afab4bde0fed17ab5910433ee2d4c4c';
const schematicName='DIRECT_WIRED'; const pageName='SHEET_1';
const ROUTES=__ROUTES__;
const RAIL_PINS=__RAILS__;
const out={wires:[],labels:[],errors:[]};
function ortho(pts){
  const r=[];
  for(const p of pts){
    const q=[Number(p[0]),Number(p[1])];
    if(!r.length){r.push(q);continue;}
    const a=r[r.length-1];
    if(a[0]!==q[0]&&a[1]!==q[1]) r.push([q[0],a[1]]);
    if(r[r.length-1][0]!==q[0]||r[r.length-1][1]!==q[1]) r.push(q);
  }
  return r;
}
for(const r of ROUTES){
  if(!r.wires) continue;
  for(const w of r.wires){
    const pts=ortho(w);
    if(pts.length<2) continue;
    try{const x=await eda.sch_SourcePrimitiveWire.add({projectId,schematicName,pageName,line:pts}); if(x&&x.ok)out.wires.push({net:r.net,id:x.value.primitiveId}); else out.errors.push({net:r.net,result:x});}
    catch(e){out.errors.push({net:r.net,error:e.message});}
  }
}
for(const q of RAIL_PINS){
  try{const w=await eda.sch_SourcePrimitiveWire.add({projectId,schematicName,pageName,line:[[q.x,q.y],[q.ex,q.ey]]});
    if(w&&w.ok){out.wires.push({net:q.net,id:w.value.primitiveId});const l=await eda.sch_SourcePrimitiveAttribute.addNetLabel({projectId,schematicName,pageName,net:q.net,x:q.lx,y:q.ly,rotation:q.rot}); out.labels.push({net:q.net,ok:!!(l&&l.ok)});} else out.errors.push({net:q.net,result:w});}
  catch(e){out.errors.push({net:q.net,error:e.message});}
}
return out;'''
js=js.replace("__ROUTES__",json.dumps(routes)).replace("__RAILS__",json.dumps(rails))
(root/"build_direct_wires.js").write_text(js,encoding="utf-8")
print("rails",len(rails),"js",len(js))
