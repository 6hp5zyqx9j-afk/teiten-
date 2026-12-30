"""できた設計を、街のコードが読む表に書き出す（town/chizu.json.gz と town/takasa.npz）。座標は街の座標（x=-E, y=-N, z=標高）。
   ここで、敷地のまわりの擁壁、坂の地面、電柱の並びも決める"""
import numpy as np,shapely,math,pickle,json,gzip,sys,os,time
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
from shapely import STRtree
from multiprocessing import get_context
import sekkei as S,chikei as C,ami,kumi,shikichi,__main__
from ami import polys,rnd
__main__.Machi=kumi.Machi; __main__.Edge=kumi.Edge; __main__.Shikichi=shikichi.Shikichi; __main__.Lot=shikichi.Lot
OUT=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__)); T=250; t0=time.time()
SLOPED={"池","梨園","畑","公園","墓地","公園:塚山公園","農地"}                      # 地面の傾きのまま使う土地
s=pickle.load(open(OUT+"/machi.pkl","rb")); K=s.K; A=s.A; G=K.G; KAZU=len(K.E); KUCHI=[]
if S.MACHI_NA:                                                            # 作らなかった街区の中の道は、書き出さない。交差点に、続きの口だけ残す
    _t=STRtree(s.B); _i={id(e) for e in K.E if e.name or any(s.B[j].intersection(e.strip.buffer(.3)).area>.8 for j in _t.query(e.strip.buffer(.3),predicate="intersects"))}
    for n in list(K.N):
        R,Q=K.N[n]; keep=[r for r in R if id(r[1]) in _i]
        if not keep: del K.N[n]; K.poly.pop(n,None); continue
        for a,e,i,u in R:
            if id(e) not in _i and e.kind=="道" and len(e.q)>1: q,z=(e.q,e.z) if i==0 else (e.q[::-1],e.z[::-1]); v=q[1]-q[0]; l=float(np.hypot(*v)); KUCHI.append(dict(p=[round(-q[0][0],3),round(-q[0][1],3)],v=[round(-v[0]/l,5),round(-v[1]/l,5)],z=round(float(z[0]),3),g=round(float((z[1]-z[0])/l),4),w=e.w,name=e.name,era=e.era or ""))
        K.N[n]=(keep,Q)
    K.E=[e for e in K.E if id(e) in _i]
E=[e for e in K.E if e.kind!="高"]; HI=[e for e in K.E if e.kind=="高"]
for i,e in enumerate(E): e.no=i
NK=list(K.poly); NP=[K.poly[n][1] for n in NK]; NZ=np.array([K.nz[n] for n in NK]); EA=E+S.kizon(); TO=S.TONARI or {"kado":[],"shiki":[]}; NP+=[p for p,_ in TO["kado"]]; NZ=np.r_[NZ,[z for _,z in TO["kado"]]]; SP=[e.strip.buffer(0) for e in EA]; SP=[max(polys(p),key=lambda q:q.area) if p.geom_type!="Polygon" else p for p in SP]
flat=[l for l in s.lots if l.use not in SLOPED]; slop=[l for l in s.lots if l.use in SLOPED]
for l in flat:                                                            # 駅前の段の所
    if l.use not in("広場","すき間") and l.poly.intersects(shapely.Polygon(S.EKIMAE)): q=l.poly.difference(shapely.Polygon(S.EKIMAE)); l.poly=max(getattr(q,"geoms",[q]),key=lambda g:g.area)
shiki=lambda L:([l.poly for l in L]+[p for p,_ in TO["shiki"]],np.array([l.z for l in L]+[z for _,z in TO["shiki"]]))      # となりの街の敷地も、面として知っておく
FP,FZ=shiki(flat)
TN,TE,TF=STRtree(NP),STRtree(SP),STRtree(FP)
def edge_z(i,P):
    """道の面の高さ。P は点の列"""
    e=EA[i]; q=e.q; d=q[1:]-q[:-1]; l2=(d*d).sum(1); v=P[:,None,:]-q[None,:-1]; t=np.clip((v*d).sum(2)/np.maximum(l2,1e-9),0,1); k=((v-t[...,None]*d)**2).sum(2).argmin(1); r=np.arange(len(P)); return e.z[k]+(e.z[k+1]-e.z[k])*t[r,k]
