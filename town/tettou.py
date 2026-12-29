"""送電線と鉄塔。西のとなりの街から低地を通って、栄町の変電所へ来て、東のとなりの街へ抜ける。昭和13年、罐詰工場ができた時に引かれ、昭和44年に建て替えた。
   道すじは chizu の「送電線」（keikaku/sekkei.py の SOUDEN と tsukai.py が決める）。鉄塔は、田や空き地や駐車場だった土地に立つ"""
import math,city,kit
from city import R
H,ARM=33.,((20.5,3.5),(24.2,4.1),(27.9,3.5)); B0,B1=2.7,.62                 # 高さ、腕の高さと長さ、足もとと上の半分のはば
def lines(): return city.chizu().get("送電線",[])
def ends(): return [((c[i-1] if i else None),c[i],(c[i+1] if i+1<len(c) else None)) for c in lines() for i in range(len(c))]
def turn(a,p,b):
    """腕の向き（線にまっすぐ交わる）"""
    a,b=a or p,b or p; t=math.atan2(b[1]-a[1],b[0]-a[0]); return t
def half(z): k=min(1,z/19.5); return B0+(B1-B0)*k if z<19.5 else B1-(B1-.28)*max(0,(z-28.5)/(H-28.5))
def tower(P,L):
    from michi import bar,drum
    m="鉄_灰"; Z=[0,4.4,8.2,11.5,14.4,17,19.5,22,24.2,26.4,28.5,H]; C=((-1,-1),(1,-1),(1,1),(-1,1))
    for a,b in zip(Z,Z[1:]):
        u,v=half(a),half(b)
        for i,(x,y) in enumerate(C):
            q,w=C[(i+1)%4]; bar(P,m,(x*u,y*u,a),(x*v,y*v,b),.13 if a<14 else .085,4)
            if L>=2 or a<19: bar(P,m,(x*u,y*u,a),(q*v,w*v,b),.045,3); bar(P,m,(q*u,w*u,a),(x*v,y*v,b),.045,3)
            if L>=2: bar(P,m,(x*v,y*v,b),(q*v,w*v,b),.04,3)
    for z,l in ARM:
        for s in(-1,1):
            t=(0,s*l,z+.1); u=half(z); [bar(P,m,(x*u,s*u,z+g),t,.05,3) for x in(-1,1) for g in(0,1.5)]
            if L>=2: drum(P,"碍子",0,s*l,.13,.13,z-1.35,z,6)
    if L>=3:
        [P.box("側溝",x*B0-.45,x*B0+.45,y*B0-.45,y*B0+.45,-.3,.35) for x,y in C]; P.front("看板_黄",-B0*.55,-B0*.55+.5,2.1,2.5,B0*.93); P.front("看板_赤",B0*.35,B0*.35+.45,2.1,2.7,B0*.93)
        for i in range(int((H-3)/.45)): z=2.6+.45*i; u=half(z); P.box(m,u-.02,u+.22,-u-.02,-u+.01,z,z+.025)      # のぼる足かけ
def base(P,l,w,d,r,L):
    """鉄塔の敷地。砕石、まわりの柵"""
    import shisetsu; shisetsu.ground(P,"砕石",-w/2+.3,w/2-.3,-d/2+.3,d/2-.3,.01); shisetsu.fence(P.M,l,L,r,"網",1.4,1.7)
    if L>=3: import akichi; akichi.weeds(P,-w/2+.4,w/2-.4,-d/2+.4,d/2-.4,int(w*d*.5),r)
def build(M,tx,ty,L):
    """このますの鉄塔と、次の鉄塔への線"""
    from michi import wire
    for a,p,b in ends():
        if tuple(max(-city.N,min(city.N-1,k)) for k in city.key(*p[:2]))!=(tx,ty): continue
        P=kit.Put(M,p[0],p[1],turn(a,p,b),p[2]); max(abs(p[0]),abs(p[1]))<2000 and tower(P,L)      # 街の外は線だけ
        if b:
            Q=kit.Put(None,b[0],b[1],turn(p,b,next((c for q,o,c in ends() if o==b),None)),b[2]); l=math.dist(p[:2],b[:2]); n=max(8,int(l/14))
            for z,k in ARM: [wire(M,P.p(0,s*k,z-1.35),Q.p(0,s*k,z-1.35),min(8.,l*l/9500),.018,n) for s in(-1,1)]
            wire(M,P.p(0,0,H),Q.p(0,0,H),min(6.,l*l/12500),.012,n)
