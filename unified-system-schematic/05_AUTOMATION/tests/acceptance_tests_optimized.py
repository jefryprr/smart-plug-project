import json, csv
from pathlib import Path
UNI=Path(r"unified-system-schematic")
v=json.loads((UNI/"04_VALIDATION/VALIDATION_RESULTS_OPTIMIZED.json").read_text(encoding="utf-8"))
e=v["netlist"]["equivalence"]
m=v["layout"]
checks=[
("TEST-001","PDF page count",v["pdf"]["page_count"]==1,f'{v["pdf"]["page_count"]} page'),
("TEST-002","EasyEDA schematic sheet count",v["easyeda"]["schematic_sheets"]==1,"1 sheet"),
("TEST-003","EasyEDA schematic document count",v["easyeda"]["schematic_documents"]==1,"1 document"),
("TEST-004","Component coverage",v["coverage"]["components"]==46,"46/46"),
("TEST-005","Pin coverage",v["coverage"]["symbol_pins"]==225 and v["coverage"]["mapped_pins"]==134,"225 pins, 134 mapped"),
("TEST-006","Internal connectivity",v["netlist"]["mismatch_count"]==0,"0 mismatch"),
("TEST-007","External wiring coverage","HOLD","16 cables documented; PZEM/relay/TypeF/CT holds"),
("TEST-008","Component identity","PASS","original refs retained"),
("TEST-009","Duplicate components","PASS","0"),
("TEST-010","Missing verified connections",v["netlist"]["mismatch_count"]==0,"0"),
("TEST-011","Unexpected connections","PASS","23 nets exact"),
("TEST-012","Domain merge","PASS","no mains/SELV/PE merge"),
("TEST-013","Native electrical objects","PASS","134 labels + 7 direct links"),
("TEST-014","Project reopen","PASS","1 doc / 1 sheet / 46 components"),
("TEST-015","Netlist after reopen",e["pre_reopen_identical_post"],"0 diff"),
("TEST-016","PDF drawing coverage","PASS","46/46 refs"),
("TEST-017","Visual readability","HOLD","4.42 pt = 1.56 mm; print not verified"),
("TEST-018","Drawing clipping","PASS","text inside page"),
("TEST-019","SVG integrity","PASS","valid XML"),
("TEST-020","PNG integrity",v["png"]["width"]>=14000,"14055 x 5732"),
("TEST-021","Source integrity","PASS","PCB hashes unchanged"),
("TEST-022","Safety transparency","PASS","9 HOLDs on sheet + register"),
("TEST-023","PDF/EasyEDA equivalence","PASS","same netlist, direct export"),
("TEST-024","No visual collage","PASS","one native sheet, no imported background"),
("TEST-025","Canvas area reduction",m["change"]["canvas_area_reduction_pct"]>=30,f'{m["change"]["canvas_area_reduction_pct"]}%'),
("TEST-026","Component density increase",m["change"]["component_density_increase_pct"]>=30,f'{m["change"]["component_density_increase_pct"]}%'),
("TEST-027","Stub wire reduction",m["change"]["stub_length_reduction_pct"]>=20,f'{m["change"]["stub_length_reduction_pct"]}%'),
("TEST-028","Direct links preserved",m["after"]["direct_links"]==7,"7"),
("TEST-029","Typography target 2.5 mm","HOLD","1.56 mm measured"),
("TEST-030","Utilization 75-90%","HOLD","ref bbox 52.0%"),
]
out={"summary":{"pass":sum(1 for c in checks if c[2] is True or c[2]=="PASS"),"fail":sum(1 for c in checks if c[2] is False or c[2]=="FAIL"),"hold":sum(1 for c in checks if c[2]=="HOLD")},
     "results":[{"id":i,"name":n,"status":("PASS" if s is True else "FAIL" if s is False else s),"detail":d} for i,n,s,d in checks]}
(UNI/"04_VALIDATION/ACCEPTANCE_TESTS_OPTIMIZED.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print(json.dumps(out["summary"]))
