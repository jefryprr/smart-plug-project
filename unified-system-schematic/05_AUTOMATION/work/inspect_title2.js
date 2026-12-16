const out={};
try{
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 out.matches=attrs.filter(a=>['NOT REVIEWED','REV_D','SMART-PLUG-V2','CUSTOM','REV_D / DIRECT-V2'].includes(a.value)||['Version','Company','Reviewed','Page Size'].includes(a.key)).map(a=>({id:a.primitiveId,key:a.key,value:a.value,x:a.x,y:a.y,parent:a.parentPrimitiveId,valueVisible:a.valueVisible,fontSize:a.fontSize,alignMode:a.alignMode}));
 const texts=await eda.sch_PrimitiveText.getAll();
 out.textCount=texts.length;
 out.texts=texts.slice(0,20).map(t=>({id:t.primitiveId,x:t.x,y:t.y,text:t.text,fontSize:t.fontSize}));
}catch(e){out.error=e.message;out.code=e.code;}
return out;
