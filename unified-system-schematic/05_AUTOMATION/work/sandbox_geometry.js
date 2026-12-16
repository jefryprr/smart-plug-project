const projectId=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
const schematicName='SANDBOX', pageName='TEST';
const refs=['RA','RB','JX'];
const out={};
for(const ref of refs){
 const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ref});
 const g=await eda.sch_SourcePin.getGeometry({projectId,schematicName,pageName,primitiveId:r.value.primitiveId});
 out[ref]={x:r.value.x,y:r.value.y,rotation:r.value.rotation,id:r.value.primitiveId,pins:g.value.map(p=>({n:p.pinNumber,name:p.pinName,x:p.x,y:p.y,side:p.side,body:p.bodyBBox}))};
}
const blob=new Blob([JSON.stringify(out,null,2)],{type:'application/json'});
const saved=await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/unified-system-schematic/05_AUTOMATION/work/sandbox_geometry.json',blob);
return {saved,out};
