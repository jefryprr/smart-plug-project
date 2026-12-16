const projectId='47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const out={};
try {
  const l=await eda.sch_SourcePrimitiveAttribute.addNetLabel({projectId,schematicName,pageName,net:'TESTNET',x:205,y:2510,rotation:180});
  out.label=l;
} catch(e){out.error=e.message;out.code=e.code;}
return out;
