const projectId = '034ed67f0ceb6c5bc413c67fef108cb4c4bbe01982abea7ce3085eca3ceef388';
const schematicName = 'Schematic1';
const pageName = 'S15_TEST_POINTS';
const out = {};
try {
  const got = await eda.sch_SourcePrimitiveComponent.get({projectId, schematicName, pageName, designator: 'TP1'});
  if (!got || !got.ok) throw new Error('TP1 not found: ' + JSON.stringify(got));
  const id = got.value.primitiveId;
  out.id = id;
  out.original = got.value.properties['Engineering Note'];
  out.update1 = await eda.sch_SourcePrimitiveComponent.update({projectId, schematicName, pageName, primitiveId: id, properties: {'Engineering Note': 'EDITABILITY TEST 2026-12-06'}});
  await new Promise(r => setTimeout(r, 500));
  const g2 = await eda.sch_SourcePrimitiveComponent.get({projectId, schematicName, pageName, primitiveId: id});
  out.readback = g2 && g2.ok ? g2.value.properties['Engineering Note'] : null;
  out.update2 = await eda.sch_SourcePrimitiveComponent.update({projectId, schematicName, pageName, primitiveId: id, properties: {'Engineering Note': out.original || ''}});
  await new Promise(r => setTimeout(r, 500));
  const g3 = await eda.sch_SourcePrimitiveComponent.get({projectId, schematicName, pageName, primitiveId: id});
  out.reverted = g3 && g3.ok ? g3.value.properties['Engineering Note'] : null;
  out.pinCount = g3 && g3.ok ? g3.value.pins.length : null;
  out.pinNames = g3 && g3.ok ? g3.value.pins.map(p => p.pinName) : null;
  out.pass = out.update1.ok && out.readback === 'EDITABILITY TEST 2026-12-06' && out.update2.ok && out.reverted === (out.original || '');
} catch (e) {
  out.error = e.message;
  out.code = e.code;
}
return out;
