const projectId = '47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName = 'UNIFIED';
const pageName = 'SHEET_1';
const out = {};
try {
  const r = await eda.sch_SourcePrimitiveComponent.add({projectId, schematicName, pageName, libraryUuid:'0819f05c4eef4c71ace90d822a990e87', name:'XH2.54-3P', x:150, y:3000, designator:'P1'});
  out.r = r;
} catch(e) { out.error=e.message; out.code=e.code; }
return out;
