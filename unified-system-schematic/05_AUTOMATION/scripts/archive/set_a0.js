const sch = 'aab906044881162a';
const page = 'c84673fa74854285';
const out = {};
try {
  await eda.dmt_EditorControl.openDocument(page);
  await eda.dmt_EditorControl.waitForDocumentReady(page, 15000);
  await new Promise(r => setTimeout(r, 800));
  out.set1 = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {Size:{showTitle:false,showValue:false,value:'A0'}});
  await new Promise(r => setTimeout(r, 1500));
  let pi = await eda.dmt_Schematic.getSchematicPageInfo(page);
  out.after1 = {w:pi.titleBlockData.Width.value,h:pi.titleBlockData.Height.value};
  if (pi.titleBlockData.Width.value < 4000) {
    await eda.dmt_EditorControl.closeDocument(page);
    await new Promise(r => setTimeout(r, 500));
    await eda.dmt_EditorControl.openDocument(page);
    await eda.dmt_EditorControl.waitForDocumentReady(page, 15000);
    await new Promise(r => setTimeout(r, 800));
    out.set2 = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {Size:{showTitle:false,showValue:false,value:'A0'}});
    await new Promise(r => setTimeout(r, 1500));
    pi = await eda.dmt_Schematic.getSchematicPageInfo(page);
    out.after2 = {w:pi.titleBlockData.Width.value,h:pi.titleBlockData.Height.value};
  }
} catch(e) { out.error=e.message; out.code=e.code; }
return out;
