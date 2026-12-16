const out={};
try{
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 const page=pages[0].uuid;
 await eda.dmt_EditorControl.openDocument(page);
 await eda.dmt_EditorControl.waitForDocumentReady(page,20000);
 await new Promise(r=>setTimeout(r,500));
 out.size=await eda.dmt_Schematic.modifySchematicPageTitleBlock(true,{
   Width:{showTitle:true,showValue:true,value:3100},
   Height:{showTitle:true,showValue:true,value:1750},
   'Page Size':{showTitle:true,showValue:true,value:'CUSTOM'},
   Company:{showTitle:true,showValue:true,value:'SMART-PLUG-V2'},
   Version:{showTitle:true,showValue:true,value:'REV_D / DIRECT-V2'},
   Reviewed:{showTitle:true,showValue:true,value:'NOT REVIEWED'}
 });
 await new Promise(r=>setTimeout(r,800));
 const pi=await eda.dmt_Schematic.getSchematicPageInfo(page);
 out.after={pageSize:pi.titleBlockData['Page Size'].value,width:pi.titleBlockData.Width.value,height:pi.titleBlockData.Height.value,version:pi.titleBlockData.Version.value,company:pi.titleBlockData.Company.value};
}catch(e){out.error=e.message;out.code=e.code;}
return out;
