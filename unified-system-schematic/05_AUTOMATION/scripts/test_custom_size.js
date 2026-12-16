const out={};
try {
  const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const p=pages[0];
  out.before={w:p.titleBlockData.Width.value,h:p.titleBlockData.Height.value,size:p.titleBlockData['Page Size']&&p.titleBlockData['Page Size'].value};
  out.mod=await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
    Width:{showTitle:false,showValue:false,value:4676},
    Height:{showTitle:false,showValue:false,value:2338}
  });
  await new Promise(r=>setTimeout(r,1000));
  const after=await eda.dmt_Schematic.getSchematicPageInfo(p.uuid);
  out.after={w:after.titleBlockData.Width.value,h:after.titleBlockData.Height.value,size:after.titleBlockData['Page Size']&&after.titleBlockData['Page Size'].value};
} catch(e){out.error=e.message;out.code=e.code;}
return out;
