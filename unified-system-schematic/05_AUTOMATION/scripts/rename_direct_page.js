const out={};
try{
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 out.before=pages.map(p=>p.name);
 out.rename=await eda.dmt_Schematic.modifySchematicPageName(pages[0].uuid,'SHEET_1');
 out.after=(await eda.dmt_Schematic.getAllSchematicPagesInfo()).map(p=>p.name);
}catch(e){out.error=e.message;out.code=e.code;}
return out;
