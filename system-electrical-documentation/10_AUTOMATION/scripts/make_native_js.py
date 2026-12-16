import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "generated"
plan = json.loads((OUT / "build_plan.json").read_text(encoding="utf-8"))

js = r'''
const PLAN = __PLAN__;
const SYS = '0819f05c4eef4c71ace90d822a990e87';
const projectId = PLAN.projectId;
const schematicName = PLAN.schematicName;
const out = {components: [], errors: [], counts: {texts: 0, rects: 0, wires: 0, labels: 0, flags: 0}};

function err(scope, e) {
  out.errors.push({scope, message: e && e.message ? e.message : String(e), code: e && e.code});
}

for (const page of PLAN.pages) {
  for (const t of page.texts) {
    if (!t[2]) continue;
    try {
      const r = await eda.sch_SourcePrimitiveText.add({projectId, schematicName, pageName: page.name, text: t[2], x: t[0], y: t[1]});
      if (!r || !r.ok) out.errors.push({scope: 'text ' + page.name + ' ' + t[2].slice(0, 30), message: JSON.stringify(r)});
      else out.counts.texts++;
    } catch (e) { err('text ' + page.name, e); }
  }
  for (const rct of page.rects) {
    try {
      const r = await eda.sch_SourcePrimitiveRectangle.add({projectId, schematicName, pageName: page.name, x: rct[0], y: rct[1], width: rct[2], height: rct[3]});
      if (!r || !r.ok) out.errors.push({scope: 'rect ' + page.name, message: JSON.stringify(r)});
      else out.counts.rects++;
    } catch (e) { err('rect ' + page.name, e); }
  }
  for (const c of page.components) {
    const rec = {ref: c.ref, orig: c.orig, page: page.name, placed: false, pins: [], nc: c.nc, errors: []};
    try {
      const placed = await eda.sch_SourcePrimitiveComponent.add({
        projectId, schematicName, pageName: page.name, libraryUuid: SYS, name: c.device,
        x: c.x, y: c.y, designator: c.ref, rotation: c.rot || 0,
        properties: {
          Value: c.value,
          Description: c.desc,
          'Original Reference': c.orig,
          'Board': c.board,
          'Verification Status': c.status,
          'Engineering Note': c.note
        }
      });
      if (!placed || !placed.ok) {
        rec.errors.push({stage: 'place', result: placed});
        out.errors.push({scope: 'place ' + c.ref, message: JSON.stringify(placed)});
        out.components.push(rec);
        continue;
      }
      rec.primitiveId = placed.value.primitiveId;
      rec.placed = true;
      const geom = await eda.sch_SourcePin.getGeometry({projectId, schematicName, pageName: page.name, primitiveId: placed.value.primitiveId});
      if (!geom || !geom.ok) {
        rec.errors.push({stage: 'geometry', result: geom});
        out.errors.push({scope: 'geometry ' + c.ref, message: JSON.stringify(geom)});
        out.components.push(rec);
        continue;
      }
      const pins = geom.value;
      const body = pins.length ? pins[0].bodyBBox : null;
      const sideIndex = {left: 0, right: 0, top: 0, bottom: 0};
      for (const p of pins) {
        const net = c.pins[p.pinNumber];
        const pr = {number: p.pinNumber, name: p.pinName, side: p.side, net: net || ''};
        rec.pins.push(pr);
        if (!net) continue;
        const idx = sideIndex[p.side] || 0;
        sideIndex[p.side] = idx + 1;
        const stagger = 60;
        let ex = p.x, ey = p.y, lx = p.x, ly = p.y, rot = 0, frot = 0;
        if (p.side === 'left') { ex = p.x - 20 - stagger; lx = ex; ly = p.y; rot = 180; frot = 180; }
        else if (p.side === 'right') { ex = p.x + 20 + stagger; lx = ex; ly = p.y; rot = 0; frot = 0; }
        else if (p.side === 'top') { ey = p.y + 20 + stagger; lx = p.x; ly = ey; rot = 270; frot = 0; }
        else if (p.side === 'bottom') { ey = p.y - 20 - stagger; lx = p.x; ly = ey; rot = 90; frot = 180; }
        else { continue; }
        try {
          const w = await eda.sch_SourcePrimitiveWire.add({projectId, schematicName, pageName: page.name, line: [[p.x, p.y], [ex, ey]]});
          if (!w || !w.ok) { pr.wireError = w; out.errors.push({scope: 'wire ' + c.ref + '.' + p.pinNumber, message: JSON.stringify(w)}); continue; }
          out.counts.wires++;
          let lr;
          if (net === 'GND' || net === '+5V' || net === '+3V3') {
            lr = await eda.sch_SourcePrimitiveComponent.addNetFlag({projectId, schematicName, pageName: page.name, type: net === 'GND' ? 'Ground' : 'Power', net, x: ex, y: ey, rotation: frot});
            if (lr && lr.ok) out.counts.flags++; else { pr.flagError = lr; out.errors.push({scope: 'flag ' + c.ref + '.' + p.pinNumber, message: JSON.stringify(lr)}); }
          } else {
            lr = await eda.sch_SourcePrimitiveAttribute.addNetLabel({projectId, schematicName, pageName: page.name, net, x: lx, y: ly, rotation: rot});
            if (lr && lr.ok) out.counts.labels++; else { pr.labelError = lr; out.errors.push({scope: 'label ' + c.ref + '.' + p.pinNumber, message: JSON.stringify(lr)}); }
          }
        } catch (e) { pr.error = e.message; out.errors.push({scope: 'connect ' + c.ref + '.' + p.pinNumber, message: e.message}); }
      }
      if (body) {
        const tx = body.minX;
        const ty = body.maxY + 18;
        try {
          await eda.sch_SourcePrimitiveText.add({projectId, schematicName, pageName: page.name, text: c.orig + ' | ' + c.status, x: tx, y: ty});
          out.counts.texts++;
          if (c.nc && c.nc.length) {
            const ncText = c.nc.length > 8 ? ('NC pins: see S13 (' + c.nc.length + ')') : ('NC: ' + c.nc.join(','));
            await eda.sch_SourcePrimitiveText.add({projectId, schematicName, pageName: page.name, text: ncText, x: tx, y: ty + 22});
            out.counts.texts++;
          }
        } catch (e) { out.errors.push({scope: 'note ' + c.ref, message: e.message}); }
      }
    } catch (e) {
      rec.errors.push({stage: 'exception', message: e.message, code: e.code});
      out.errors.push({scope: c.ref, message: e.message, code: e.code});
    }
    out.components.push(rec);
  }
}
return out;
'''

js = js.replace("__PLAN__", json.dumps(plan, ensure_ascii=False))
(OUT / "build_native.js").write_text(js, encoding="utf-8")
print("wrote", OUT / "build_native.js", len(js), "chars")
