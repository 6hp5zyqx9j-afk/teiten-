"""下屋（1階だけの低い屋根）と2階の、雨どいのつなぎ。上の屋根→下の屋根→軒どい→たてどい→地面 まで切れずに下ろす。
   窓、設備、塀、人の通り道をよけて場所を選び、どこにも通せない家はもとの形のまま残す。
   dotsくんの案（R114〜R115）を、街の全部の家で使えるように直した物"""
import math,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
def bar(*args,**kw):
    from michi import bar as put
    return put(*args,**kw)
RAD=.032
def begin(P,L,R1,R2):
    ex={k:d for k,d in zip("LRBF",(R2[0]-R1[0],R1[1]-R2[1],R2[2]-R1[2],R1[3]-R2[3])) if d>.05}
    P._gd=None
    if L<3 or len(ex)!=1 or "F" in ex or not getattr(P,"l",None) or P.l.get("use")!="家":return
    P._gd=dict(fc=next(iter(ex)),R1=R1,R2=R2,start=mark(P),gutter=None,roof_faces=[],upper=[],side=[],result=[])
def mark(P):
    # ireru.Rec records local polygon faces in P.F; it intentionally has no
    # Mesh.f/Mesh.v. This is the actual walkable-house exporter.
    if isinstance(getattr(P,"F",None),list) and not hasattr(P.M,"f"):
        return ("rec",len(P.F))
    return {m:len(f) for m,f in P.M.f.items()}
def local(P,p):
    x,y,z=p;dx=x-P.x;dy=y-P.y
    return (dx*P.c+dy*P.s,-dx*P.s+dy*P.c,z-P.z)
def faces(P,start,end=None):
    if isinstance(start,tuple) and start[0]=="rec":
        for i in range(start[1],len(P.F) if end is None else end[1]):
            mat,q=P.F[i];yield ((mat,i),q)
        return
    for mat,F in P.M.f.items():
        for i in range(start.get(mat,0),len(F) if end is None else end.get(mat,0)):
            yield ((mat,i),[local(P,P.M.v[mat][j]) for j in F[i]])
def gutter(P,fc,D,a,b,roof_start,roof_end,gstart,gend):
    G=getattr(P,"_gd",None)
    if G is None or fc!=G["fc"]:return
    G["gutter"]=(D,a,b); G["roof_faces"]=[p for key,p in faces(P,roof_start,roof_end) if key[0].startswith("屋根_")]
    G["gutter_keys"]={key for key,p in faces(P,gstart,gend)}
def upper(P,D,w,ze,lo,end):
    G=getattr(P,"_gd",None)
    if G is None or lo<=1:return False
    G["upper"].append((D,w,ze,lo,end));return True
def side(P,o,a,b):
    G=getattr(P,"_gd",None)
    if G is None or G["fc"]!=("L" if o<0 else "R"):return False
    G["side"].append((a,b));return True
def bvh(F):
    v=[];f=[]
    for p in F:
        if len(p)<3:continue
        q=[Vector(a) for a in p];off=len(v)
        for t in tessellate_polygon([q]):
            ids=[k if isinstance(k,int) else q.index(k) for k in t]
            a,b,c=[q[i] for i in ids]
            if (b-a).cross(c-a).length>1e-10:f.append(tuple(off+i for i in ids))
        v+=q
    return BVHTree.FromPolygons(v,f,all_triangles=True) if f else None
def top(T,x,y,z=4.,end=-.15):
    if T is None:return None
    p,n,i,d=T.ray_cast((x,y,z),(0,0,-1),max(0,z-end))
    return p.z if i is not None else None
def polyline(points,r=RAD,n=8,cap=False):
    """同じ断面環を使う連続した樋。折れ点のすき間なし。"""
    p=[Vector(q) for q in points];D=[(b-a).normalized() for a,b in zip(p,p[1:])]
    R=[];V=Vector((0,0,1)); U=next((d.cross(V).normalized() for d in D if d.cross(V).length>.01),Vector((1,0,0)))
    for i,q in enumerate(p):
        d=D[0] if i==0 else D[-1] if i==len(p)-1 else (D[i-1]+D[i]).normalized()
        # 下降面内の曲げでも円断面を持つ、固定横方向を選ぶ
        u=(U-d*d.dot(U)).normalized();v=d.cross(u).normalized()
        s=1. if i==0 or i==len(p)-1 else 1/max(.5,d.dot(D[i-1]))
        R.append([tuple(q+r*(math.cos(t*math.tau/n)*u+s*math.sin(t*math.tau/n)*v)) for t in range(n)])
    F=[[a[i],a[(i+1)%n],b[(i+1)%n],b[i]] for a,b in zip(R,R[1:]) for i in range(n)]
    if cap:F.extend([R[0][::-1],R[-1]])
    return F
def inside(P,x,y):
    pp=P.p(x,y,0);x,y=pp[:2];Q=P.l["p"]
    return bool(sum(1 for a,b in zip(Q,Q[1:]+Q[:1]) if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])%2)
