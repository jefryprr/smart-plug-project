const projectId='47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const routes = [
  {id:'RELAY_IN_Q1_J3', line:[[1050,1270],[1050,1330],[1160,1330],[1160,1195],[1285,1195]]},
  {id:'PZEM_RX_U9_J2', line:[[4155,2510],[4060,2510],[4060,2600],[3840,2600],[3840,2505],[3935,2505]]},
  {id:'PZEM_TX_R4_J2', line:[[4430,2400],[4400,2400],[4400,2640],[3820,2640],[3820,2495],[3935,2495]]},
  {id:'CT_P', line:[[3735,2555],[3700,2555],[3700,2450],[3380,2450],[3380,2515],[3480,2515]]},
  {id:'CT_N', line:[[3735,2545],[3725,2545],[3725,2620],[3360,2620],[3360,2505],[3480,2505]]},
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
