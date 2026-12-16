const out={fixed:[],errors:[]};
try{
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 await eda.dmt_EditorControl.openDocument(pages[0].uuid);
 await eda.dmt_EditorControl.waitForDocumentReady(pages[0].uuid,20000);
 await new Promise(r=>setTimeout(r,800));
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 for(const a of attrs){
   if(a.key==='Name' && a.value==='PZEM_RX_5V' && Math.abs(a.x-1555)<4 && Math.abs(a.y-1427)<4){
     await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{x:1300,y:1428,rotation:0,fontSize:8,valueVisible:true,keyVisible:false,alignMode:3});
     out.fixed.push('PZEM_RX_5V');
   }
   if(a.key==='Name' && a.value==='PZEM_TX_5V' && Math.abs(a.x-1557.5)<4 && Math.abs(a.y-1422)<4){
     await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{x:1800,y:1392,rotation:0,fontSize:8,valueVisible:true,keyVisible:false,alignMode:3});
     out.fixed.push('PZEM_TX_5V');
   }
 }
 await new Promise(r=>setTimeout(r,600));
 out.summary={fixed:out.fixed.length,errors:out.errors.length};
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