def clear(T,F):
    B=bvh(F)
    return bool(B) and not T.overlap(B)
def lower_candidate(P,G,obs,ground):
    D,a,b=G["gutter"];fc=G["fc"];R=G["R1"];lr=fc in "LR";s=-1 if fc in "LB" else 1;ax=1 if lr else 0; wall=R["LRBF".index(fc)]
    u0,u1=R[2:] if lr else R[:2];gcoord=a[0 if lr else 1];gz=a[2]
    fn=lambda q,u,z: (q,u,z) if lr else (u,q,z)
    # 旧配管位置を基準に、端から順に窓をよける。窓側の家具は動かさない。
    prefs=[u0+.12,u1-.12]+[u0+.25+i*.15 for i in range(max(0,int((u1-u0-.5)/.15))+1)]
    W=[(m["u0"]-.18,m["u1"]+.18) for m in P.D["mado"] if m["f"]==0 and m["face"]==fc]
    W+= [(P.gx-.9,P.gx+.9)] if fc=="F" else []
    oldpath=[];reasons={}
    for u in sorted(set(prefs),key=lambda v:(min(abs(v-u0-.12),abs(v-u1+.12)),v)):
        if not u0+.08<u<u1-.08 or any(x<u<y for x,y in W):reasons["window"]=reasons.get("window",0)+1;continue
        wcoord=wall+s*.10; tail=wall+s*.24
        # Keep a narrow lateral/rear walkway rather than extend an elbow into it.
        # The lot polygon is exact, not the nominal rectangular width.
        Q=[local(P,(x,y,P.z)) for x,y in P.l["p"]]
        axis=0 if lr else 1; transverse=1-axis; ends=[]
        for a0,b0 in zip(Q,Q[1:]+Q[:1]):
            if min(a0[transverse],b0[transverse])<=u<=max(a0[transverse],b0[transverse]) and abs(a0[transverse]-b0[transverse])>1e-8:
                t=(u-a0[transverse])/(b0[transverse]-a0[transverse]);ends.append(a0[axis]+t*(b0[axis]-a0[axis]))
        if not ends:reasons["lot"]=reasons.get("lot",0)+1;continue
        border=max(ends) if s>0 else min(ends); width=abs(border-wall)
        # Actual mesh cross-section checks: a fence or hedge is often inside the lot line.
        # Test the low outlet's prospective footprint before choosing the projecting elbow.
        def walk_room(q0,z):
            p=Vector(fn(q0+s*(RAD+.006),u,z));dv=Vector(fn(s,0,0))
            limit=abs(border-q0)-RAD-.006
            if limit<=0:return 0.
            hit,_,i,d=obs.ray_cast(p,dv,limit)
            return min(limit,d) if i is not None else limit
        narrow=width-.272<1.0 or min(walk_room(tail,z) for z in (.07,.12,.20))<.58
        if narrow:tail=wcoord=wall+s*.085
        if width-abs(tail-wall)-RAD<.70 or min(walk_room(tail,z) for z in (.07,.12,.20))<.50:
            reasons["walk_width"]=reasons.get("walk_width",0)+1;continue
        h=top(ground,*fn(tail,u,0)[:2],z=.18,end=-.7)
        if h is None or not -.2<h<.09:reasons["ground"]=reasons.get("ground",0)+1;continue
        # gutter centre in its lower third -> drop below fascia -> inward under eave.
        # Discharge elbow points outward above actual ground, not an invented buried connection.
        pts=[fn(gcoord,u,gz-.015),fn(gcoord,u,gz-.18),fn(gcoord-s*.11,u,gz-.29),fn(wcoord+s*.10,u,gz-.34),fn(wcoord,u,gz-.46),fn(wcoord,u,h+.23)]+([fn(wcoord,u,h+.085)] if narrow else [fn(wcoord+s*.035,u,h+.13),fn(tail,u,h+.085)])
        F=polyline(pts)
        if not all(inside(P,p[0],p[1]) for f in F for p in f):reasons["lot"]=reasons.get("lot",0)+1;continue
        if not clear(obs,F):reasons["mesh"]=reasons.get("mesh",0)+1;continue
        # Brackets at unoccluded wall coordinates; touching the wall is intentional.
        # Do not insert at windows/doors, only attach between solid wall and tube.
        brackets=[]
        for z in (1.10,2.05):
            p=fn(wall,u,z);q=fn(wcoord,u,z)
            # crossbar ends at the centreline of the pipe: overlapping mount only, 12mm diameter.
            brackets.append((p,q))
        return {"ok":True,"fc":fc,"gutter":(a,b),"points":pts,"ground":h,"r":RAD,"brackets":brackets,"rejected":reasons,"lot_gap":width,"lot_remaining_at_foot":width-abs(tail-wall)-RAD,"straight_terminal":narrow,"mesh_walk_room_m":min(walk_room(tail,z) for z in (.07,.12,.20))}
    return {"ok":False,"fc":fc,"rejected":reasons,"reason":"no collision-free eave-to-ground route"}
