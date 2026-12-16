const out={};
try{
 const projectId=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
 const schematicName='DIRECT_WIRED', pageName='SHEET_1';
 const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:'U1'});
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 out.u1=attrs.filter(a=>a.parentPrimitiveId===r.value.primitiveId && ['Pin Name','Pin Number','Designator','Value'].includes(a.key)).slice(0,12).map(a=>({key:a.key,value:a.value,x:a.x,y:a.y,rotation:a.rotation,fontSize:a.fontSize,keyVisible:a.keyVisible,valueVisible:a.valueVisible,alignMode:a.alignMode,id:a.primitiveId}));
 out.count=attrs.filter(a=>a.parentPrimitiveId===r.value.primitiveId).length;
}catch(e){out.error=e.message;out.code=e.code;}
return out;
