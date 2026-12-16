const out = {};
try {
  const name = 'SMART-PLUG-UNIFIED-SINGLE-SHEET';
  const uuid = await eda.dmt_Project.createProject(name, name, undefined, undefined, 'Unified single-sheet end-to-end electrical schematic', undefined, 'eprj3');
  out.project = uuid;
  await eda.dmt_Project.openProject(uuid);
  await eda.dmt_Project.waitForReady(uuid, 30000);
  const sch = await eda.dmt_Schematic.createSchematic();
  out.sch = sch;
  await eda.dmt_Project.waitForReady(uuid, 30000);
  let info = await eda.dmt_Schematic.getSchematicInfo(sch);
  const page = info.page[0].uuid;
  out.page = page;
  await eda.dmt_EditorControl.openDocument(page);
  await eda.dmt_EditorControl.waitForDocumentReady(page, 15000);
  await new Promise(r => setTimeout(r, 500));
  out.renameSch = await eda.dmt_Schematic.modifySchematicName(sch, 'UNIFIED');
  out.renamePage = await eda.dmt_Schematic.modifySchematicPageName(page, 'SHEET_1');
  out.size = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
    Size: {showTitle: false, showValue: false, value: 'A0'},
    Company: {showTitle: true, showValue: true, value: 'SMART-PLUG-V2'},
    Version: {showTitle: true, showValue: true, value: 'REV_D_CORE_ONLY / DOC-A'},
    Reviewed: {showTitle: true, showValue: true, value: 'NOT REVIEWED'}
  });
  // delete any other schematics
  const all = await eda.dmt_Schematic.getAllSchematicsInfo();
  out.deleted = [];
  for (const s of all) if (s.uuid !== sch) out.deleted.push({name:s.name, ok: await eda.dmt_Schematic.deleteSchematic(s.uuid)});
  await eda.dmt_Project.waitForReady(uuid, 30000);
  out.schematics = (await eda.dmt_Schematic.getAllSchematicsInfo()).map(s=>({name:s.name,uuid:s.uuid,pages:s.page.length}));
  out.pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()).map(p=>({name:p.name,uuid:p.uuid}));
  const pi = await eda.dmt_Schematic.getSchematicPageInfo(page);
  out.width = pi.titleBlockData.Width.value;
  out.height = pi.titleBlockData.Height.value;
} catch (e) { out.error = e.message; out.code = e.code; }
return out;
