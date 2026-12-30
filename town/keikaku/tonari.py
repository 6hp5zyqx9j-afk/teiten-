"""となりの街とのつなぎ目。もう出来ている街の表（chizu.json.gz）を読み、新しい街の設計に渡す: どこまで出来ているか、道の口（場所、向き、高さ、傾き、幅）、端の地面。
   出来ている街は動かさない。新しい街が、口から続きを引き、地面をなじませる（../HIROGERU.md）"""
import os,json,gzip,math,numpy as np,shapely
from shapely.geometry import LineString,Polygon,Point,box
HERE=os.path.dirname(os.path.abspath(__file__)); T=250; NATURAL={"池","梨園","畑","公園","墓地","農地"}
def basho(n): return os.path.join(HERE,"..",*(["machi",n] if n else []))
class Michi:
    """となりの街の道。こちらの敷地が面してよい"""
    def __init__(s,e,tag): s.q=-np.array(e["q"]); s.nrm=-np.array(e["n"]); s.z=np.array(e["z"]); s.w=e["w"]; s.name=e.get("name",""); s.kind=e.get("kind","道"); s.era=e.get("era",""); s.walk=e.get("walk",0); s.tag=tag; s.p=s.q; s.t=[0.,0.]; s.d=np.maximum(np.hypot(*np.diff(s.q,axis=0).T),.05); s.len=float(s.d.sum()); s.strip=Polygon(np.vstack([s.q+s.nrm*s.w/2,(s.q-s.nrm*s.w/2)[::-1]])).buffer(0)
def yomu(names,W,hiroi=420):
    """W=(西,南,東,北) のまわりにある、となりの街の物"""
    area=box(W[0]-hiroi,W[1]-hiroi,W[2]+hiroi,W[3]+hiroi); hako=[]; men=[]; doro=[]; O=dict(michi=[],kado=[],shiki=[],kuchi=[],jimen=[],hashira=[],midori=[],uchi=[])
    for n in names:
        X=json.load(gzip.open(os.path.join(basho(n),"chizu.json.gz"),"rt",encoding="utf8")); a,b,c,d=X.get("masu",[-8,-8,7,7]); H=box(-(c+1)*T,-(d+1)*T,-a*T,-b*T); hako.append(H if not n else shapely.union_all([shapely.set_precision(Polygon([(-q[0],-q[1]) for q in f]).buffer(0),.001) for L in X["自然"].values() for _,F in L for f in F]))      # 梨野は四角ぜんぶ出来ている。となりの街は、端の作りかけの街区を残してある
        z=np.load(os.path.join(basho(n),"takasa.npz")); o=z["o"]; O["jimen"].append((z["z"]/50.,float(o[0]),float(o[2] if len(o)>2 else o[0]),float(o[1]),H.bounds))
        E=[]
        for i,e in enumerate(X["道"]):
            m=Michi(e,f"{n}:{i}"); E.append(m)
            if m.kind=="高" or not m.strip.intersects(area): continue
            men.append(m.strip)
            O["uchi" if H.contains(m.strip) else "michi"].append(m)
        for k in X["交差点"]:
            p=Polygon(-np.array(k["p"])) if len(k["p"])>2 else None; c=Point(-k["c"][0],-k["c"][1])
            if not area.contains(c): continue
            if p is not None: p=p.buffer(0); men.append(p); O["kado"].append((p,k["z"]))
            if len(k["e"])==1 and not H.contains(c):
                i,j=k["e"][0]; m=E[i]; q,h=(m.q[::-1],m.z[::-1]) if j==0 else (m.q,m.z); v=q[-1]-q[-2]; l=float(np.hypot(*v)); g=(h[-1]-h[-2])/max(l,.5)
                if m.kind=="道": O["kuchi"].append(dict(p=q[-1].copy(),v=v/l,z=float(h[-1]),g=float(max(-.04,min(.04,g))),w=m.w,name=m.name,era=m.era,tag=m.tag))
        for u in X.get("口",()):
            if area.contains(Point(-u["p"][0],-u["p"][1])): O["kuchi"].append(dict(u,p=-np.array(u["p"]),v=-np.array(u["v"]),tag=""))
        for l in X["敷地"]:
            p=Polygon(-np.array(l["p"])).buffer(0)
            if not p.intersects(area): continue
            if l["use"] in NATURAL: doro.append(p); g=p.difference(H); O["midori"]+=[(k,l["name"] if l.get("name")=="塚山公園" else l["use"]) for k in getattr(g,"geoms",[g]) if k.geom_type=="Polygon" and k.area>.05]
            else: men.append(p); O["shiki"].append((p,l["z"]))
        for c in X["電柱"]:
            for p in(c[0],c[-1]):
                if not H.contains(Point(-p[0],-p[1])) and area.contains(Point(-p[0],-p[1])): O["hashira"].append(p)
    f=lambda L:shapely.union_all([shapely.set_precision(p,.001) for p in L]).buffer(.002)
    O["men"]=f(hako+men).buffer(.06).buffer(-.06); O["own"]=f([O["men"]]+doro).buffer(.06).buffer(-.06); O["hako"]=shapely.union_all(hako); return O
