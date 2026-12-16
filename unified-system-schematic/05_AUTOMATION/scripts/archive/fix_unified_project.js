const out = {};
try {
  out.rename = await eda.dmt_Project.modifyProjectFriendlyName('6a2c3079bae5ad6355fccc5c2949209a23482fe1fc37e87c69785394ba173026', 'SMART_PLUG_UNIFIED_SINGLE_SHEET');
  out.deleted = await eda.dmt_Project.deleteProject('f05434e9e214a2111088e54fa654f2c612c1b146ec0036814f9a57e7f6e3deef');
  out.current = await eda.dmt_Project.getCurrentProjectInfo();
  out.schematics = (await eda.dmt_Schematic.getAllSchematicsInfo()).map(s=>({name:s.name,uuid:s.uuid,pages:s.page.length}));
  out.pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()).map(p=>({name:p.name,uuid:p.uuid}));
} catch(e) { out.error=e.message; out.code=e.code; }
return out;
