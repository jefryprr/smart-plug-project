const out = {};
try {
  out.project = await eda.dmt_Project.getCurrentProjectInfo();
  out.schematics = (await eda.dmt_Schematic.getAllSchematicsInfo()).map(s=>({name:s.name,uuid:s.uuid,pages:s.page.length}));
  out.pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()).map(p=>({name:p.name,uuid:p.uuid}));
} catch(e) { out.error=e.message; out.code=e.code; }
return out;
