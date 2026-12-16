const projectId='47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const routes = [
  {id:'LOAD_L', line:[[1680,1185],[1660,1185],[1660,1260],[1990,1260],[1990,1210],[1985,1210]]},
  {id:'LOAD_N', line:[[1680,1165],[1640,1165],[1640,1140],[1990,1140],[1990,1200],[1985,1200]]},
];
const out={added:[], errors:[]};
for (const r of routes) {
  try {
    const w=await eda.sch_SourcePrimitiveWire.add({projectId,schematicName,pageName,line:r.line});
    if (w && w.ok) out.added.push({id:r.id, primitiveId:w.value.primitiveId, net:w.value.net});
    else out.errors.push({id:r.id, result:w});
  } catch(e){out.errors.push({id:r.id, error:e.message});}
}
return out;
