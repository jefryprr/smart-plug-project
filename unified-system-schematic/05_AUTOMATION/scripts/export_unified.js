const root = 'C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/unified-system-schematic/02_EASYEDA_NATIVE/EXPORT';
const out = {saved: []};
async function save(label, file, path) {
  if (!file) { out.saved.push({label, ok:false, reason:'undefined'}); return; }
  const ok = await eda.sys_FileSystem.saveFileToFileSystem(path, file);
  out.saved.push({label, name:file.name, size:file.size, path, ok});
}
try {
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const page = pages[0].uuid;
  await eda.dmt_EditorControl.openDocument(page);
  await eda.dmt_EditorControl.waitForDocumentReady(page, 20000);
  await new Promise(r => setTimeout(r, 1200));
  const pdf = await eda.sch_ManufactureData.getExportDocumentFile('SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC', 'PDF', {theme:'Black on White'}, 'Current Schematic Page');
  await save('pdf', pdf, root + '/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.pdf');
  const svg = await eda.sch_ManufactureData.getSvgFile('SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC');
  await save('svg', svg, root + '/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.svg');
  const png = await eda.sch_ManufactureData.getPngFile('SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC', {width:14043});
  await save('png', png, root + '/SMART_PLUG_UNIFIED_SYSTEM_SCHEMATIC.png');
} catch(e) { out.error=e.message; out.code=e.code; }
return out;
