const projectId='47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const ids=['e7be8227b8c1fe27','22ac0311289c2d48','53f0c166a9843055','d1aa3f900a7a3d7b','d3142c271f0f11ca','9c982fe9a0069f6e','5fb2a8eb6f6581bb','00960b5c0f06bc70'];
const out={removed:[],errors:[]};
for (const id of ids) {
  try {
    const r=await eda.sch_SourcePrimitiveWire.remove({projectId,schematicName,pageName,primitiveId:id});
    out.removed.push({id,result:r});
  } catch(e){out.errors.push({id,error:e.message});}
}
return out;
