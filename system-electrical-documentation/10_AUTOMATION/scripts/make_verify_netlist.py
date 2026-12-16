import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "generated"
plan = json.loads((OUT / "build_plan.json").read_text(encoding="utf-8"))

js = r'''
const PLAN = __PLAN__;
const projectId = PLAN.projectId;
const schematicName = PLAN.schematicName;
const schUuid = '90a30bd9db32d579';
  const info = await eda.dmt_Schematic.getSchematicInfo(schUuid);
  const page0 = info.page[0].uuid;
async function main() {
  await eda.dmt_EditorControl.openDocument(page0);
  await eda.dmt_EditorControl.waitForDocumentReady(page0, 20000);
  await new Promise(r => setTimeout(r, 1500));
  const raw = await eda.sch_Netlist.getNetlist('JLCEDA');
  const nl = JSON.parse(raw);
  const actual = {};
  const comps = {};
  for (const [uid, comp] of Object.entries(nl.components || {})) {
    const ref = comp.props && comp.props.Designator;
    comps[ref] = {uid, value: comp.props && comp.props.Value, props: comp.props};
    for (const [pin, info] of Object.entries(comp.pinInfoMap || {})) {
      actual[ref + '.' + pin] = info.net || '';
    }
  }
  const expected = [];
  for (const page of PLAN.pages) for (const c of page.components) for (const [pin, net] of Object.entries(c.pins)) {
    expected.push({ref: c.ref, pin: String(pin), net});
  }
  const mismatches = [];
  for (const e of expected) {
    const a = actual[e.ref + '.' + e.pin];
    if (a === undefined) mismatches.push({type: 'missing_pin', ref: e.ref, pin: e.pin, expected: e.net});
    else if ((a || '') !== (e.net || '')) mismatches.push({type: 'net_mismatch', ref: e.ref, pin: e.pin, expected: e.net, actual: a});
  }
  const expectedRefs = new Set();
  for (const page of PLAN.pages) for (const c of page.components) expectedRefs.add(c.ref);
  const missingComponents = [...expectedRefs].filter(r => !comps[r]);
  const extraComponents = Object.keys(comps).filter(r => !expectedRefs.has(r));
  // Build net -> endpoints
  const nets = {};
  for (const [key, net] of Object.entries(actual)) {
    if (!net) continue;
    if (!nets[net]) nets[net] = [];
    nets[net].push(key);
  }
  const blob = new Blob([raw], {type: 'application/json'});
  const saved = await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/system-electrical-documentation/06_SYSTEM_DATA/easyeda_netlist.json', blob);
  return {
    saved,
    componentCount: Object.keys(comps).length,
    expectedComponentCount: expectedRefs.size,
    missingComponents, extraComponents,
    expectedPinCount: expected.length,
    actualPinCount: Object.keys(actual).length,
    mismatchCount: mismatches.length,
    mismatches: mismatches.slice(0, 80),
    netCount: Object.keys(nets).length,
    nets: nets
  };
}
return await main();
'''
js = js.replace("__PLAN__", json.dumps(plan, ensure_ascii=False))
(OUT / "verify_netlist.js").write_text(js, encoding="utf-8")
print("wrote", OUT / "verify_netlist.js")
