const projectId='422801e571c3d68ca1010358adff3b2ec6a42b3a607ecd54c28d7400dd9a57a8';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const out={};
try {
  const got=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:'TB1'});
  out.tb1Found=!!(got&&got.ok);
  const id=got.value.primitiveId;
  out.original=got.value.properties['Engineering Note']||'';
  out.update1=await eda.sch_SourcePrimitiveComponent.update({projectId,schematicName,pageName,primitiveId:id,properties:{'Engineering Note':'EDITABILITY TEST 2026-12-06'}});
  await new Promise(r=>setTimeout(r,400));
  const g2=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,primitiveId:id});
  out.readback=g2&&g2.ok?g2.value.properties['Engineering Note']:null;
  out.update2=await eda.sch_SourcePrimitiveComponent.update({projectId,schematicName,pageName,primitiveId:id,properties:{'Engineering Note':out.original}});
  await new Promise(r=>setTimeout(r,400));
  const g3=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,primitiveId:id});
  out.reverted=g3&&g3.ok?g3.value.properties['Engineering Note']:null;
  out.pinCount=g3&&g3.ok?g3.value.pins.length:null;
  // text add/delete test
  const t=await eda.sch_SourcePrimitiveText.add({projectId,schematicName,pageName,text:'EDITABILITY TEST - TEMPORARY',x:4300,y:3150});
  out.textAdd=!!(t&&t.ok);
  if(t&&t.ok){
    out.textRemove=await eda.sch_SourcePrimitiveText.remove({projectId,schematicName,pageName,primitiveId:t.value.primitiveId});
  }
  out.pass=!!(out.tb1Found && out.update1&&out.update1.ok && out.readback==='EDITABILITY TEST 2026-12-06' && out.update2&&out.update2.ok && out.reverted===out.original && out.textAdd && out.textRemove&&out.textRemove.ok);
} catch(e){ out.error=e.message; out.code=e.code; }
return out;
