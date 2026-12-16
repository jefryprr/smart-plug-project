const projectId='85f8b26b0af6ae2d6286bcd46ece350d1afab4bde0fed17ab5910433ee2d4c4c';
const schematicName='DIRECT_WIRED'; const pageName='SHEET_1';
const routes=[
 {net:'L_IN',line:[[135,1760],[100,1760],[100,1800],[380,1800],[380,1745]]},
 {net:'L_IN',line:[[380,1745],[350,1745],[350,1800],[630,1800],[630,1750]]},
 {net:'L_FUSED',line:[[670,1750],[930,1750]]},
 {net:'L_FUSED',line:[[670,1750],[670,1600],[610,1600],[610,1500],[630,1500]]},
 {net:'L_FUSED',line:[[630,1500],[600,1500],[600,1450],[900,1450],[900,1750],[930,1750]]}
];
const out={added:[],errors:[]};
for(const r of routes){
 try{const w=await eda.sch_SourcePrimitiveWire.add({projectId,schematicName,pageName,line:r.line}); if(w&&w.ok)out.added.push({net:r.net,id:w.value.primitiveId}); else out.errors.push({net:r.net,result:w});}
 catch(e){out.errors.push({net:r.net,error:e.message});}
}
return out;
