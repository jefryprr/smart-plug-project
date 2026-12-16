const out={};
try{
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 out.title=attrs.filter(a=>['Version','Company','Reviewed','Size','Page Size','Drawn','Sheet','Title','Date','Revision'].includes(a.key)).map(a=>({id:a.primitiveId,key:a.key,value:a.value,x:a.x,y:a.y,parent:a.parentPrimitiveId,valueVisible:a.valueVisible,fontSize:a.fontSize,alignMode:a.alignMode}));
 const texts=await eda.sch_PrimitiveText.getAll();
 out.texts=texts.map(t=>({id:t.primitiveId,x:t.x,y:t.y,text:t.text,fontSize:t.fontSize})).filter(t=>t.y<300 || (t.text&&/REV|SMART|CUSTOM|REVIEW|DIRECT/i.test(t.text)));
}catch(e){out.error=e.message;out.code=e.code;}
return out;
