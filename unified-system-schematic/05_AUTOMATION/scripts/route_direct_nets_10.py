import json, heapq
from pathlib import Path
ROOT=Path(r"unified-system-schematic")
PLAN=json.loads((ROOT/"05_AUTOMATION/generated/direct_wired_plan.json").read_text(encoding="utf-8"))
GEO=json.loads((ROOT/"05_AUTOMATION/generated/direct_geometry.json").read_text(encoding="utf-8"))
STEP=10; W,H=4676,1900; NX,NY=W//STEP+1,H//STEP+1
def k(x,y): return (max(0,min(NX-1,round(x/STEP))),max(0,min(NY-1,round(y/STEP))))
def xy(k): return (k[0]*STEP,k[1]*STEP)
obst=[]
for ref,g in GEO.items():
    if "bbox" not in g: continue
    b=g["bbox"]; obst.append((b["minX"]-12,b["minY"]-12,b["maxX"]+12,b["maxY"]+12))
pins=set(); rail_cells=set(); rail_pins=set()
for ref,g in GEO.items():
    if "pins" not in g: continue
    for p in g["pins"]:
        pins.add(k(p["x"],p["y"]))
# rail stubs
for c in PLAN["pages"][0]["components"]:
 for pin,net in c.get("pins",{}).items():
  if net not in ("GND","+5V","+3V3","+5V_IN"): continue
  p=next(x for x in GEO[c["ref"]]["pins"] if x["n"]==str(pin))
  rail_pins.add(k(p["x"],p["y"]))
  if p["side"]=="left": ex,ey=p["x"]-40,p["y"]
  elif p["side"]=="right": ex,ey=p["x"]+40,p["y"]
  elif p["side"]=="top": ex,ey=p["x"],p["y"]+40
  else: ex,ey=p["x"],p["y"]-40
  a=k(p["x"],p["y"]); b=k(ex,ey)
  for i in range(min(a[0],b[0]),max(a[0],b[0])+1): rail_cells.add((i,a[1]))
  for j in range(min(a[1],b[1]),max(a[1],b[1])+1): rail_cells.add((a[0],j))
def blocked(n):
    x,y=xy(n)
    for x0,y0,x1,y1 in obst:
        if x0<=x<=x1 and y0<=y<=y1: return True
    return False
def astar(start,goal,occupied):
    if start==goal: return [start]
    pq=[(abs(start[0]-goal[0])+abs(start[1]-goal[1]),0,start)]
    best={start:0}; prev={}
    while pq:
        f,g,n=heapq.heappop(pq)
        if n==goal:
            path=[n]
            while n in prev: n=prev[n]; path.append(n)
            return path[::-1]
        if best.get(n,1e9)<g: continue
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            m=(n[0]+dx,n[1]+dy)
            if m[0]<1 or m[1]<1 or m[0]>=NX-1 or m[1]>=NY-1: continue
            if m==goal: pass
            elif blocked(m) or m in pins or m in rail_cells or m in occupied: continue
            ng=g+1
            if ng<best.get(m,1e9):
                best[m]=ng; prev[m]=n; heapq.heappush(pq,(ng+abs(m[0]-goal[0])+abs(m[1]-goal[1]),ng,m))
    return None
RAIL={"GND","+5V","+3V3","+5V_IN"}
nets={}
for c in PLAN["pages"][0]["components"]:
    for pin,net in c.get("pins",{}).items():
        if net in RAIL: continue
        nets.setdefault(net,[]).append((c["ref"],str(pin)))
occupied=set(); routes=[]
for net,eps in sorted(nets.items()):
    pts=[]
    for r,p in eps:
        g=GEO[r]; pp=next(x for x in g["pins"] if x["n"]==p); pts.append((pp["x"],pp["y"]))
    cx=sum(p[0] for p in pts)/len(pts); cy=sum(p[1] for p in pts)/len(pts)
    root=min(eps,key=lambda rp:(next(x["x"] for x in GEO[rp[0]]["pins"] if x["n"]==rp[1])-cx)**2+(next(x["y"] for x in GEO[rp[0]]["pins"] if x["n"]==rp[1])-cy)**2)
    g=GEO[root[0]]; rp=next(x for x in g["pins"] if x["n"]==root[1]); rk=k(rp["x"],rp["y"])
    wires=[]; tree={rk}
    for ep in eps:
        if ep==root: continue
        g=GEO[ep[0]]; pp=next(x for x in g["pins"] if x["n"]==ep[1]); ek=k(pp["x"],pp["y"])
        path=astar(ek,rk,occupied)
        if not path:
            routes.append({"net":net,"error":"no route","from":ep}); break
        wires.append({"from":ep,"pin":[pp["x"],pp["y"]],"path":[xy(n) for n in path]})
        occupied.update(path); tree.update(path)
    if wires: routes.append({"net":net,"root":root,"wires":wires})
(ROOT/"05_AUTOMATION/generated/direct_routes10.json").write_text(json.dumps({"routes":routes},indent=2),encoding="utf-8")
print(json.dumps({"nets":len(nets),"routes":len(routes),"errors":[r for r in routes if "error" in r],"points":sum(len(w["path"]) for r in routes if "wires" in r for w in r["wires"])},indent=2))
