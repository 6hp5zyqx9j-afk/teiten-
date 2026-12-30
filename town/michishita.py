"""谷川の土手、土、川ぞいの道が、わたる道の上へ出ないようにする。道と重なる所だけ切り分けて、道の1cm下へ下げ、はしの段をふさぐ。
   道、橋、川の高さは動かさない。もとは道299だけの dotsくんの案（R103・R117）。同じ事が5本の橋で起きていた（最大15cm）ので、全部の橋で使えるようにした"""
import functools,math
from collections import Counter
import numpy as np
MARGIN=.012; CHIKAI=24.                                  # 橋のまん中から、これより遠い面は見ない
def area(p):return .5*sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
def good(p):return len(p)>=3 and abs(area(p))>1e-9
def height(a,x,y):
 p,q,r=a;n=np.cross(q-p,r-p);return float(p[2]-(n[0]*(x-p[0])+n[1]*(y-p[1]))/n[2])
def split_linear(p,f,eps=1e-9):
 yes=[];no=[]
 for x,y in zip(p,p[1:]+p[:1]):
  u,v=f(x),f(y)
  if u>=-eps:yes.append(x)
  if u<=eps:no.append(x)
  if u*v<0:
   k=x+(y-x)*u/(u-v);yes.append(k);no.append(k)
 return np.array(yes),np.array(no)
def partition(p,g):
 if area(g)<0:g=g[::-1]
 out=[]
 for i in range(len(g)):
  if not good(p):return out,np.empty((0,2))
  a,b=g[i],g[(i+1)%len(g)];u,v=b-a
  p,q=split_linear(list(p),lambda x:u*(x[1]-a[1])-v*(x[0]-a[0]))
  if good(q):out.append(q)
 return out,p
def prepare(P):
 rp=[]
 for p in P:
  a=np.array(p,float)
  for i in range(1,len(a)-1):
   q=a[[0,i,i+1]];g=q[:,:2]
   if good(g):rp.append((q,g))
 roads=np.array([p for a,p in rp]);lo=roads.min(axis=1);hi=roads.max(axis=1)
 key=lambda a,b:tuple(sorted((tuple(np.round(a,6)),tuple(np.round(b,6)))))
 edges=Counter(key(p[i],p[(i+1)%3]) for _,p in rp for i in range(3))
 outer=[(np.array(a),np.array(b)) for (a,b),n in edges.items() if n==1]
 return rp,lo,hi,outer
def onsegment(x,a,b):
 u,v=b-a;X,Y=x-a;t=u*u+v*v
 return t>1e-12 and abs(u*Y-v*X)<1e-6*math.sqrt(t) and -1e-6<=u*X+v*Y<=t+1e-6
def pieces(p,ref):
 """V2 signed clamp; unchanged negative sides kept at original heights; road-edge skirts only."""
 a=np.array(p,float);rp,lo,hi,skirts=ref;result=[];nsub,nadj,nskirts=0,0,0
 for i in range(1,len(a)-1):
  orig=a[[0,i,i+1]];f=orig[:,:2]
  if not good(f):result.append(orig.tolist());continue
  pending=[f];clamped=[]
  for j in np.flatnonzero(np.all(hi>=f.min(axis=0),axis=1)&np.all(lo<=f.max(axis=0),axis=1)):
   sea,g=rp[j];new=[]
   for poly in pending:
    out,inside=partition(poly,g)
    if not good(inside):new.append(poly);continue
    delta=lambda pt:height(orig,*pt)-height(sea,*pt)+MARGIN
    if max(delta(pt) for pt in inside)<=1e-8:
     new.append(poly);continue
    high,low=split_linear(list(inside),delta);nsub+=1
    new.extend(out)
    if good(low):new.append(low)
    if good(high):
     nadj+=1;clamped.append((high,sea))
     for k,e in enumerate(high):
      q=high[(k+1)%len(high)]
      if not any(onsegment(e,b,c) and onsegment(q,b,c) for b,c in skirts):continue
      zo,zq=height(orig,*e),height(orig,*q);uo,uq=height(sea,*e)-MARGIN,height(sea,*q)-MARGIN
      if max(abs(zo-uo),abs(zq-uq))<=1e-7:continue
      result.append([[*e,zo],[*q,zq],[*q,uq],[*e,uo]]);nskirts+=1
   pending=new
  result.extend([[ [float(x),float(y),height(orig,x,y)] for x,y in poly] for poly in pending])
  result.extend([[ [float(x),float(y),height(plane,x,y)-MARGIN] for x,y in poly] for poly,plane in clamped])
 # Preserve exact original source quad when no part was clamped.
 return (result if nadj else [p]),(nsub,nadj,nskirts)
@functools.lru_cache(None)
def reference(i):
 """わたる道の i 番め（kawa.over の順）の、舗装の面。橋のまん中の近くだけ"""
 import kit,kawa,michi
 q,r,q0,w,k=kawa.over()[i]
 if r.kind in("段","人道橋"):return None
 M=kit.Mesh();M.L=3;michi.surface(M,r);O=np.array(r.at(q0))
 P=[F for F in ([M.v["道"][j] for j in f] for f in M.f.get("道",[])) if np.min(np.linalg.norm(np.array(F)[:,:2]-O,axis=1))<CHIKAI+8]
 return (O,prepare(P)) if P else None
def tidy(face):
 # Plane split at equality can return the same endpoint twice (numerical ~1e-12m).
 # Remove only coincident vertices, not any finite-area sliver or point displacement.
 out=[]
 for p in face:
  a=tuple(map(float,p))
  if not any(math.dist(a,b)<1e-8 for b in out):out.append(a)
 return out
def bind(P,x0,x1):
 """この区間の川の部品を描く間、道の上へ出る面を下げる"""
 import kawa
 K=[z for z in (reference(i) for i,o in enumerate(kawa.over()) if x0-CHIKAI<o[0]<x1+CHIKAI) if z]
 if not K:return
 original=P.poly
 def poly(m,q):
  if m not in("土","道_古い","護岸","側溝"):return original(m,q)
  q=list(q);F=[[P.p(*v) for v in q]];hit=False;a=np.array(F[0])[:,:2]
  for O,ref in K:
   if (a.max(axis=0)<O-CHIKAI).any() or (a.min(axis=0)>O+CHIKAI).any():continue
   N=[]
   for p in F:
    G,stats=pieces(p,ref);N+=G if stats[1] else [p];hit=hit or bool(stats[1])
   F=N
  if not hit:return original(m,q)
  for face in F:
   face=tidy(face)
   if len(face)>=3:P.M.quad(m,face,P.z)
 P.poly=poly
