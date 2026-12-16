import json, heapq, math, sys
from pathlib import Path

ROOT=Path(r"unified-system-schematic")
GEOM=json.loads((ROOT/"05_AUTOMATION/work/direct_v3_geometry.json").read_text(encoding="utf-8"))
NETS=json.loads((ROOT/"05_AUTOMATION/generated/direct_v3_nets.json").read_text(encoding="utf-8"))
STEP=5
MINX,MAXX,MINY,MAXY=40,3120,40,1860
NX=(MAXX-MINX)//STEP+1
NY=(MAXY-MINY)//STEP+1

def C(x,y): return (int(round((x-MINX)/STEP)), int(round((y-MINY)/STEP)))
def P(c): return (MINX+c[0]*STEP, MINY+c[1]*STEP)
def inside(c): return 0<=c[0]<NX and 0<=c[1]<NY
def cheb(a,b): return max(abs(a[0]-b[0]),abs(a[1]-b[1]))
def man(a,b): return abs(a[0]-b[0])+abs(a[1]-b[1])

# component body obstacles
blocked=set()
body_bbox={}
for ref,g in GEOM.items():
    if ref.startswith("_"): continue
    if "bbox" not in g: continue
    b=g["bbox"]; body_bbox[ref]=b
    x0,y0=C(b["minX"]-4,b["minY"]-4); x1,y1=C(b["maxX"]+4,b["maxY"]+4)
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            blocked.add((x,y))

# pins
pin_pos={}
pin_net={}
pin_side={}
for ref,g in GEOM.items():
    if ref.startswith("_"): continue
    for p in g.get("pins",[]):
        key=(ref,str(p["n"]))
        pin_pos[key]=(p["x"],p["y"])
        pin_side[key]=p.get("side","left")
# net membership from plan
net_of={}
for c in json.loads((ROOT/"05_AUTOMATION/generated/direct_v3_plan.json").read_text(encoding="utf-8"))["pages"][0]["components"]:
    for pin,net in c["pins"].items():
        net_of[(c["ref"],str(pin))]=net

# symbol geometry for rails
SYM_BBOX={"Power0":(-10,-15,10,-5),"Power180":(-10,5,10,15),"Ground0":(-10,10,10,19),"Ground180":(-10,-19,10,-10)}
def sym_key(sym):
    return sym["type"]+("0" if sym.get("rotation",0)==0 else "180")
def sym_bbox(sym):
    dx0,dy0,dx1,dy1=SYM_BBOX[sym_key(sym)]
    return {"minX":sym["x"]+dx0,"minY":sym["y"]+dy0,"maxX":sym["x"]+dx1,"maxY":sym["y"]+dy1}
def sym_side(sym):
    k=sym_key(sym)
    if k=="Power0": return "bottom"
    if k=="Power180": return "top"
    if k=="Ground0": return "top"
    if k=="Ground180": return "bottom"

# add symbol obstacles and pins
sym_pins={}
for net,groups in NETS["rails"].items():
    for gi,g in enumerate(groups):
        s=g["symbol"]; b=sym_bbox(s)
        x0,y0=C(b["minX"]-3,b["minY"]-3); x1,y1=C(b["maxX"]+3,b["maxY"]+3)
        for x in range(x0,x1+1):
            for y in range(y0,y1+1): blocked.add((x,y))
        key=("SYM:"+g["name"],"1")
        pin_pos[key]=(s["x"],s["y"]); pin_side[key]=sym_side(s); net_of[key]=net
        sym_pins[g["name"]]=key

# reserved pin escape corridors (15 units outward from every pin)
escape_owner={}
for key,net in net_of.items():
    x,y=pin_pos[key]; side=pin_side[key]
    dx,dy={"left":(-1,0),"right":(1,0),"top":(0,1),"bottom":(0,-1)}.get(side,(1,0))
    for d in range(0,16,5):
        c=C(x+dx*d,y+dy*d)
        if inside(c): escape_owner.setdefault(c,set()).add(net)