def najimu(C,H,TO,haba=230,soto=55):
    """端の地面を、出来ている街の地面になじませる。相手の端から soto までは相手の値、そこから haba かけて自分の値へ"""
    from scipy.ndimage import map_coordinates; W=np.zeros(H.shape); D=np.zeros(H.shape)
    for z,ox,oy,s,(a,b,c,d) in TO["jimen"]:
        def at(e,n): return map_coordinates(z,[(-n-oy)/s,(-e-ox)/s],order=1,mode="nearest")
        e,n=np.clip(C.EE,a-soto,c+soto),np.clip(C.NN,b-soto,d+soto); k=np.hypot(C.EE-e,C.NN-n); w=C.ss(1-k/haba)
        i=map_coordinates(H,[((n-C.AN[0])/C.STEP),((e-C.AE[0])/C.STEP)],order=1,mode="nearest"); g=at(e,n)-i; W+=w**3; D+=w**4*g
    return H+np.where(W>0,D/np.maximum(W,1e-9),0)
def ukeru(TO,ROADS,W,line,nobi=150,uke=None):
    """街ごとに切った道の一覧。もとの線（どの街でも同じ）を受け持つ範囲で切り、両はしを口にぴったり合わせる。相手の細い道の口は、まっすぐのばして最初の道に当てる"""
    g=box(W[0]-nobi,W[1]-nobi,W[2]+nobi,W[3]+nobi) if not uke else box(*uke); own=TO["own"] if TO else None; g=g.difference(own) if TO else g; K=TO["kuchi"] if TO else []; used=set(); out=[]
    for r in ROADS:
        L=LineString(line(r)[:,:2]).intersection(g); mae=[LineString(m.q).buffer(13,cap_style="flat") for m in TO["michi"]+TO["uchi"] if m.name==r[0]] if TO and r[0] else []
        if mae: L=L.difference(shapely.union_all(mae))                     # 相手がもう引いた所は、少し曲げてあっても同じ道
        for l in getattr(L,"geoms",[L]):
            if l.geom_type!="LineString" or l.length<25: continue
            p=np.array(l.coords); on=[0,0]
            for k in(0,-1):
                for i,u in enumerate(K):
                    if u["name"]==r[0] and np.hypot(*(p[k]-u["p"]))<17:
                        used.add(i); on[k]=1; q=p if k==0 else p[::-1]; o=np.array([-u["v"][1],u["v"][0]]); d=((u["p"]-q[0])@o)*o; s_=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; q=q+d*np.clip(1-s_/70,0,1)[:,None]**2*(3-2*np.clip(1-s_/70,0,1)[:,None]); q=q[(q-u["p"])@u["v"]>13]; q=np.vstack([u["p"],u["p"]+u["v"]*7,q]); p=q if k==0 else q[::-1]; break
            if on[-1] and not on[0]: p=p[::-1]
            out.append((r[0],r[1],r[2],[tuple(c) for c in p],r[4].replace("止","").replace("まっすぐ","")+"まっすぐ"+("両止" if all(on) else "止" if any(on) else "")))
    X=[LineString(r[3]) for r in out]
    for i,u in enumerate(K):
        if i in used: continue
        l=LineString([u["p"]+u["v"]*1.,u["p"]+u["v"]*230]).intersection(g); l=max(getattr(l,"geoms",[l]),key=lambda q:q.length); h=[l.intersection(x) for x in X]; d=[l.project(k) for x in h if not x.is_empty for k in getattr(x,"geoms",[x]) if k.geom_type=="Point"]; e=min(d) if d else min(34,l.length-1)
        if e<8: continue
        n=max(1,int(e/7)); out.append((u["name"],u["w"],u["era"],[tuple(u["p"])]+[tuple(u["p"]+u["v"]*(1+e*j/n)) for j in range(1,n+1)],"まっすぐ止")); X.append(LineString(out[-1][3]))
    return out
