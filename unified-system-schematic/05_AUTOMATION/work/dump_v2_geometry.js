const refs=['P1','PE1','TB1','F1_PSU','MOV1_PSU','TF1_PSU','TB2','X1','PS1','F2_PSU','D1_PSU','C1_PSU','C2_PSU','J5_PSU','J6_PSU','J7_PSU','C1','C2','J8','JP1','J1A','U1','J1B','U2','CT1','J2','R4','R5','U9','C3','R1','R2','C4','Q1','J3','K1','R8','J6','SW1','U10','R9','W5V_CARRIER','TP1','TP2','TP4','TP5'];
const out={};
try{
 const projectId=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
 const schematicName='DIRECT_WIRED', pageName='SHEET_1';
 for(const ref of refs){
  try{
   const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ref});
   const g=await eda.sch_SourcePin.getGeometry({projectId,schematicName,pageName,primitiveId:r.value.primitiveId});
   const bbs=g.value.map(p=>p.bodyBBox).filter(Boolean);
   const bbox={minX:Math.min(...bbs.map(b=>b.minX)),minY:Math.min(...bbs.map(b=>b.minY)),maxX:Math.max(...bbs.map(b=>b.maxX)),maxY:Math.max(...bbs.map(b=>b.maxY))};
   out[ref]={x:r.value.x,y:r.value.y,rotation:r.value.rotation,primitiveId:r.value.primitiveId,bbox,pins:g.value.map(p=>({n:p.pinNumber,name:p.pinName,x:p.x,y:p.y,side:p.side}))};
  }catch(e){out[ref]={error:e.message};}
 }
 const blob=new Blob([JSON.stringify(out,null,2)],{type:'application/json'});
 out._saved=await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/unified-system-schematic/05_AUTOMATION/work/direct_v2_geometry.json',blob);
}catch(e){out._fatal={message:e.message,code:e.code};}
return out;
