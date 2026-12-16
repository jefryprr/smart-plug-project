const TEXT_POS={"C1": {"align": 3, "d": [2039.5, 1321.2], "v": [2039.5, 1272.5]}, "C1_PSU": {"align": 3, "d": [1289.5, 1321.2], "v": [1289.5, 1272.5]}, "C2": {"align": 3, "d": [2189.5, 1322.5], "v": [2189.5, 1271.5]}, "C2_PSU": {"align": 3, "d": [1439.5, 1322.5], "v": [1439.5, 1271.5]}, "C3": {"align": 3, "d": [2789.5, 1022.5], "v": [2789.5, 971.5]}, "C4": {"align": 3, "d": [1289.5, 722.5], "v": [1289.5, 671.5]}, "CT1": {"align": 3, "d": [1080, 1532], "v": [1080, 1462]}, "D1_PSU": {"align": 3, "d": [1140.5, 1323.5], "v": [1140.5, 1270.5]}, "F1_PSU": {"align": 3, "d": [589.5, 1618], "v": [589.5, 1576]}, "F2_PSU": {"align": 3, "d": [979.5, 1317.5], "v": [979.5, 1276.5]}, "J1A": {"align": 2, "d": [852, 1105], "v": [852, 1088]}, "J1B": {"align": 3, "d": [2188, 1105], "v": [2188, 1088]}, "J2": {"align": 3, "d": [2345, 1042], "v": [2345, 958]}, "J3": {"align": 3, "d": [1595, 742], "v": [1595, 658]}, "J5_PSU": {"align": 3, "d": [1595, 1329], "v": [1595, 1265]}, "J6": {"align": 3, "d": [1145, 532], "v": [1145, 468]}, "J6_PSU": {"align": 3, "d": [1745, 1329], "v": [1745, 1265]}, "J7_PSU": {"align": 3, "d": [1895, 1329], "v": [1895, 1265]}, "J8": {"align": 3, "d": [2345, 1329], "v": [2345, 1265]}, "JP1": {"align": 3, "d": [2490, 1329], "v": [2490, 1265]}, "K1": {"align": 3, "d": [1518, 1540], "v": [1518, 1450]}, "MOV1_PSU": {"align": 3, "d": [589.5, 1471.5], "v": [589.5, 1422.5]}, "P1": {"align": 3, "d": [195, 1645], "v": [195, 1565]}, "PE1": {"align": 3, "d": [190, 1470], "v": [190, 1425]}, "PS1": {"align": 3, "d": [965, 1530], "v": [965, 1468]}, "Q1": {"align": 3, "d": [1437.5, 724.5], "v": [1437.5, 669.5]}, "R1": {"align": 3, "d": [990, 719], "v": [990, 675]}, "R2": {"align": 3, "d": [1140, 719], "v": [1140, 675]}, "R4": {"align": 3, "d": [2490, 1069], "v": [2490, 1025]}, "R5": {"align": 3, "d": [2490, 969], "v": [2490, 925]}, "R8": {"align": 3, "d": [990, 519], "v": [990, 475]}, "R9": {"align": 3, "d": [1590, 519], "v": [1590, 475]}, "SW1": {"align": 3, "d": [1279.5, 514.5], "v": [1279.5, 469.5]}, "TB1": {"align": 3, "d": [390, 1629], "v": [390, 1565]}, "TB2": {"align": 3, "d": [790, 1479], "v": [790, 1415]}, "TF1_PSU": {"align": 3, "d": [789.5, 1618], "v": [789.5, 1576]}, "TP1": {"align": 3, "d": [1990, 1224], "v": [1990, 1170]}, "TP2": {"align": 3, "d": [2140, 1224], "v": [2140, 1170]}, "TP4": {"align": 3, "d": [1590, 874], "v": [1590, 820]}, "TP5": {"align": 3, "d": [1440, 624], "v": [1440, 570]}, "U1": {"align": 3, "d": [1080, 1130], "v": [1080, 870]}, "U10": {"align": 3, "d": [1435, 535], "v": [1435, 468]}, "U2": {"align": 3, "d": [1218, 1540], "v": [1218, 1450]}, "U9": {"align": 3, "d": [2615, 1052], "v": [2615, 948]}, "W5V_CARRIER": {"align": 3, "d": [2645, 1329], "v": [2645, 1265]}, "X1": {"align": 3, "d": [1695, 1535], "v": [1695, 1460]}};
const VALUES={"C1": "100uF 10V", "C1_PSU": "100uF 10V", "C2": "100nF 50V", "C2_PSU": "100nF 50V", "C3": "100nF 50V", "C4": "100nF 50V", "CT1": "100A CT", "D1_PSU": "SMBJ5.0A", "F1_PSU": "BLX-A + 6.3A fuse", "F2_PSU": "1.0A PTC", "J1A": "1x22 socket J1", "J1B": "1x22 socket J3", "J2": "PZEM_TTL", "J3": "RELAY", "J5_PSU": "OUT1 CARRIER", "J6": "BUTTON", "J6_PSU": "OUT2 RELAY", "J7_PSU": "OUT3 PZEM", "J8": "5V_IN", "JP1": "5V PSU/USB", "K1": "2CH-5V-OPTO-10A", "MOV1_PSU": "10D271K", "P1": "Type F plug", "PE1": "PE stud", "PS1": "HLK-5M05", "Q1": "AO3400A", "R1": "1k", "R2": "100k", "R4": "10k", "R5": "20k", "R8": "10k", "R9": "4.7k", "SW1": "Panel button", "TB1": "KF129-2P 25A IN", "TB2": "KF129-2P 25A OUT", "TF1_PSU": "TCO 96C 10A", "TP1": "+5V", "TP2": "GND", "TP4": "RELAY_GATE", "TP5": "BUTTON", "U1": "ESP32-S3-DevKitC-1-N16R8", "U10": "DS18B20", "U2": "PZEM-004T V4", "U9": "74HCT125D", "W5V_CARRIER": "W5V_CARRIER cable", "X1": "Type F socket"};

