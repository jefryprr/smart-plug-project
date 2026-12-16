const out={fixed:[],errors:[]};
try{
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 // PZEM_TX_5V label: move away from C1
 for(const a of attrs){
   if(a.key==='Name' && a.value==='PZEM_TX_5V' && Math.abs(a.x-2000)<3 && Math.abs(a.y-1300)<3){
     await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{x:2000,y:1270,rotation:0,fontSize:8,valueVisible:true,keyVisible:false,alignMode:3});
     out.fixed.push('PZEM_TX_5V');
   }
 }
 // Power/ground symbol labels: force horizontal orientation
 const gnet=attrs.filter(a=>a.key==='Global Net Name');
 for(const g of gnet){
   const nm=attrs.find(x=>x.parentPrimitiveId===g.parentPrimitiveId && x.key==='Name');
   if(nm){
     await eda.sch_PrimitiveAttribute.modify(nm.primitiveId,{rotation:0,fontSize:8,valueVisible:true,keyVisible:false,alignMode:3});
     out.fixed.push('sym:'+g.value);
   }
 }
 await new Promise(r=>setTimeout(r,800));
 out.summary={fixed:out.fixed.length,errors:out.errors.length};
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
