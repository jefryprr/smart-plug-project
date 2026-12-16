const out={};
try{
 const info=await eda.dmt_Project.getCurrentProjectInfo();
 out.project=info.uuid;
 const schs=await eda.dmt_Schematic.getAllSchematicsInfo();
 out.schematics=schs.map(s=>({name:s.name,uuid:s.uuid,pages:s.page.length}));
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 out.pages=pages.map(p=>({name:p.name,uuid:p.uuid}));
 const page=pages[0].uuid;
 await eda.dmt_EditorControl.openDocument(page);
 await eda.dmt_EditorControl.waitForDocumentReady(page,20000);
 await new Promise(r=>setTimeout(r,800));
 const wires=await eda.sch_PrimitiveWire.getAllPrimitiveId();
 out.wires={count:wires.length,sample:wires.slice(0,3)};
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 out.attrs={count:attrs.length,sample:attrs.slice(0,5)};
 const texts=await eda.sch_PrimitiveText.getAllPrimitiveId();
 out.texts={count:texts.length,sample:texts.slice(0,3)};
 const rects=await eda.sch_PrimitiveRectangle.getAllPrimitiveId();
 out.rects={count:rects.length,sample:rects.slice(0,3)};
}catch(e){out.error=e.message;out.code=e.code;}
return out;
