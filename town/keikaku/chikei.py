"""地形を作る。sekkei.py の線から、5m ごとの標高の表を作る"""
import sys,numpy as np,shapely
from shapely.geometry import LineString,Polygon,Point
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.interpolate import CubicSpline
import sekkei as S
STEP=5; PAD=100; AE,AN=(np.arange(S.WAKU[i]-PAD,S.WAKU[i+2]+PAD+1,STEP) for i in(0,1)); EE,NN=np.meshgrid(AE,AN)          # EE[n,e]
def smooth(P,step=6,straight=False):
    """手で置いた点を、なめらかな線に"""
    P=np.array(P,float)
    if straight or len(P)<3: d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; n=max(1,int(d[-1]/step)); return P
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T)**.7)]; c=CubicSpline(d,P,bc_type="natural"); t=np.concatenate([np.linspace(a,b,max(2,int(np.hypot(*(q-p)[:2])/step)+1))[:-1] for a,b,p,q in zip(d,d[1:],P,P[1:])]+[[d[-1]]]); return c(t)
def noise(seed,scale,amp=1):
    r=np.random.default_rng(seed); g=gaussian_filter(r.standard_normal(EE.shape),scale/STEP); return g/g.std()*amp
def dist(line): return shapely.distance(shapely.points(EE,NN),line)
def ss(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def rise(t):
    t=np.clip(t,0,1); f=ss(t*.96+.02)*.55+t*.45; return np.where(t>=1,1,np.clip(f,0,1))
def field(V):
    """谷底の標高と、谷らしさ（0〜1）"""
    z=np.zeros(EE.shape); W=np.zeros(EE.shape)
    for v in V:
        v=smooth(v,10); P=v[:,:2]; best=np.full(EE.shape,1e9); zz=np.zeros(EE.shape); wd=np.zeros(EE.shape); I=list(range(0,len(v),3)); I+=[len(v)-1] if I[-1]!=len(v)-1 else []
        for i,j in zip(I,I[1:]):
            p,q=v[i],v[j]; d=q[:2]-p[:2]; l=(d@d) or 1; t=np.clip(((EE-p[0])*d[0]+(NN-p[1])*d[1])/l,0,1); k=np.hypot(EE-p[0]-t*d[0],NN-p[1]-t*d[1]); m=k<best; best=np.where(m,k,best); zz=np.where(m,p[2]+(q[2]-p[2])*t,zz); wd=np.where(m,p[3]+(q[3]-p[3])*t,wd)
        w=np.exp(-(best/(wd*.8+45))**2)+1e-9; z=(z*W+zz*w)/(W+w); W=W+w
    return z,np.clip(W,0,1)
def north(L):
    f=smooth(L,10); return Polygon([*map(tuple,f),(2400,f[-1][1]),(2400,2400),(-2400,2400),(-2400,f[0][1])]).buffer(0)
def carve(P,V):
    for v in V:
        v=smooth(v,10); c=[Point(p[0],p[1]).buffer(max(4,p[3])) for p in v]; P=P.difference(shapely.union_all([shapely.convex_hull(a.union(b)) for a,b in zip(c,c[1:])]))
    return P
def noise2(seed,se,sn,amp):
    """東西にのびたうねり。段ができた時の、川の中州と流れのあと"""
    r=np.random.default_rng(seed); g=gaussian_filter(r.standard_normal(EE.shape),(sn/STEP,se/STEP)); return g/g.std()*amp
def asatani():
    """浅い谷の深さ"""
    D=np.zeros(EE.shape)
    for v in S.ASATANI:
        v=smooth(v,8); best=np.full(EE.shape,1e9); dp=np.zeros(EE.shape); wd=np.ones(EE.shape)*30
        for i in range(0,len(v)-1,2):
            p,q=v[i],v[min(len(v)-1,i+2)]; d=q[:2]-p[:2]; l=(d@d) or 1; t=np.clip(((EE-p[0])*d[0]+(NN-p[1])*d[1])/l,0,1); k=np.hypot(EE-p[0]-t*d[0],NN-p[1]-t*d[1]); m=k<best; best=np.where(m,k,best); dp=np.where(m,p[2]+(q[2]-p[2])*t,dp); wd=np.where(m,p[3]+(q[3]-p[3])*t,wd)
        D=np.maximum(D,dp*np.exp(-(best/(wd*1.25))**2))
    return D
def yurui(w,L):
    """崖のふちの坂の長さを、くぼみの所だけのばす"""
    for e,n,r,k in L: g=np.exp(-(np.hypot(EE-e,NN-n)/r)**4); w=w*(1-g)+k*g
    return w
def make():
    if S.JIMEN: return S.JIMEN(sys.modules[__name__]),None       # となりの街は、自分の地面の作り方を持つ
    up=north(S.UPPER); f=smooth(S.LOWER,10); u=smooth(S.UPPER,10); mid=Polygon([*map(tuple,f),(660,620),(700,2400),(-2400,2400),(-2400,f[0][1])]).buffer(0).union(up)
    vz,vw=field(S.VALLEY); U=carve(up,S.VALLEY); Mi=carve(mid,S.VALLEY[:1])
    ins=lambda P:shapely.contains_xy(P,EE,NN); du=np.where(ins(U),dist(U.boundary),0); dm=np.where(ins(Mi),dist(Mi.boundary),0); toe=np.where(ins(mid),0,dist(mid.boundary))
    old=dist(LineString(smooth(S.OLD_RIVER,10))); flat=5.9-EE*.00075; low=flat+1.6*np.exp(-toe/120)+1.6*np.exp(-((old-46)/40)**2)-1.0*np.exp(-(old/17)**2)+noise(3,170,.20)*np.clip(toe/60,0,1)
    low=np.where(vw>.02,low*(1-ss(vw*1.6))+np.minimum(vz,np.maximum(low,vz))*ss(vw*1.6),low)
    ter=13.2-EE*.0009+(NN+100).clip(-400,900)*.0016+noise(21,190,.30); rl=dist(LineString(smooth(S.RAIL,6)[:,:2])); nr=1-.6*np.exp(-(rl/38)**2); eg=1-.6*np.exp(-(np.hypot(EE+210,NN-130)/170)**4); ter=ter+noise2(31,95,42,.9)*nr*eg; wm=yurui(np.clip(24+noise(8,120,7),14,42)*(1+.5*(vw>.1)),S.YURUI2); H=low+(ter-low).clip(0)*rise((dm+noise(13,40,2.5)*(dm>4))/wm)
    F=np.where(vw>.02,H*(1-ss(vw*1.4))+vz*ss(vw*1.4),H); F=np.where(du>0,F,H*(dm>0)+np.where(dm>0,0,H)); F=np.where((du<=0)&(vw>.35)&ins(up),vz*ss((vw-.35)*2.2)+F*(1-ss((vw-.35)*2.2)),F)
    suso=np.where(ins(U),0,dist(U.boundary)); F=np.where(ins(U)|~ins(mid),F,F+3.4*np.exp(-suso/40)*nr*(1-ss(vw*1.4)))
    F=np.where(ins(U),F+3.4*(1-ss(vw*1.4)),F); top=29.6+NN.clip(-200)*.0014-EE*.0003+noise(5,260,.9)-1.0*np.exp(-(du/150)**2); wu=yurui(np.clip(50+noise(9,140,14),26,86)*(1+.5*(vw>.05)),S.YURUI); top=top+noise2(33,95,75,.95)*ss(du/140); H=F+(top-F).clip(0)*rise((du+noise(11,45,4)*(du>6))/wu)*(du>0)
    v=asatani()*nr*np.where(vw>.02,1-ss(vw*2.2),1); H=np.where(ins(mid),np.maximum(H-v,np.minimum(H,low+.35)),H)      # 浅い谷は、低地の面より下へはほれない
    rp,rz=rail(); from scipy.spatial import cKDTree; m=(rp[:,0]<S.TUNNEL[0]-20)|(rp[:,0]>S.TUNNEL[1]+400); dd,ii=cKDTree(rp[m][:,:2]).query(np.c_[EE.ravel(),NN.ravel()]); dz=rz[m][ii].reshape(EE.shape)-H; H=H+np.where(np.abs(dz)<3.4,dz,0)*np.exp(-(dd.reshape(EE.shape)/46)**2)*.92*(rl<200)*(EE<330)      # 線路は、段の上のいちばん平らな所をえらんで通した
    for e,n,r,h in S.KOFUN: d=np.hypot(EE-e,NN-n)/r; H=H+h*ss((1.25-d)/.95)
    return gaussian_filter(H,1.3),(U,Mi)
def at(H,e,n):
    q=map_coordinates(H,[np.atleast_1d((np.asarray(n,float)-AN[0])/STEP),np.atleast_1d((np.asarray(e,float)-AE[0])/STEP)],order=1,mode="nearest"); return float(q[0]) if np.ndim(e)==0 and np.ndim(n)==0 else q
def ike(n):
    """池の形。まん中が太く、両はしが細い"""
    P,w=S.IKE[n]; p=smooth(P,5); t=np.linspace(0,1,len(p)); return shapely.union_all([Point(a,b).buffer(max(1.5,w/2*(1-(2*u-1)**2)**(.6 if n=="弁天池" else .8)),12) for (a,b),u in zip(p,t)]).convex_hull if n=="弁天池" else shapely.union_all([shapely.convex_hull(Point(*p[i]).buffer(max(1.2,w/2*(1-(2*t[i]-1)**2)**.75),12).union(Point(*p[i+1]).buffer(max(1.2,w/2*(1-(2*t[i+1]-1)**2)**.75),12))) for i in range(len(p)-1)])
def base():
    """make() の結果を使い回す"""
    import hashlib,os,inspect; k=hashlib.md5((repr([S.UPPER,S.LOWER,S.VALLEY,S.OLD_RIVER,S.KOFUN,S.YURUI,S.YURUI2,S.ASATANI,S.RAIL]+([S.MACHI_NA,S.WAKU,open(S.MOTO).read()] if S.JIMEN else []))+open(__file__).read().split('def at(')[0]).encode()).hexdigest()[:10]; f=f"/tmp/nashino_{k}.npy"
    if not os.path.exists(f): np.save(f,make()[0])
    return np.load(f)
if __name__=="__main__":
    H,p=make(); print(H.min(),H.max(),at(H,[0,-440,700,-1300],[0,300,0,0]))
def grade(z,d,g):
    """勾配を g までに抑える。削る分と盛る分を半分ずつにする"""
    k=np.abs(d[:,None]-d[None,:])*g; return (np.max(z[None,:]-k,1)+np.min(z[None,:]+k,1))/2
def length(p): return np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]
def cut(H,p,z,hw,up=1.1,down=1.6,reach=40,square=False):
    """道や線路の高さに、地面を削る・盛る。up,down は斜面のゆるさ（横÷縦）"""
    if len(p)<2: return H
    H=H.copy(); T=[(np.array([1e9]),)]; from scipy.spatial import cKDTree
    q=np.vstack([np.c_[np.linspace(a[0],b[0],5)[:-1],np.linspace(a[1],b[1],5)[:-1],np.linspace(s,t,5)[:-1]] for a,b,s,t in zip(p[:,:2],p[1:,:2],z,z[1:])]); t=cKDTree(q[:,:2]); m=(EE>q[:,0].min()-reach)&(EE<q[:,0].max()+reach)&(NN>q[:,1].min()-reach)&(NN<q[:,1].max()+reach)
    d,i=t.query(np.c_[EE[m],NN[m]],distance_upper_bound=reach); ok=np.isfinite(d); i=np.where(ok,i,0); zz=q[i,2]; k=np.where(ok,(d-hw).clip(0),1e9); h=H[m]
    if square:                                                       # 線の両はしより先は、けずらない（トンネルの口）
        for e,f in((q[0],q[4]),(q[-1],q[-5])): u=(e-f)[:2]; u=u/np.hypot(*u); k=np.where((EE[m]-e[0])*u[0]+(NN[m]-e[1])*u[1]>.5,1e9,k)
    H[m]=np.where(ok,np.minimum(np.maximum(h,zz-k/down),zz+k/up),h); return H
