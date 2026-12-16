const out={};
try{
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 const page=pages[0].uuid;
 await eda.dmt_EditorControl.openDocument(page);
 await eda.dmt_EditorControl.waitForDocumentReady(page,20000);
 await new Promise(r=>setTimeout(r,500));
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 const keys={};
 for(const a of attrs){keys[a.key]=(keys[a.key]||0)+1;}
 out.keys=Object.entries(keys).sort((a,b)=>b[1]-a[1]).slice(0,30);
 out.netAttrs=attrs.filter(a=>a.key==='NET').slice(0,5).map(a=>({id:a.primitiveId,key:a.key,value:a.value,parent:a.parentPrimitiveId,x:a.x,y:a.y}));
 const texts=await eda.sch_PrimitiveText.getAll();
 out.texts=texts.slice(0,10).map(t=>({id:t.primitiveId,x:t.x,y:t.y,text:t.text,fontSize:t.fontSize,rotation:t.rotation}));
}catch(e){out.error=e.message;out.code=e.code;}
return out;
