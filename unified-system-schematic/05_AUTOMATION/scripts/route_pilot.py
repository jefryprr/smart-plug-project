import json, heapq
from pathlib import Path
ROOT=Path(r"unified-system-schematic")
PLAN=json.loads((ROOT/"05_AUTOMATION/generated/direct_wired_plan.json").read_text(encoding="utf-8"))
GEO=json.loads((ROOT/"05_AUTOMATION/generated/direct_geometry.json").read_text(encoding="utf-8"))
STEP=10; W,H=4676,1900; NX,NY=W//STEP+1,H//STEP+1
def k(x,y): return (max(0,min(NX-1,round(x/STEP))),max(0,min(NY-1,round(y/STEP))))
def xy(n): return (n[0]*STEP,n[1]*STEP)
obst=[]
for ref,g in GEO.items():
    if "bbox" not in g: continue
    b=g["bbox"]; obst.append((b["minX"]-8,b["minY"]-8,b["maxX"]+8,b["maxY"]+8))
allpins=set()
for ref,g in GEO.items():
    if "pins" in g:
        for p in g["pins"]: allpins.add(k(p["x"],p["y"]))
def blocked(n):
    x,y=xy(n)
    for x0,y0,x1,y1 in obst:
        if x0<=x<=x1 and y0<=y<=y1: return True
    return False
def escape(ref,pin,net_pins):
    g=GEO[ref]; p=next(p for p in g["pins"] if p["n"]==str(pin))
    dx,dy={"left":(-1,0),"right":(1,0),"top":(0,1),"bottom":(0,-1)}.get(p["side"],(1,0))
    for d in (20,30,40,50,60,80,100):
        n=k(p["x"]+dx*d,p["y"]+dy*d)
        if not blocked(n) and (n not in allpins or n in net_pins): return n,(p["x"],p["y"])
    return k(p["x"]+dx*100,p["y"]+dy*100),(p["x"],p["y"])
def astar(start,goal,blocked_cells):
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
            if m in blocked_cells and m!=goal: continue
            ng=g+1
            if ng<best.get(m,1e9):
                best[m]=ng; prev[m]=n; heapq.heappush(pq,(ng+abs(m[0]-goal[0])+abs(m[1]-goal[1]),ng,m))
    return None
nets={"L_IN":[("P1","1"),("TB1","2"),("F1_PSU","1")],"L_FUSED":[("F1_PSU","2"),("MOV1_PSU","1"),("TF1_PSU","1")]}
out={}
for net,eps in nets.items():
    netpins={k(next(p for p in GEO[r]["pins"] if p["n"]==n)["x"],next(p for p in GEO[r]["pins"] if p["n"]==n)["y"]) for r,n in eps}
    # root = median x
    pts=[]
    for r,n in eps:
        p=next(p for p in GEO[r]["pins"] if p["n"]==n); pts.append((p["x"],p["y"]))
    cx=sorted(p[0] for p in pts)[len(pts)//2]
    root=min(eps,key=lambda rn: abs(next(p["x"] for p in GEO[rn[0]]["pins"] if p["n"]==rn[1])-cx))
    rk,rpin=escape(*root,netpins)
    tree={rk}; wires=[[rpin,xy(rk)]]
    for ep in eps:
        if ep==root: continue
        ek,pin=escape(*ep,netpins)
        path=astar(ek,rk,allpins|set())
        if not path:
            out[net]={"error":"no route","from":ep}; break
        wires.append([pin]+[xy(n) for n in path])
        tree.update(path)
    if net not in out or "error" not in out[net]:
        out[net]={"root":root,"wires":wires}
(ROOT/"05_AUTOMATION/generated/pilot_routes.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print(json.dumps(out,indent=2)[:2000])
