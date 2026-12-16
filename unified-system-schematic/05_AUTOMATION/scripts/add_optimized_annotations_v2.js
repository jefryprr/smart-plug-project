const projectId='9dd395a8809d08d22a87488d1eaa7cd3ef5232d8c8152090415c9fe9bbe9ffb9';
const schematicName='UNIFIED_OPT'; const pageName='SHEET_1';
const zones=[
  {id:'Z01',x:100,y:1050,w:2250,h:800,label:'Z01/Z02  AC INPUT - PROTECTION - PSU - DC DISTRIBUTION'},
  {id:'Z03',x:2380,y:1300,w:1500,h:300,label:'Z03  ESP32-S3 + J1A/J1B SOCKETS'},
  {id:'Z04',x:2380,y:1650,w:1700,h:200,label:'Z04  PZEM-004T + CT + LOGIC LEVEL INTERFACE'},
  {id:'Z05',x:2380,y:850,w:1670,h:300,label:'Z05  RELAY DRIVER'},
  {id:'Z05B',x:4100,y:1000,w:500,h:700,label:'Z05B  RELAY MODULE + OUTPUT'},
  {id:'Z06',x:2380,y:550,w:1820,h:200,label:'Z06  USER INPUT + DS18B20 + TEST POINTS'},
  {id:'Z07',x:100,y:100,w:4500,h:400,label:'Z07  CABLE SCHEDULE + ISSUE REGISTER + LEGEND'}
];
const out={rects:[],texts:[]};
for(const z of zones){
  try{
    const r=await eda.sch_PrimitiveRectangle.create(z.x,z.y+z.h,z.w,z.h,0,0,'#808080','none',2,1,'None');
    out.rects.push({id:z.id,ok:!!r});
    const t=await eda.sch_SourcePrimitiveText.add({projectId,schematicName,pageName,text:z.label,x:z.x+15,y:z.y+z.h-22});
    out.texts.push({id:z.id,ok:!!(t&&t.ok)});
  }catch(e){out.rects.push({id:z.id,error:e.message});}
}
const T=async(x,y,s)=>{const r=await eda.sch_SourcePrimitiveText.add({projectId,schematicName,pageName,text:s,x,y});out.texts.push({ok:!!(r&&r.ok)});};
await T(120,470,'CABLE SCHEDULE - MAIN HARNESS (DOCUMENTED-EXTERNAL; SAMPLES NOT MEASURED)');
await T(120,450,'ID        FROM -> TO                                      COND.        LEN.    COLOR   STATUS');
const main=[
['WL','P1.L -> TB1.2 / F1.1','1x1.5 mm2','0.20 m','BN','DOCUMENTED'],
['WN','P1.N -> TB1.1 / N_MAINS','1x1.5 mm2','0.20 m','BU','DOCUMENTED'],
['WPE_IN','P1.PE -> PE1','1x1.5 mm2','0.20 m','GNYE','DOCUMENTED'],
['WPE_OUT','PE1 -> X1.PE','1x1.5 mm2','0.15 m','GNYE','DOCUMENTED'],
['WL_OUT','TB2.2 -> K1.COM1','1x1.5 mm2','0.15 m','BN','DOCUMENTED'],
['WN_OUT','TB2.1 -> K1.COM2','1x1.5 mm2','0.15 m','BU','DOCUMENTED'],
['WOUT_L','K1.NO1 -> X1.L','1x1.5 mm2','0.10 m','BN','DOCUMENTED'],
['WOUT_N','K1.NO2 -> X1.N','1x1.5 mm2','0.10 m','BU','DOCUMENTED'],
['W5V_CARRIER','J5_PSU -> J8','2x0.5 mm2','0.20 m','RD/BK','DOCUMENTED'],
['W5V_RELAY','J6_PSU -> K1.VCC/GND','2x0.5 mm2','0.20 m','RD/BK','DOCUMENTED'],
['WRELAY','J3 -> K1.IN1/IN2','2x0.25 mm2','0.15 m','WH/GN','DOCUMENTED']
];
let y=430; for(const r of main){await T(120,y,`${r[0].padEnd(11)} ${r[1].padEnd(47)} ${r[2].padEnd(11)} ${r[3].padEnd(7)} ${r[4].padEnd(7)} ${r[5]}`);y-=13;}
await T(1250,470,'CABLE SCHEDULE - METERING HARNESS');
await T(1250,450,'ID        FROM -> TO                      COND.        LEN.    COLOR   STATUS');
const meter=[
['W_CT','CT1 -> U2.CT_P/CT_N','2x0.25 mm2','0.20 m','WH/BK','DOCUMENTED'],
['W_PZEM_5V','J7_PSU -> U2.+5V/GND','2x0.25 mm2','0.20 m','RD/BK','DOCUMENTED'],
['W_TTL','U2.TX/RX -> J2.TX/RX_5V','2x0.25 mm2','0.20 m','WH/GN','DOCUMENTED'],
['W_PZEM_L','TB2.2 -> U2.L','1x0.5 mm2','0.20 m','BN','DOCUMENTED'],
['W_PZEM_N','TB2.1 -> U2.N','1x0.5 mm2','0.20 m','BU','DOCUMENTED']
];
y=430; for(const r of meter){await T(1250,y,`${r[0].padEnd(11)} ${r[1].padEnd(33)} ${r[2].padEnd(11)} ${r[3].padEnd(7)} ${r[4].padEnd(7)} ${r[5]}`);y-=13;}
await T(2320,470,'UNRESOLVED CONNECTION / ISSUE REGISTER - HOLD - QUALIFIED REVIEW REQUIRED');
const issues=[
'HOLD-01  PZEM-004T V4 pin order, UART direction, batch isolation and J2 direction not verified.',
'HOLD-02  Relay module K1 pinout, active level, contact rating and lifecycle not verified.',
'HOLD-03  Type F plug P1, socket X1 and PE stud PE1 not measured; PE bonding not tested.',
'HOLD-04  CT1 ratio, orientation and clamp position not verified; CT on L is design intent.',
'HOLD-05  DS18B20 U10/R9 off-board; cable and pull-up not physically verified.',
'HOLD-06  JP1 USB backfeed policy and open-before-USB rule not hardware-tested.',
'HOLD-07  F1_PSU holder 8 A vs 6.3 A / 6 A conflict open; derating not approved.',
'HOLD-08  PSU native designer schematic/ERC not available; connectivity from PCB netlist.',
'HOLD-09  Mains safety NOT approved: creepage, hipot, leakage, thermal, PE and load tests not executed.'
];
y=448; for(const s of issues){await T(2320,y,s);y-=30;}
await T(2320,170,'STATUS: UNIFIED DOCUMENTATION GENERATED - ENGINEERING HOLD. Do not energize, assemble or release for fabrication.');
await T(3980,470,'LEGEND / CONVENTIONS');
await T(3980,448,'- Native wire: orthogonal electrical connection.');
await T(3980,430,'- Net label: global scope, controlled cross-zone link.');
await T(3980,412,'- Dashed grey box: functional/PCB grouping only.');
await T(3980,394,'- MAINS: Z01/Z02 + K1 contacts. SELV: +5V/+3V3/GND.');
await T(3980,376,'- PE: P1-PE1-X1 only; never switched or fused.');
await T(3980,358,'- Board IDs in component Board property + registry.');
return out;
