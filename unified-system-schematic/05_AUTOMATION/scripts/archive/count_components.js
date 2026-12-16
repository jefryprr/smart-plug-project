const projectId = '6a2c3079bae5ad6355fccc5c2949209a23482fe1fc37e87c69785394ba173026';
const schematicName = 'UNIFIED';
const pageName = 'SHEET_1';
const out = {};
for (const ref of ['P1','TB1','U1','K1','W5V_CARRIER']) {
  try {
    const g = await eda.sch_SourcePrimitiveComponent.get({projectId, schematicName, pageName, designator: ref});
    out[ref] = g && g.ok ? {id:g.value.primitiveId, x:g.value.x, y:g.value.y} : g;
  } catch(e) { out[ref] = {error:e.message}; }
}
return out;
