const out={};
try{
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 const symId='269e5143c0069fde';
 const wireId='c1af12232a8d31fe';
 out.sym=attrs.filter(a=>a.parentPrimitiveId===symId).map(a=>({id:a.primitiveId,key:a.key,value:a.value,x:a.x,y:a.y,rotation:a.rotation,fontSize:a.fontSize,keyVisible:a.keyVisible,valueVisible:a.valueVisible,alignMode:a.alignMode}));
 out.wire=attrs.filter(a=>a.parentPrimitiveId===wireId).map(a=>({id:a.primitiveId,key:a.key,value:a.value,x:a.x,y:a.y,rotation:a.rotation,fontSize:a.fontSize,keyVisible:a.keyVisible,valueVisible:a.valueVisible,alignMode:a.alignMode}));
 out.counts={attrs:attrs.length,wireNames:attrs.filter(a=>a.key==='Name'&&a.valueVisible).length};
}catch(e){out.error=e.message;out.code=e.code;}
return out;
