const EXPECTED={"C1.1": "+5V", "C1.2": "GND", "C1_PSU.1": "+5V", "C1_PSU.2": "GND", "C2.1": "+5V", "C2.2": "GND", "C2_PSU.1": "+5V", "C2_PSU.2": "GND", "C3.1": "+5V", "C3.2": "GND", "C4.1": "RELAY_GATE", "C4.2": "GND", "CT1.1": "CT_P", "CT1.2": "CT_N", "D1_PSU.1": "+5V", "D1_PSU.2": "GND", "F1_PSU.1": "L_IN", "F1_PSU.2": "L_FUSED", "F2_PSU.1": "+5V", "F2_PSU.2": "+5V_PRE", "J1A.1": "+3V3", "J1A.10": "PZEM_TX_3V3", "J1A.11": "PZEM_RX_3V3", "J1A.17": "DS18B20_DQ", "J1A.2": "+3V3", "J1A.21": "+5V", "J1A.22": "GND", "J1A.4": "RELAY_CTRL", "J1A.5": "BUTTON", "J1B.1": "GND", "J1B.21": "GND", "J1B.22": "GND", "J2.2": "PZEM_RX_5V", "J2.3": "PZEM_TX_5V", "J2.4": "GND", "J3.2": "GND", "J3.3": "RELAY_IN", "J3.4": "RELAY_IN", "J5_PSU.1": "+5V", "J5_PSU.2": "GND", "J6.1": "BUTTON", "J6.2": "GND", "J6_PSU.1": "+5V", "J6_PSU.2": "GND", "J7_PSU.1": "+5V", "J7_PSU.2": "GND", "J8.1": "+5V_IN", "J8.2": "GND", "JP1.1": "+5V_IN", "JP1.2": "+5V", "K1.1": "+5V", "K1.2": "GND", "K1.3": "RELAY_IN", "K1.4": "RELAY_IN", "K1.5": "L_LOAD", "K1.6": "LOAD_L", "K1.7": "N_MAINS", "K1.8": "LOAD_N", "MOV1_PSU.1": "L_FUSED", "MOV1_PSU.2": "N_MAINS", "P1.1": "L_IN", "P1.2": "N_MAINS", "P1.3": "PE", "PE1.1": "PE", "PS1.1": "L_LOAD", "PS1.2": "N_MAINS", "PS1.3": "GND", "PS1.4": "+5V_PRE", "Q1.1": "RELAY_GATE", "Q1.2": "GND", "Q1.3": "RELAY_IN", "R1.1": "RELAY_CTRL", "R1.2": "RELAY_GATE", "R2.1": "RELAY_GATE", "R2.2": "GND", "R4.1": "PZEM_TX_5V", "R4.2": "PZEM_RX_3V3", "R5.1": "PZEM_RX_3V3", "R5.2": "GND", "R8.1": "+3V3", "R8.2": "BUTTON", "R9.1": "+3V3", "R9.2": "DS18B20_DQ", "SW1.1": "BUTTON", "SW1.2": "GND", "TB1.1": "N_MAINS", "TB1.2": "L_IN", "TB2.1": "N_MAINS", "TB2.2": "L_LOAD", "TF1_PSU.1": "L_FUSED", "TF1_PSU.2": "L_LOAD", "TP1.1": "+5V", "TP2.1": "GND", "TP4.1": "RELAY_GATE", "TP5.1": "BUTTON", "U1.1": "+3V3", "U1.10": "PZEM_TX_3V3", "U1.11": "PZEM_RX_3V3", "U1.17": "DS18B20_DQ", "U1.2": "+3V3", "U1.21": "+5V", "U1.22": "GND", "U1.23": "GND", "U1.24": "GND", "U1.4": "RELAY_CTRL", "U1.44": "GND", "U1.5": "BUTTON", "U10.1": "GND", "U10.2": "DS18B20_DQ", "U10.3": "+3V3", "U2.1": "L_LOAD", "U2.2": "N_MAINS", "U2.3": "CT_P", "U2.4": "CT_N", "U2.5": "+5V", "U2.6": "GND", "U2.7": "PZEM_TX_5V", "U2.8": "PZEM_RX_5V", "U9.1": "GND", "U9.10": "GND", "U9.12": "GND", "U9.13": "GND", "U9.14": "+5V", "U9.2": "PZEM_TX_3V3", "U9.3": "PZEM_RX_5V", "U9.4": "GND", "U9.5": "GND", "U9.7": "GND", "U9.9": "GND", "W5V_CARRIER.1": "+5V", "W5V_CARRIER.2": "+5V_IN", "X1.1": "LOAD_L", "X1.2": "LOAD_N", "X1.3": "PE"};

const out={mismatches:[],extra:[],missing:[],nets:{}};
try{
 const pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();
 const page=pages[0].uuid;
 await eda.dmt_EditorControl.openDocument(page);
 await eda.dmt_EditorControl.waitForDocumentReady(page,20000);
 await new Promise(r=>setTimeout(r,1500));
 const raw=await eda.sch_Netlist.getNetlist('JLCEDA');
 const nl=JSON.parse(raw);
 const actual={};
 for(const [uid,comp] of Object.entries(nl.components||{})){
   const ref=comp.props&&comp.props.Designator;
   for(const [pin,inf] of Object.entries(comp.pinInfoMap||{})) actual[ref+'.'+pin]=inf.net||'';
 }
 for(const [k,v] of Object.entries(EXPECTED)){
   const a=actual[k];
   if(a===undefined) out.missing.push(k);
   else if((a||'')!==v) out.mismatches.push({key:k,expected:v,actual:a});
 }
 for(const [k,v] of Object.entries(actual)){
   if(v && !(k in EXPECTED)) out.extra.push({key:k,actual:v});
 }
 const byNet={};
 for(const [k,v] of Object.entries(actual)){ if(!v) continue; (byNet[v]=byNet[v]||[]).push(k); }
 out.nets=byNet;
 const blob=new Blob([raw],{type:'application/json'});
 out.saved=await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/JEFRY PRATAMA/Zed/SMART-PLUG-V2/unified-system-schematic/05_AUTOMATION/work/direct_v2_netlist.json',blob);
 out.summary={mismatches:out.mismatches.length,missing:out.missing.length,extra:out.extra.length,nets:Object.keys(byNet).length};
}catch(e){out.fatal={message:e.message,code:e.code};}
return out;
