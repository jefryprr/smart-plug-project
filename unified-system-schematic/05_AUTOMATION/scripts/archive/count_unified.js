const projectId = '47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName = 'UNIFIED';
const pageName = 'SHEET_1';
const out = {};
for (const ref of ['P1','TB1','U1','K1','W5V_CARRIER']) {
  const g = await eda.sch_SourcePrimitiveComponent.get({projectId, schematicName, pageName, designator: ref});
  out[ref] = g && g.ok ? {id:g.value.primitiveId, x:g.value.x, y:g.value.y} : {code:g.error && g.error.code};
}
return out;
