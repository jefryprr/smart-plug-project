const projectId='47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const oldIds=['bd3f06308b6f6294','e090040f3e24b56b','f834d4d73e9d3b44','26813b60e25a7ea7','cb8d5d1cca354721','f58bb9ef9b95003c','289673084f0fc230','bfab00200603d7db','38e05ad40da2b2f5','baf0cbd510146b3c','f1f46477952803bb'];
const removed=[];
for (const id of oldIds) {
  try { const r=await eda.sch_SourcePrimitiveRectangle.remove({projectId,schematicName,pageName,primitiveId:id}); removed.push({id,ok:r&&r.ok}); }
  catch(e){ removed.push({id,error:e.message}); }
}
const zones = [
  {id:'Z01', x:90, y:2920, w:480, h:210},
  {id:'Z02', x:600, y:2740, w:1450, h:390},
  {id:'Z03', x:2070, y:2740, w:2000, h:390},
  {id:'Z04', x:90, y:2120, w:1000, h:220},
  {id:'Z05', x:90, y:1700, w:1900, h:420},
  {id:'Z06', x:3880, y:2200, w:720, h:450},
  {id:'Z07', x:3380, y:2400, w:480, h:240},
  {id:'Z08', x:90, y:1100, w:1400, h:250},
  {id:'Z09', x:1580, y:1080, w:900, h:260},
  {id:'Z10', x:90, y:720, w:2100, h:240},
  {id:'Z11', x:2300, y:300, w:2300, h:600}
];
const created=[];
for (const z of zones) {
  try {
    const r=await eda.sch_PrimitiveRectangle.create(z.x, z.y+z.h, z.w, z.h, 0, 0, '#808080', 'none', 2, 1, 'None');
    created.push({id:z.id, ok:!!r, primitiveId:r&&r.getState_PrimitiveId?r.getState_PrimitiveId():null});
  } catch(e){ created.push({id:z.id,error:e.message}); }
}
return {removed, created};