# occupancy structures
edge_nets={}      # frozenset(cell1,cell2) -> set(net)
cell_nets={}      # cell -> set(net)
cell_dirs={}      # cell -> set('H','V')
cell_ends={}      # cell -> set(net)

def add_segment(net,a,b):
    if a==b: return
    if a[0]!=b[0] and a[1]!=b[1]:
        raise ValueError("non-orthogonal segment")
    d='H' if a[1]==b[1] else 'V'
    x0,y0=a; x1,y1=b
    if x0>x1 or y0>y1: x0,y0,x1,y1=x1,y1,x0,y0
    # add unit edges
    if d=='H':
        for x in range(x0,x1):
            e=frozenset(((x,y0),(x+1,y0)))
            edge_nets.setdefault(e,set()).add(net)
        for x in range(x0,x1+1):
            cell_nets.setdefault((x,y0),set()).add(net)
            cell_dirs.setdefault((x,y0),set()).add('H')
    else:
        for y in range(y0,y1):
            e=frozenset(((x0,y),(x0,y+1)))
            edge_nets.setdefault(e,set()).add(net)
        for y in range(y0,y1+1):
            cell_nets.setdefault((x0,y),set()).add(net)
            cell_dirs.setdefault((x0,y),set()).add('V')

def simplify_cells(cells):
    out=[]
    for c in cells:
        if out and out[-1]==c: continue
        if len(out)>=2:
            a,b=out[-2],out[-1]
            if (a[0]==b[0]==c[0]) or (a[1]==b[1]==c[1]):
                out[-1]=c
                continue
        out.append(c)
    return out

def add_polyline(net,cells):
    verts=simplify_cells(cells)
    for a,b in zip(verts,verts[1:]):
        add_segment(net,a,b)
    for v in verts:
        cell_ends.setdefault(v,set()).add(net)

def escape_cell(key,net):
    x,y=pin_pos[key]; side=pin_side[key]
    dx,dy={"left":(-1,0),"right":(1,0),"top":(0,1),"bottom":(0,-1)}.get(side,(1,0))
    for dist in (15,20,25,30,35,40,50,60):
        c=C(x+dx*dist,y+dy*dist)
        if inside(c) and c not in blocked:
            return c
    c=C(x+dx*80,y+dy*80)
    return c

# A* per net
def astar(start, goals, net, pin_keys, max_expand=400000):
    # goals: set of cells
    if start in goals: return [start]
    gx0=min(g[0] for g in goals); gx1=max(g[0] for g in goals)
    gy0=min(g[1] for g in goals); gy1=max(g[1] for g in goals)
    def h(c):
        dx=0 if gx0<=c[0]<=gx1 else min(abs(c[0]-gx0),abs(c[0]-gx1))
        dy=0 if gy0<=c[1]<=gy1 else min(abs(c[1]-gy0),abs(c[1]-gy1))
        return dx+dy
    # state: (x,y,dir); dir 0=R,1=L,2=U,3=D, 4=start
    start_state=(start[0],start[1],4)
    best={start_state:0}
    prev={}
    pq=[(h(start),0,start[0],start[1],4)]
    dirs=[(1,0),( -1,0),(0,1),(0,-1)]
    expand=0
    while pq:
        f,g,x,y,d=heapq.heappop(pq)
        if best.get((x,y,d),1e18)<g: continue
        expand+=1
        if expand>max_expand: break
        if (x,y) in goals and (x,y)!=start:
            path=[(x,y)]
            st=(x,y,d)
            while st in prev:
                st=prev[st]; path.append((st[0],st[1]))
            return path[::-1]
        for nd,(dx,dy) in enumerate(dirs):
            nx,ny=x+dx,y+dy
            if not (0<=nx<NX and 0<=ny<NY): continue
            nc=(nx,ny)
            if nc in blocked: continue
            # pins of other nets
            conflict=False
            for pk in pin_keys:
                pass
            # occupancy checks
            other=cell_nets.get(nc,set())-{net}
            if other:
                # endpoint of another net => T connection, forbidden
                if cell_ends.get(nc,set())-{net}: continue
                # collinear overlap => forbidden
                e=frozenset(((x,y),nc))
                if edge_nets.get(e,set())-{net}: continue
                # if the cell is interior of a perpendicular segment, crossing allowed
                d_new='H' if dy==0 else 'V'
                dirs_here=cell_dirs.get(nc,set())
                if d_new in dirs_here:
                    # collinear touch, likely overlap; forbid unless it's just a crossing at a bend
                    continue
                crossing=12
            else:
                crossing=0
            # bend cost
            bend=0 if d==4 or d==nd else 2
            ng=g+1+bend+crossing
            st=(nx,ny,nd)
            if ng<best.get(st,1e18):
                best[st]=ng; prev[st]=(x,y,d)
                heapq.heappush(pq,(ng+h(nc),ng,nx,ny,nd))
    return None