def finish(P):
    G=getattr(P,"_gd",None)
    if G is None:return
    # No incomplete gutter layout is published: preserve old pieces on any local HOLD.
    if not G["gutter"]:return
    records=list(faces(P,G["start"]));exclude=G["gutter_keys"]
    # Rec leaves the outer shell boxes out and adds the window-holed walls later.
    # Use the identical old box faces as virtual occupancy only; never append
    # these to the exported house. Thus placement choices match the street mesh.
    if isinstance(G["start"],tuple):
        for idx,(mat,(x0,x1,y0,y1),z0,z1) in enumerate(getattr(P,"kabe",None) or []):
            A=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
            FF=[ [(*p,z0),(*q,z0),(*q,z1),(*p,z1)] for p,q in zip(A,A[1:]+A[:1])]+[[(*p,z1) for p in A]]
            records.extend(((("recwall",idx*5+i),f) for i,f in enumerate(FF)))
    obs=bvh([p for k,p in records if k not in exclude])
    import saka
    ground_faces=[[local(P,(x,y,P.l["z"]-.012)) for x,y in f] for f in saka.holes(P.l,P.l["p"])]
    for (m,i),p in records:
        if m in ("地面","土間","道_古い","土","砕石","芝生","側溝","歩道","段石","基礎") and len(p)>2 and max(q[2] for q in p)<.10:
            ground_faces.append(p)
    ground=bvh(ground_faces)
    # Add actual roof-to-roof outlets above real tile/slate peaks, not approximate height.
    R=bvh(G["roof_faces"]);upp=[];queued=[]
    for D,w,ze,lo,end in G["upper"]:
        fc=G["fc"];s=-1 if fc in "LB" else 1;lr=fc in "LR"
        for reach in (.32,.24,.17):                       # 下の屋根が浅い家は、口を短く
            dest=(w[0]+s*reach,w[1]) if lr else (w[0],w[1]+s*reach)
            probes=[(w[0]+(dest[0]-w[0])*i/24+dx,w[1]+(dest[1]-w[1])*i/24+dy) for i in range(25) for dx,dy in ((0,0),(.045,0),(-.045,0),(0,.045),(0,-.045))]
            hits=[top(R,x,y,9.) for x,y in probes];endh=top(R,*dest,9.);starth=top(R,*w,9.)
            ok=all(h is not None for h in hits) and endh is not None and starth is not None
            if ok:
                target=max(hits)+.050
                pts=[(*w,ze-.5),(*w,target+.07),(*dest,target)]
                F=polyline(pts)
                # 上の継ぎ目だけは、もとの管と重なってよい。残りは、できている面ぜんぶと照らす
                ok=pts[0][2]>pts[1][2]+.08 and clear(obs,polyline([(w[0],w[1],pts[0][2]-.060),*pts[1:]]))
            if ok: break
        if not ok:
            upp.append({"ok":False,"w":w,"reason":"roof edge/obstacle/no sufficient clearance","probe_misses":sum(h is None for h in hits),"probe_range":(min((h for h in hits if h is not None),default=None),max((h for h in hits if h is not None),default=None))});continue
        # Short socket over the old angled/vertical joint avoids a visible mismatch
        # between original five-sided ring and the new continuous octagonal tube.
        joint=polyline([(*w,ze-.47),(*w,ze-.55)],.037,8)
        F=F+joint;queued.extend((D,f) for f in F)
        upp.append({"ok":True,"points":pts,"roof_max":max(hits),"roof_at_end":endh,"r":RAD})
        # Include accepted upper parts before the lower outlet check.
        records.extend(((("up",i),f) for i,f in enumerate(F)))
    obs=bvh([p for k,p in records if k not in exclude])
    lower=lower_candidate(P,G,obs,ground)
    ok=lower["ok"] and all(a["ok"] for a in upp)
    if ok:
        D=G["gutter"][0]
        queued.extend((D,f) for f in polyline(lower["points"]))
        for m,f in queued:P.poly(m,f)
        for a,b in lower["brackets"]:bar(P,D,a,b,.006,4)
    else:
        # All-or-nothing per dwelling. Reinsert exact originals, not a partial system.
        for D,w,ze,lo,end in G["upper"]:
            bar(P,D,(*w,ze-.5),(*w,lo),RAD,5);bar(P,D,(*w,lo),end,RAD,5)
        for a,b in G["side"]:
            x,y,_=a;o=-1 if G["fc"]=="L" else 1;wall=x-o*.07
            bar(P,"雨どい",a,b,.045,5)
            P.box("雨どい",min(wall,wall+o*.13),max(wall,wall+o*.13),y-.06,y+.06,1,1.03,bottom=True)
    G["result"]={"accepted":ok,"lower":lower,"upper":upp}
