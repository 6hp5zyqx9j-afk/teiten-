"""地図の絵。真上の絵（tex.png）と、建物の箱（box.npz）を作り、ezu3d.py が立体に撮る"""
import numpy as np,math,pickle,sys,shapely
from PIL import Image,ImageDraw,ImageFilter
from shapely.geometry import LineString
import sekkei as S,chikei as C,ami,kumi,shikichi,__main__; __main__.Machi=kumi.Machi; __main__.Edge=kumi.Edge; __main__.Shikichi=shikichi.Shikichi; __main__.Lot=shikichi.Lot
OUT=sys.argv[1]; s=pickle.load(open(OUT+"/machi.pkl","rb")); K=s.K; H=K.G.copy(); N=8000; Z=N/4000
def xy(P): return [((e+2000)*Z,(2000-n)*Z) for e,n in np.asarray(P)[:,:2]]
def dist(l): return C.dist(l)
R=C.smooth(S.RIVER,6); d=dist(LineString(R)); flat=5.9-C.EE*.00075
sec=flat+np.interp(d,[0,15,18,45,52,57,66],[-4.3,-4,-.9,-.6,4.2,4.2,0]); H=np.where(d<66,np.where(d<57,sec,np.maximum(sec,np.minimum(H,flat+4.2))),H); b=dist(LineString(C.smooth(S.BROOK,6))); H=np.where(b<6,H-3,H)
im=Image.new("RGB",(N,N),(150,170,110)); D=ImageDraw.Draw(im); T=S.HALF+40
F={"田":(150,184,112),"梨園":(122,160,86),"畑":(176,160,112),"公園":(120,164,88),"空き地":(176,176,130),"すき間":(170,168,150),"駐車場":(150,150,150),"学校":(214,190,142),"墓地":(170,180,160),"神社":(74,112,60),"寺":(120,136,92),"小さな社":(74,112,60),"池":(112,152,92),"広場":(214,204,190),"資材置き場":(168,156,140),"配水場":(140,176,120),"処理場":(150,166,170)}
def poly(p,c): D.polygon(xy(p.exterior.coords),fill=c); [D.polygon(xy(h.coords),fill=(150,170,110)) for h in p.interiors]
for g,M,k in s.green: poly(g,F.get((k or "").split(":")[0],(92,132,72) if k=="林" or not k else (92,132,72)))
for l in s.lots: poly(l.poly,F.get(l.use,(196,186,166)))
r=np.random.default_rng(2)
for l in s.lots:                                                         # 梨棚の列、田の筋
    if l.use in("梨園","田","畑") and l.rect:
        x,y,a,w,d_=l.rect; u=np.array([math.cos(a),math.sin(a)]); v=np.array([-u[1],u[0]]); o=np.array([x,y]); c={"梨園":(98,138,68),"田":(134,170,98),"畑":(158,142,96)}[l.use]
        for q in np.arange(-w/2+3,w/2-2,5): D.line(xy([o+u*q-v*(d_/2-1),o+u*q+v*(d_/2-1)]),fill=c,width=3)
W=lambda e: (250,226,150) if e.w>=14 else (216,132,84) if e.era in("江戸","中世","明治") and e.name else (240,238,230)
D.line(xy(R),fill=(140,170,104),width=int(132*Z),joint="curve"); D.line(xy(R),fill=(186,180,150),width=int(114*Z),joint="curve"); D.line(xy(R),fill=(150,176,110),width=int(104*Z),joint="curve"); D.line(xy(R),fill=(70,118,146),width=int(33*Z),joint="curve"); D.line(xy(C.smooth(S.BROOK,6)),fill=(70,118,146),width=int(9*Z))
for n,(P,p) in K.poly.items():
    e=max((e for _,e,*_ in K.N[n][0]),key=lambda e:(e.w,e.name!="")); D.polygon(xy(p.exterior.coords),fill=W(e))
for e in sorted(K.E,key=lambda e:e.w): D.polygon(xy(e.strip.exterior.coords),fill=(196,150,120) if e.kind=="段" else W(e))
p,z=C.rail(); m=[p[p[:,0]<S.TUNNEL[0]],p[p[:,0]>S.TUNNEL[1]]]
for q in m:
    L=xy(q); D.line(L,fill=(120,112,104),width=int(9*Z),joint="curve"); D.line(L,fill=(30,30,34),width=int(4*Z),joint="curve")
for q in polys if False else [l.poly for l in s.lots if l.use=="池"]: c=q.buffer(-14); D.polygon(xy((c if c.area>50 else q).convex_hull.exterior.coords),fill=(70,118,146))
im.save(OUT+"/tex.png"); np.save(OUT+"/ezuH.npy",H)
B=[]; r=np.random.default_rng(3)
def add(x,y,a,w,d,z,h,c): B.append((x,y,a,w,d,z,h,*c))
ROOF=[(.17,.17,.19),(.24,.22,.21),(.30,.19,.14),(.16,.20,.25),(.35,.33,.31)]; WALL=[(.72,.70,.65),(.66,.60,.50),(.58,.56,.54),(.60,.50,.42),(.70,.66,.58)]
for l in s.lots:
    if not l.rect or not l.fl or l.use in("公園","駐車場","空き地","畑","田","梨園","すき間","広場","池","墓地","資材置き場"): continue
    x,y,a,w,d=l.rect; u=np.array([math.cos(a),math.sin(a)]); v=np.array([-u[1],u[0]]); i=r.integers(5)
    if l.use in("家","農家"): W_,D_=min(w-1.6,r.uniform(7,10)),min(d-3,r.uniform(7,10)); o=np.array([x,y])-v*(d/2-2-D_/2)+u*(w-1.6-W_)*(r.random()-.5); add(*o,a,W_,D_,l.z,1.2+2.6*l.fl,ROOF[i])
    elif l.use=="学校": add(*(np.array([x,y])+v*d*.3),a,w*.8,13,l.z,12,WALL[0]); add(*(np.array([x,y])+u*w*.3-v*d*.1),a,24,18,l.z,9,ROOF[3])
    elif l.use=="神社": add(x,y+v[1]*0,a,16,14,l.z,8,ROOF[3])
    elif l.use in("大型店","工場","処理場","病院","倉庫"): add(x,y,a,w*.72,d*.62,l.z,{"工場":11,"処理場":5,"病院":18,"倉庫":9}.get(l.use,14),WALL[i])
    elif l.use=="団地":
        n=max(1,int(d//34)); [add(*(np.array([x,y])+v*(q-(n-1)/2)*32),a,w*.82,10,l.z,14.5,WALL[0]) for q in range(n)]
    elif l.use=="配水場": add(x,y,a,11,11,l.z,34,WALL[0])
    else: add(x,y,a,w*.88,d*.74,l.z,.4+3.1*l.fl,WALL[i] if l.fl>2 else (ROOF+WALL)[r.integers(10)])
np.savez(OUT+"/box.npz",b=np.array(B)); print("建物",len(B))
