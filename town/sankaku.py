"""三角の土地に合わせた細い家。線路、曲がった道、ふたをした水路のわきに残った土地に、形のまま2階か3階を建てる。昭和の終わりから平成に多い。中はまだ無い"""
import math,functools
import city,kit,ie
from city import R
def area(p): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))/2
def hull(P):
    P=sorted(set(P)); H=[]
    for S in(P,P[::-1]):
        k=len(H)
        for p in S:
            while len(H)>=k+2 and (H[-1][0]-H[-2][0])*(p[1]-H[-2][1])-(H[-1][1]-H[-2][1])*(p[0]-H[-2][0])<=1e-9: H.pop()
            H.append(p)
        H.pop()
    return H
def cut(p,a,b,k):
    """辺 a→b から内がわへ k だけ離れた線で切る（左まわり）"""
    n=(-(b[1]-a[1]),b[0]-a[0]); m=math.hypot(*n); f=lambda q:((q[0]-a[0])*n[0]+(q[1]-a[1])*n[1])/m-k; o=[]
    for u,v in zip(p,p[1:]+p[:1]):
        s,t=f(u),f(v); s>=0 and o.append(u)
        if (s>=0)!=(t>=0): q=s/(s-t); o.append((u[0]+(v[0]-u[0])*q,u[1]+(v[1]-u[1])*q))
    return o
@functools.lru_cache(None)
def kata(s,pts,x,y,a):
    """家の外形。敷地の座標（+y が道の側）で、左まわり"""
    c,q=math.cos(a),math.sin(a); L=[((u-x)*c+(v-y)*q,-(u-x)*q+(v-y)*c) for u,v in pts]; h=hull(L)
    if len(h)<3 or area(h)>abs(area(L))*1.07: return None
    while len(h)>3:                                                           # 角を、目立たない順に落とす
        A=[abs(area([h[i-1],h[i],h[(i+1)%len(h)]])) for i in range(len(h))]; i=min(range(len(h)),key=A.__getitem__)
        if A[i]>(2.2 if len(h)>4 else 5): break
        h=h[:i]+h[i+1:]
    E=list(zip(h,h[1:]+h[:1])); f=max(E,key=lambda e:(e[0][1]+e[1][1])/2+math.dist(*e)*.12 if e[0][0]>e[1][0] else -99); o=h
    for e in E: o=cut(o,*e,1.05 if e==f else .5)
    if len(o)<3: return None
    m=[]
    for i,p in enumerate(o):                                                 # 鋭い先は、50cmほどで切り落とす
        u,v=o[i-1],o[(i+1)%len(o)]; g=math.dist(u,p),math.dist(v,p)
        if min(g)<.3: continue
        w=math.acos(max(-1,min(1,((u[0]-p[0])*(v[0]-p[0])+(u[1]-p[1])*(v[1]-p[1]))/g[0]/g[1])))
        if w<.75 and min(g)>2.5: k=.45/math.sin(w/2)/2; m+=[(p[0]+(u[0]-p[0])*k/g[0],p[1]+(u[1]-p[1])*k/g[0]),(p[0]+(v[0]-p[0])*k/g[1],p[1]+(v[1]-p[1])*k/g[1])]
        else: m.append(p)
    o=m
    if len(o)<3 or not 24<area(o)<64: return None
    d=min(max(((q[0]-u[0])*-(v[1]-u[1])+(q[1]-u[1])*(v[0]-u[0]))/math.dist(u,v) for q in o) for u,v in zip(o,o[1:]+o[:1]) if math.dist(u,v)>1)
    return (o,f) if d>2.7 else None
def fit(l):
    if l["use"]!="すき間" or "r" not in l or l["s"]=="-660.183" or R("三角",l["s"]).random()>.5: return None
    import tsuji; return None if l["s"] in tsuji.old() else kata(l["s"],tuple(tuple(p[:2]) for p in l["p"]),*l["r"][:3])
def make(M,l,L,K):
    x,y,a,w,d=l["r"]; o,f=K; r=R("三角の家",l["s"]); n=3 if area(o)<42 and r.random()<.45 else 2; H=.35+2.8*n; wl=r.choice(("壁_白","壁_灰","壁_ベージュ","壁_クリーム","壁_茶")); lo=r.choice((wl,wl,"タイル_茶","タイル_灰")); P=kit.Put(M,x,y,a,l["z"]); P.era=r.choice((1987,1993,1999,2006))
    E=list(zip(o,o[1:]+o[:1])); fr=max(E,key=lambda e:(e[0][1]+e[1][1])/2+math.dist(*e)*.12 if e[0][0]>e[1][0] and math.dist(*e)>1.7 else -99)
    P.poly("屋上",[(*p,H) for p in o])
    for e in E:
        (ax,ay),(bx,by)=e; g=math.dist(*e); t=math.atan2(by-ay,bx-ax); m=((ax+bx)/2,(ay+by)/2); q=P.p(*m,0); Q=kit.Put(M,q[0],q[1],a+t+math.pi,l["z"]); Q.era=P.era; u=g/2      # Q の +y が、家の外
        Q.front("基礎",-u,u,-.1,.35,.02,1); Q.front(lo,-u,u,.35,3.15,0,1); Q.front(wl,-u,u,3.15,H+.35,0,1); Q.poly(wl,[(-u,-.12,H+.35),(u,-.12,H+.35),(u,0,H+.35),(-u,0,H+.35)]); Q.front(wl,-u,u,H,H+.35,-.12,-1)
        if L>=3: Q.box("サッシ",-u,u,-.13,.03,H+.35,H+.39); lo!=wl and Q.box("サッシ",-u,u,0,.03,3.12,3.18)
        if L<2 or g<1.3: continue
        door=e==fr
        if door: s=-u+.25; Q.front("玄関戸",s,s+.85,.35,2.4,.04,1); Q.box("壁_灰",s-.2,s+1.15,0,.75,2.55,2.66); L>=3 and (Q.box("側溝",s-.2,s+1.15,0,.62,-.05,.18),Q.box("鉄_灰",s+1.0,s+1.28,.0,.14,1.15,1.5))
        if L>=3 and door: ie.door(Q,s,s+.85,.04,r,0)
        for k in range(n):
            z=.35+2.8*k; q=-u+(1.6 if door and k==0 else .35)
            while q+.65<u-.25:
                b=min(r.choice((.65,1.2,1.65)) if door or g>5 else r.choice((.6,.6,.9)),u-.25-q)
                if r.random()<(.85 if door else .5): kit.glass(Q,q,q+b,z+(.9 if b<1.5 or k==0 else .35),z+2.0,0,1,L,r,False)
                q+=b+r.uniform(.7,1.8)
        if L>=3 and door:
            if u>1.9:
                Q.box("室外機",u-.95,u-.15,.05,.38,.08,.66); [Q.box("側溝",v,v+.1,.02,.42,-.02,.08) for v in(u-.88,u-.32)]; v,z=u-.63,.37      # 室外機の羽と、壁へ入る管
                Q.poly("鉄",[(v+.2*math.cos(-math.tau*i/14),.385,z+.2*math.sin(-math.tau*i/14)) for i in range(14)][::-1]); [Q.front("室外機",v-.21,v+.21,z+k*.07-.008,z+k*.07+.008,.39,1) for k in range(-2,3)]; Q.box("室外機",u-.13,u-.07,.02,.07,.2,2.1)
            import michi; q=max(-u+1.5,min(u-1.05,-u+1.5+r.uniform(.8,2.6))); q>-u+1.8 and r.random()<.75 and michi.pots(Q,-u+1.5,q,.3,r)
