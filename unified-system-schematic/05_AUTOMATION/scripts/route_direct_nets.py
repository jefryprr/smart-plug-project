import json, math, heapq
from pathlib import Path

ROOT=Path(r"unified-system-schematic")
PLAN=json.loads((ROOT/"05_AUTOMATION/generated/direct_wired_plan.json").read_text(encoding="utf-8"))
GEO=json.loads((ROOT/"05_AUTOMATION/generated/direct_geometry.json").read_text(encoding="utf-8"))
STEP=10
W,H=4676,1900
NX,NY=W//STEP+1,H//STEP+1

def key(x,y): return (round(x/STEP),round(y/STEP))
def xy(k): return (k[0]*STEP,k[1]*STEP)

# body obstacles
obst=[]
for ref,g in GEO.items():
    if "bbox" not in g: continue
    b=g["bbox"]
    obst.append((b["minX"]-18,b["minY"]-18,b["maxX"]+18,b["maxY"]+18,ref))
def blocked(k):
    x,y=xy(k)
    for x0,y0,x1,y1,ref in obst:
        if x0<=x<=x1 and y0<=y<=y1: return True
    return False

def escape(ref,pin):
    g=GEO[ref]; p=next(p for p in g["pins"] if p["n"]==str(pin))
    side=p["side"]
    dx,dy={"left":(-1,0),"right":(1,0),"top":(0,1),"bottom":(0,-1)}.get(side,(1,0))
    for d in (40,50,60,70,80,100):
        k=key(p["x"]+dx*d,p["y"]+dy*d)
        if not blocked(k): return k,(p["x"],p["y"])
    k=key(p["x"]+dx*100,p["y"]+dy*100); return k,(p["x"],p["y"])

def astar(start,goal,tree,occupied,net_pins):
    # state (k, dir) dir 0..3, 4 none
    def h(k): return abs(k[0]-goal[0])+abs(k[1]-goal[1])
    pq=[(h(start),0,start,4)]
    best={(start,4):0}; prev={}
    while pq:
        f,g,k,d=heapq.heappop(pq)
        if k==goal:
            path=[k]
            while (k,d) in prev:
                k,d=prev[(k,d)]; path.append(k)
            return path[::-1]
        if best.get((k,d),1e9)<g: continue
        x,y=xy(k)
        for nd,(dx,dy) in enumerate(((1,0),(-1,0),(0,1),(0,-1))):
            nk=(k[0]+dx,k[1]+dy)
            if nk[0]<1 or nk[1]<1 or nk[0]>=NX-1 or nk[1]>=NY-1: continue
            if (blocked(nk) or (nk in net_pins and nk not in tree) or (nk in occupied and nk not in tree)) and nk!=goal: continue
            if nk in tree: cost=0.15
            else: cost=1.0
            if d!=4 and nd!=d: cost+=2.5
            ng=g+cost
            st=(nk,nd)
            if ng<best.get(st,1e9):
                best[st]=ng; prev[st]=(k,d)
                heapq.heappush(pq,(ng+h(nk),ng,nk,nd))
    return None

RAIL={"GND","+5V","+3V3","+5V_IN"}
nets={}
for c in PLAN["pages"][0]["components"]:
    for pin,net in c.get("pins",{}).items():
        if net in RAIL: continue
        nets.setdefault(net,[]).append((c["ref"],str(pin)))

routes=[]
junctions=[]
occupied=set()
all_pins=set()
for ref,g in GEO.items():
    if "pins" in g:
        for p in g["pins"]: all_pins.add(key(p["x"],p["y"]))
for net,endpoints in sorted(nets.items()):
    # medoid root
    pts=[]
    for r,p in endpoints:
        g=GEO[r]; pp=next(x for x in g["pins"] if x["n"]==p); pts.append((pp["x"],pp["y"]))
    cx=sum(p[0] for p in pts)/len(pts); cy=sum(p[1] for p in pts)/len(pts)
    root=min(endpoints,key=lambda rp: (next(x["x"] for x in GEO[rp[0]]["pins"] if x["n"]==rp[1])-cx)**2+(next(x["y"] for x in GEO[rp[0]]["pins"] if x["n"]==rp[1])-cy)**2)
    rk,rpin=escape(*root)
    tree={rk}
    occupied.add(rk)
    wires=[[ (rpin[0],rpin[1]), xy(rk) ]]
    for ep in endpoints:
        if ep==root: continue
        ek,pin=escape(*ep)
        path=astar(ek,rk,tree,occupied,all_pins)
        if not path:
            # try nearest tree cell
            best=None
            for tk in tree:
                pp=astar(ek,tk,tree,occupied,all_pins)
                if pp and (best is None or len(pp)<len(best)): best=pp
            path=best
        if not path:
            routes.append({"net":net,"error":"no route","from":ep}); continue
        pts=[(pin[0],pin[1])]+[xy(k) for k in path]
        wires.append(pts)
        tree.update(path)
        occupied.update(path)
        occupied.add(ek)
        if path[-1]!=rk:
            junctions.append(xy(path[-1]))
    routes.append({"net":net,"root":root,"wires":wires})
(ROOT/"05_AUTOMATION/generated/direct_routes.json").write_text(json.dumps({"routes":routes,"junctions":junctions},indent=2),encoding="utf-8")
print(json.dumps({"nets":len(nets),"routes":len(routes),"junctions":len(junctions),"errors":[r for r in routes if "error" in r]},indent=2))
