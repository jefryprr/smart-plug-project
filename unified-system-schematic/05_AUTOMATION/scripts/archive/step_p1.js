const projectId='47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const out={};
try {
  const p=await eda.sch_SourcePrimitiveComponent.add({projectId,schematicName,pageName,libraryUuid:'0819f05c4eef4c71ace90d822a990e87',name:'XH2.54-3P',x:150,y:3000,designator:'TESTP2'});
  out.place=p;
  if(!p.ok) return out;
  const g=await eda.sch_SourcePin.getGeometry({projectId,schematicName,pageName,primitiveId:p.value.primitiveId});
  out.geom=g.ok;
  const labels=['L_IN','N_MAINS','PE'];
  out.steps=[];
  for (let i=0;i<3;i++){
    const pin=g.value[i];
    const w=await eda.sch_SourcePrimitiveWire.add({projectId,schematicName,pageName,line:[[pin.x,pin.y],[pin.x-80,pin.y]]});
    out.steps.push({i,wire:w});
    const l=await eda.sch_SourcePrimitiveAttribute.addNetLabel({projectId,schematicName,pageName,net:labels[i],x:pin.x-80,y:pin.y,rotation:180});
    out.steps.push({i,label:l});
  }
} catch(e){out.error=e.message;out.code=e.code;}
return out;
