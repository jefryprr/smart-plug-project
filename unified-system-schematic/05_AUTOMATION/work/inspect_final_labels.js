const out={};
try{
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 out.pzem=attrs.filter(a=>a.value==='PZEM_TX_5V'||(a.key==='Name'&&a.value==='PZEM_TX_5V')).map(a=>({id:a.primitiveId,key:a.key,value:a.value,x:a.x,y:a.y,parent:a.parentPrimitiveId,rotation:a.rotation,fontSize:a.fontSize,valueVisible:a.valueVisible,alignMode:a.alignMode}));
 out.gnet=attrs.filter(a=>a.key==='Global Net Name').map(a=>({id:a.primitiveId,key:a.key,value:a.value,x:a.x,y:a.y,parent:a.parentPrimitiveId,rotation:a.rotation,valueVisible:a.valueVisible}));
 out.names=attrs.filter(a=>a.key==='Name'&&['GND','+5V','+3V3'].includes(a.value)).slice(0,20).map(a=>({id:a.primitiveId,key:a.key,value:a.value,x:a.x,y:a.y,parent:a.parentPrimitiveId,rotation:a.rotation,fontSize:a.fontSize,valueVisible:a.valueVisible,alignMode:a.alignMode}));
}catch(e){out.error=e.message;out.code=e.code;}
return out;