def outside(P):
    """点の真下の高さと種類（0 自然 1 敷地 2 道）"""
    z=C.at(G,P[:,0],P[:,1]); k=np.zeros(len(P),int); g=shapely.points(P); a,b=TE.query(g,predicate="intersects")
    for i in np.unique(b): m=a[b==i]; z[m]=edge_z(i,P[m]); k[m]=2
    a,b=TN.query(g,predicate="intersects"); z[a]=NZ[b]; k[a]=2; a,b=TF.query(g,predicate="intersects"); z[a]=FZ[b]; k[a]=1; return z,k
def ring(p): c=np.array(p.exterior.coords); return c if p.exterior.is_ccw else c[::-1]
def walls(L):
    """敷地のまわりで、外の地面と高さがちがう所: [x0,y0,x1,y1,外の高さ0,外の高さ1,種類]"""
    Q=[];own=[]
    for i,l in enumerate(L):
        c=ring(l.poly)
        for a,b in zip(c,c[1:]):
            h=math.hypot(*(b-a))
            if h<.12: continue
            n=max(1,math.ceil(h/2.2)); o=np.array([b[1]-a[1],a[0]-b[0]])/h
            for j in range(n): u,v=a+(b-a)*j/n,a+(b-a)*(j+1)/n; Q.append((*u,*v,*((u+v)/2+o*.14),*(u*.92+v*.08+o*.14),*(u*.08+v*.92+o*.14))); own.append((i,j==0))
    Q=np.array(Q); zm,k=outside(Q[:,4:6]); z0,k0=outside(Q[:,6:8]); z1,k1=outside(Q[:,8:10]); z0=np.where(k0==k,z0,zm); z1=np.where(k1==k,z1,zm); W=[[] for _ in L]
    for (i,new),q,a,b,m in zip(own,Q,z0,z1,k):
        z=L[i].z; r=W[i]; m=int(m)
        if min(a,b)<z-.12 or (max(a,b)>z+.09 and m!=1):
            if r and not new and r[-1][6]==m and abs(r[-1][5]-a)<.04 and abs((r[-1][5]-r[-1][4])/max(math.hypot(r[-1][2]-r[-1][0],r[-1][3]-r[-1][1]),.1)-(b-a)/max(math.hypot(q[2]-q[0],q[3]-q[1]),.1))<.03 and abs(r[-1][2]-q[0])+abs(r[-1][3]-q[1])<.01: r[-1][2],r[-1][3],r[-1][5]=q[2],q[3],b
            else: r.append([*q[:4],a,b,m])
    return W