# check pin cell blocking: A* only checks blocked, not other pins. Build pin cell sets.
pin_cells_by_net={}
for key,net in net_of.items():
    c=C(*pin_pos[key])
    pin_cells_by_net.setdefault(net,set()).add(c)
# We'll augment blocked per search with other nets' pin cells. Simpler: precompute all pin cells and net.
all_pin_cells={}
for key,net in net_of.items():
    c=C(*pin_pos[key]); all_pin_cells.setdefault(c,set()).add(net)

def pin_blocked(c,net):
    s=all_pin_cells.get(c)
    return bool(s and (s-{net}))

# wrap astar to include pin blocking
def astar2(start,goals,net,pin_keys,max_expand=2000000):
    if start in goals: return [start]
    if net=='BUTTON' and start==C(1255,500):
        print('DEBUG BUTTON start',start,'goals',len(goals),'blocked',start in blocked,'pinblocked',pin_blocked(start,net),'goal_sample',list(goals)[:5])
    gx0=min(g[0] for g in goals); gx1=max(g[0] for g in goals)
    gy0=min(g[1] for g in goals); gy1=max(g[1] for g in goals)
    def h(c):
        dx=0 if gx0<=c[0]<=gx1 else min(abs(c[0]-gx0),abs(c[0]-gx1))
        dy=0 if gy0<=c[1]<=gy1 else min(abs(c[1]-gy0),abs(c[1]-gy1))
        return dx+dy
    start_state=(start[0],start[1],4)
    best={start_state:0}; prev={}
    pq=[(h(start),0,start[0],start[1],4)]
    dirs=[(1,0),(-1,0),(0,1),(0,-1)]
    expand=0
    while pq:
        f,g,x,y,d=heapq.heappop(pq)
        if best.get((x,y,d),1e18)<g: continue
        expand+=1
        if expand>max_expand: break
        if (x,y) in goals and (x,y)!=start:
            path=[(x,y)]; st=(x,y,d)
            while st in prev:
                st=prev[st]; path.append((st[0],st[1]))
            return path[::-1]
        for nd,(dx,dy) in enumerate(dirs):
            nx,ny=x+dx,y+dy
            if not (0<=nx<NX and 0<=ny<NY): continue
            nc=(nx,ny)
            if nc in blocked: continue
            eo=escape_owner.get(nc)
            if eo and (eo-{net}): continue
            if pin_blocked(nc,net): continue
            other=cell_nets.get(nc,set())-{net}
            crossing=0
            if other:
                if cell_ends.get(nc,set())-{net}: continue
                e=frozenset(((x,y),nc))
                if edge_nets.get(e,set())-{net}: continue
                d_new='H' if dy==0 else 'V'
                if d_new in cell_dirs.get(nc,set()): continue
                # a bend on another net's segment could create a T; forbid
                if d!=4 and d!=nd: continue
                crossing=12
            bend=0 if d==4 or d==nd else 2
            ng=g+1+bend+crossing
            st=(nx,ny,nd)
            if ng<best.get(st,1e18):
                best[st]=ng; prev[st]=(x,y,d)
                heapq.heappush(pq,(ng+h(nc),ng,nx,ny,nd))
    if net=='BUTTON' and start==C(1255,500):
        print('DEBUG BUTTON fail expand',expand,'states',len(best),'frontier',len(pq))
        xs=[s[0] for s in best]; ys=[s[1] for s in best]
        print('DEBUG bbox',min(xs),max(xs),min(ys),max(ys),'start',start)
        x0,y0=start
        for yy in range(y0+12,y0-13,-1):
            row=''
            for xx in range(x0-15,x0+16):
                c=(xx,yy)
                if c==start: row+='S'
                elif c in goals: row+='G'
                elif c in blocked: row+='#'
                elif pin_blocked(c,net): row+='P'
                else: row+='.'
            print(row)
    return None

