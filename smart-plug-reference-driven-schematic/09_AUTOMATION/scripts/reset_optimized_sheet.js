const out = {};
try {
  const schematics = await eda.dmt_Schematic.getAllSchematicsInfo();
  for (const s of schematics) {
    out.deleted = out.deleted || [];
    out.deleted.push({name:s.name, ok: await eda.dmt_Schematic.deleteSchematic(s.uuid)});
  }
  const sch = await eda.dmt_Schematic.createSchematic();
  await new Promise(r => setTimeout(r, 800));
  const info = await eda.dmt_Schematic.getSchematicInfo(sch);
  const page = info.page[0].uuid;
  await eda.dmt_EditorControl.openDocument(page);
  await eda.dmt_EditorControl.waitForDocumentReady(page, 20000);
  await new Promise(r => setTimeout(r, 500));
  out.renameSch = await eda.dmt_Schematic.modifySchematicName(sch, 'UNIFIED_OPT');
  out.renamePage = await eda.dmt_Schematic.modifySchematicPageName(page, 'SHEET_1');
  out.size = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
    Size: {showTitle:false, showValue:false, value:'A0'},
    Width: {showTitle:false, showValue:false, value:4676},
    Height: {showTitle:false, showValue:false, value:1900},
    'Page Size': {showTitle:false, showValue:false, value:'CUSTOM 4676 x 1900'},
    Company: {showTitle:true, showValue:true, value:'SMART-PLUG-V2'},
    Version: {showTitle:true, showValue:true, value:'REV_D_CORE_ONLY / DOC-A / OPTIMIZED'},
    Reviewed: {showTitle:true, showValue:true, value:'NOT REVIEWED'}
  });
  await new Promise(r => setTimeout(r, 800));
  out.schematics = (await eda.dmt_Schematic.getAllSchematicsInfo()).map(s=>({name:s.name,uuid:s.uuid,pages:s.page.length}));
  out.pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()).map(p=>({name:p.name,uuid:p.uuid}));
  const pi = await eda.dmt_Schematic.getSchematicPageInfo(page);
  out.width = pi.titleBlockData.Width.value;
  out.height = pi.titleBlockData.Height.value;
  out.page = page;
} catch(e) { out.error=e.message; out.code=e.code; }
return out;
