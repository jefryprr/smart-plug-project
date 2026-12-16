const out={wires:[],errors:[]};
try{
  const info=await eda.dmt_Project.getCurrentProjectInfo();
  const projectId=info.uuid, schematicName='SANDBOX', pageName='TEST';
  const defs=[
    {net:'A',line:[[180,200],[160,200],[160,210],[585,210]]},
    {net:'B',line:[[220,200],[380,200]]},
    {net:'B',line:[[380,200],[360,200],[360,170],[570,170],[570,200],[585,200]]},
    {net:'B',line:[[280,300],[280,200],[300,200]]},
    {net:'C',line:[[420,200],[440,200],[440,190],[585,190]]}
  ];
  for(const d of defs){
    const r=await eda.sch_SourcePrimitiveWire.add({projectId,schematicName,pageName,line:d.line,net:d.net});
    out.wires.push({net:d.net,ok:r.ok,value:r.ok?r.value:null,error:r.ok?null:r.error});
    await new Promise(r=>setTimeout(r,250));
  }
  await new Promise(r=>setTimeout(r,1500));
  const raw=await eda.sch_Netlist.getNetlist('JLCEDA');
  const nl=JSON.parse(raw);
  const actual={};
  for(const [uid,comp] of Object.entries(nl.components||{})){
    const ref=comp.props&&comp.props.Designator;
    for(const [pin,inf] of Object.entries(comp.pinInfoMap||{})) actual[ref+'.'+pin]=inf.net||'';
  }
  out.actual=actual;
  const blob=new Blob([JSON.stringify({defs,actual},null,2)],{type:'application/json'});
  out.saved=await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/unified-system-schematic/05_AUTOMATION/work/sandbox_netlist.json',blob);
}catch(e){out.errors.push({message:e.message,code:e.code});}
return out;
