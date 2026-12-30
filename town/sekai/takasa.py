"""地方の標高の表を作る。大わくの高さ → 水にけずらせて谷を作る → 川の低地と海をはめる。約20秒。要る物: numpy scipy shapely numba"""
import os,sys,heapq,numpy as np,shapely,numba
from scipy.interpolate import RBFInterpolator,CubicSpline
from scipy.ndimage import gaussian_filter,distance_transform_edt
from shapely.geometry import Polygon
sys.path.insert(0,os.path.dirname(__file__)); import chihou as C
X=np.arange(C.E0,C.E1+1e-6,C.D); Y=np.arange(C.N0,C.N1+1e-6,C.D); EE,NN=np.meshgrid(X,Y)
def smooth(P,step=.15):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T)**.6)]; c=CubicSpline(d,P[:,:2],bc_type="natural"); t=np.unique(np.concatenate([np.linspace(a,b,max(2,int(np.hypot(*(q-p)[:2])/step))) for a,b,p,q in zip(d,d[1:],P,P[1:])])); return np.c_[c(t),np.array([np.interp(t,d,P[:,k]) for k in range(2,P.shape[1])]).T] if P.shape[1]>2 else c(t)
def wavy(P,amp,wl,seed):
    """海岸や川の、細かい出入り"""
    r=np.random.default_rng(seed); n=len(P); s=np.arange(n)*.15; T=np.gradient(P[:,:2],axis=0); T/=np.hypot(*T.T)[:,None]+1e-9; w=sum(np.sin(2*np.pi*s/(wl/k)+r.uniform(0,6.3))/k for k in(1,1.7,2.9,4.6)); w*=np.minimum(1,np.minimum(s,s[::-1])/3); Q=P.copy(); a=amp*np.interp(np.hypot(P[:,0],P[:,1]),(3,9),(0,1)); Q[:,0]-=T[:,1]*w*a; Q[:,1]+=T[:,0]*w*a; return Q
def fbm(seed,l0,n=5,g=.55):
    r=np.random.default_rng(seed); z=0
    for k in range(n): q=gaussian_filter(r.standard_normal(EE.shape),l0/2**k/C.D,mode="wrap"); z=z+q/q.std()*g**k
    return z/np.std(z)
def umi():
    p=np.array(C.UMI+C.UMI[:1],float); return shapely.make_valid(Polygon(wavy(smooth(p),.28,7,4)))
def kawa(): return {k:wavy(smooth(v),{"真菰川":.7}.get(k,.32),{"真菰川":9}.get(k,5),i) for i,(k,v) in enumerate(C.KAWA.items())}
@numba.njit(cache=True)
def fill(z,fix):                                                   # くぼ地を埋めながら、水の流れる先を決める
    h,w=z.shape; n=h*w; rec=np.arange(n); done=np.zeros(n,np.uint8); order=np.empty(n,np.int64); c=0; q=[(0.,0)]; q.pop()
    for i in range(n):
        if fix.flat[i]: heapq.heappush(q,(z.flat[i],i)); done[i]=1
    while q:
        a,i=heapq.heappop(q); order[c]=i; c+=1; y,x=i//w,i%w
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                u,v=y+dy,x+dx
                if 0<=u<h and 0<=v<w and not done[u*w+v]:
                    j=u*w+v; done[j]=1; rec[j]=i; b=z.flat[j]
                    if b<=a: b=a+1e-3; z.flat[j]=b
                    heapq.heappush(q,(b,j))
    return rec,order
@numba.njit(cache=True)
def down(z,fix,rec):                                               # いちばん急な下り先へ
    h,w=z.shape
    for y in range(h):
        for x in range(w):
            i=y*w+x
            if fix[y,x]: continue
            b=0.; r=rec[i]
            for dy in(-1,0,1):
                for dx in(-1,0,1):
                    u,v=y+dy,x+dx
                    if (dy or dx) and 0<=u<h and 0<=v<w:
                        s=(z[y,x]-z[u,v])/((dy*dy+dx*dx)**.5)
                        if s>b: b=s; r=u*w+v
            rec[i]=r
