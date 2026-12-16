const projectId='422801e571c3d68ca1010358adff3b2ec6a42b3a607ecd54c28d7400dd9a57a8';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const out={};
try {
  out.remove=await eda.sch_SourcePrimitiveText.remove({projectId,schematicName,pageName,primitiveId:'a01d93393d227242'});
  out.add=await eda.sch_SourcePrimitiveText.add({
    projectId,schematicName,pageName,
    text:'SHEET 1 OF 1. Native Title Block Page Size = A0 (verified by readback); exported PDF page = A0 (3373 x 2387 pt).',
    x:3050,y:352
  });
} catch(e){ out.error=e.message; out.code=e.code; }
return out;