NOKORI=unary_union([p.buffer(.01) for p in getattr(s,"nokori",[])])
def natural(k):
    """1ますの自然の地面。[(種類, 面の列)] と、道ぎわの擁壁"""
    tx,ty=k; b=box(-(tx+1)*T,-(ty+1)*T,-tx*T,-ty*T); hit=lambda t,P:[P[i] for i in t.query(b,predicate="intersects")]
    solid=unary_union(hit(TN,NP)+hit(TE,SP)+hit(TF,FP)+[A.river.intersection(b),A.brook.intersection(b),MOUTH.intersection(b)]).buffer(.003); rest=(b.intersection(S.ryoiki(150,True)) if S.TONARI else b).difference(solid); rest=rest if NOKORI.is_empty else rest.difference(NOKORI); src=[]
    for l in slop:
        if l.poly.intersects(b): src.append((l.name if l.name=='塚山公園' else l.use,l.poly))
    for p,M,u in s.green:
        if p.intersects(b): src.append(((u or "奥").split(":")[-1] if u else "奥",p))
    src+=[(u,p) for p,u in TO.get("midori",()) if p.intersects(b)]
    src.append(("線路",A.railzone)); src.append(("高架",A.kpoly)); out=[]; W=[]
    def emit(kind,g):
        nonlocal W
        for p in polys(g):
            if p.area<.05: continue
            x0,y0,x1,y1=p.bounds; q=np.array(p.exterior.coords); X,Y=np.meshgrid(np.linspace(x0,x1,6),np.linspace(y0,y1,6)); h=C.at(G,X.ravel(),Y.ravel()); st=5 if np.ptp(h)>.5 or kind in("線路","林") else 25
            gx=np.arange(math.floor(x0/st)*st,x1,st); gy=np.arange(math.floor(y0/st)*st,y1,st); X,Y=np.meshgrid(gx,gy); c=shapely.intersection(p,shapely.box(X.ravel(),Y.ravel(),X.ravel()+st,Y.ravel()+st)) if len(gx)*len(gy)>1 else [p]
            F=[y for z in c for y in polys(z) if y.area>.004]
            F2=[]
            for y in F:
                if y.interiors:
                    m=y.representative_point().x; F2+=[w for h_ in(box(-9e3,-9e3,m,9e3),box(m,-9e3,9e3,9e3)) for w in polys(y.intersection(h_))]
                else: F2.append(y)
            R=[ring(y)[:-1] for y in F2]
            if not R: continue
            V=np.vstack(R); z=C.at(G,V[:,0],V[:,1]); on=np.full(len(V),np.nan); gpt=shapely.points(V); a,b_=TE.query(gpt,predicate="dwithin",distance=.02)
            for i in np.unique(b_): m=a[b_==i]; on[m]=edge_z(i,V[m])
            a,b_=TN.query(gpt,predicate="dwithin",distance=.02); on[a]=NZ[b_]; near=np.abs(on-z)<.7; z=np.where(near,on,z); i=0; fs=[]
            for r in R:
                n=len(r); zz=z[i:i+n]; oo=on[i:i+n]; fs.append([[round(-x,2),round(-y,2),round(float(h),2)] for (x,y),h in zip(r,zz)])
                for j in range(n):
                    u,v=j,(j+1)%n
                    if not(np.isnan(oo[u]) or np.isnan(oo[v])) and max(abs(oo[u]-zz[u]),abs(oo[v]-zz[v]))>.2: W.append([round(float(t),2) for t in(-r[u][0],-r[u][1],-r[v][0],-r[v][1],oo[u],oo[v],zz[u],zz[v])])
                i+=n
            out.append([kind,fs])
    for kind,p in src:
        g=p.intersection(rest)
        if g.is_empty: continue
        emit(kind,g); rest=rest.difference(p.buffer(.002))
    emit("すき間",rest); return k,out,W
from shapely.ops import substring
_r=A.rail; _p=np.array(_r.coords); _f=lambda e:_r.project(Point(_p[np.abs(_p[:,0]-e).argmin()]))
MOUTH=unary_union([substring(_r,_f(S.TUNNEL[0])-1,_f(S.TUNNEL[0])+8).buffer(2.4,cap_style="flat"),substring(_r,_f(S.TUNNEL[1])-8,_f(S.TUNNEL[1])+1).buffer(2.4,cap_style="flat")])      # トンネルの口の所は、地面に穴をあける
RZ=shapely.simplify(A.railzone,.3).buffer(1); shapely.prepare(RZ)
def chains():
    """まっすぐ続く道を1本につないで、電柱を立てる"""
    N=K.N; used=set(); out=[]
    def ahead(e,i):
        n=e.a if i==0 else e.b; R=N[n][0]; me=next(r for r in R if r[1] is e and r[2]==i); best=None
        for a,f,j,u in R:
            if f is e or f.kind in("高","段") or f in used: continue
            t=abs((a-me[0])%(2*math.pi)-math.pi)
            if t<.5 and abs(f.w-e.w)<2.5 and(best is None or t<best[0]): best=(t,f,j)
        return best
    for e in sorted(E,key=lambda e:(-e.w,-e.len)):
        if e in used or e.kind=="段" or e.w<3.3: continue
        used.add(e); L=[(e,1)]
        for end in(1,0):
            f,i=L[-1 if end else 0][0],None; d=L[-1 if end else 0][1]; cur=(f,(1 if d>0 else 0) if end else (0 if d>0 else 1))
            while (b:=ahead(*cur)):
                g,j=b[1],b[2]; used.add(g); dr=(1 if j==0 else -1) if end else (-1 if j==0 else 1); L.append((g,dr)) if end else L.insert(0,(g,dr)); cur=(g,1-j)
        r=rnd("電柱",e.no); side=r.choice((-1,1)); pos=r.uniform(4,16); P=[]; run=0
        for f,d in L:
            q=f.q if d>0 else f.q[::-1]; n=f.nrm*d if d>0 else f.nrm[::-1]*d; z=f.z if d>0 else f.z[::-1]; D=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; gap=(f.t[0]+f.t[1]); run+=f.t[0 if d>0 else 1]; l=D[-1]
            while pos<run+l-1.2:
                t=pos-run
                if t<1.2: pos=run+1.3; continue
                k=min(len(D)-2,int(np.searchsorted(D,t,side="right"))-1); u=(t-D[k])/max(D[k+1]-D[k],1e-6); c=q[k]+(q[k+1]-q[k])*u; m=n[k]+(n[k+1]-n[k])*u; h=z[k]+(z[k+1]-z[k])*u; dv=q[k+1]-q[k]; o=side*(f.w/2-.3); p=c+m*o
                if not RZ.contains(Point(p)): P.append([round(-p[0],2),round(-p[1],2),round(float(h),2),round(math.atan2(-dv[1],-dv[0]),3),side,round(f.w,1)])
                pos+=r.uniform(27,34)
            run+=l+f.t[1 if d>0 else 0]
        if len(P)>1: out.append(P)
    return out
