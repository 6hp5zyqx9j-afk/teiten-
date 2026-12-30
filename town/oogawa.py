"""梨野川。昭和8〜13年にまっすぐにした、大きな川。まん中の水、護岸、草の高水敷、両がわの土手とその上の道、土手の階段、水門。
   座標は川の中心から: y は左へ、x は流れに沿って。高さは、まわりの低地の地面から"""
import math,city,kit,michi,functools,suimon,kawara
from city import R
W0,W1,H1,T0,T1,T2=15,18.5,45,52,57,66; LOW,FLOOD,TOP=-4.0,-1.0,4.2      # 水ぎわ、護岸の上、高水敷の端、土手の上の内・外、外のすそ / 水面、高水敷、土手の高さ
SEC=(("護岸",W0-1,LOW-.4,W1,FLOOD-.1),("草地",W1,FLOOD-.1,H1,FLOOD+.2),("草地",H1,FLOOD+.2,T0,TOP),("道_古い",T0,TOP,T1,TOP),("草地",T1,TOP,T2,None))
class On(kit.Put):
    def __init__(s,M,x,y=0.,z=0.): s.W=city.river(); s.X,s.Y,s.dz=x,y,z; kit.Put.__init__(s,M,*s.W.at(x,y),s.W.ang(x),s.W.h(x)+z)
    def p(s,x,y,z): x+=s.X; y+=s.Y; return (*s.W.at(x,y),s.W.h(x)+s.dz+z)
def height(x,y):
    """川の中心から y の所の、地面の高さ（低地の地面から）"""
    y=abs(y)
    for _,a,z0,b,z1 in SEC:
        if a<=y<=b: return z0+((TOP if z1 is None and False else z1 if z1 is not None else 0)-z0)*(y-a)/(b-a)
    return LOW if y<W0 else 0
def river(M,x,L):
    W=city.river()
    for a,b in W.inside(*x):
        K=michi.stops(W,a,b,12); P=On(M,0); G={s:suimon.wareme(s) for s in(-1,1)}; K=sorted({*K,*(q for g in G.values() if g for q in g if a<q<b)})
        for u,v in zip(K,K[1:]):
            P.poly("川",[(u,-W0,LOW),(v,-W0,LOW),(v,W0,LOW),(u,W0,LOW)])
            for s in(-1,1):
                e=[city.ground(*W.at(q,s*T2))-W.h(q) for q in(u,v)]
                for m,y0,z0,y1,z1 in suimon.sec(SEC,T1,TOP,G[s],u,v): q=[(u,s*y0,z0),(v,s*y0,z0),(v,s*y1,e[1] if z1 is None else z1),(u,s*y1,e[0] if z1 is None else z1)]; P.poly(m,q if s>0 else q[::-1])
        if L>=2: detail(M,a,b,L)
        g=suimon.basho()
        if g and a<=g[0]<b: suimon.tateru(M,L)
        if a<=kawara.Q0+20<b: kawara.tateru(M,L)
def clear(q,w):
    """橋の下でないか"""
    g=suimon.basho(); x=city.river().at(q); return not(g and abs(q-g[0])<w*.5+8) and all(abs(x[0]-c)>w for c in(222,197,172,852,-1713,-1745))
def detail(M,a,b,L):
    r=R("川原",round(a))
    for s in(-1,1):
        if L>=3:
            for _ in range(int((b-a)*5)):                                        # 高水敷と土手の草
                q=r.uniform(a,b); y=r.uniform(W1,T2-1) if r.random()<.6 else r.uniform(H1,T0) if r.random()<.6 else W1+r.random()**2*14
                if T0-.1<y<T1+.1 or kawara.naka(q,s,y,.2) or (g:=suimon.wareme(s)) and g[0]-2<q<g[1]+2: continue
                k=2.8 if y<W1+5 and r.random()<.5 else r.choice((1,1,1.5)); P=On(M,q,s*y,height(q,y) if y<T1 else TOP+(city.ground(*city.river().at(q,s*T2))-city.river().h(q)-TOP)*(y-T1)/(T2-T1)); michi_tuft(P,r,k)
            for _ in range(int((b-a)/14)):
                q=r.uniform(a,b); y=r.uniform(W1+2,H1-6); clear(q,22) and not kawara.naka(q,s,y,9) and michi.leafy(On(M,q,s*y,height(q,y)-.05),0,0,r.uniform(3,5.5),r)
        q=math.ceil(a/200)*200                                                  # 200mごとの距離の杭と、土手へ上がる階段
        while q<b:
            P=On(M,q,s*(T0+.4),TOP); P.box("看板_白",-.09,.09,-.09,.09,0,.75)
            if clear(q,20):
                for y0,z0,y1,z1 in((T2,None,T1,TOP),(H1,FLOOD+.2,T0,TOP)):
                    z0=city.ground(*city.river().at(q+8,s*T2))-city.river().h(q) if z0 is None else z0; n=max(1,round(abs(z1-z0)/.165)); S=On(M,q+8)
                    for i in range(n): u,v=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n; z=z0+(z1-z0)*(i+1)/n+.04; S.box("側溝",-1,1,*sorted((s*u,s*v)),z-.5,z)
                    if L>=3: [michi.bar(S,"柵",(1.05,s*y0,z0+.9),(1.05,s*y1,z1+.9),.025,6)]+[S.box("柵",1.03,1.07,s*(y0+(y1-y0)*t)-.02,s*(y0+(y1-y0)*t)+.02,z0+(z1-z0)*t-.2,z0+(z1-z0)*t+.9) for t in(0,.33,.66,1)]
            q+=200
def michi_tuft(P,r,k): import senro; senro.tuft(P,0,0,r,k)
