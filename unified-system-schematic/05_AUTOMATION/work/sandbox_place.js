const out={errors:[],components:[]};
try{
  const info=await eda.dmt_Project.getCurrentProjectInfo();
  const projectId=info.uuid;
  const schematicName='SANDBOX', pageName='TEST';
  const SYS='0819f05c4eef4c71ace90d822a990e87';
  const items=[
    {ref:'RA',device:'R0805测试',x:200,y:200,value:'1k'},
    {ref:'RB',device:'R0805测试',x:400,y:200,value:'1k'},
    {ref:'JX',device:'XH2.54-3P',x:600,y:200,value:'TEST3'}
  ];
  for(const it of items){
    const r=await eda.sch_SourcePrimitiveComponent.add({projectId,schematicName,pageName,libraryUuid:SYS,name:it.device,x:it.x,y:it.y,designator:it.ref,rotation:0,properties:{Value:it.value}});
    out.components.push({ref:it.ref,ok:r.ok,id:r.ok?r.value.primitiveId:null,error:r.ok?null:r.error});
  }
  await new Promise(r=>setTimeout(r,1000));
  out.pages=(await eda.dmt_Schematic.getAllSchematicPagesInfo()).map(p=>({name:p.name,uuid:p.uuid}));
}catch(e){out.errors.push({message:e.message,code:e.code});}
return out;
