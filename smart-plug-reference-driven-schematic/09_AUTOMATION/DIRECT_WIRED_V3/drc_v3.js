const out={};
try{
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 const page=pages[0].uuid;
 await eda.dmt_EditorControl.openDocument(page);
 await eda.dmt_EditorControl.waitForDocumentReady(page,20000);
 await new Promise(r=>setTimeout(r,1200));
 const v=await eda.sch_Drc.check(true,false,true);
 out.count=Array.isArray(v)?v.length:null;
 out.violations=Array.isArray(v)?v.map(x=>typeof x==='string'?x:{type:x.type,message:x.message,rule:x.rule,level:x.level,primitiveId:x.primitiveId}):v;
 const counts={}; if(Array.isArray(v)) for(const x of v){const t=(x&&x.type)||'unknown';counts[t]=(counts[t]||0)+1;}
 out.counts=counts;
}catch(e){out.error=e.message;out.code=e.code;}
return out;
