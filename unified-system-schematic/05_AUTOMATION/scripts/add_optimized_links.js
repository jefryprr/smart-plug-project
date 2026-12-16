const projectId='aab12dd2aed2cbc9d880a80bc904d5df43ee885f0e5b61f2da7aab4b63ff7681';
const schematicName='UNIFIED_OPT'; const pageName='SHEET_1';
const routes=[
 {id:'LOAD_L',line:[[4330,1585],[4240,1585],[4240,1380],[4335,1380],[4335,1360]]},
 {id:'LOAD_N',line:[[4330,1565],[4220,1565],[4220,1350],[4335,1350]]},
 {id:'CT_P',line:[[2735,1755],[2700,1755],[2700,1680],[2440,1680],[2440,1765],[2480,1765]]},
 {id:'RELAY_IN',line:[[3300,1020],[3300,1080],[3480,1080],[3480,995],[3585,995]]}
];
const out={added:[],errors:[]};
for(const r of routes){
 try{const w=await eda.sch_SourcePrimitiveWire.add({projectId,schematicName,pageName,line:r.line}); if(w&&w.ok)out.added.push({id:r.id,primitiveId:w.value.primitiveId,net:w.value.net}); else out.errors.push({id:r.id,result:w});}
 catch(e){out.errors.push({id:r.id,error:e.message});}
}
return out;