const out={components:[],symbols:[],labels:[],errors:[]};
try{
 const projectId=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
 const schematicName='DIRECT_WIRED', pageName='SHEET_1';
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 await eda.dmt_EditorControl.openDocument(pages[0].uuid);
 await eda.dmt_EditorControl.waitForDocumentReady(pages[0].uuid,20000);
 await new Promise(r=>setTimeout(r,800));
 const attrs=await eda.sch_PrimitiveAttribute.getAll();
 for(const [ref,p] of Object.entries(TEXT_POS)){
   let c=null;
   try{ const r=await eda.sch_SourcePrimitiveComponent.get({projectId,schematicName,pageName,designator:ref}); c=r&&r.ok?r.value:null; }catch(e){}
   if(!c){out.errors.push({ref,stage:'component'});continue;}
   const ca=attrs.filter(a=>a.parentPrimitiveId===c.primitiveId);
   const d=ca.find(a=>a.key==='Designator');
   const v=ca.find(a=>a.key==='Value');
   const n=ca.find(a=>a.key==='Name');
   if(d) await eda.sch_PrimitiveAttribute.modify(d.primitiveId,{x:p.d[0],y:p.d[1],fontSize:9.5,valueVisible:true,keyVisible:false,alignMode:p.align});
   if(v){ await eda.sch_PrimitiveAttribute.modify(v.primitiveId,{x:p.v[0],y:p.v[1],fontSize:9.5,valueVisible:true,keyVisible:false,alignMode:p.align,value:VALUES[ref]}); }
   if(n) await eda.sch_PrimitiveAttribute.modify(n.primitiveId,{valueVisible:false,keyVisible:false});
   out.components.push(ref);
 }
 // power symbols: hide duplicate Global Net Name/Designator, keep Name, small readable
 const gnetAttrs=attrs.filter(a=>a.key==='Global Net Name' && a.valueVisible);
 for(const a of gnetAttrs){
   const parent=a.parentPrimitiveId;
   await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{valueVisible:false,keyVisible:false});
   const nm=attrs.find(x=>x.parentPrimitiveId===parent && x.key==='Name');
   if(nm){
     const isGnd=(a.value==='GND');
     await eda.sch_PrimitiveAttribute.modify(nm.primitiveId,{x:a.x+6,y:isGnd?a.y-20:a.y+20,fontSize:8,valueVisible:true,keyVisible:false,alignMode:3});
   }
   const ds=attrs.find(x=>x.parentPrimitiveId===parent && x.key==='Designator');
   if(ds) await eda.sch_PrimitiveAttribute.modify(ds.primitiveId,{valueVisible:false,keyVisible:false});
   out.symbols.push(parent);
 }
 // wire labels: hide all, then show one per direct net at the longest segment midpoint
 const wires=await eda.sch_PrimitiveWire.getAll();
 const wireById={}; for(const w of wires) wireById[w.primitiveId]=w;
 const nameAttrs=attrs.filter(a=>a.key==='Name' && wireById[a.parentPrimitiveId]);
 for(const a of nameAttrs){ await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{valueVisible:false,keyVisible:false}); }
 const directNets=new Set(['L_IN','N_MAINS','PE','L_FUSED','L_LOAD','LOAD_L','LOAD_N','+5V_PRE','+5V_IN','RELAY_CTRL','BUTTON','PZEM_TX_3V3','PZEM_RX_3V3','DS18B20_DQ','CT_P','CT_N','PZEM_TX_5V','PZEM_RX_5V','RELAY_GATE','RELAY_IN']);
 const byNet={};
 for(const w of wires){ if(!directNets.has(w.net)) continue; (byNet[w.net]=byNet[w.net]||[]).push(w); }
 for(const [net,ws] of Object.entries(byNet)){
   let best=null;
   for(const w of ws){
     const line=w.line||[];
     for(let i=0;i+3<line.length;i+=2){
       const x1=line[i],y1=line[i+1],x2=line[i+2],y2=line[i+3];
       const len=Math.abs(x2-x1)+Math.abs(y2-y1);
       if(!best||len>best.len) best={w,x1,y1,x2,y2,len};
     }
   }
   if(!best) continue;
   const a=nameAttrs.find(a=>a.parentPrimitiveId===best.w.primitiveId);
   if(!a) continue;
   const horiz=best.y1===best.y2;
   const mx=(best.x1+best.x2)/2, my=(best.y1+best.y2)/2;
   const x=horiz?mx:mx+8;
   const y=horiz?my+12:my;
   await eda.sch_PrimitiveAttribute.modify(a.primitiveId,{x,y,rotation:horiz?0:90,fontSize:8,valueVisible:true,keyVisible:false,alignMode:3});
   out.labels.push({net,x,y,rotation:horiz?0:90});
 }
 await new Promise(r=>setTimeout(r,1200));
 out.summary={components:out.components.length,symbols:out.symbols.length,labels:out.labels.length,errors:out.errors.length};
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
