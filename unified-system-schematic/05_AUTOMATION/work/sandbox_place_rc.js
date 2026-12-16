const out={errors:[],components:[]};
try{
  const info=await eda.dmt_Project.getCurrentProjectInfo();
  const projectId=info.uuid, schematicName='SANDBOX', pageName='TEST';
  const SYS='0819f05c4eef4c71ace90d822a990e87';
  const r=await eda.sch_SourcePrimitiveComponent.add({projectId,schematicName,pageName,libraryUuid:SYS,name:'R0805测试',x:300,y:300,designator:'RC',rotation:0,properties:{Value:'1k'}});
  out.components.push(r);
  await new Promise(r=>setTimeout(r,800));
  const g=await eda.sch_SourcePin.getGeometry({projectId,schematicName,pageName,primitiveId:r.value.primitiveId});
  out.pins=g.value.map(p=>({n:p.pinNumber,x:p.x,y:p.y,side:p.side}));
}catch(e){out.errors.push({message:e.message,code:e.code});}
return out;
