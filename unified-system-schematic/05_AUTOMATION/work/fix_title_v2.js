const out={};
try{
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 const page=pages[0].uuid;
 await eda.dmt_EditorControl.openDocument(page);
 await eda.dmt_EditorControl.waitForDocumentReady(page,20000);
 await new Promise(r=>setTimeout(r,500));
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 const keys=['Company','Version','Page Size','Reviewed'];
 for(const a of attrs){
   if(keys.includes(a.key) && a.parentPrimitiveId==='7e37bdff953aa36e'){
     await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{valueVisible:false,keyVisible:false});
     out[a.key]=true;
   }
 }
 out.size=await eda.dmt_Schematic.modifySchematicPageTitleBlock(true,{
   Version:{showTitle:true,showValue:true,value:'REV_D'},
   Company:{showTitle:true,showValue:true,value:'SMART-PLUG-V2'},
   Reviewed:{showTitle:true,showValue:true,value:'NOT REVIEWED'}
 });
 await new Promise(r=>setTimeout(r,800));
}catch(e){out.error=e.message;out.code=e.code;}
return out;
