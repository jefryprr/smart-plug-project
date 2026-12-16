const out={};
try {
  const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const page=pages[0];
  out.before=page.titleBlockData && page.titleBlockData['Page Size'];
  const r=await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
    'Page Size': {showTitle:false, showValue:false, value:'A0'}
  });
  out.modify=r;
  await new Promise(r=>setTimeout(r,1200));
  const after=await eda.dmt_Schematic.getSchematicPageInfo(page.uuid);
  out.after=after && after.titleBlockData && after.titleBlockData['Page Size'];
} catch(e){ out.error=e.message; out.code=e.code; }
return out;
