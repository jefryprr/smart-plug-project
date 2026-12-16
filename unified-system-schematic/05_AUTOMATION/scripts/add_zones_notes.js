const projectId='47f041a287b471029c874bbc1afa7c7210ce00c375e7f11c6ecf1b5bcfbbe190';
const schematicName='UNIFIED'; const pageName='SHEET_1';
const zones = [
  {id:'Z01', x:90, y:2920, w:480, h:210, label:'Z01 - AC INPUT INTERFACE (OFFBOARD P1 / PE1)'},
  {id:'Z02', x:600, y:2740, w:1450, h:390, label:'Z02 - AC PROTECTION + PSU BOARD INPUT/OUTPUT'},
  {id:'Z03', x:2070, y:2740, w:2000, h:390, label:'Z03 - DC DISTRIBUTION + 5V OUTPUTS'},
  {id:'Z04', x:90, y:2120, w:1000, h:220, label:'Z04 - CARRIER 5V INPUT / JP1 / BULK CAPS'},
  {id:'Z05', x:90, y:1700, w:1900, h:420, label:'Z05 - ESP32-S3 + J1A/J1B SOCKETS'},
  {id:'Z06', x:3880, y:2200, w:720, h:450, label:'Z06 - LOGIC LEVEL INTERFACE (U9 / DIVIDER / J2)'},
  {id:'Z07', x:3380, y:2400, w:480, h:240, label:'Z07 - PZEM-004T + CT INTERFACE'},
  {id:'Z08', x:90, y:1100, w:1400, h:250, label:'Z08 - RELAY DRIVER (R1/R2/C4/Q1/J3)'},
  {id:'Z09', x:1580, y:1080, w:900, h:260, label:'Z09 - RELAY MODULE + OUTPUT SOCKET'},
  {id:'Z10', x:90, y:720, w:2100, h:240, label:'Z10 - USER INPUT / DS18B20 / TEST POINTS'},
  {id:'Z11', x:2300, y:300, w:2300, h:600, label:'Z11 - CABLE SCHEDULE / ISSUE REGISTER / LEGEND (GRAPHICAL NOTES)'}
];
const rectOut=[];
for (const z of zones) {
  try {
    const r=await eda.sch_PrimitiveRectangle.create(z.x, z.y, z.w, z.h, 0, 0, '#808080', 'none', 2, 1, 'None');
    rectOut.push({id:z.id, ok:!!r, primitiveId:r && r.getState_PrimitiveId ? r.getState_PrimitiveId() : null});
  } catch(e) { rectOut.push({id:z.id, error:e.message}); }
}
const texts = [];
function T(x,y,s){ texts.push([x,y,s]); }
for (const z of zones) T(z.x+15, z.y+z.h-25, z.label);
// Legend
T(2320, 2180, 'LEGEND / CONVENTIONS');
T(2320, 2150, 'Native electrical wire: continuous orthogonal line between pin anchors; no graphical substitutes.');
T(2320, 2122, 'Net label: global scope on this single sheet; used for common rails and controlled cross-zone links.');
T(2320, 2094, 'Dashed grey boundary: functional zone only; graphical, not an electrical or isolation barrier.');
T(2320, 2066, 'MAINS 230 VAC domain: Z01, Z02, Z07, Z09 (L_IN / N_MAINS / L_FUSED / L_LOAD).');
T(2320, 2038, 'SELV domain: +5V_PRE, +5V, +5V_IN, +3V3, GND (Z03-Z06, Z10). PE is dedicated: P1-PE1-X1, never switched/fused.');
T(2320, 2010, 'Board membership is carried by each component property Board = PSU / CARRIER / OFFBOARD and by 03_CONNECTIVITY_DATA.');
T(2320, 1982, 'Net names are canonical; +5V_PRE, +5V and +5V_IN are deliberately separate nets (JP1 selects PSU/USB).');
// Cable schedule table
T(2320, 610, 'CABLE SCHEDULE - MAIN HARNESS (DOCUMENTED-EXTERNAL; physical samples not measured)');
T(2320, 588, 'CABLE ID      FROM -> TO (PIN)                                   CONDUCTORS   LENGTH   COLOR   STATUS');
const mainCables = [
 ['WL','P1.L -> TB1.2 / F1.1','1 x 1.5 mm2','0.20 m','BN','DOCUMENTED-EXTERNAL'],
 ['WN','P1.N -> TB1.1 / N_MAINS','1 x 1.5 mm2','0.20 m','BU','DOCUMENTED-EXTERNAL'],
 ['WPE_IN','P1.PE -> PE1','1 x 1.5 mm2','0.20 m','GNYE','DOCUMENTED-EXTERNAL'],
 ['WPE_OUT','PE1 -> X1.PE','1 x 1.5 mm2','0.15 m','GNYE','DOCUMENTED-EXTERNAL'],
 ['WL_OUT','TB2.2 -> K1.COM1','1 x 1.5 mm2','0.15 m','BN','DOCUMENTED-EXTERNAL'],
 ['WN_OUT','TB2.1 -> K1.COM2','1 x 1.5 mm2','0.15 m','BU','DOCUMENTED-EXTERNAL'],
 ['WOUT_L','K1.NO1 -> X1.L','1 x 1.5 mm2','0.10 m','BN','DOCUMENTED-EXTERNAL'],
 ['WOUT_N','K1.NO2 -> X1.N','1 x 1.5 mm2','0.10 m','BU','DOCUMENTED-EXTERNAL'],
 ['W5V_CARRIER','J5_PSU -> J8','2 x 0.5 mm2','0.20 m','RD/BK','DOCUMENTED-EXTERNAL'],
 ['W5V_RELAY','J6_PSU -> K1.VCC/GND','2 x 0.5 mm2','0.20 m','RD/BK','DOCUMENTED-EXTERNAL'],
 ['WRELAY','J3 -> K1.IN1/IN2','2 x 0.25 mm2','0.15 m','WH/GN','DOCUMENTED-EXTERNAL']
];
let yy=566;
for (const r of mainCables) { T(2320, yy, `${r[0].padEnd(12)} ${r[1].padEnd(42)} ${r[2].padEnd(12)} ${r[3].padEnd(8)} ${r[4].padEnd(7)} ${r[5]}`); yy-=14; }
T(3460, 610, 'CABLE SCHEDULE - METERING HARNESS');
T(3460, 588, 'CABLE ID      FROM -> TO (PIN)                                   CONDUCTORS   LENGTH   COLOR   STATUS');
const meterCables = [
 ['W_CT','CT1 -> U2.CT_P/CT_N','2 x 0.25 mm2','0.20 m','WH/BK','DOCUMENTED-EXTERNAL'],
 ['W_PZEM_5V','J7_PSU -> U2.+5V/GND','2 x 0.25 mm2','0.20 m','RD/BK','DOCUMENTED-EXTERNAL'],
 ['W_TTL','U2.TX/RX -> J2.PZEM_TX/RX_5V','2 x 0.25 mm2','0.20 m','WH/GN','DOCUMENTED-EXTERNAL'],
 ['W_PZEM_L','TB2.2 -> U2.L','1 x 0.5 mm2','0.20 m','BN','DOCUMENTED-EXTERNAL'],
 ['W_PZEM_N','TB2.1 -> U2.N','1 x 0.5 mm2','0.20 m','BU','DOCUMENTED-EXTERNAL']
];
yy=566;
for (const r of meterCables) { T(3460, yy, `${r[0].padEnd(12)} ${r[1].padEnd(36)} ${r[2].padEnd(12)} ${r[3].padEnd(8)} ${r[4].padEnd(7)} ${r[5]}`); yy-=14; }
// Issue register
T(2320, 1420, 'UNRESOLVED CONNECTION / ENGINEERING ISSUE REGISTER (HOLD - QUALIFIED ELECTRICAL ENGINEERING REVIEW REQUIRED)');
const issues = [
 'HOLD-01  PZEM-004T V4 pin order [L,N,CT,CT,+5V,GND,TX,RX] is a project assumption; U2 pinout/isolation and J2 direction must be verified on the module.',
 'HOLD-02  Relay module K1 pin order [VCC,GND,IN1,IN2,COM1,NO1,COM2,NO2], contact rating and active-LOW behaviour are not verified on the purchased module.',
 'HOLD-03  Type F plug P1, socket X1 and PE stud PE1 are documentation models; sample dimensions, PE continuity and strain relief are not measured.',
 'HOLD-04  CT1 orientation, ratio and burden are not verified; CT is shown on L only as design intent, not as a verified physical clamp position.',
 'HOLD-05  DS18B20 U10 and R9 are off-board / not on the carrier PCB; cable, pull-up location and 1-Wire stub are not physically verified.',
 'HOLD-06  JP1 is a solder jumper between +5V_IN and +5V. USB backfeed policy and "open before USB service" rule are not hardware-tested.',
 'HOLD-07  F1_PSU holder is a 5x20 mm BLX-A type; 8 A vs 6.3 A fuse/holder rating conflict remains open (continuous derating to 6 A assumed).',
 'HOLD-08  PSU board has no native designer schematic/ERC; PSU connectivity is reconstructed from the PCB netlist. Native PSU ERC remains unavailable.',
 'HOLD-09  Mains safety is NOT approved: creepage/clearance, hipot, leakage, thermal rise, PE bonding and Type F sample tests are NOT executed.'
];
yy=1392;
for (const s of issues) { T(2320, yy, s); yy-=36; }
T(2320, 1000, 'STATUS: UNIFIED DOCUMENTATION GENERATED - ENGINEERING HOLD. Do not energize from mains. Do not assemble or release for fabrication until every HOLD is closed.');
// Title block clarification
T(3050, 380, 'DRAWING SIZE: A0 LANDSCAPE (1189 x 841 mm) - EASYEDA CANVAS 4676 x 3304 UNITS (10 mil).');
T(3050, 352, 'SHEET 1 OF 1. Native Title Block "A4" field is a template artefact; the exported PDF page is A0 (3373 x 2387 pt).');
T(3050, 324, 'PDF/SVG/PNG are vector exports of this native EasyEDA sheet; no imported SVG/PDF background and no collage.');
// Add texts
const textOut=[];
for (const [x,y,s] of texts) {
  try {
    const r=await eda.sch_SourcePrimitiveText.add({projectId,schematicName,pageName,text:s,x,y});
    textOut.push({ok:!!(r&&r.ok), primitiveId:r&&r.value&&r.value.primitiveId});
  } catch(e){ textOut.push({error:e.message}); }
}
return {rects:rectOut, texts:textOut.length, textErrors:textOut.filter(t=>!t.ok).slice(0,5)};
