const projectId='aab12dd2aed2cbc9d880a80bc904d5df43ee885f0e5b61f2da7aab4b63ff7681';
const schematicName='UNIFIED_OPT'; const pageName='SHEET_1';
const refs=['J2','U9','R4'];
const out={};
for(const ref of refs){
 try{
  const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ref});
  const g=await eda.sch_SourcePin.getGeometry({projectId,schematicName,pageName,primitiveId:r.value.primitiveId});
  out[ref]=g.value.map(p=>({n:p.pinNumber,x:p.x,y:p.y,side:p.side}));
 }catch(e){out[ref]={error:e.message};}
}
return out;
