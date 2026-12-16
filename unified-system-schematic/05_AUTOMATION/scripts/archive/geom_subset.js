const projectId='47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const refs=['K1','X1','J3','Q1','J5_PSU','J6_PSU','J7_PSU','J8','U2','CT1','J2','U9','C3','R4','R5','JP1','C1','C2','PS1','F2_PSU','D1_PSU','C1_PSU','C2_PSU'];
const out={};
for (const ref of refs) {
  try {
    const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ref});
    if(!r||!r.ok){out[ref]={error:r};continue;}
    const id=r.value.primitiveId||r.value;
    const g=await eda.sch_SourcePin.getGeometry({projectId,schematicName,pageName,primitiveId:id});
    out[ref]={id, pins:g.ok?g.value.map(p=>({n:p.pinNumber,x:p.x,y:p.y,side:p.side,bbox:p.bodyBBox})):g};
  } catch(e){out[ref]={error:e.message};}
}
return out;
