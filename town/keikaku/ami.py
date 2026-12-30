"""道の網を作る。骨組みの道と、線路・川・崖で囲まれた所を、町の型に合わせて細い道で割っていく"""
import numpy as np,shapely,random,math,pickle,sys
from shapely.geometry import LineString,Polygon,Point,box,MultiPolygon
from shapely.ops import polygonize,split,unary_union,linemerge
from shapely import STRtree
from scipy.ndimage import gaussian_filter
import sekkei as S,chikei as C
def rnd(*k): return random.Random("梨野"+"/".join(map(str,k)))
def machi(e,n):
    for m in S.MACHI:
        if m[1]<=e<m[2] and m[3]<=n<m[4]: return m
    return S.MACHI[-1]
def site(k):
    """施設の敷地の形"""
    if k[0] in S.IKE: return C.ike(k[0]).buffer(20 if k[0]=="三日月池公園" else 15).simplify(1.5)
    return shapely.affinity.rotate(box(k[2]-k[4]/2,k[3]-k[5]/2,k[2]+k[4]/2,k[3]+k[5]/2),S.MUKI.get(k[0],0))
def polys(g): return [p for p in getattr(g,"geoms",[g]) if p.geom_type=="Polygon"]
def segs(g): return [l for l in getattr(g,"geoms",[g]) if l.geom_type=="LineString" and l.length>.01]
def snap_ends(L):
    """端を、近くの道の上にぴったり乗せる。乗せられた道には頂点を足す"""
    for i,(r,p) in enumerate(L):
        for k in(0,-1):
            e=Point(p[k][:2])
            if S.soto(e.x,e.y,40): continue
            if k==0 and "止" in r[4] or "両止" in r[4]: continue
            c=[(LineString(q[:,:2]).distance(e),j) for j,(_,q) in enumerate(L) if j!=i]; d,j=min(c)
            if d>34: continue
            q=L[j][1]; l=LineString(q[:,:2]); s=l.project(e); D=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]; m=int(np.argmin(abs(D-s)))
            if abs(D[m]-s)<2.2: t=q[m,:2]
            else: pt=l.interpolate(s); t=np.array([pt.x,pt.y]); a=int(np.searchsorted(D,s)); L[j][1]=np.insert(q,a,t,0)
            if d<3: L[i][1][k]=t
            else: L[i][1]=np.vstack([t,L[i][1]]) if k==0 else np.vstack([L[i][1],t])
    return L
def slopes(H):
    """道も家も置けない急な斜面"""
    import contourpy
    gy,gx=np.gradient(gaussian_filter(H,1.2),C.STEP); s=np.hypot(gx,gy); g=contourpy.contour_generator(C.AE,C.AN,s,fill_type="OuterOffset"); P,O=g.filled(.30,9); out=[]
    for p,o in zip(P,O): r=[p[a:b] for a,b in zip(o,o[1:])]; q=Polygon(r[0],[h for h in r[1:] if Polygon(h).area>600]).buffer(0); out+=[k for k in polys(q.buffer(-2).buffer(4).buffer(-2)) if k.area>900]
    return unary_union(out).simplify(1.2)
