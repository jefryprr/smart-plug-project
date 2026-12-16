const out={};
try { out.proj=await eda.dmt_Project.getCurrentProjectInfo(); } catch(e){ out.projErr=e.message; }
try { out.schematics=await eda.dmt_Schematic.getAllSchematicsInfo(); } catch(e){ out.schErr=e.message; }
try { out.pages=await eda.dmt_Schematic.getAllSchematicPagesInfo(); } catch(e){ out.pageErr=e.message; }
try { out.tabs=await eda.dmt_EditorControl.getAllTabs(); } catch(e){ out.tabErr=e.message; }
return out;
