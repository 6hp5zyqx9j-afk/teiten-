"""街区を敷地に分け、使い道と建物の高さを決める"""
import numpy as np,shapely,math,random,pickle,sys
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import split,unary_union
from shapely import STRtree
import sekkei as S,chikei as C,ami,kumi
from ami import polys,segs,machi,rnd
GREEN={"新田","田","梨畑の町"}
class Lot:
    __slots__=("poly","z","rect","use","fl","year","seed","m","edge","name","state","w","g")
class Shikichi:
    def __init__(s,K):
        s.K=K; s.A=K.A; s.lots=[]; s.green=[]
        for n,(P,p) in K.poly.items():
            if not p.is_valid or p.area<.01: q=p.buffer(0); K.poly[n]=(P,q if q.geom_type=="Polygon" and q.area>.6*unary_union([Point(c) for c in P]).convex_hull.area else unary_union([Point(c) for c in P]).convex_hull)
        s.edges=K.E+S.kizon(); s.roads=unary_union([shapely.set_precision(e.strip.buffer(0),.001) for e in K.E if e.kind!="高"]+[shapely.set_precision(p,.001) for _,p in K.poly.values()]); s.tree=STRtree([e.strip for e in s.edges])
    def blocks(s):
        A=s.A; W=unary_union([A.railzone,A.river,A.brook,A.kpoly]); g=S.ryoiki(60).difference(s.roads.buffer(.004)).difference(W); V=[LineString(v) for v in A.virtual]; T=STRtree(V); out=[]
        for p in polys(g):
            if p.area<8: continue
            q=[p]
            for j in T.query(p,predicate="intersects"):
                l=shapely.affinity.scale(V[j],1+3/V[j].length,1+3/V[j].length)
                q=[b for a in q for b in polys(split(a,l) if not a.interiors else a)]
            out+=q
        if S.MACHI_NA:                                                       # 端で切れた街区は作らず、次にとなりを作る時に残す。敷地のつなぎ目が、まっすぐな線に見えないように
            hashi=S.hako(60).boundary; s.nokori=[p for p in out if p.distance(hashi)<.5]; out=[p for p in out if p.distance(hashi)>=.5]
        s.B=out; s.steep=A.slope; return s
    def front(s,p):
        """道に面した辺を、道ごとに集める: [(道, 長さ, 向き, 点の列)]"""
        c=np.array(p.exterior.coords); D={}
        if not p.exterior.is_ccw: c=c[::-1]
        for a,b in zip(c,c[1:]):
            l=math.hypot(*(b-a))
            if l<.3: continue
            m=Point((a+b)/2); 
            for j in s.tree.query(m.buffer(.08),predicate="intersects"):
                e=s.edges[int(j)]
                if e.kind in("段","高"): continue
                D.setdefault(int(j),[]).append((l,a,b)); break
        out=[]
        for j,L in D.items():
            t=sum(l for l,_,_ in L); k=max(L,key=lambda q:q[0]); v=np.sum([b-a for _,a,b in L],0); out.append((j,t,math.atan2(v[1],v[0]),L))
        return sorted(out,key=lambda q:-q[1])
    def cut(s,p,M,lo,hi,r,depth=0):
        """敷地に割る。道に面した辺に直角な線で"""
        F=s.front(p); k=M[5]
        if not F: s.back(p,M); return
        if p.interiors: p=Polygon(p.exterior) if sum(Polygon(h).area for h in p.interiors)<.02*p.area else p
        c=np.array(p.exterior.coords); wide=max(s.edges[j].w for j,*_ in F)
        j,t,a,_=max(F,key=lambda q:q[1]*(1.5 if s.edges[q[0]].w>=wide-.1 and q[1]>6 else 1)); u=np.array([math.cos(a),math.sin(a)]); v=np.array([-u[1],u[0]])      # 反時計回りなので、v は内がわ
        U,V=c@u,c@v; W,D=np.ptp(U),np.ptp(V); A=math.exp(r.uniform(math.log(lo),math.log(hi))); dep=min(max(math.sqrt(A*1.55),9),42 if k not in GREEN else 34)
        opp=[q for q in F if q[0]!=j and math.cos(q[2]-a)<-.5 and q[1]>5]; cutv=None
        if p.area>hi*1.35 and depth<16:
            if D>dep*1.62 and(opp or D>dep*1.9): cutv=("v",(V.min()+V.max())/2 if opp and D<dep*3 else V.min()+dep*r.uniform(.95,1.1))
            elif W>5.5:
                wt=max(5.2 if k in("駅前","宿") else 7.4,A/min(D,dep*1.3)); n=round(W/wt)
                if n>=2: i=n//2 if n<9 else n//2; cutv=("u",U.min()+W*i/n+r.uniform(-.06,.06)*W/n)
        if not cutv and depth<16 and 185<p.area<470 and D>16.5 and W>8.6 and D>W*1.05 and k in("崖下","台","宿","古村","耕地","小開発","東町") and r.random()<.34: cutv=("v",V.min()+D*r.uniform(.44,.5)); opp=[]      # 古い大きな敷地が、代がわりで前と奥に割られた
        if cutv:
            wari=p.area<470 and cutv[0]=="v" and not opp; ax,x=cutv; d=400; m=np.array([(U.min()+U.max())/2,(V.min()+V.max())/2]); l=LineString([(x*u-d*v),(x*u+d*v)]) if ax=="u" else LineString([(x*v-d*u),(x*v+d*u)]); Q=polys(split(p,l))
            if ax=="u": l=LineString([x*u+(V.min()-9)*v,x*u+(V.max()+9)*v]); Q=polys(split(p,l))
            else: l=LineString([x*v+(U.min()-9)*u,x*v+(U.max()+9)*u]); Q=polys(split(p,l))
            if len(Q)==2 and ax=="v" and not opp and k not in GREEN:           # 奥の家は、幅2.3mの細い通路で道に出る（旗竿地）
                Q.sort(key=lambda q:-sum(f[1] for f in s.front(q))); g,h=Q
                if h.area>74 and not [f for f in s.front(h) if f[1]>2.5] and g.area>66:
                    U1=np.array(g.exterior.coords)@u; e=r.choice((0,1)); w=r.uniform(2.1,2.6); x0=(U1.min()-1,U1.min()+w) if e==0 else (U1.max()-w,U1.max()+1); y0,y1=V.min()-2,V.max()+2; n=box(0,0,1,1); band=Polygon([q0*u+q1*v for q0,q1 in((x0[0],y0),(x0[1],y0),(x0[1],y1),(x0[0],y1))]); sao=max(polys(g.intersection(band)) or [n],key=lambda t:t.area); H=unary_union([h,sao.buffer(.02,join_style="mitre")]).buffer(0); G=max(polys(g.difference(band)) or [n],key=lambda t:t.area)
                    if H.geom_type=="Polygon" and sum(f[1] for f in s.front(H))>1.8 and G.area>58: H=H.difference(G); H=max(polys(H),key=lambda t:t.area); s.cut(G,M,lo,hi,r,depth+1); s.add(H,s.front(H),M,r).state="旗竿"; return
            if len(Q)>1 and sorted(q.area for q in Q)[-2]>28 and not wari:
                for q in Q: s.cut(q,M,lo,hi,r,depth+1) if q.area>28 else s.back(q,M)
                return
        s.add(p,F,M,r)
    def field(s,p,M,r):
        """畑のまま残った街区。大きな畑に割り、道ぎわに農家を1軒"""
        k="田" if M[5]=="田" else r.choice(("梨園","梨園","梨園","畑","畑")) if M[5] in("新田","梨畑の町") else r.choice(("畑","畑","梨園","空き地")); n=len(s.lots); g=len(s.green); s.cut(p,M,900,3400,r); new=s.lots[n:]; s.green[g:]=[(a,b,k) for a,b,_ in s.green[g:]]
        for i,l in enumerate(new):
            if l.use is None: l.use=k if r.random()<.86 else r.choice(("畑","梨園","農家","農家","資材置き場")) if k!="田" else "畑"
    def back(s,p,M,kind=None):
        """道に面していない奥の土地"""
        s.green.append((p,M,kind))
    def rect(s,p,a,line,deep=False):
        """敷地の中に入る、いちばん大きな四角。表の辺に合わせる。(中心, 向き, 間口, 奥行)"""
        u=np.array([math.cos(a),math.sin(a)]); v=np.array([-u[1],u[0]]); c=np.array(p.exterior.coords); U,V=c@u,c@v; v0=np.median([q@v for l,x,y in line for q in(x,y)]); best=None; vs=np.linspace(V.min()+.02,V.max()-.02,28); I=[]
        for q in vs:
            l=LineString([q*v+(U.min()-1)*u,q*v+(U.max()+1)*u]); g=[k for k in segs(l.intersection(p))]
            if not g: I.append(None); continue
            k=max(g,key=lambda k:k.length); x=np.array(k.coords)@u; I.append((x.min(),x.max()))
        i0=min(range(28),key=lambda i:abs(vs[i]-v0))
        for i in range(0 if deep else max(0,i0-1),27 if deep else min(27,i0+7)):
            lo,hi=-1e9,1e9
            for j in range(i,28):
                if I[j] is None: break
                lo,hi=max(lo,I[j][0]),min(hi,I[j][1])
                if hi-lo<2: break
                w,d=hi-lo,vs[j]-vs[i]; k=w*d*(1-.012*(vs[i]-vs[i0]))
                if j>i and(best is None or k>best[0]): best=(k,(lo+hi)/2,(vs[i]+vs[j])/2,w,d)
        if not best: return None
        _,x,y,w,d=best; o=x*u+y*v; return (float(o[0]),float(o[1]),a,float(w)-.04,float(d)-.04)
    def add(s,p,F,M,r,use=None,name=None):
        wide=max(s.edges[j].w for j,*_ in F); G=[q for q in F if q[1]>3.5] or F; j,t,a,L=max(G,key=lambda q:min(q[1],12)*(1+.5*(s.edges[q[0]].w>=wide-.1)*(q[1]>5))); q=s.rect(p,a,L,t<3.4 and p.area>80); l=Lot(); l.state=""; l.poly=p; l.edge=j; l.rect=q; l.m=M; l.use=use; l.name=name; l.fl=0; l.w=s.edges[j].w; l.seed=f"{p.centroid.x:.0f}.{p.centroid.y:.0f}"; l.state=""; l.year=0; l.g=None; l.z=None
        if q is None or min(q[3],q[4])<3.2 or t<2: l.use=l.use or "すき間"
        s.lots.append(l); return l
    def one(s,i):
        """街区1つを敷地に"""
        s.lots=[]; s.green=[]; p=s.B[i]; c=p.representative_point(); M=machi(c.x,c.y); lo,hi=S.KATA[M[5]][6]; r=rnd("敷地",round(c.x),round(c.y))
        for g in polys(p.intersection(s.steep)):
            if g.area>3: s.back(g,M,"林")
        for g in polys(p.difference(s.steep)):
            if g.area<5: s.back(g,M); continue
            rest=[g]
            for k,b in s.host.get(i,()):
                if g.intersection(b).area<.3*b.area: continue
                t=g if g.area<(1.5 if k[0] not in S.IKE else 1.15)*b.area else max(polys(g.intersection(b)),key=lambda t:t.area); F=s.front(t)
                for q in(6,14,26,40):                                    # 道にとどくまで広げる
                    if F and sum(f[1] for f in F)>8: break
                    t=max(polys(g.intersection(b.buffer(q,join_style="mitre"))),key=lambda t:t.area); F=s.front(t)
                if F: s.add(t,F,M,r,k[1],k[0])
                else: s.back(t,M,k[1]+":"+k[0])
                rest=[y for x in rest for y in polys(x.difference(t.buffer(.002)))]
            for x in rest:
                if x.area<5: continue
                if i in s.res and x.area>250:                            # 街区まるごと1つの建物
                    F=s.front(x)
                    if F and s.rect(x,F[0][2],F[0][3]): s.add(x,F,M,r,*s.res[i]); continue
                if i in s.parks and x.area>500:
                    F=s.front(x)
                    if F: s.add(x,F,M,r,"公園",M[0]+"公園"); continue
                if r.random()<{"新田":.66,"梨畑の町":.40,"田":.94,"小開発":.10,"古村":.10,"倉庫町":.08}.get(M[5],0): s.field(x,M,r)
                else: s.cut(x,M,lo,hi,r)
        return s.lots,s.green
    def make(s):
        s.blocks(); T=[ami.site(k) for k in S.SITES]; s.host={}; Q=STRtree(s.B)
        for k,b in zip(S.SITES,T): c=[int(j) for j in Q.query(b,predicate="intersects")]; j=max(c,key=lambda j:s.B[j].intersection(b).area); s.host.setdefault(j,[]).append((k,b))
        s.parks=set(); cell={}                                           # 歩いて行ける小さな公園を、約380mごとに
        for i,p in enumerate(s.B):
            c=p.centroid; M=machi(c.x,c.y)
            if M[5] in("新田","田","倉庫町") or i in s.host or not 800<p.area<3000: continue
            k=(math.floor(c.x/380),math.floor(c.y/380)); q=math.hypot(c.x/380-k[0]-.5,c.y/380-k[1]-.5)+abs(p.area-1500)/3000+.6*(p.area/max(p.minimum_rotated_rectangle.area,1)<.7)
            if k not in cell or q<cell[k][0]: cell[k]=(q,i)
        s.parks={i for _,i in cell.values()}; s.res={}; cen=np.array([[p.centroid.x,p.centroid.y] for p in s.B]); ar=np.array([p.area for p in s.B])
        for n,k,e,m,lo,hi in S.KOMONO:
            if lo<300: continue
            for i in np.argsort(np.hypot(cen[:,0]-e,cen[:,1]-m)):
                i=int(i)
                if lo*1.15<ar[i]<hi*1.25 and i not in s.host and i not in s.parks and i not in s.res and ar[i]>.72*s.B[i].minimum_rotated_rectangle.area: s.res[i]=(k,n); break
        for i,p in enumerate(s.B):                                       # 工場や社宅の跡に建った大きなマンション
            M=machi(*cen[i]); q=rnd("大きなマンション",round(cen[i][0]),round(cen[i][1]))
            if 750<p.area<2700 and i not in s.host and i not in s.parks and i not in s.res and p.area>.75*p.minimum_rotated_rectangle.area and q.random()<{"耕地":.05,"工場町":.07,"駅前":.05,"区画整理":.03,"倉庫町":.12,"崖下":.015,"台":.012}.get(M[5],0): s.res[i]=("マンション","")
        from multiprocessing import get_context; global ME; ME=s
        with get_context("fork").Pool(4) as pool: R=pool.map(work,range(len(s.B)),chunksize=40)
        s.lots=[l for a,_ in R for l in a]; s.green=[g for _,b in R for g in b]; return s
def work(i): return ME.one(i)
OUT=sys.argv[1] if len(sys.argv)>1 else "/tmp/nashino"
if __name__=="__main__":
    import __main__,time; __main__.Machi=kumi.Machi; __main__.Edge=kumi.Edge; t=time.time(); K=pickle.load(open(OUT+"/kumi.pkl","rb")); s=Shikichi(K).make()
    from collections import Counter; print("敷地",len(s.lots),"奥",len(s.green),round(time.time()-t,1)); u=Counter(l.use for l in s.lots); print(u); A=[l.poly.area for l in s.lots if not l.use]; print("広さ",np.percentile(A,[5,25,50,75,95]).round()); X=[l.rect[3]*l.rect[4]/l.poly.area for l in s.lots if l.rect]; print("四角の割合",np.percentile(X,[5,25,50,75]).round(2)); s.tree=None; pickle.dump(s,open(OUT+"/shikichi.pkl","wb"))
