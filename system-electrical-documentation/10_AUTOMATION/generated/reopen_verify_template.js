const PLAN = __PLAN__;
async function main() {
  const proj = await eda.dmt_Project.getCurrentProjectInfo();
  const all = await eda.dmt_Schematic.getAllSchematicsInfo();
  const sch = all[0];
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const page0 = pages[0].uuid;
  await eda.dmt_EditorControl.openDocument(page0);
  await eda.dmt_EditorControl.waitForDocumentReady(page0, 20000);
  await new Promise(r => setTimeout(r, 1500));
  const raw = await eda.sch_Netlist.getNetlist('JLCEDA');
  const nl = JSON.parse(raw);
  const actual = {};
  const comps = {};
  for (const [uid, comp] of Object.entries(nl.components || {})) {
    const ref = comp.props && comp.props.Designator;
    comps[ref] = comp;
    for (const [pin, info] of Object.entries(comp.pinInfoMap || {})) actual[ref + '.' + pin] = info.net || '';
  }
  const expected = [];
  for (const page of PLAN.pages) for (const c of page.components) for (const [pin, net] of Object.entries(c.pins)) expected.push({ref:c.ref,pin:String(pin),net});
  const mismatches = [];
  for (const e of expected) {
    const a = actual[e.ref + '.' + e.pin];
    if (a === undefined) mismatches.push({type:'missing_pin',ref:e.ref,pin:e.pin,expected:e.net});
    else if ((a||'') !== (e.net||'')) mismatches.push({type:'net_mismatch',ref:e.ref,pin:e.pin,expected:e.net,actual:a});
  }
  const expectedRefs = new Set();
  for (const page of PLAN.pages) for (const c of page.components) expectedRefs.add(c.ref);
  const blob = new Blob([raw], {type:'application/json'});
  const saved = await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/system-electrical-documentation/06_SYSTEM_DATA/easyeda_netlist_reopened.json', blob);
  return {
    projectUuid: proj && proj.uuid, projectName: proj && proj.friendlyName,
    schematicName: sch && sch.name, schematicUuid: sch && sch.uuid,
    pageCount: pages.length, pages: pages.map(p=>p.name),
    componentCount: Object.keys(comps).length, expectedComponentCount: expectedRefs.size,
    missing: [...expectedRefs].filter(r=>!comps[r]),
    extra: Object.keys(comps).filter(r=>!expectedRefs.has(r)),
    mismatchCount: mismatches.length, mismatches: mismatches.slice(0,20),
    saved
  };
}
return await main();
