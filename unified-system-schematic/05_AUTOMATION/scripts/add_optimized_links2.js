const projectId='aab12dd2aed2cbc9d880a80bc904d5df43ee885f0e5b61f2da7aab4b63ff7681';
const schematicName='UNIFIED_OPT'; const pageName='SHEET_1';
const routes=[
 {id:'PZEM_RX',line:[[3255,1760],[3150,1760],[3150,1830],[2900,1830],[2900,1755],[2985,1755]]},
 {id:'PZEM_TX',line:[[3630,1800],[3600,1800],[3600,1860],[2880,1860],[2880,1745],[2985,1745]]},
 {id:'CT_N',line:[[2735,1745],[2720,1745],[2720,1640],[2420,1640],[2420,1755],[2480,1755]]}
];
const out={added:[],errors:[]};
for(const r of routes){
 try{const w=await eda.sch_SourcePrimitiveWire.add({projectId,schematicName,pageName,line:r.line}); if(w&&w.ok)out.added.push({id:r.id,primitiveId:w.value.primitiveId,net:w.value.net}); else out.errors.push({id:r.id,result:w});}
 catch(e){out.errors.push({id:r.id,error:e.message});}
}
return out;
