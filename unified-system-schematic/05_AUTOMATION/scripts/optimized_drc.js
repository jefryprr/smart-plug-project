async function main() {
  const out = {};
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const page = pages[0].uuid;
  await eda.dmt_EditorControl.openDocument(page);
  await eda.dmt_EditorControl.waitForDocumentReady(page, 20000);
  await new Promise(r => setTimeout(r, 1000));
  const v = await eda.sch_Drc.check(true, false, true);
  const arr = Array.isArray(v) ? v : [v];
  const counts = {};
  for (const item of arr) {
    const k = (item && (item.type || item.code || item.rule)) || 'unknown';
    counts[k] = (counts[k] || 0) + 1;
  }
  const blob = new Blob([JSON.stringify(arr, null, 2)], {type:'application/json'});
  const saved = await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/unified-system-schematic/04_VALIDATION/ERC_REPORT/easyeda_optimized_drc.json', blob);
  out.count = arr.length; out.counts = counts; out.saved = saved;
  return out;
}
return await main();
