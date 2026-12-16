import json
from pathlib import Path
ROOT=Path(r"unified-system-schematic")
plan=json.loads((ROOT/"05_AUTOMATION/generated/direct_v2_plan.json").read_text(encoding="utf-8"))
pos={c["ref"]:[c["x"],c["y"]] for c in plan["pages"][0]["components"]}
js="const POS = "+json.dumps(pos,sort_keys=True)+";\n"
js+="""
const out={moved:[],errors:[],deleted:{wires:0,texts:0}};
try{
 const info=await eda.dmt_Project.getCurrentProjectInfo();
 const projectId=info.uuid;
 const schs=await eda.dmt_Schematic.getAllSchematicsInfo();
 const sch=schs[0].uuid;
 const sinfo=await eda.dmt_Schematic.getSchematicInfo(sch);
 const page=sinfo.page[0].uuid;
 await eda.dmt_EditorControl.openDocument(page);
 await eda.dmt_EditorControl.waitForDocumentReady(page,20000);
 await new Promise(r=>setTimeout(r,600));
 await eda.dmt_Schematic.modifySchematicName(sch,'DIRECT_WIRED');
 await eda.dmt_Schematic.modifySchematicPageName(page,'SHEET_1');
 await eda.dmt_Schematic.modifySchematicPageTitleBlock(true,{
   Width:{showTitle:true,showValue:true,value:3200},
   Height:{showTitle:true,showValue:true,value:1900},
   'Page Size':{showTitle:true,showValue:true,value:'CUSTOM'},
   Company:{showTitle:true,showValue:true,value:'SMART-PLUG-V2'},
   Version:{showTitle:true,showValue:true,value:'REV_D_CORE_ONLY / DOC-A / DIRECT-V2'},
   Reviewed:{showTitle:true,showValue:true,value:'NOT REVIEWED'}
 });
 await new Promise(r=>setTimeout(r,800));
 const schematicName='DIRECT_WIRED', pageName='SHEET_1';
 for(const [ref,xy] of Object.entries(POS)){
   try{
     const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ref});
     if(!r||!r.ok){out.errors.push({ref,stage:'get',r});continue;}
     const u=await eda.sch_SourcePrimitiveComponent.update({projectId,schematicName,pageName,primitiveId:r.value.primitiveId,x:xy[0],y:xy[1]});
     out.moved.push({ref,ok:u.ok,error:u.ok?null:u.error});
   }catch(e){out.errors.push({ref,stage:'move',message:e.message});}
 }
 await new Promise(r=>setTimeout(r,1000));
 const wids=await eda.sch_PrimitiveWire.getAllPrimitiveId();
 for(const id of wids){
   try{ const r=await eda.sch_SourcePrimitiveWire.remove({projectId,schematicName,pageName,primitiveId:id}); if(r.ok) out.deleted.wires++; else out.errors.push({stage:'wire',id,r}); }
   catch(e){out.errors.push({stage:'wire',id,message:e.message});}
 }
 const tids=await eda.sch_PrimitiveText.getAllPrimitiveId();
 for(const id of tids){
   try{ const r=await eda.sch_SourcePrimitiveText.remove({projectId,schematicName,pageName,primitiveId:id}); if(r.ok) out.deleted.texts++; else out.errors.push({stage:'text',id,r}); }
   catch(e){out.errors.push({stage:'text',id,message:e.message});}
 }
 await new Promise(r=>setTimeout(r,1200));
 out.page=(await eda.dmt_Schematic.getAllSchematicPagesInfo()).map(p=>({name:p.name,uuid:p.uuid}));
 out.remainingWires=(await eda.sch_PrimitiveWire.getAllPrimitiveId()).length;
 out.remainingTexts=(await eda.sch_PrimitiveText.getAllPrimitiveId()).length;
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
"""
(ROOT/"05_AUTOMATION/work/move_clean_v2.js").write_text(js,encoding="ascii")
print("wrote",len(pos),"positions")