class Ami:
    def __init__(s,H):
        s.H=H; s.walls={}; L=[[r,C.line(r)[:,:2].copy()] for r in S.ROADS]; L=snap_ends(L); s.L=L
        rp,rz=C.rail(); s.rail=LineString(rp[:,:2]); d=np.abs(rz-C.at(H,rp[:,0],rp[:,1])); s.railzone=unary_union([Point(p[:2]).buffer(7.2+2.8*w+1.7*min(k,9)*(k>.4),8) for p,k,w in zip(rp,d,C.eki(rp)) if not S.TUNNEL[0]<p[0]<S.TUNNEL[1]]+[C.ekisha()]).buffer(.5)
        s.river=LineString(C.smooth(S.RIVER,8)).buffer(66,8); b=C.smooth(S.BROOK,8); s.brook=LineString(b).buffer(11.5,cap_style="flat"); s.slope=slopes(H)
        s.kouka=[]; free=[]
        for r,p in L:                                                    # 高い区間を切り分ける
            m=np.zeros(len(p),bool)
            for n,ax,a,b_,*o in S.KOUKA:
                if n==r[0]: c=p[:,0 if ax=="E" else 1]; q=p[:,1 if ax=="E" else 0]; m|=(c>a)&(c<b_)&(not o or (q>o[0][0])&(q<o[0][1]))
            i=0
            while i<len(p):
                j=i
                while j+1<len(p) and m[j+1]==m[min(i+1,len(p)-1)]: j+=1
                if j==i: break
                (s.kouka if m[min(i+1,len(p)-1)] else free).append((r,p[max(0,i):j+1])); i=j
        s.free=free; s.kpoly=unary_union([LineString(p).buffer(r[1]/2+1.4,cap_style="square") for r,p in s.kouka])
        s.dan=[(("段","段",w),C.smooth(P,6)[:,:2]) for n,P,w in S.KAIDAN]
        s.sites=[(k,site(k)) for k in S.SITES]
        s.streets=[]; s.blocks=[]; s.ends={}; s.virtual=[]
    def node(s,p):
        """近くの交差点に合わせる"""
        k=(round(p.x/14),round(p.y/14)); best=None
        for a in(-1,0,1):
            for b in(-1,0,1):
                for q in s.ends.get((k[0]+a,k[1]+b),()):
                    d=q.distance(p)
                    if d<13 and (best is None or d<best[0]): best=(d,q)
        return best[1] if best else None
    def add_end(s,p): s.ends.setdefault((round(p.x/14),round(p.y/14)),[]).append(p)
    def faces(s):
        dom=S.ryoiki(70); edge=dom.boundary; net=unary_union([LineString(p) for _,p in s.free]+[LineString(p) for _,p in s.dan]+[edge]); s.net=net
        for l in segs(net): [s.add_end(Point(c)) for c in(l.coords[0],l.coords[-1])]
        wall=unary_union([s.railzone,s.river,s.brook,s.slope,s.kpoly]); out=[]
        for p in polygonize(net):
            if p.area<60 or S.TONARI and not dom.contains(p.representative_point()): continue
            out+=[q for q in polys(p.difference(wall).buffer(-.6).buffer(.6)) if q.area>120]
        s.wall=wall; return out
    def grade(s,l):
        n=max(2,int(l.length/8)); t=np.linspace(0,1,n+1); p=shapely.line_interpolate_point(l,t,normalized=True); z=C.at(s.H,shapely.get_x(p),shapely.get_y(p)); return float(np.max(np.abs(np.diff(z)))/(l.length/n)) if n else 0
    def cuts(s,P,axis,pos,r,jit):
        """axis の向きに、重心からの横の位置 pos で引く線"""
        a=axis+math.radians(r.gauss(0,jit)) if jit else axis; c=P.centroid; nx,ny=-math.sin(a),math.cos(a); x,y=c.x+nx*pos,c.y+ny*pos; d=3000; return LineString([(x-d*math.cos(a),y-d*math.sin(a)),(x+d*math.cos(a),y+d*math.sin(a))])
    def open(s,P):
        """中に崖などの島がある形を、島を通る線で開く。ゆるい所だけ道にする"""
        h=max((Polygon(q) for q in P.interiors),key=lambda q:q.area); c=h.representative_point(); best=None
        for i in range(12):
            a=math.pi*i/12; d=3000; l=LineString([(c.x-d*math.cos(a),c.y-d*math.sin(a)),(c.x+d*math.cos(a),c.y+d*math.sin(a))]); g=segs(l.intersection(P))
            Q=polys(split(P,l)); k=sum(q.length for q in g)*(1+4*max(s.grade(q) for q in g)); 
            if len(Q)>1 and(best is None or k<best[0]): best=(k,g,Q)
        for k in best[1]:
            f=s.fit(k,P) if k.length<420 and s.grade(k)<.14 else None
            if f is None: s.virtual.append(np.array(k.coords))
            if f is not None: s.streets.append((("",4.5,"",None,"道"),np.array(k.coords))); [s.add_end(Point(q)) for q in(k.coords[0],k.coords[-1])]
        return best[2]
    def divide(s,P,depth=0,key=0):
        if any(Polygon(q).area>150 for q in P.interiors): return [s.divide(q,depth+1) for q in s.open(P)]
        if P.interiors: P=Polygon(P.exterior)
        c=P.representative_point(); M=machi(c.x,c.y); K=S.KATA[M[5]]; W,Lm,wl,ws,grid,jit,_,dead=K; r=rnd("割る",round(c.x),round(c.y)); st=[(k,q) for k,q in s.sites if q.intersection(P).area>.45*q.area]
        big=any(q.area>420 for _,q in st); keep=unary_union([q.buffer(-3 if q.area>420 else 1) for _,q in st]) if st else None
        o=shapely.oriented_envelope(P); X=np.array(o.exterior.coords)[:4]; e0,e1=X[1]-X[0],X[2]-X[1]; l0,l1=np.hypot(*e0),np.hypot(*e1)
        if grid is None:
            ax=math.atan2(*(e0 if l0>=l1 else e1)[::-1]); Lu,Lv=max(l0,l1),min(l0,l1)
            gx=C.at(s.H,c.x+15,c.y)-C.at(s.H,c.x-15,c.y); gy=C.at(s.H,c.x,c.y+15)-C.at(s.H,c.x,c.y-15); g=math.hypot(gx,gy)/30
            if g>.07 and M[5] in("丘の町","台","崖下","梨畑の町","小開発") : ax=math.atan2(gx,-gy); q=np.array(P.exterior.coords); u=q@[math.cos(ax),math.sin(ax)]; v=q@[-math.sin(ax),math.cos(ax)]; Lu,Lv=np.ptp(u),np.ptp(v)
        else: ax=math.radians(grid); q=np.array(P.exterior.coords); Lu,Lv=np.ptp(q@[math.cos(ax),math.sin(ax)]),np.ptp(q@[-math.sin(ax),math.cos(ax)])
        fv,fu=Lv/W,Lu/Lm; best=None; fb=None
        if P.area>W*Lm*.55 or min(fv,fu)>.5 or big:
            tries=[]
            if fv>1.42: tries.append(("長",fv))
            if fu>1.38: tries.append(("短",fu))
            if big and not tries and P.area>1.5*sum(q.area for _,q in st): tries=[("長",1.9),("短",1.9)]
            tries.sort(key=lambda t:-t[1])
            if M[5]=="耕地" and 1.7<fv<2.4 and fu>.7 and r.random()<.3: tries=[("縦",fu*3)]      # ところどころ、向きを変えて割った区画
            for kind,f in tries:
                A=ax if kind=="長" else ax+math.pi/2; ext=Lv if kind=="長" else Lu; n=max(2,round(f)); pitch=W if kind=="長" else 36.4 if kind=="縦" else Lm; cc=np.array(P.exterior.coords)@[-math.sin(A),math.cos(A)]; mid=(cc.min()+cc.max())/2-np.array([c.x,c.y])@[-math.sin(A),math.cos(A)]; c0=P.centroid; base=np.array([c0.x,c0.y])@[-math.sin(A),math.cos(A)]
                if grid is not None:
                    lo=base; g0=0 if kind=="長" else 20; k=np.arange(-60,60)*pitch+g0-base; mm=(cc.min()+cc.max())/2-base; k=k[(k>cc.min()-base+pitch*.42)&(k<cc.max()-base-pitch*.42)]; pos=sorted(k,key=lambda t:abs(t-mm))[:4]
                else:
                    mm=(cc.min()+cc.max())/2-base; j=n//2; q0=mm if n%2==0 else mm+(r.choice((-1,1)))*ext/n/2; pos=[q0+r.uniform(-.09,.09)*ext/n*(i>0)+[0,.12,-.12,.24,-.24,.33,-.33][i]*ext/n for i in range(7)]
                if keep is not None:
                    q=np.vstack([np.array(k.exterior.coords) for _,k in st])@[-math.sin(A),math.cos(A)]-base; pos=([q.max()+5,q.min()-5] if big else [])+list(pos)
                for i,p in enumerate(pos):
                    l=s.cuts(P,A,p,r,jit if i%2==0 else jit*.5); g=[k for k in segs(l.intersection(P)) if k.length>14]
                    for k in sorted(g,key=lambda k:-k.length)[:3]:                 # 1本ずつ試す。くびれた形でも割れる
                        if keep is not None and k.intersects(keep): continue
                        k=s.fit(k,P)
                        if k is None: continue
                        gr=s.grade(k)
                        try: Q=polys(split(P,shapely.affinity.scale(k,1+.02/k.length,1+.02/k.length)))
                        except Exception: continue
                        if gr>.17 and (k.length>95 or M[5] in("耕地","駅前","区画整理","田","新田")):
                            if len(Q)>1 and min(q.area for q in Q)>900 and(fb is None or k.length<fb[0]): fb=(k.length,k,Q)
                            continue
                        if len(Q)<2 or min(a.area for a in Q)<min(260,W*14): continue
                        thin=min(2*a.area/a.length for a in Q); score=abs(i)*.12+max(0,gr-.10)*22+max(0,9-thin)*.5+(len(g)-1)*.3+(0 if kind==tries[0][0] else .6)
                        if best is None or score<best[0]: best=(score,[k],Q,kind,gr)
        if best and best[0]<4.2 and depth<26:
            _,g,Q,kind,gr=best; w=r.choice(wl if kind=="長" else ws); t="段" if gr>.17 else "道"
            if w>=5 and M[5] in("耕地",) and kind=="短" and r.random()<.3: w=4
            for k in g: s.streets.append((("",2.4 if t=="段" else w,M[6],None,t),np.array(k.coords))); [s.add_end(Point(q)) for q in(k.coords[0],k.coords[-1])]
            for q in Q: s.divide(q,depth+1)
            return
        if fb and P.area>2.6*W*Lm and depth<26:                            # 急で道にできない。形だけ割って、平らな所を先へ進める
            s.virtual.append(np.array(fb[1].coords)); [s.divide(q,depth+1) for q in fb[2]]; return
        # 行き止まりの道
        if not big and dead and r.random()<dead and P.area>1500 and Lv>30 and len(P.exterior.coords)<40:
            A=ax+math.pi/2; l=s.cuts(P,A,r.uniform(-.1,.1)*Lu,r,1); g=segs(l.intersection(P))
            if len(g)==1 and g[0].length>30:
                k=np.array(g[0].coords); a,b=(0,1) if r.random()<.5 else (1,0); on=s.near(Point(k[a])) 
                if not on: a,b=b,a; on=s.near(Point(k[a]))
                if on:
                    k=k[[a,b]]; d=k[1]-k[0]; f=1-13/np.hypot(*d)
                    if s.grade(LineString([k[0],k[0]+d*f]))<.13 and s.node(Point(k[0])) is None: s.streets.append((("",4,M[6],None,"奥"),np.array([k[0],k[0]+d*f]))); s.add_end(Point(k[0])); Q=polys(split(P,shapely.affinity.scale(LineString(k),1.001,1.001))); s.virtual.append(np.array([k[0]+d*f,k[1]])); s.blocks+=[(q,M,None) for q in Q]; return
        s.blocks.append((P,M,st))
    def near(s,p): return s.lines.query(p.buffer(.3),predicate="intersects").size>0 or any(LineString(q).distance(p)<.3 for r_,q in s.streets[-400:])
    def fit(s,l,P):
        """端を、近い交差点か、街区の縁に合わせる。浅い角度で当たる線は使わない"""
        q=[Point(l.coords[0]),Point(l.coords[-1])]; b=P.exterior
        for i in(0,1):
            n=s.node(q[i])
            if n is not None and b.distance(n)<.05: q[i]=n
        l=LineString(q)
        if l.length<12: return None
        a=math.atan2(q[1].y-q[0].y,q[1].x-q[0].x)
        for p in q:
            t=b.project(p); u,v=b.interpolate((t-3)%b.length),b.interpolate((t+3)%b.length); k=abs(math.sin(a-math.atan2(v.y-u.y,v.x-u.x)))
            if k<.62: return None
        return l if l.buffer(-0).difference(P.buffer(.6)).length<1 else None
    def make(s):
        F=s.faces(); s.lines=STRtree([LineString(p) for _,p in s.free]+[LineString(p) for _,p in s.dan])
        for p in sorted(F,key=lambda q:-q.area): s.divide(p)
        return s
