const projectId='9dd395a8809d08d22a87488d1eaa7cd3ef5232d8c8152090415c9fe9bbe9ffb9';
const schematicName='UNIFIED_OPT'; const pageName='SHEET_1';
const ids=['9c0b6628387ad445','99babc75f429e6a7','d161bfc0f5c63c0e'];
const out={removed:[]};
for(const id of ids){
  try{const r=await eda.sch_PrimitiveRectangle.delete(id);out.removed.push({id,ok:r&&r.ok});}
  catch(e){out.removed.push({id,error:e.message});}
}
return out;
