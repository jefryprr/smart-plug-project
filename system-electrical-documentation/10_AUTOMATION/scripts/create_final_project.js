const PAGES = [
  ['S00_MASTER', 'A3'],
  ['S01_AC_INPUT_PROTECTION', 'A3'],
  ['S02_PSU_BOARD', 'A3'],
  ['S03_DC_DISTRIBUTION', 'A4'],
  ['S04_CARRIER_POWER', 'A4'],
  ['S05_ESP32_MAPPING', 'A3'],
  ['S06_PZEM_MEASUREMENT', 'A3'],
  ['S07_UART_LEVEL_INTERFACE', 'A4'],
  ['S08_RELAY_DRIVER', 'A3'],
  ['S09_OUTPUT_SWITCHING', 'A4'],
  ['S10_BUTTON_UI', 'A4'],
  ['S11_EXTERNAL_MODULES', 'A4'],
  ['S12_INTERBOARD_CONNECTIVITY', 'A3'],
  ['S13_CONNECTOR_PINOUT', 'A3'],
  ['S14_CABLE_HARNESS', 'A3'],
  ['S15_TEST_POINTS', 'A4'],
  ['S16_UNRESOLVED_INTERFACES', 'A4'],
  ['S17_PROPOSED_EXTENSIONS', 'A4']
];
const out = {pages: []};
try {
  const name = 'SMARTPLUG-V2-SYSTEM-EE-R5';
  const projectId = await eda.dmt_Project.createProject(name, name, undefined, undefined, 'SMART-PLUG-V2 complete system electrical schematic, reconstructed from PCB/firmware/harness evidence', undefined, 'eprj3');
  out.projectId = projectId;
  out.opened = await eda.dmt_Project.openProject(projectId);
  out.ready = await eda.dmt_Project.waitForReady(projectId, 30000);
  const sch = await eda.dmt_Schematic.createSchematic();
  out.schematicUuid = sch;
  await eda.dmt_Project.waitForReady(projectId, 30000);
  let info = await eda.dmt_Schematic.getSchematicInfo(sch);
  const page0 = info.page[0].uuid;
  await eda.dmt_EditorControl.openDocument(page0);
  await eda.dmt_EditorControl.waitForDocumentReady(page0, 15000);
  await new Promise(r => setTimeout(r, 800));
  out.renamedSchematic = await eda.dmt_Schematic.modifySchematicName(sch, 'SP_SYSTEM');
  out.renamedPage0 = await eda.dmt_Schematic.modifySchematicPageName(page0, PAGES[0][0]);
  out.pages.push({name: PAGES[0][0], uuid: page0, size: PAGES[0][1]});
  for (let i = 1; i < PAGES.length; i++) {
    const p = await eda.dmt_Schematic.createSchematicPage(sch);
    await eda.dmt_Project.waitForReady(projectId, 30000);
    await eda.dmt_EditorControl.openDocument(p);
    await eda.dmt_EditorControl.waitForDocumentReady(p, 15000);
    await new Promise(r => setTimeout(r, 500));
    const ok = await eda.dmt_Schematic.modifySchematicPageName(p, PAGES[i][0]);
    out.pages.push({name: PAGES[i][0], uuid: p, size: PAGES[i][1], renamed: ok});
  }
  // delete any other schematics (auto-created defaults)
  const all = await eda.dmt_Schematic.getAllSchematicsInfo();
  out.deleted = [];
  for (const s of all) {
    if (s.uuid !== sch) {
      out.deleted.push({uuid: s.uuid, name: s.name, ok: await eda.dmt_Schematic.deleteSchematic(s.uuid)});
    }
  }
  await eda.dmt_Project.waitForReady(projectId, 30000);
  // set title blocks and page sizes
  out.titleBlocks = [];
  for (const p of out.pages) {
    try {
      await eda.dmt_EditorControl.openDocument(p.uuid);
      await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 15000);
      await new Promise(r => setTimeout(r, 350));
      const ok = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
        Size: {showTitle: false, showValue: false, value: p.size},
        Company: {showTitle: true, showValue: true, value: 'SMART-PLUG-V2'},
        Version: {showTitle: true, showValue: true, value: 'REV_D_CORE_ONLY / DOC-A'},
        Reviewed: {showTitle: true, showValue: true, value: 'NOT REVIEWED'}
      });
      out.titleBlocks.push({name: p.name, ok});
    } catch (e) {
      out.titleBlocks.push({name: p.name, error: e.message});
    }
  }
  out.finalInfo = await eda.dmt_Schematic.getAllSchematicPagesInfo();
} catch (e) {
  out.error = e.message;
  out.code = e.code;
}
return out;
