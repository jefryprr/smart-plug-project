const out={};
try{
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 const page=pages[0].uuid;
 await eda.dmt_EditorControl.openDocument(page);
 await eda.dmt_EditorControl.waitForDocumentReady(page,20000);
 await new Promise(r=>setTimeout(r,500));
 const ids=await eda.sch_PrimitiveWire.getAllPrimitiveId();
 const id=ids[0];
 out.wire=await eda.sch_PrimitiveWire.get(id);
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 out.attrs=attrs.filter(a=>a.parentPrimitiveId===id);
 out.rel=attrs.filter(a=>a.key==='Relevance').slice(0,10);
}catch(e){out.error=e.message;out.code=e.code;}
return out;
