const out = {};
try {
  const name = 'SP-UNIFIED-PAGE-PROBE';
  const uuid = await eda.dmt_Project.createProject(name, name, undefined, undefined, 'page size probe', undefined, 'eprj3');
  out.project = uuid;
  await eda.dmt_Project.openProject(uuid);
  await eda.dmt_Project.waitForReady(uuid, 30000);
  const sch = await eda.dmt_Schematic.createSchematic();
  out.sch = sch;
  await eda.dmt_Project.waitForReady(uuid, 30000);
  const info = await eda.dmt_Schematic.getSchematicInfo(sch);
  const page = info.page[0].uuid;
  out.page = page;
  await eda.dmt_EditorControl.openDocument(page);
  await eda.dmt_EditorControl.waitForDocumentReady(page, 15000);
  await new Promise(r => setTimeout(r, 500));
  for (const size of ['A0', 'A1', 'A2']) {
    try {
      const ok = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {Size: {showTitle: false, showValue: false, value: size}});
      await new Promise(r => setTimeout(r, 400));
      const pi = await eda.dmt_Schematic.getSchematicPageInfo(page);
      out[size] = {ok, width: pi.titleBlockData.Width.value, height: pi.titleBlockData.Height.value, pageSize: pi.titleBlockData['Page Size'].value};
    } catch (e) { out[size] = {error: e.message}; }
  }
  out.schematics = (await eda.dmt_Schematic.getAllSchematicsInfo()).map(s => ({name:s.name,uuid:s.uuid,pages:s.page.length}));
} catch (e) { out.error = e.message; out.code = e.code; }
return out;
