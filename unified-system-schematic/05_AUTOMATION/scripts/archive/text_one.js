const projectId = '47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName = 'UNIFIED';
const pageName = 'SHEET_1';
const out = {};
try {
  out.r = await eda.sch_SourcePrimitiveText.add({projectId, schematicName, pageName, text:'UNIFIED SMART PLUG SYSTEM ELECTRICAL SCHEMATIC', x:80, y:3230});
} catch(e) { out.error=e.message; out.code=e.code; }
return out;
