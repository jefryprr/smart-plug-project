const out={};
try{
  const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const p=pages[0];
  out.before=p.titleBlockData['Page Size']&&p.titleBlockData['Page Size'].value;
  out.mod=await eda.dmt_Schematic.modifySchematicPageTitleBlock(true,{
    'Page Size':{showTitle:false,showValue:false,value:'CUSTOM'}
  });
  await new Promise(r=>setTimeout(r,800));
  const a=await eda.dmt_Schematic.getSchematicPageInfo(p.uuid);
  out.after=a.titleBlockData['Page Size']&&a.titleBlockData['Page Size'].value;
  out.w=a.titleBlockData.Width.value;out.h=a.titleBlockData.Height.value;
}catch(e){out.error=e.message;out.code=e.code;}
return out;