@numba.njit(cache=True)
def cut(z,fix,rec,order,U,K,dt,D,m):
    n=z.size; w=z.shape[1]; A=np.ones(n)*D*D
    for k in range(n-1,-1,-1):
        i=order[k]
        if rec[i]!=i: A[rec[i]]+=A[i]
    for k in range(n):
        i=order[k]; r=rec[i]
        if fix.flat[i] or r==i: continue
        d=D*(2**.5 if (i%w!=r%w and i//w!=r//w) else 1.); f=K.flat[i]*dt*A[i]**m/d; z.flat[i]=(z.flat[i]+dt*U.flat[i]+f*z.flat[r])/(1+f)
    return A
def make():
    P=np.array(C.OOWAKU,float); sea=shapely.contains_xy(umi(),EE,NN); G=np.log(P[:,2]); big=np.exp(RBFInterpolator(P[:,:2],G,kernel="thin_plate_spline",smoothing=.05)(np.c_[EE.ravel(),NN.ravel()]).reshape(EE.shape)).clip(8,2500)
    m=np.clip((big-70)/500,0,1)**.7; z=big*np.exp((fbm(1,7)*.20)*m)+fbm(2,3)*np.clip(big*.03,0.6,14)
    K=kawa(); L=np.full(EE.shape,1e9); LZ=np.zeros(EE.shape); fix=sea.copy(); from scipy.spatial import cKDTree
    for k,p in K.items():
        dd,ii=cKDTree(p[:,:2]).query(np.c_[EE.ravel(),NN.ravel()]); dd=dd.reshape(EE.shape); h=np.array(C.HABA[k]); w=np.where(NN.ravel()>p[ii,1],np.interp(p[ii,0],h[:,0],h[:,1]),np.interp(p[ii,0],h[:,0],h[:,2])).reshape(EE.shape); q=dd/w; b=q<L; L=np.where(b,q,L); LZ=np.where(b,p[ii,2].reshape(EE.shape)+1.2*np.minimum(dd,4)*(p[ii,2].reshape(EE.shape)<90),LZ)
    L=L*(1+.16*fbm(7,2.6,3)); ds=distance_transform_edt(~sea)*C.D; beach=ds<.8+.5*fbm(9,4,2); low=(L<1)|(beach&(big<70)); LZ=np.where(L<1,LZ,1.4+ds*1.5); z=np.where(low,LZ,np.maximum(z,LZ*(L<3)+4*(L<3))); z[sea]=0; fix|=low
    KK=np.interp(big,(45,90,220,900),(.004,.012,.026,.040))*np.exp(.45*fbm(12,2.2,4)); U=np.clip(big-90,0,None)*.010; D=C.D; r=np.random.default_rng(5)
    for i in range(30):
        z=np.where(fix,z,z+r.standard_normal(z.shape)*np.interp(big,(20,60,300,1500),(.05,.8,7,22))*(i<22)); rec,order=fill(z,fix); down(z,fix,rec); o=np.argsort(z.ravel(),kind="stable"); A=cut(z,fix,rec,o,U,KK,2.5,D,.5); z=np.where(fix,z,z+.22*(gaussian_filter(z,.9)-z))
    from scipy.ndimage import maximum_filter                       # 頂きを、手で決めた高さに合わせる
    top=gaussian_filter(maximum_filter(np.where(sea,0,z),31),12); g=np.clip(gaussian_filter(big,8)/np.maximum(top,1),.12,1.6); z=np.where(fix,z,np.maximum(z*(1+(g*1.2-1)*np.interp(big,(50,220),(0,1))),np.minimum(z,4)))
    fuse=~fix&(z<np.where(L<4,LZ,-9)); z=np.where(fuse,LZ+1,z)
    e,n,h=C.FUJI; r=np.hypot(EE-e,NN-n); t=np.arctan2(NN-n,EE-e); c=h*np.exp(-r/6.1)+0; c=c*(1-.03*np.sin(23*t+fbm(3,3))*np.clip(r/3,0,1)); c=np.where(r<.35,h-190,c); z=np.where(r<30,np.maximum(z*np.clip((r-9)/12,0,1),c)+0,z)
    q=np.load(os.path.join(os.path.dirname(__file__),"../takasa.npz")); z=machi(z,q); z[sea]=-1; return z,sea,A.reshape(EE.shape)
def machi(z,q):
    """梨野の所は、本物の標高の表をはめる"""
    from scipy.ndimage import map_coordinates; H=q["z"][::-1,::-1]/50.; a=(H.shape[0]-1)/2; st=5; G=gaussian_filter(H,100/st); m=np.maximum(abs(EE),abs(NN)); v=map_coordinates(G,[(NN*1000/st+a).ravel(),(EE*1000/st+a).ravel()],order=1,mode="nearest").reshape(z.shape); w=np.clip((3.2-m)/1.2,0,1); return z*(1-w)+v*w
def load():
    import hashlib; k=hashlib.md5((open(C.__file__).read()+open(__file__).read()).encode()).hexdigest()[:8]; f=f"/tmp/chihou_{k}.npz"
    if not os.path.exists(f): z,s,a=make(); np.savez_compressed(f,z=z.astype("f4"),s=s,a=a.astype("f4"))
    q=np.load(f); return q["z"],q["s"],q["a"]
if __name__=="__main__":
    z,s,a=load(); q=lambda e,n:float(z[int((n-C.N0)/C.D+.5),int((e-C.E0)/C.D+.5)]); print({k:round(q(*p)) for k,p in dict(梨野高台=(-.6,1),北=(0,8),低地=(1,-1),青瀬=(-27,5),雲切=(-60,20),遊園地=(-9,2.4)).items()})
