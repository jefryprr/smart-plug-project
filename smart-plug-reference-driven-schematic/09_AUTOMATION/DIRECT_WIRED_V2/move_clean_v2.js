const POS = {"C1": [2050, 1300], "C1_PSU": [1300, 1300], "C2": [2200, 1300], "C2_PSU": [1450, 1300], "C3": [2800, 1000], "C4": [1300, 700], "CT1": [1350, 1500], "D1_PSU": [1150, 1300], "F1_PSU": [600, 1600], "F2_PSU": [1000, 1300], "J1A": [870, 1000], "J1B": [2170, 1000], "J2": [2350, 1000], "J3": [1600, 700], "J5_PSU": [1600, 1300], "J6": [1150, 500], "J6_PSU": [1750, 1300], "J7_PSU": [1900, 1300], "J8": [2350, 1300], "JP1": [2500, 1300], "K1": [1500, 1500], "MOV1_PSU": [600, 1450], "P1": [200, 1600], "PE1": [200, 1450], "PS1": [1000, 1500], "Q1": [1450, 700], "R1": [1000, 700], "R2": [1150, 700], "R4": [2500, 1050], "R5": [2500, 950], "R8": [1000, 500], "R9": [1600, 500], "SW1": [1300, 500], "TB1": [400, 1600], "TB2": [800, 1450], "TF1_PSU": [800, 1600], "TP1": [2000, 1200], "TP2": [2150, 1200], "TP4": [1600, 850], "TP5": [1450, 600], "U1": [1500, 1000], "U10": [1450, 500], "U2": [1200, 1500], "U9": [2650, 1000], "W5V_CARRIER": [2650, 1300], "X1": [1700, 1500]};

const out={moved:[],errors:[],deleted:{wires:0,texts:0}};
try{
 const info=await eda.dmt_Project.getCurrentProjectInfo();
 const projectId=info.uuid;
 const schs=await eda.dmt_Schematic.getAllSchematicsInfo();
 const sch=schs[0].uuid;
 const sinfo=await eda.dmt_Schematic.getSchematicInfo(sch);
 const page=sinfo.page[0].uuid;
 await eda.dmt_EditorControl.openDocument(page);
 await eda.dmt_EditorControl.waitForDocumentReady(page,20000);
 await new Promise(r=>setTimeout(r,600));
 await eda.dmt_Schematic.modifySchematicName(sch,'DIRECT_WIRED');
 await eda.dmt_Schematic.modifySchematicPageName(page,'SHEET_1');
 await eda.dmt_Schematic.modifySchematicPageTitleBlock(true,{
   Width:{showTitle:true,showValue:true,value:3200},
   Height:{showTitle:true,showValue:true,value:1900},
   'Page Size':{showTitle:true,showValue:true,value:'CUSTOM'},
   Company:{showTitle:true,showValue:true,value:'SMART-PLUG-V2'},
   Version:{showTitle:true,showValue:true,value:'REV_D_CORE_ONLY / DOC-A / DIRECT-V2'},
   Reviewed:{showTitle:true,showValue:true,value:'NOT REVIEWED'}
 });
 await new Promise(r=>setTimeout(r,800));
 const schematicName='DIRECT_WIRED', pageName='SHEET_1';
 for(const [ref,xy] of Object.entries(POS)){
   try{
     const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ref});
     if(!r||!r.ok){out.errors.push({ref,stage:'get',r});continue;}
     const u=await eda.sch_SourcePrimitiveComponent.update({projectId,schematicName,pageName,primitiveId:r.value.primitiveId,x:xy[0],y:xy[1]});
     out.moved.push({ref,ok:u.ok,error:u.ok?null:u.error});
   }catch(e){out.errors.push({ref,stage:'move',message:e.message});}
 }
 await new Promise(r=>setTimeout(r,1000));
 const wids=await eda.sch_PrimitiveWire.getAllPrimitiveId();
 for(const id of wids){
   try{ const r=await eda.sch_SourcePrimitiveWire.remove({projectId,schematicName,pageName,primitiveId:id}); if(r.ok) out.deleted.wires++; else out.errors.push({stage:'wire',id,r}); }
   catch(e){out.errors.push({stage:'wire',id,message:e.message});}
 }
 const tids=await eda.sch_PrimitiveText.getAllPrimitiveId();
 for(const id of tids){
   try{ const r=await eda.sch_SourcePrimitiveText.remove({projectId,schematicName,pageName,primitiveId:id}); if(r.ok) out.deleted.texts++; else out.errors.push({stage:'text',id,r}); }
   catch(e){out.errors.push({stage:'text',id,message:e.message});}
 }
 await new Promise(r=>setTimeout(r,1200));
 out.page=(await eda.dmt_Schematic.getAllSchematicPagesInfo()).map(p=>({name:p.name,uuid:p.uuid}));
 out.remainingWires=(await eda.sch_PrimitiveWire.getAllPrimitiveId()).length;
 out.remainingTexts=(await eda.sch_PrimitiveText.getAllPrimitiveId()).length;
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
