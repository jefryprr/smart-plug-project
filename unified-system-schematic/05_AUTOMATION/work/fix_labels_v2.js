const out={fixed:[],errors:[]};
try{
 const projectId=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
 const schematicName='DIRECT_WIRED', pageName='SHEET_1';
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 await eda.dmt_EditorControl.openDocument(pages[0].uuid);
 await eda.dmt_EditorControl.waitForDocumentReady(pages[0].uuid,20000);
 await new Promise(r=>setTimeout(r,600));
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 async function setComp(ref,key,prop){
   const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ref});
   if(!r||!r.ok){out.errors.push({ref,key,stage:'get'});return;}
   const a=attrs.find(x=>x.parentPrimitiveId===r.value.primitiveId && x.key===key);
   if(!a){out.errors.push({ref,key,stage:'attr'});return;}
   await eda.sch_PrimitiveAttribute.modify(a.primitiveId,prop);
   out.fixed.push({ref,key});
 }
 await setComp('J1A','Designator',{x:860,y:1135,fontSize:9.5,valueVisible:true,keyVisible:false,alignMode:3});
 await setComp('J1A','Value',{x:860,y:868,fontSize:9.5,valueVisible:true,keyVisible:false,alignMode:3});
 await setComp('J1B','Designator',{x:2160,y:1135,fontSize:9.5,valueVisible:true,keyVisible:false,alignMode:3});
 await setComp('J1B','Value',{x:2160,y:868,fontSize:9.5,valueVisible:true,keyVisible:false,alignMode:3});
 // wire labels: match net + current position
 async function setLabel(net,oldX,oldY,prop){
   const a=attrs.find(x=>x.key==='Name' && x.value===net && Math.abs(x.x-oldX)<2 && Math.abs(x.y-oldY)<2);
   if(!a){out.errors.push({net,oldX,oldY,stage:'label'});return;}
   await eda.sch_PrimitiveAttribute.modify(a.primitiveId,prop);
   out.fixed.push({net,label:true});
 }
 await setLabel('L_IN',390.5,1605,{x:250,y:1632,rotation:0,fontSize:8,valueVisible:true,keyVisible:false,alignMode:3});
 await setLabel('CT_P',1157.5,1527,{x:1145,y:1535,rotation:0,fontSize:7.5,valueVisible:true,keyVisible:false,alignMode:2});
 await setLabel('CT_N',1155,1517,{x:1145,y:1478,rotation:0,fontSize:7.5,valueVisible:true,keyVisible:false,alignMode:2});
 await setLabel('PZEM_TX_5V',1695,1287,{x:2000,y:1300,rotation:0,fontSize:8,valueVisible:true,keyVisible:false,alignMode:3});
 // title block fields
 for(const a of attrs){
   if(a.key==='Version' && typeof a.value==='string' && a.value.includes('REV_D')){ await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{value:'REV_D / DIRECT-V2'}); out.fixed.push({title:'Version'}); }
   if(a.key==='Company' && a.value==='SMART-PLUG-V2'){ out.fixed.push({title:'Company'}); }
 }
 await new Promise(r=>setTimeout(r,800));
 out.summary={fixed:out.fixed.length,errors:out.errors.length};
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
