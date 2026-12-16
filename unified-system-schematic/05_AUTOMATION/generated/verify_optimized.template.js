const PLAN = __PLAN__;
async function main() {
  const out = {};
  const proj = await eda.dmt_Project.getCurrentProjectInfo();
  const schematics = await eda.dmt_Schematic.getAllSchematicsInfo();
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  out.project = proj && {uuid:proj.uuid, name:proj.friendlyName};
  out.schematicCount = schematics.length;
  out.schematics = schematics.map(s=>({name:s.name, uuid:s.uuid, pages:s.page.length}));
  out.pageCount = pages.length;
  out.pages = pages.map(p=>({name:p.name, uuid:p.uuid}));
  const page0 = pages[0].uuid;
  await eda.dmt_EditorControl.openDocument(page0);
  await eda.dmt_EditorControl.waitForDocumentReady(page0, 20000);
  await new Promise(r => setTimeout(r, 1200));
  const raw = await eda.sch_Netlist.getNetlist('JLCEDA');
  const nl = JSON.parse(raw);
  const comps = nl.components || {};
  const actual = {};
  for (const [uid, comp] of Object.entries(comps)) {
    const ref = comp.props && comp.props.Designator;
    for (const [pin, info] of Object.entries(comp.pinInfoMap || {})) actual[ref + '.' + pin] = info.net || '';
  }
  const expected = [];
  for (const c of PLAN.pages[0].components) for (const [pin, net] of Object.entries(c.pins)) expected.push({ref:c.ref, pin:String(pin), net});
  const mismatches = [];
  for (const e of expected) {
    const a = actual[e.ref + '.' + e.pin];
    if (a === undefined) mismatches.push({type:'missing_pin', ref:e.ref, pin:e.pin, expected:e.net});
    else if ((a||'') !== (e.net||'')) mismatches.push({type:'net_mismatch', ref:e.ref, pin:e.pin, expected:e.net, actual:a});
  }
  const expectedRefs = new Set(PLAN.pages[0].components.map(c=>c.ref));
  const missing = [...expectedRefs].filter(r=>!comps[r] && !Object.values(comps).some(c=>c.props && c.props.Designator===r));
  const extra = Object.values(comps).map(c=>c.props && c.props.Designator).filter(r=>r && !expectedRefs.has(r));
  const nets = {};
  for (const [key, net] of Object.entries(actual)) { if (!net) continue; (nets[net] = nets[net] || []).push(key); }
  const blob = new Blob([raw], {type:'application/json'});
  const saved = await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/unified-system-schematic/03_CONNECTIVITY_DATA/easyeda_optimized_netlist.json', blob);
  return {
    ...out, saved,
    componentCount: Object.keys(comps).length, expectedComponentCount: expectedRefs.size,
    missing, extra, expectedPinCount: expected.length, actualPinCount: Object.keys(actual).length,
    mismatchCount: mismatches.length, mismatches: mismatches.slice(0,40),
    netCount: Object.keys(nets).length, nets
  };
}
return await main();
