const out = {};
try {
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const page = pages[0].uuid;
  out.page = page;
  await eda.dmt_EditorControl.openDocument(page);
  await eda.dmt_EditorControl.waitForDocumentReady(page, 15000);
  await new Promise(r => setTimeout(r, 800));
  out.set = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {Size:{showTitle:false,showValue:false,value:'A0'}});
  await new Promise(r => setTimeout(r, 1500));
  const pi = await eda.dmt_Schematic.getSchematicPageInfo(page);
  out.w = pi.titleBlockData.Width.value; out.h = pi.titleBlockData.Height.value;
  out.schematics = (await eda.dmt_Schematic.getAllSchematicsInfo()).map(s=>({name:s.name,uuid:s.uuid,pages:s.page.length}));
} catch(e) { out.error=e.message; out.code=e.code; }
return out;
