const out={};
try{
 const projectId=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
 const schematicName='DIRECT_WIRED', pageName='SHEET_1';
 const changes=[
  {ref:'J1A',mirror:true},
  {ref:'CT1',x:1050,y:1500,rotation:180},
  {ref:'U10',mirror:true}
 ];
 for(const ch of changes){
  const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ch.ref});
  const u=await eda.sch_SourcePrimitiveComponent.update({projectId,schematicName,pageName,primitiveId:r.value.primitiveId,...ch});
  out[ch.ref]={ok:u.ok,error:u.ok?null:u.error};
 }
 await new Promise(r=>setTimeout(r,1000));
 for(const ref of ['J1A','CT1','U10']){
  const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ref});
  const g=await eda.sch_SourcePin.getGeometry({projectId,schematicName,pageName,primitiveId:r.value.primitiveId});
  out[ref]={x:r.value.x,y:r.value.y,rotation:r.value.rotation,mirror:r.value.mirror,pins:g.value.map(p=>({n:p.pinNumber,x:p.x,y:p.y,side:p.side}))};
 }
}catch(e){out.error=e.message;out.code=e.code;}
return out;
