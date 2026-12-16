"""Generate the optimized A1 EasyEDA build script (native stubs 55 units)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PLAN = ROOT / "unified-system-schematic/05_AUTOMATION/generated/optimized_plan.json"
OUT = ROOT / "unified-system-schematic/05_AUTOMATION/generated"
plan = json.loads(PLAN.read_text(encoding="utf-8"))

js = r'''
const PLAN = __PLAN__;
const SYS = '0819f05c4eef4c71ace90d822a990e87';
const STUB = 55;
const projectId = PLAN.projectId;
const schematicName = PLAN.schematicName;
const pageName = PLAN.pages[0].name;
const out = {components: [], errors: [], counts: {texts: 0, wires: 0, labels: 0, flags: 0, direct: 0}};

for (const t of PLAN.pages[0].texts) {
  if (!t[2]) continue;
  try {
    const r = await eda.sch_SourcePrimitiveText.add({projectId, schematicName, pageName, text: t[2], x: t[0], y: t[1]});
    if (!r || !r.ok) out.errors.push({scope:'text', message: JSON.stringify(r)}); else out.counts.texts++;
  } catch(e) { out.errors.push({scope:'text', message:e.message}); }
}

const geo = {};
for (const c of PLAN.pages[0].components) {
  const rec = {ref:c.ref, placed:false, pins:[], errors:[]};
  try {
    const placed = await eda.sch_SourcePrimitiveComponent.add({
      projectId, schematicName, pageName, libraryUuid: SYS, name: c.device,
      x: c.x, y: c.y, designator: c.ref, rotation: c.rot || 0,
      properties: {
        Value: c.value, Description: c.desc, 'Original Reference': c.orig,
        'Board': c.board, 'Verification Status': c.status, 'Engineering Note': c.note
      }
    });
    if (!placed || !placed.ok) { rec.errors.push(placed); out.errors.push({scope:'place '+c.ref, message:JSON.stringify(placed)}); out.components.push(rec); continue; }
    rec.primitiveId = placed.value.primitiveId; rec.placed = true;
    const g = await eda.sch_SourcePin.getGeometry({projectId, schematicName, pageName, primitiveId: placed.value.primitiveId});
    if (!g || !g.ok) { rec.errors.push(g); out.errors.push({scope:'geom '+c.ref, message:JSON.stringify(g)}); out.components.push(rec); continue; }
    geo[c.ref] = {};
    const pins = g.value;
    for (const p of pins) {
      geo[c.ref][p.pinNumber] = {x:p.x, y:p.y, side:p.side, name:p.pinName};
      const net = c.pins[p.pinNumber];
      rec.pins.push({number:p.pinNumber, name:p.pinName, side:p.side, net:net||''});
      if (!net) continue;
      let ex=p.x, ey=p.y, lx=p.x, ly=p.y, rot=0;
      if (p.side === 'left') { ex=p.x-STUB; lx=ex; ly=p.y; rot=180; }
      else if (p.side === 'right') { ex=p.x+STUB; lx=ex; ly=p.y; rot=0; }
      else if (p.side === 'top') { ey=p.y+STUB; lx=p.x; ly=ey; rot=270; }
      else if (p.side === 'bottom') { ey=p.y-STUB; lx=p.x; ly=ey; rot=90; }
      else continue;
      try {
        const w = await eda.sch_SourcePrimitiveWire.add({projectId, schematicName, pageName, line:[[p.x,p.y],[ex,ey]]});
        if (!w || !w.ok) { out.errors.push({scope:'wire '+c.ref+'.'+p.pinNumber, message:JSON.stringify(w)}); continue; }
        out.counts.wires++;
        const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({projectId, schematicName, pageName, net, x:lx, y:ly, rotation:rot});
        if (l && l.ok) out.counts.labels++; else out.errors.push({scope:'label '+c.ref+'.'+p.pinNumber, message:JSON.stringify(l)});
      } catch(e) { out.errors.push({scope:'connect '+c.ref+'.'+p.pinNumber, message:e.message}); }
    }
  } catch(e) { rec.errors.push({message:e.message}); out.errors.push({scope:c.ref, message:e.message}); }
  out.components.push(rec);
}
return out;
'''
js = js.replace("__PLAN__", json.dumps(plan, ensure_ascii=False))
(OUT / "build_optimized_native.js").write_text(js, encoding="utf-8")
print("wrote", OUT / "build_optimized_native.js", len(js))
