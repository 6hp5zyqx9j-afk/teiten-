"""道の網を、交差点と道に組み上げる。交差点の形、すみ切り、坂の高さ、直した地面まで"""
import numpy as np,shapely,math,pickle,sys
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union,substring
from shapely import STRtree
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.ndimage import gaussian_filter
import sekkei as S,chikei as C,ami
from ami import segs,polys
class Edge:
    def __init__(s,p,name,w,era,kind): s.p=np.asarray(p,float)[:,:2]; s.name,s.w,s.era,s.kind=name,w,era,kind; s.a=s.b=None; s.ta=s.tb=0
    @property
    def l(s): return float(np.hypot(*np.diff(s.p,axis=0).T).sum())
def key(p): return (round(p[0]*20),round(p[1]*20))
def dense(p,step=6):
    out=[p[0]]
    for a,b in zip(p,p[1:]): n=max(1,int(np.ceil(np.hypot(*(b-a))/step))); out+=[a+(b-a)*i/n for i in range(1,n+1)]
    return np.array(out)
class Machi:
    def __init__(s,A): s.A=A; s.H=A.H
    # ---- つなぐ
    def net(s):
        A=s.A; src=[(LineString(p),r[0],r[1],r[2],"道") for r,p in A.free]+[(LineString(p),r[0],r[2],"","段") for r,p in A.dan]
        for r,p in A.streets:
            src.append((LineString(p),r[0],r[1],r[2],r[4]))
        T=STRtree([q[0] for q in src]); add={}
        for i,q in enumerate(src):                                       # 端を、乗っている道の頂点に足す
            for c in(q[0].coords[0],q[0].coords[-1]):
                pt=Point(c)
                for j in T.query(pt.buffer(.8),predicate="intersects"):
                    if j!=i: add.setdefault(int(j),[]).append(c)
        L=[]
        for i,q in enumerate(src):
            l=q[0]
            if i in add:
                D=[(l.project(Point(c)),tuple(c)) for c in add[i]]+[(l.project(Point(c)),tuple(c)) for c in l.coords]; n0=len(add[i]); D=[(d,k<n0,c) for k,(d,c) in enumerate(D)]; D.sort(key=lambda t:(t[0],not t[1])); out=[]
                for d,m,c in D:
                    if out and d-out[-1][0]<.9:
                        if m and not out[-1][1] : out[-1]=(d,m,c)
                        continue
                    out.append((d,m,c))
                l=LineString([c for _,_,c in out]) if len(out)>1 else l
            L.append(l)
        U=shapely.union_all([shapely.set_precision(l,.01) for l in L],grid_size=.01); T=STRtree(L); E=[]
        for g in segs(U):                                                # 1本ずつの性質は、元の線から取る
            m=g.interpolate(.5,normalized=True); c=[int(j) for j in T.query(m.buffer(.6),predicate="intersects")]
            if not c: continue
            j=min(c,key=lambda j:(L[j].distance(m)>.05,-src[j][2])); E.append(Edge(g.coords,*src[j][1:]))
        for r,p in A.kouka: E.append(Edge(p,r[0],r[1],r[2],"高"))
        s.E=E; s.merge(); s.short(); s.merge(); s.mageru(); return s
    def mageru(s):
        """道をゆるく曲げる。交差点も同じだけ動くので、つながりは変わらない。広い道、線路、階段の道、アパートの前は動かさない"""
        A=s.A; still=unary_union([LineString(e.p) for e in s.E if e.w>=7 or e.kind in("段","高")]); r_=A.rail; W=unary_union([A.river,A.brook,A.kpoly]); f=np.zeros(C.EE.shape); amp=np.zeros(C.EE.shape); ln=np.zeros(C.EE.shape)
        for i,m in enumerate(S.MACHI[::-1]): k=(C.EE>=m[1])&(C.EE<m[2])&(C.NN>=m[3])&(C.NN<m[4]); a,l=S.MAGARI.get(m[5],(0,30)); amp[k]=a; ln[k]=l
        amp=gaussian_filter(amp,5); ramp=lambda g,a,b: C.ss((C.dist(g)-a)/b); ka=next((q for q in S.SITES if q[0]=="梨くんのアパート"),(0,0,1e6,1e6)); amp*=ramp(still,3,30)*ramp(r_,10,26)*ramp(W,4,20)*C.ss((np.hypot(C.EE-ka[2],C.NN-ka[3])-24)/34)
        if S.TONARI: amp*=ramp(S.TONARI["own"],12,50)                       # となりの街とのつなぎ目は動かさない
        def u(seed): return sum(np.exp(-((ln-l)/7)**2)*C.noise(seed+i,l) for i,l in enumerate((21,30,48)))/np.maximum(sum(np.exp(-((ln-l)/7)**2) for l in(21,30,48)),1e-6)
        dx,dy=np.clip(u(71),-2,2)*amp,np.clip(u(81),-2,2)*amp
        for e in s.E:
            if e.kind=="高": continue
            p=dense(e.p) if e.w<7 and e.kind!="段" else e.p; e.p=np.c_[p[:,0]+C.at(dx,p[:,0],p[:,1]),p[:,1]+C.at(dy,p[:,0],p[:,1])]
        A.virtual=[(lambda q:np.c_[q[:,0]+C.at(dx,q[:,0],q[:,1]),q[:,1]+C.at(dy,q[:,0],q[:,1])])(np.asarray(v,float)[:,:2]) for v in A.virtual]
    def nodes(s):
        N={}
        for e in s.E: e.a,e.b=key(e.p[0]),key(e.p[-1]); N.setdefault(e.a,[]).append((e,0)); N.setdefault(e.b,[]).append((e,1))
        return N
    def merge(s):
        """交差点でない継ぎ目をつなぐ"""
        while True:
            N=s.nodes(); dead=set(); k=0
            for n,L in N.items():
                if len(L)!=2 or L[0][0] is L[1][0]: continue
                (e,i),(f,j)=L
                if e in dead or f in dead or (e.name,e.w,e.kind)!=(f.name,f.w,f.kind): continue
                p=e.p if i==1 else e.p[::-1]; q=f.p if j==0 else f.p[::-1]; e.p=np.vstack([p,q[1:]]); dead.add(f); dead.add(e); s.E=[g for g in s.E if g is not f] if k<0 else s.E; k+=1; f.gone=True
            s.E=[g for g in s.E if not getattr(g,"gone",False)]
            if not k: break
    def short(s):
        """短すぎる道をちぢめて、交差点を1つにする"""
        for _ in range(6):
            N=s.nodes(); mv={}; busy=set()
            for e in sorted(s.E,key=lambda e:e.l):
                if e.l>=9 or e.a==e.b or len(N[e.a])<2 or len(N[e.b])<2 or e.a in busy or e.b in busy: continue
                wa=max(f.w for f,_ in N[e.a] if f is not e); wb=max(f.w for f,_ in N[e.b] if f is not e); big=lambda n:sum((f.name!="")*3+1 for f,_ in N[n] if f is not e); keep,go=(e.a,e.b) if (wa,big(e.a))>=(wb,big(e.b)) else (e.b,e.a); e.gone=True
                pt=e.p[0] if keep==e.a else e.p[-1]; [mv.__setitem__((id(f),i),pt) for f,i in N[go] if f is not e]; busy|={e.a,e.b}; [busy.update((f.a,f.b)) for n in(e.a,e.b) for f,_ in N[n]]
            if not busy: break
            for f in s.E:
                for i in(0,1):
                    if (id(f),i) in mv:
                        q=mv[(id(f),i)]; f.p=f.p.copy()
                        if i==0:
                            while len(f.p)>2 and np.hypot(*(f.p[1]-q))<6: f.p=np.delete(f.p,1,0)
                            f.p[0]=q
                        else:
                            while len(f.p)>2 and np.hypot(*(f.p[-2]-q))<6: f.p=np.delete(f.p,-2,0)
                            f.p[-1]=q
            s.E=[e for e in s.E if not getattr(e,"gone",False) and e.l>1.5]
            seen=set(); K=[]
            for e in s.E:                                                # 同じ所を結ぶ重なり
                k=tuple(sorted((key(e.p[0]),key(e.p[-1]))))
                if k in seen and e.name=="" and e.l<1.25*np.hypot(*(e.p[0]-e.p[-1])): continue
                seen.add(k); K.append(e)
            s.E=K
    # ---- 交差点
    def cross(s):
        if S.TONARI:                                                         # となりの街の道に当たる端は、道のへりで止める
            N=s.nodes(); own=S.TONARI["own"]; KU=[u["p"] for u in S.TONARI["kuchi"]]
            for e in s.E:
                l=LineString(e.p); o=l.intersection(own).length
                if o<.05 or e.l<3: continue
                g=l.difference(own); g=max(getattr(g,"geoms",[g]),key=lambda q:q.length); p=np.array(g.coords)
                if len(p)>1 and all(np.hypot(*(p[k]-e.p[k]))<.01 or len(N[n])==1 for k,n in((0,e.a),(-1,e.b))): e.p=p
        for e in s.E: e.p=dense(e.p); e.ls=LineString(e.p); e.len=e.ls.length; e.t=[0.,0.]
        N=s.nodes(); s.N={}
        for it in range(2):
            for n,L in N.items():
                R=[]
                for e,i in L:
                    d=max(6,min(e.len*.5,e.t[i]+3)); q=e.ls.interpolate(d if i==0 else e.len-d); p=e.p[0] if i==0 else e.p[-1]; v=np.array([q.x,q.y])-p; R.append((math.atan2(v[1],v[0]),e,i,v/np.hypot(*v)))
                R.sort(key=lambda t:t[0]); m=len(R); T=[0.]*m; Q=[]
                for k in range(m):
                    a,e,i,u=R[k]; b,f,j,v=R[(k+1)%m]; g=(b-a)%(2*math.pi) if m>1 else 2*math.pi; c=0
                    if m==1: Q.append(None); break
                    if g>math.radians(168) or g<1e-3: Q.append((0,0,0)); T[k]=max(T[k],.3); T[(k+1)%m]=max(T[(k+1)%m],.3); continue
                    h1,h2=e.w/2,f.w/2; sn=math.sin(g); cs=math.cos(g); t1=(h2+h1*cs)/sn; t2=(h1+h2*cs)/sn; cap=26; t1,t2=min(max(t1,-3),cap),min(max(t2,-3),cap)
                    if g<math.radians(150) and "段" not in(e.kind,f.kind): c=min(2.2,1.0+.12*min(e.w,f.w)) if g>math.radians(50) else .8
                    Q.append((t1,t2,c)); T[k]=max(T[k],t1+c); T[(k+1)%m]=max(T[(k+1)%m],t2+c)
                for k,(a,e,i,u) in enumerate(R): e.t[i]=max(0,T[k]) if m>1 else 0
                s.N[n]=(R,Q)
            for e in s.E:
                q=sum(e.t)
                if q>e.len*.86: f=e.len*.86/q; e.t=[t*f for t in e.t]
        for e in s.E:
            a,b=e.t[0],e.len-e.t[1]; g=substring(e.ls,a,b); q=np.array(g.coords); d=np.hypot(*np.diff(q,axis=0).T); keep=[0]
            for k in range(1,len(q)-1):
                if np.hypot(*(q[k]-q[keep[-1]]))>1.2 and np.hypot(*(q[k]-q[-1]))>1.2: keep.append(k)
            e.q=q[keep+[len(q)-1]] if len(q)>1 else q; t=np.diff(e.q,axis=0); t/=np.hypot(*t.T)[:,None]; v=np.vstack([t[:1],t[:-1]+t[1:],t[-1:]]); v/=np.maximum(np.hypot(*v.T),1e-6)[:,None]; k=np.r_[1,1/np.maximum(.6,np.einsum("ij,ij->i",v[1:-1],t[1:])),1] if len(e.q)>2 else np.ones(2); e.nrm=np.c_[-v[:,1],v[:,0]]*k[:,None]
            e.strip=Polygon(np.vstack([e.q+e.nrm*e.w/2,(e.q-e.nrm*e.w/2)[::-1]]))
        s.poly={}
        for n,(R,Q) in s.N.items():
            m=len(R)
            if m==1: continue
            P=[]
            for k,(a,e,i,u) in enumerate(R):
                o=e.nrm[0 if i==0 else -1]*e.w/2*(1 if i==0 else -1); c=e.q[0 if i==0 else -1]; P+=[c-o,c+o]          # 出ていく向きで、右、左
                t1,t2,cc=Q[k]; f,j=R[(k+1)%m][1:3]
                if t1 or t2:
                    o2=f.nrm[0 if j==0 else -1]*f.w/2*(1 if j==0 else -1); c2=f.q[0 if j==0 else -1]; dn=e.t[i]-(t1+cc); L=c+o; dirv=np.array([-o[1],o[0]])/max(np.hypot(*o),1e-6); dirv=-dirv; g=(L[0]-0,L[1]-0)
                    if dn>.05: P.append(L-u*dn)
                    dn2=f.t[j]-(t2+cc); L2=c2-o2; v=R[(k+1)%m][3]
                    if dn2>.05: P.append(L2-v*dn2)
            p=Polygon(P); s.poly[n]=(P,p)
        return s
    # ---- 高さ
    def heights(s):
        H=s.H; idx={}; X=[]; key2=lambda n:idx.setdefault(("n",n),len(idx)); xy=[]; w=[]; tgt=[]; fix={}
        for n,(R,Q) in s.N.items(): key2(n); c=np.array(n)/20; xy.append(c)
        rows=[]; g0=[]
        T={r[0]:r for r in S.ROADS}
        for e in s.E:
            e.i=[key2(e.a)]
            for k in range(1,len(e.q)-1): e.i.append(len(idx)); idx[("e",id(e),k)]=len(idx); xy.append(e.q[k])
            e.i.append(key2(e.b)); e.d=np.hypot(*np.diff(e.q,axis=0).T); e.d=np.maximum(e.d,.5)
        xy=np.array(xy); n=len(xy); z0=C.at(H,xy[:,0],xy[:,1]); W=np.ones(n)*.9
        for e in s.E:
            if e.name in S.TAKASA:
                ax,V=S.TAKASA[e.name]; V=np.array(V)
                for k,i in enumerate(e.i):
                    if e.name=="丘の環状" and not 500<xy[i,1]<700: continue
                    c=xy[i,0 if ax=="E" else 1]
                    if V[0,0]-.5<=c<=V[-1,0]+.5: z0[i]=np.interp(c,V[:,0],V[:,1]); W[i]=900
        rp,rz=C.rail(); rl=LineString(rp[:,:2]); s.kiri=[]                  # 線路と交わる所
        for e in s.E:
            if not e.strip.intersects(rl) or e.a==e.b: continue
            g=LineString(e.q).intersection(rl)
            if g.is_empty: continue
            g=getattr(g,"geoms",[g])[0]; c=np.array(g.coords[0]); k=int(np.argmin(np.hypot(*(rp[:,:2]-c).T))); zr=rz[k]; h=C.at(H,c[0],c[1]); t="上" if e.kind=="高" or h-zr>4 else "下" if zr-h>3.2 else "踏切"; s.kiri.append((e,c,t,float(zr)))
            if t=="踏切":
                for i in e.i:
                    if np.hypot(*(xy[i]-c))<9: z0[i]=zr; W[i]=1e4
        if S.TONARI:                                                         # となりの街の道の続き: 口の高さと傾きを受ける
            for e in s.E:
                for k in(0,-1):
                    for u in S.TONARI["kuchi"]:
                        if math.dist(e.q[k],u["p"])<.3:
                            m=e.i[k]; z0[m]=u["z"]; W[m]=1e4; j=e.i[1 if k==0 else -2]
                            if len(e.i)>2: z0[j]=u["z"]+u["g"]*(e.d[0] if k==0 else e.d[-1]); W[j]=1e3
            for e in s.E:                                                    # となりの街の道のへりに当たる端は、その道の高さに
                for k in(0,-1):
                    if len(s.N[e.a if k==0 else e.b][0])>1 or W[e.i[k]]>1e3: continue
                    c=e.q[k]
                    for m in S.TONARI["michi"]+S.TONARI["uchi"]:
                        if m.strip.distance(Point(c))<.8: d_=np.hypot(*(m.q-c).T); a=m.q[:-1]; v=m.q[1:]-a; t=np.clip(((c-a)*v).sum(1)/np.maximum((v*v).sum(1),1e-9),0,1); j=np.hypot(*(a+v*t[:,None]-c).T).argmin(); z0[e.i[k]]=m.z[j]+(m.z[j+1]-m.z[j])*t[j]; W[e.i[k]]=1e4; break
        s.z0=z0
        gmax=lambda e:.055 if e.w>=14 else .9 if e.kind=="段" else .10 if e.w>=5 else .125
        soft=np.ones(n); zz=z0.copy()
        for it in range(14):
            r,c_,v,rhs=[],[],[],[]; q=0
            for e in s.E:
                I=e.i
                for k in range(1,len(I)-1):
                    a,b=1/e.d[k-1],1/e.d[k]; f=26. if e.kind!="段" else 6.
                    r+=[q]*3; c_+=[I[k-1],I[k],I[k+1]]; v+=[a*f,-(a+b)*f,b*f]; rhs.append(0); q+=1
                G=gmax(e)*.93
                for k in range(len(I)-1):
                    g=(zz[I[k+1]]-zz[I[k]])/e.d[k]
                    if abs(g)>G: f=60/ e.d[k]*(1+it*.6); r+=[q]*2; c_+=[I[k],I[k+1]]; v+=[-f,f]; rhs.append(f*e.d[k]*math.copysign(G,g)); q+=1; soft[I[k]]*=.93; soft[I[k+1]]*=.93
            w=np.sqrt(W*np.where(W<2,soft,1)); A=sparse.csr_matrix((v,(r,c_)),shape=(q,n)); D=sparse.diags(w); M=(A.T@A+D@D).tocsc(); zz=spsolve(M,A.T@np.array(rhs)+w*w*z0)
        s.xy,s.zz=xy,zz; bad=[]
        for e in s.E:
            e.z=zz[e.i]; g=np.abs(np.diff(e.z)/e.d).max(); 
            if g>gmax(e)*1.25 and e.kind!="段": bad.append((round(g,2),e.name or e.kind,e.q[len(e.q)//2].round().tolist()))
        s.nz={n:float(zz[idx[("n",n)]]) for n in s.N}; print("高さの点",n,"急すぎる道",len(bad),sorted(bad)[::-1][:12]); return s
    # ---- 直した地面
    def ground(s):
        H=s.H; D=np.zeros(H.shape); K=np.zeros(H.shape); n=H.shape[0]
        P=[];Z=[]
        for e in s.E:
            if e.kind=="高": continue
            for o in(-e.w/2,0,e.w/2): P.append(e.q+e.nrm*o); Z.append(e.z)
        P=np.vstack(P); Z=np.concatenate(Z); d=Z-C.at(H,P[:,0],P[:,1]); fi=(P[:,1]-C.AN[0])/C.STEP; fj=(P[:,0]-C.AE[0])/C.STEP; ok=(fi>1)&(fi<n-2)&(fj>1)&(fj<H.shape[1]-2)
        i,j=np.floor(fi[ok]).astype(int),np.floor(fj[ok]).astype(int); a,b=fi[ok]-i,fj[ok]-j
        for u,v,w in((0,0,(1-a)*(1-b)),(1,0,a*(1-b)),(0,1,(1-a)*b),(1,1,a*b)): np.add.at(D,(i+u,j+v),d[ok]*w); np.add.at(K,(i+u,j+v),w)
        out=np.zeros(H.shape); left=np.ones(H.shape)
        for sg,p in((1.0,.05),(2.4,.012),(5.,.004)):
            k=gaussian_filter(K,sg); q=gaussian_filter(D,sg)/np.maximum(k,1e-9); w=np.clip(k/p,0,1); out+=left*w*q; left*=1-w
        G=H+out
        p,z=C.rail(); m=p[:,0]<S.TUNNEL[0]+3; G=C.cut(G,p[m],z[m],7.6,up=1.0,down=1.6,reach=34,square=True); m=p[:,0]>S.TUNNEL[1]-3; G=C.cut(G,p[m],z[m],7.6,up=1.0,down=1.6,reach=34,square=True); d=np.hypot(*(p[:,:2]-np.array(S.STATION)).T); [G:=C.cut(G,p[d<r],z[d<r],w,up=1.0,down=1.6,reach=40) for r,w in((90,13),(20,21))]
        for q in S.IKE:                                                  # 池の底
            m=shapely.contains_xy(C.ike(q),C.EE,C.NN); lv=np.percentile(G[m],20) if m.any() else 0; dd=C.dist(C.ike(q).boundary); G=np.where(m,np.minimum(G,lv-.5-np.clip(dd,0,5)*.22),G)
        s.G=G; return s
OUT=sys.argv[1] if len(sys.argv)>1 else "/tmp/nashino"
if __name__=="__main__":
    import __main__; import time; t=time.time(); A=ami.Ami(C.base()).make(); print("網",len(A.streets),round(time.time()-t,1)); m=Machi(A).net(); print("道",len(m.E),round(time.time()-t,1)); m.cross(); print("交差点",len(m.N),"短い",sum(e.len<12 for e in m.E),"だめな形",sum(not p.is_valid for _,p in m.poly.values()),sum(not e.strip.is_valid for e in m.E),round(time.time()-t,1)); m.heights(); print(round(time.time()-t,1)); m.ground(); print([(t_,e.name,c.round().tolist()) for e,c,t_,_ in m.kiri]); A.lines=None; pickle.dump(m,open(OUT+"/kumi.pkl","wb")); print(round(time.time()-t,1))
