const out={};
try{
 const projectId=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
 const schematicName='DIRECT_WIRED', pageName='SHEET_1';
 const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:'CT1'});
 const u=await eda.sch_SourcePrimitiveComponent.update({projectId,schematicName,pageName,primitiveId:r.value.primitiveId,x:1100,y:1500,rotation:180});
 out.update={ok:u.ok,error:u.ok?null:u.error};
 await new Promise(r=>setTimeout(r,600));
 const g=await eda.sch_SourcePin.getGeometry({projectId,schematicName,pageName,primitiveId:r.value.primitiveId});
 out.pins=g.value.map(p=>({n:p.pinNumber,x:p.x,y:p.y,side:p.side}));
}catch(e){out.error=e.message;out.code=e.code;}
return out;
