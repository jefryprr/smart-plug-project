const out={steps:[],errors:[]};
try{
  const info=await eda.dmt_Project.getCurrentProjectInfo();
  out.project={uuid:info.uuid,name:info.friendlyName};
  const schematics=await eda.dmt_Schematic.getAllSchematicsInfo();
  for(const s of schematics){ await eda.dmt_Schematic.deleteSchematic(s.uuid); }
  await new Promise(r=>setTimeout(r,800));
  const sch=await eda.dmt_Schematic.createSchematic();
  await new Promise(r=>setTimeout(r,800));
  const sinfo=await eda.dmt_Schematic.getSchematicInfo(sch);
  const page=sinfo.page[0].uuid;
  await eda.dmt_EditorControl.openDocument(page);
  await eda.dmt_EditorControl.waitForDocumentReady(page,20000);
  await new Promise(r=>setTimeout(r,500));
  out.renameSch=await eda.dmt_Schematic.modifySchematicName(sch,'SANDBOX');
  out.renamePage=await eda.dmt_Schematic.modifySchematicPageName(page,'TEST');
  out.size=await eda.dmt_Schematic.modifySchematicPageTitleBlock(true,{Size:{value:'A4'},Width:{value:1200},Height:{value:800},'Page Size':{value:'CUSTOM'}});
  await new Promise(r=>setTimeout(r,500));
  const projectId=info.uuid, schematicName='SANDBOX', pageName='TEST';
  const SYS='0819f05c4eef4c71ace90d822a990e87';
  const items=[
    {ref:'RA',device:'R0805测试',x:200,y:200,value:'1k'},
    {ref:'RB',device:'R0805测试',x:400,y:200,value:'1k'},
    {ref:'JX',device:'XH2.54-3P',x:600,y:200,value:'TEST3'}
  ];
  out.components=[];
  for(const it of items){
    const r=await eda.sch_SourcePrimitiveComponent.add({projectId,schematicName,pageName,libraryUuid:SYS,name:it.device,x:it.x,y:it.y,designator:it.ref,rotation:0,properties:{Value:it.value}});
    out.components.push({ref:it.ref,r});
  }
  await new Promise(r=>setTimeout(r,1000));
  out.schematics=(await eda.dmt_Schematic.getAllSchematicsInfo()).map(s=>({name:s.name,uuid:s.uuid,pages:s.page.length}));
  out.pages=(await eda.dmt_Schematic.getAllSchematicPagesInfo()).map(p=>({name:p.name,uuid:p.uuid}));
}catch(e){out.errors.push({message:e.message,code:e.code});}
return out;
