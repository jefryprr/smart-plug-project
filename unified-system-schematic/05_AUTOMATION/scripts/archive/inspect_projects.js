const out = {};
for (const id of ['f05434e9e214a2111088e54fa654f2c612c1b146ec0036814f9a57e7f6e3deef', '6a2c3079bae5ad6355fccc5c2949209a23482fe1fc37e87c69785394ba173026']) {
  try {
    const p = await eda.dmt_Project.getProjectInfo(id);
    out[id] = p ? {name:p.friendlyName, data:(p.data||[]).map(d=>({type:d.itemType,name:d.name,uuid:d.uuid,pages:d.page?d.page.length:null}))} : null;
  } catch(e) { out[id] = {error:e.message}; }
}
return out;
