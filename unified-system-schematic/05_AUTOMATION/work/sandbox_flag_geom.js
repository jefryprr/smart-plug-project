const projectId=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
const schematicName='SANDBOX', pageName='TEST';
const ids=['517b6a17717c9d11','3202540e67533387','d07ec49493ff3b5f'];
const out={};
for(const id of ids){
  try{
    const g=await eda.sch_SourcePin.getGeometry({projectId,schematicName,pageName,primitiveId:id});
    out[id]=g.value.map(p=>({n:p.pinNumber,name:p.pinName,x:p.x,y:p.y,side:p.side,body:p.bodyBBox}));
  }catch(e){out[id]={error:e.message};}
}
return out;