routes=[]
errors=[]

def free_escape(key,net):
    x,y=pin_pos[key]; side=pin_side[key]
    dx,dy={"left":(-1,0),"right":(1,0),"top":(0,1),"bottom":(0,-1)}.get(side,(1,0))
    for dist in (15,20,25,30,35,40,50,60,80):
        c=C(x+dx*dist,y+dy*dist)
        if not inside(c) or c in blocked: continue
        if pin_blocked(c,net): continue
        if cell_nets.get(c,set())-{net}: continue
        return c
    return C(x+dx*100,y+dy*100)

def route_tree(net,label,pin_keys,symbol_key=None):
    # root: symbol if given else pin with min x
    if symbol_key:
        root=symbol_key
    else:
        root=min(pin_keys,key=lambda k:(pin_pos[k][0],pin_pos[k][1]))
    keys=[k for k in pin_keys if k!=root]
    root_esc=free_escape(root,net)
    tree_cells=set()
    # root pin->escape segment
    rp=C(*pin_pos[root])
    # add segment cells along the line
    if rp==root_esc:
        tree_cells.add(rp)
    else:
        # all cells along orthogonal line
        if rp[0]==root_esc[0]:
            for y in range(min(rp[1],root_esc[1]),max(rp[1],root_esc[1])+1): tree_cells.add((rp[0],y))
        elif rp[1]==root_esc[1]:
            for x in range(min(rp[0],root_esc[0]),max(rp[0],root_esc[0])+1): tree_cells.add((x,rp[1]))
        else:
            errors.append({"net":net,"group":label,"error":"non-orthogonal root escape","root":root})
            return
        add_polyline(net,[rp,root_esc])
    routes.append({"net":net,"group":label,"pin":root,"line":[list(P(rp)),list(P(root_esc))],"kind":"root"})
    # sort remaining by distance to root
    keys.sort(key=lambda k:man(C(*pin_pos[k]),root_esc))
    for k in keys:
        esc=free_escape(k,net)
        pc=C(*pin_pos[k])
        # include pin->escape cells in tree? The branch wire will include it.
        path=astar2(esc,tree_cells,net,pin_keys)
        if path is None:
            errors.append({"net":net,"group":label,"pin":k,"error":"no route","from":list(P(esc)),"tree_size":len(tree_cells)})
            continue
        line=[list(P(pc)),list(P(esc))]+[list(P(c)) for c in path[1:]]
        # add segments (only simplified vertices are endpoints)
        add_polyline(net,[pc,esc]+path[1:])
        # add cells to tree
        if pc[0]==esc[0]:
            for y in range(min(pc[1],esc[1]),max(pc[1],esc[1])+1): tree_cells.add((pc[0],y))
        elif pc[1]==esc[1]:
            for x in range(min(pc[0],esc[0]),max(pc[0],esc[0])+1): tree_cells.add((x,pc[1]))
        tree_cells.update(path)
        routes.append({"net":net,"group":label,"pin":k,"line":line,"kind":"branch"})