def line(r):
    n,w,t,P,f=r
    if "まっすぐ" not in f: return smooth(P,6)
    q=[]; [q.extend(np.linspace(a,b,max(2,int(np.hypot(*np.subtract(b,a))/6))+1)[(1 if i else 0):].tolist()) for i,(a,b) in enumerate(zip(P,P[1:]))]; return np.array(q)
def rail():
    p=smooth(S.RAIL,6); a=np.array(S.RAIL_Z); d=length(p); z=np.interp(p[:,0],a[:,0],a[:,1]); z=gaussian_filter(z,14,mode="nearest"); return p,z
def eki(p):
    """駅の広がり。上り下りがすれ違うので、駅の前後だけ線路の敷地が広い: 0〜1"""
    return ss((118-np.hypot(*(np.asarray(p)[...,:2]-np.array(S.STATION)).T))/45)
def ekisha():
    """駅舎と、その前後の平らな所"""
    from shapely.affinity import rotate; p,_=rail(); i=int(np.hypot(*(p[:,:2]-np.array(S.STATION)).T).argmin()); d=p[i+2,:2]-p[i-2,:2]; a=np.arctan2(d[1],d[0]); n=np.array([np.sin(a),-np.cos(a)]); c=p[i,:2]+n*12.6
    return rotate(shapely.box(c[0]-17,c[1]-5.4,c[0]+17,c[1]+5.4),np.degrees(a),origin=tuple(c))
