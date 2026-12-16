const projectId='47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const boxes = [
  {id:'Z12', x:2300, y:980, w:2300, h:450, label:'Z12 - UNRESOLVED CONNECTION / ENGINEERING ISSUE REGISTER'},
  {id:'Z13', x:2300, y:1940, w:2300, h:260, label:'Z13 - LEGEND / DRAWING CONVENTIONS'}
];
const out={rects:[],texts:[]};
for (const b of boxes) {
  try {
    const r=await eda.sch_PrimitiveRectangle.create(b.x, b.y+b.h, b.w, b.h, 0, 0, '#808080', 'none', 2, 1, 'None');
    out.rects.push({id:b.id, ok:!!r});
    const t=await eda.sch_SourcePrimitiveText.add({projectId,schematicName,pageName,text:b.label,x:b.x+15,y:b.y+b.h-25});
    out.texts.push({id:b.id, ok:!!(t&&t.ok)});
  } catch(e){ out.rects.push({id:b.id,error:e.message}); }
}
return out;
