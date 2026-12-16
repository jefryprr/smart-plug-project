const out={removedComponents:[],deleted:{wires:0,texts:0},errors:[]};
try{
 const projectId=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
 const schematicName='DIRECT_WIRED', pageName='SHEET_1';
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 await eda.dmt_EditorControl.openDocument(pages[0].uuid);
 await eda.dmt_EditorControl.waitForDocumentReady(pages[0].uuid,20000);
 await new Promise(r=>setTimeout(r,800));
 for(const ref of ['J1A','J1B']){
   try{
     const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ref});
     if(r&&r.ok){
       const d=await eda.sch_SourcePrimitiveComponent.remove({projectId,schematicName,pageName,primitiveId:r.value.primitiveId});
       out.removedComponents.push({ref,ok:d.ok,value:d.ok?d.value:null,error:d.ok?null:d.error});
     } else out.errors.push({ref,stage:'get',r});
   }catch(e){out.errors.push({ref,stage:'remove',message:e.message});}
 }
 await new Promise(r=>setTimeout(r,800));
 const wids=await eda.sch_PrimitiveWire.getAllPrimitiveId();
 for(const id of wids){
   try{ const r=await eda.sch_SourcePrimitiveWire.remove({projectId,schematicName,pageName,primitiveId:id}); if(r.ok) out.deleted.wires++; else out.errors.push({stage:'wire',id,r}); }
   catch(e){out.errors.push({stage:'wire',id,message:e.message});}
 }
 const tids=await eda.sch_PrimitiveText.getAllPrimitiveId();
 for(const id of tids){
   try{ const r=await eda.sch_SourcePrimitiveText.remove({projectId,schematicName,pageName,primitiveId:id}); if(r.ok) out.deleted.texts++; else out.errors.push({stage:'text',id,r}); }
   catch(e){out.errors.push({stage:'text',id,message:e.message});}
 }
 await new Promise(r=>setTimeout(r,1200));
 out.remainingWires=(await eda.sch_PrimitiveWire.getAllPrimitiveId()).length;
 out.remainingTexts=(await eda.sch_PrimitiveText.getAllPrimitiveId()).length;
 out.summary={removed:out.removedComponents.length,wires:out.deleted.wires,texts:out.deleted.texts,errors:out.errors.length};
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
