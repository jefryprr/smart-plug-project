const out={};
try{
 const page=(await eda.dmt_Schematic.getAllSchematicPagesInfo())[0].uuid;
 out.r1=await eda.dmt_Schematic.modifySchematicPageTitleBlock(true,{
   'Page Size':{showTitle:true,showValue:true,value:'CUSTOM'},
   Width:{showTitle:true,showValue:true,value:3200},
   Height:{showTitle:true,showValue:true,value:1900}
 });
 await new Promise(r=>setTimeout(r,1200));
 let pi=await eda.dmt_Schematic.getSchematicPageInfo(page);
 out.after1={pageSize:pi.titleBlockData['Page Size'].value,width:pi.titleBlockData.Width.value,height:pi.titleBlockData.Height.value};
 out.r2=await eda.dmt_Schematic.modifySchematicPageTitleBlock(true,{
   Size:{showTitle:true,showValue:true,value:'CUSTOM'},
   Width:{showTitle:true,showValue:true,value:3200},
   Height:{showTitle:true,showValue:true,value:1900}
 });
 await new Promise(r=>setTimeout(r,1200));
 pi=await eda.dmt_Schematic.getSchematicPageInfo(page);
 out.after2={pageSize:pi.titleBlockData['Page Size'].value,width:pi.titleBlockData.Width.value,height:pi.titleBlockData.Height.value};
}catch(e){out.error=e.message;out.code=e.code;out.details=e.details;}
return out;