def spans(e):
    """高い道が、橋になる区間: [道のり0, 道のり1, 何をまたぐか]"""
    l=LineString(e.q); D=e.len-sum(e.t); out=[]; O=[("川",A.river.buffer(-7)),("線路",A.railzone.buffer(1.2))]
    if e.name=="丘の環状": return [[0,round(l.length,1),"谷"]]
    for i in TE.query(e.strip,predicate="intersects"):
        f=E[int(i)]; m=f.strip.intersection(e.strip).centroid
        if m.is_empty: continue
        q=l.project(m); zt=np.interp(q,np.r_[0,np.cumsum(np.hypot(*np.diff(e.q,axis=0).T))],e.z); zf=edge_z(int(i),np.array([[m.x,m.y]]))[0]
        if zt-zf>3.6: Q=[l.project(Point(p)) for p in ring(f.strip.buffer(.9,cap_style="flat").intersection(e.strip.buffer(.4)))]; out.append([round(min(Q)-.6,1),round(max(Q)+.6,1),"道"])      # ななめに交わるので、道の幅ぜんぶで測る
    for k,g in O:
        for c in ami.segs(l.intersection(g)): a,b=sorted((l.project(Point(c.coords[0])),l.project(Point(c.coords[-1])))); out.append([round(a,1),round(b,1),k])
    return sorted(out)
