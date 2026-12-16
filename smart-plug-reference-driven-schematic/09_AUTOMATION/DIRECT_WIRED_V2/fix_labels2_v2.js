const out={fixed:[],errors:[]};
try{
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 async function setLabel(net,oldX,oldY,prop){
   const a=attrs.find(x=>x.key==='Name' && x.value===net && Math.abs(x.x-oldX)<2 && Math.abs(x.y-oldY)<2);
   if(!a){out.errors.push({net,oldX,oldY});return;}
   await eda.sch_PrimitiveAttribute.modify(a.primitiveId,prop);
   out.fixed.push(net);
 }
 await setLabel('CT_P',1145,1535,{x:1115,y:1535,rotation:0,fontSize:7.5,valueVisible:true,keyVisible:false,alignMode:3});
 await setLabel('CT_N',1145,1478,{x:1115,y:1475,rotation:0,fontSize:7.5,valueVisible:true,keyVisible:false,alignMode:3});
 await setLabel('+5V_PRE',1073,1402.5,{x:1090,y:1400,rotation:0,fontSize:7.5,valueVisible:true,keyVisible:false,alignMode:3});
 await new Promise(r=>setTimeout(r,600));
 out.summary={fixed:out.fixed.length,errors:out.errors.length};
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
