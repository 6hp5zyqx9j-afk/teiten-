"""つなぎ目を数で見る: 境目の両がわで、面の高さの段、すき間、重なり"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")); import numpy as np,shapely,city; from shapely.geometry import Polygon,Point,box
C=city.chizu(); W=C["街"]; ST=lambda k,i:sum(i>=w[k] for w in W)-1
S=[]                                                                     # (形, 高さの関数, 街, 種類)
R=(-520,1960,1020,3000); near=lambda b:b[2]>R[0] and b[0]<R[2] and b[3]>R[1] and b[1]<R[3]
def add(p,z,t,k):
    p=p.buffer(0)
    if p.geom_type=="MultiPolygon": p=max(p.geoms,key=lambda q:q.area)
    if p.area>.01 and near(p.bounds): S.append((p,z,t,k))
for r in city.roads(): q=[r.at(d,r.w/2) for d in r.d]+[r.at(d,-r.w/2) for d in r.d[::-1]]; add(Polygon(q),(lambda x,y,r=r:r.h(max(0,min(r.L,r.near(x,y)[0])))),ST("道",r.no),"道")
for j,n in enumerate(C["交差点"]):
    if len(n["p"])>2: add(Polygon(n["p"]),(lambda x,y,z=n["z"]:z),ST("交差点",j),"交差点")
SL={"池","梨園","畑","公園","墓地","農地"}
for j,l in enumerate(C["敷地"]):
    if l["use"] not in SL: add(Polygon(l["p"]),(lambda x,y,z=l["z"]:z),ST("敷地",j),"敷地")
seen={}
for w,s in enumerate(W):
    import json,gzip; D=C if 0 else json.load(gzip.open(city.HERE+"/"+(f"machi/{s['名']}/" if s["名"] else "")+"chizu.json.gz","rt",encoding="utf8"))["自然"]
    for k,L in D.items():
        for kind,F in L:
            for f in F:
                if len(f)>2:
                    P=np.array(f)
                    def z(x,y,P=P): d=np.hypot(P[:,0]-x,P[:,1]-y); v=1/np.maximum(d,1e-3)**2; return float((P[:,2]*v).sum()/v.sum())
                    add(Polygon(P[:,:2]),z,w,"自然")
T=shapely.STRtree([s[0] for s in S]); print("面",len(S)); from collections import Counter
U=[shapely.union_all([shapely.set_precision(s[0],.001) for s in S if s[2]==w]) for w in range(len(W))]
A=[u.area for u in U]; print("広さ",[round(a) for a in A])
for i in range(len(W)):
    for j in range(i): o=U[i].intersection(U[j]); print(W[j]["名"] or "梨野",W[i]["名"],"重なり m2",round(o.area,2),"いちばん大きい",round(max((g.area for g in getattr(o,"geoms",[o])),default=0),2))
B=box(-330,1990,640,2990); allu=shapely.union_all(U); h=B.difference(allu); H=sorted((g for g in getattr(h,"geoms",[h]) if g.area>.02),key=lambda g:-g.area); print("すき間",len(H),[(round(g.area,2),[round(c) for c in g.representative_point().coords[0]]) for g in H[:12]])
D=[]
for i in range(len(W)):
    for j in range(i):
        e=U[i].buffer(.02).intersection(U[j].boundary) if 1 else 0
        for g in getattr(e,"geoms",[e]):
            if g.geom_type!="LineString" or g.length<.3: continue
            c=np.array(g.coords)
            for t in np.arange(.15,g.length,2.): 
                p=g.interpolate(t); q=[S[k] for k in T.query(p.buffer(.06),predicate="intersects")]; a=[s for s in q if s[2]==j]; b=[s for s in q if s[2]==i]
                if a and b:
                    for u in a:
                        for v in b: D.append((abs(u[1](p.x,p.y)-v[1](p.x,p.y)),u[3],v[3],round(p.x,1),round(p.y,1)))
import collections; G=collections.defaultdict(list); [G[a,b].append((d,x,y)) for d,a,b,x,y in D]
for k,v in G.items(): d=np.array([q[0] for q in v]); print(k,len(v),"段の中央",round(np.median(d),3),"95%",round(np.percentile(d,95),3),"最大",tuple(np.round(max(v),2)))
o=U[1].intersection(U[2]); print([(round(g.area,1),[round(c,1) for c in g.representative_point().coords[0]],round(g.length,1)) for g in sorted(getattr(o,"geoms",[o]),key=lambda g:-g.area)[:8]])
for g in H[:3]:
    p=g.representative_point(); print(round(g.area,2),round(g.length,1),[(s[3],s[2],round(s[1](p.x,p.y),2)) for s in (S[k] for k in T.query(g.buffer(.05),predicate="intersects"))][:8])
for g in sorted(getattr(o,"geoms",[o]),key=lambda g:-g.area)[:4]:
    p=g.representative_point(); print([(s[3],s[2]) for s in (S[k] for k in T.query(p,predicate="intersects"))])
