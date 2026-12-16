const out={};
try{
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 for(const a of attrs){
   if(['Company','Version','Reviewed'].includes(a.key) && a.parentPrimitiveId==='7e37bdff953aa36e'){
     await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{valueVisible:false,keyVisible:false});
     out[a.key]=true;
   }
 }
 await new Promise(r=>setTimeout(r,800));
}catch(e){out.error=e.message;out.code=e.code;}
return out;