def rd(x,n=2): return np.round(np.asarray(x,float),n).tolist()
if __name__=="__main__":
    big=lambda e: 2.6 if e.w>=14 else 2.0 if e.w>=9 else 0
    def pack(e):
        d={"q":rd(-e.q),"n":rd(-e.nrm,4),"z":rd(e.z),"w":e.w}
        if e.name: d["name"]=e.name
        if e.kind!="道": d["kind"]=e.kind
        if big(e): d["walk"]=big(e)
        if e.era: d["era"]=e.era
        return d
    no={id(e):i for i,e in enumerate(E+HI)}; X={"道":[pack(e) for e in E+HI]}
    for e in HI: X["道"][no[id(e)]]["spans"]=spans(e)
    X["交差点"]=[]
    for n,(R,Q) in K.N.items():
        P,p=K.poly.get(n,(None,None)); c=[round(-n[0]/20,2),round(-n[1]/20,2)]; X["交差点"].append({"c":c,"z":round(K.nz[n],2),"p":rd(-np.array(p.exterior.coords)[:-1]) if p is not None else [],"e":[[no[id(e)],i] for a,e,i,u in R]})
    print("道",round(time.time()-t0,1)); W=walls(flat); high=lambda l,w:max((l.z-min(q[4:6]) for q in w),default=0)
    gake=[i for i,(l,w) in enumerate(zip(flat,W)) if not l.name and high(l,w)>5.5]      # 高すぎる擁壁の上には建てない。林の斜面に戻す
    if gake: k=set(gake); s.green+=[(flat[i].poly,None,"林") for i in gake]; flat=[l for i,l in enumerate(flat) if i not in k]; FP,FZ=shiki(flat); TF=STRtree(FP); W=walls(flat); print("林に戻した敷地",len(gake),"残った高い壁",sum(high(l,w)>5.5 for l,w in zip(flat,W)))
    print("擁壁",sum(map(len,W)),round(time.time()-t0,1))
    def lot(l,w=None):
        d={"p":rd(-ring(l.poly)[:-1]),"z":l.z,"use":l.use,"k":l.m[5],"m":l.m[0],"s":l.seed,"e":no[id(E[0])] if l.edge is None else no[id(s.edges[l.edge])] if l.edge<KAZU else s.edges[l.edge].tag,"w":l.w}
        if l.rect: x,y,a,ww,dd=l.rect; d["r"]=[round(-x,2),round(-y,2),round(a,4),round(ww,2),round(dd,2)]
        for k,v in(("fl",l.fl),("y",l.year),("st",l.state),("g",getattr(l,"g",None)),("name",l.name)):
            if v: d[k]=v
        if w: d["h"]=[rd(-np.array(q[:4])).__add__(rd(q[4:6]))+[q[6]] for q in w]
        return d
    X["敷地"]=[lot(l,w) for l,w in zip(flat,W)]+[lot(l) for l in slop]
    with get_context("fork").Pool(4) as pool: R=pool.map(natural,S.MASU,chunksize=4)
    X["自然"]={f"{k[0]}_{k[1]}":o for k,o,_ in R}; X["土どめ"]={f"{k[0]}_{k[1]}":w for k,_,w in R if w}; print("地面",sum(len(f) for _,o,_ in R for _,f in o),"土どめ",sum(len(w) for *_,w in R),round(time.time()-t0,1))
    X["電柱"]=chains(); p,z=C.rail(); X["線路"]={"q":rd(-p[:,:2]),"z":rd(z),"tunnel":[-S.TUNNEL[1],-S.TUNNEL[0]],"駅":[-S.STATION[0],-S.STATION[1]]}
    Kx=[]
    for e,c,k,zr in K.kiri: Kx.append({"e":no[id(e)],"c":rd(-c),"k":k,"z":round(zr,2),"w":e.w})
    X["線路と道"]=Kx; X["川"]=rd(-C.smooth(S.RIVER,8)); b=C.smooth(S.BROOK,6); X["谷川"]=rd(-b)
    X["水面"]=[]
    for q in S.IKE: g=C.ike(q); m=shapely.contains_xy(g,C.EE,C.NN); X["水面"].append({"p":rd(-ring(g)[:-1]),"z":round(float(np.percentile(C.at(G,*np.array(g.exterior.coords).T),15))-.25,2),"name":q})
    X["点"]=[]
    for k,i,f,sd,name in s.pts:
        e=s.edges[i]; j=max(1,min(len(e.q)-1,int(f*len(e.q)))); c=e.q[j]+e.nrm[j]*sd*(e.w/2); v=e.q[j]-e.q[j-1]; X["点"].append([k,round(-c[0],2),round(-c[1],2),round(float(e.z[j]),2),round(math.atan2(-v[1],-v[0]),3),sd,name])
    X["送電線"]=[[[round(-e,2),round(-n,2),round(float(l.z if l and l.use=="鉄塔" else C.at(G,np.array([e]),np.array([n]))[0]),2)] for e,n,l in O] for O in s.souden]
    X["施設"]=[[k[0],k[1],-k[2],-k[3],k[7]] for k in S.SITES]+[[k[0],k[1],-k[2],-k[3],""] for k in S.KOMONO]
    if S.MACHI_NA: X["masu"]=list(S.MASU_HANI); X["口"]=KUCHI; X["となり"]=list(S._tonari)
    j=json.dumps(X,ensure_ascii=False,separators=(",",":")); D=os.path.join(HERE,"..",*(["machi",S.MACHI_NA] if S.MACHI_NA else [])); f=os.path.join(D,"chizu.json.gz"); gzip.GzipFile(f,"wb",mtime=0).write(j.encode()); np.savez_compressed(os.path.join(D,"takasa.npz"),z=np.round(G[::-1,::-1]*50).astype(np.int16),o=np.array([-C.AE[-1],C.STEP]+([-C.AN[-1]] if S.MACHI_NA else [])))
    print("書き出し",round(len(j)/1e6,1),"MB →",round(os.path.getsize(f)/1e6,2),"MB",round(os.path.getsize(os.path.join(D,"takasa.npz"))/1e6,2),"MB  電柱",sum(map(len,X["電柱"])),round(time.time()-t0,1))
