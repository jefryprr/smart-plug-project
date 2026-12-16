async function main() {
  const out = {};
  const proj = await eda.dmt_Project.getCurrentProjectInfo();
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const page0 = pages[0].uuid;
  await eda.dmt_EditorControl.openDocument(page0);
  await eda.dmt_EditorControl.waitForDocumentReady(page0, 20000);
  await new Promise(r => setTimeout(r, 1000));
  const v = await eda.sch_Drc.check(true, false, true);
  const arr = Array.isArray(v) ? v : [v];
  const counts = {};
  for (const item of arr) {
    const k = (item && (item.type || item.code || item.rule)) || 'unknown';
    counts[k] = (counts[k] || 0) + 1;
  }
  const blob = new Blob([JSON.stringify(arr, null, 2)], {type:'application/json'});
  const saved = await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/system-electrical-documentation/09_VALIDATION/ERC_REPORT/easyeda_drc.json', blob);
  out.project = proj && proj.uuid;
  out.pageCount = pages.length;
  out.count = arr.length;
  out.counts = counts;
  out.saved = saved;
  out.sample = arr.slice(0, 5);
  return out;
}
return await main();
