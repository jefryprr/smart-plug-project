const projectId='47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const out={};
try {
  out.n=await eda.sch_SourcePrimitiveAttribute.addNetLabel({projectId,schematicName,pageName,net:'N_MAINS',x:205,y:2500,rotation:180});
  out.pe=await eda.sch_SourcePrimitiveAttribute.addNetLabel({projectId,schematicName,pageName,net:'PE',x:205,y:2490,rotation:180});
  out.gnd=await eda.sch_SourcePrimitiveAttribute.addNetLabel({projectId,schematicName,pageName,net:'GND',x:205,y:2480,rotation:180});
} catch(e){out.error=e.message;out.code=e.code;}
return out;
