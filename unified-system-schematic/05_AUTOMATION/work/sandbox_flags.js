const out={flags:[],errors:[]};
try{
  const info=await eda.dmt_Project.getCurrentProjectInfo();
  const projectId=info.uuid, schematicName='SANDBOX', pageName='TEST';
  for(const f of [{type:'Power',net:'+5V',x:300,y:400,rotation:0},{type:'Ground',net:'GND',x:450,y:400,rotation:0},{type:'Power',net:'+3V3',x:600,y:400,rotation:180}]){
    const r=await eda.sch_SourcePrimitiveComponent.addNetFlag({projectId,schematicName,pageName,...f});
    out.flags.push({f,r});
  }
  await new Promise(r=>setTimeout(r,800));
  const comps=await eda.sch_SourcePrimitiveComponent.getAll({projectId,schematicName,pageName});
  out.comps=comps;
}catch(e){out.errors.push({message:e.message,code:e.code});}
return out;
