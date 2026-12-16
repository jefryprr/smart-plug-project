const projectId='aab12dd2aed2cbc9d880a80bc904d5df43ee885f0e5b61f2da7aab4b63ff7681';
const schematicName='UNIFIED_OPT'; const pageName='SHEET_1';
const out={};
try{
 const g=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:'TB1'});
 const id=g.value.primitiveId; out.original=g.value.properties['Engineering Note']||'';
 out.u1=await eda.sch_SourcePrimitiveComponent.update({projectId,schematicName,pageName,primitiveId:id,properties:{'Engineering Note':'OPT EDITABILITY TEST'}});
 await new Promise(r=>setTimeout(r,400));
 const g2=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,primitiveId:id}); out.readback=g2.value.properties['Engineering Note'];
 out.u2=await eda.sch_SourcePrimitiveComponent.update({projectId,schematicName,pageName,primitiveId:id,properties:{'Engineering Note':out.original}});
 await new Promise(r=>setTimeout(r,400));
 const g3=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,primitiveId:id}); out.reverted=g3.value.properties['Engineering Note'];
 out.pass=out.readback==='OPT EDITABILITY TEST' && out.reverted===out.original;
}catch(e){out.error=e.message;out.code=e.code;}
return out;
