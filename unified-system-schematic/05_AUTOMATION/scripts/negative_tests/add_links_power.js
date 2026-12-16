const projectId='47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const routes = [
  {id:'+5V_PRE_PS1_F2', line:[[2180,3050],[2200,3050],[2200,2955],[2045,2955]]},
  {id:'+5V_F2_D1', line:[[2110,3050],[2110,3010],[2430,3010],[2430,3050]]},
  {id:'+5V_D1_C1PSU', line:[[2430,3050],[2430,2990],[2730,2990],[2730,3050]]},
  {id:'+5V_C1PSU_C2PSU', line:[[2730,3050],[2730,2970],[3030,2970],[3030,3050]]},
  {id:'+5V_J5_J6', line:[[3335,2855],[3335,2900],[3635,2900],[3635,2855]]},
  {id:'+5V_J6_J7', line:[[3635,2855],[3635,2920],[3935,2920],[3935,2855]]},
  {id:'GND_J5_J6', line:[[3335,2845],[3335,2810],[3635,2810],[3635,2845]]},
  {id:'GND_J6_J7', line:[[3635,2845],[3635,2790],[3935,2790],[3935,2845]]},
  {id:'+5V_IN_J8_JP1', line:[[135,2205],[330,2205]]},
  {id:'GND_J8_JP1', line:[[135,2195],[330,2195]]},
  {id:'+5V_JP1_C1', line:[[330,2195],[230,2195],[230,2245],[480,2245],[480,2200]]},
  {id:'+5V_C1_C2', line:[[480,2200],[480,2265],[780,2265],[780,2200]]},
  {id:'GND_C1_C2', line:[[520,2200],[520,2170],[820,2170],[820,2200]]},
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