# Route direct nets sorted by pin count
for net,pins in sorted(NETS["direct"].items(),key=lambda kv:(len(kv[1]),kv[0])):
    keys=[(r,str(p)) for r,p in pins]
    route_tree(net,net,keys)

# Route rails
for net,groups in NETS["rails"].items():
    for g in groups:
        keys=[(r,str(p)) for r,p in g["pins"]]
        sk=sym_pins[g["name"]]
        keys.append(sk)
        route_tree(net,g["name"],keys,symbol_key=sk)

def simplify_line(line):
    pts=[(int(p[0]),int(p[1])) for p in line]
    out=[]
    for p in pts:
        if out and out[-1]==p: continue
        if len(out)>=1:
            # skip if collinear with last two
            if len(out)>=2:
                a,b=out[-2],out[-1]
                if (a[0]==b[0]==p[0]) or (a[1]==b[1]==p[1]):
                    out[-1]=p
                    continue
        out.append(p)
    return [[x,y] for x,y in out]

for r in routes:
    r["line"]=simplify_line(r["line"])

# validation
def seg_points(line):
    pts=[C(*p) for p in line]
    segs=[]
    for a,b in zip(pts,pts[1:]):
        if a[0]!=b[0] and a[1]!=b[1]:
            raise ValueError("diagonal")
        segs.append((a,b))
    return pts,segs

def on_seg_interior(p,a,b):
    if a[0]==b[0]==p[0]:
        return min(a[1],b[1])<p[1]<max(a[1],b[1])
    if a[1]==b[1]==p[1]:
        return min(a[0],b[0])<p[0]<max(a[0],b[0])
    return False

def collinear_overlap(s1,s2):
    a,b=s1; c,d=s2
    if a[1]==b[1]==c[1]==d[1]:
        lo1,hi1=sorted((a[0],b[0])); lo2,hi2=sorted((c[0],d[0]))
        return max(lo1,lo2)<min(hi1,hi2)
    if a[0]==b[0]==c[0]==d[0]:
        lo1,hi1=sorted((a[1],b[1])); lo2,hi2=sorted((c[1],d[1]))
        return max(lo1,lo2)<min(hi1,hi2)
    return False

by_net={}
for r in routes:
    by_net.setdefault((r["net"],r["group"]),[]).append(r)
conflicts=[]
for key,rs in by_net.items():
    pts_all=[]; segs_all=[]
    for r in rs:
        pts,segs=seg_points(r["line"]); pts_all+=pts; segs_all+=segs
    for other_key,ors in by_net.items():
        if other_key==key: continue
        for r2 in ors:
            pts2,segs2=seg_points(r2["line"])
            for s1 in segs_all:
                for s2 in segs2:
                    if collinear_overlap(s1,s2):
                        conflicts.append({"type":"overlap","a":key,"b":other_key,"s1":[list(P(s1[0])),list(P(s1[1]))],"s2":[list(P(s2[0])),list(P(s2[1]))]})
            for p in pts_all:
                for s2 in segs2:
                    if on_seg_interior(p,s2[0],s2[1]):
                        conflicts.append({"type":"endpoint_on_segment","a":key,"b":other_key,"p":list(P(p)),"s2":[list(P(s2[0])),list(P(s2[1]))]})
# dedupe
seen=set(); uniq=[]
for c in conflicts:
    k=json.dumps(c,sort_keys=True)
    if k not in seen: seen.add(k); uniq.append(c)

out={"routes":routes,"errors":errors,"conflicts":uniq[:200],"summary":{"routes":len(routes),"nets":len(set(r["net"] for r in routes)),"groups":len(by_net),"errors":len(errors),"conflicts":len(uniq)}}
(ROOT/"05_AUTOMATION/work/direct_v3_routes.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
print(json.dumps(out["summary"],indent=2))
print("errors",errors[:10])
print("conflicts",uniq[:10])

