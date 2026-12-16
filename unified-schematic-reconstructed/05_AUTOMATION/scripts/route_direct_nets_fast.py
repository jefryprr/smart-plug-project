import json, heapq, math
from pathlib import Path
ROOT=Path(r"unified-system-schematic")
PLAN=json.loads((ROOT/"05_AUTOMATION/generated/direct_wired_plan.json").read_text(encoding="utf-8"))
GEO=json.loads((ROOT/"05_AUTOMATION/generated/direct_geometry.json").read_text(encoding="utf-8"))
STEP=20
W,H=4676,1900
NX,NY=W//STEP+1,H//STEP+1
def k(x,y): return (max(0,min(NX-1,round(x/STEP))),max(0,min(NY-1,round(y/STEP))))
def xy(k): return (k[0]*STEP,k[1]*STEP)
obst=[]
for ref,g in GEO.items():
    if "bbox" not in g: continue
    b=g["bbox"]; obst.append((b["minX"]-20,b["minY"]-20,b["maxX"]+20,b["maxY"]+20))
pins=set()
for ref,g in GEO.items():
    if "pins" in g:
        for p in g["pins"]: pins.add(k(p["x"],p["y"]))
def blocked(n):
    x,y=xy(n)
    for x0,y0,x1,y1 in obst:
        if x0<=x<=x1 and y0<=y<=y1: return True
    return False
def escape(ref,pin):
    g=GEO[ref]; p=next(p for p in g["pins"] if p["n"]==str(pin))
    dx,dy={"left":(-1,0),"right":(1,0),"top":(0,1),"bottom":(0,-1)}.get(p["side"],(1,0))
    for d in (40,60,80,100,120):
        n=k(p["x"]+dx*d,p["y"]+dy*d)
        if not blocked(n): return n,(p["x"],p["y"])
    return k(p["x"]+dx*120,p["y"]+dy*120),(p["x"],p["y"])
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
            if (blocked(m) or (m in pins and m!=goal) or (m in occupied and m!=goal)) and m!=goal: continue
            ng=g+(0.2 if m in occupied else 1.0)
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
    rk,rpin=escape(*root); wires=[[rpin,xy(rk)]]
    tree={rk}; tree.update([rk])
    for ep in eps:
        if ep==root: continue
        ek,pin=escape(*ep)
        path=astar(ek,rk,occupied-tree if False else occupied)
        if not path:
            # fallback: ignore occupancy
            path=astar(ek,rk,set())
        if not path:
            routes.append({"net":net,"error":"no route","from":ep}); continue
        wires.append([pin]+[xy(n) for n in path])
        occupied.update(path); occupied.add(ek); tree.update(path)
    routes.append({"net":net,"root":root,"wires":wires})
(ROOT/"05_AUTOMATION/generated/direct_routes.json").write_text(json.dumps({"routes":routes},indent=2),encoding="utf-8")
print(json.dumps({"nets":len(nets),"errors":[r for r in routes if "error" in r],"points":sum(len(w) for r in routes if "wires" in r for w in r["wires"])},indent=2))
