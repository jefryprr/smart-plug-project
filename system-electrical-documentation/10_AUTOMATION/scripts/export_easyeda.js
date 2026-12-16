const root = 'C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/system-electrical-documentation/01_EASYEDA_NATIVE_PROJECT/PROJECT_EXPORT';
const schUuid = '90a30bd9db32d579';
const out = {saved: []};
async function save(label, file, path) {
  if (!file) { out.saved.push({label, ok: false, reason: 'undefined'}); return; }
  const ok = await eda.sys_FileSystem.saveFileToFileSystem(path, file);
  out.saved.push({label, name: file.name, size: file.size, path, ok});
}
try {
  const info = await eda.dmt_Schematic.getSchematicInfo(schUuid);
  const page0 = info.page[0].uuid;
  await eda.dmt_EditorControl.openDocument(page0);
  await eda.dmt_EditorControl.waitForDocumentReady(page0, 20000);
  await new Promise(r => setTimeout(r, 1200));
  const pdf = await eda.sch_ManufactureData.getExportDocumentFile('SP_SYSTEM', 'PDF', {theme: 'Black on White'}, 'All Schematic', {outputMethod: 'Merged sheet'});
  await save('pdf', pdf, root + '/SP_SYSTEM_EASYEDA.pdf');
  const svg = await eda.sch_ManufactureData.getSvgFile('SP_SYSTEM_SVG');
  await save('svg', svg, root + '/SP_SYSTEM_EASYEDA_SVG.zip');
  const png = await eda.sch_ManufactureData.getPngFile('SP_SYSTEM_PNG', {width: 4961});
  await save('png', png, root + '/SP_SYSTEM_EASYEDA_PNG.zip');
} catch (e) {
  out.error = e.message;
  out.code = e.code;
}
return out;
