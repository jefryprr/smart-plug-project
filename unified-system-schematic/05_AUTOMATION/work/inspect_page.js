const out={};
try{
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 const page=pages[0].uuid;
 const pi=await eda.dmt_Schematic.getSchematicPageInfo(page);
 out.keys=Object.keys(pi.titleBlockData||{});
 out.data={};
 for(const [k,v] of Object.entries(pi.titleBlockData||{})) out.data[k]={value:v.value,showTitle:v.showTitle,showValue:v.showValue};
 out.showTitleBlock=pi.showTitleBlock;
}catch(e){out.error=e.message;out.code=e.code;}
return out;
