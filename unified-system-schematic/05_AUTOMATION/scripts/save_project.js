const out={};
try {
  out.info=await eda.dmt_Project.getCurrentProjectInfo();
  out.save=await eda.dmt_Project.saveProject();
} catch(e){ out.error=e.message; out.code=e.code; }
return out;
