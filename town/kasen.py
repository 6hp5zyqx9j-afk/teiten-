"""線路の上の電気の線（架線）と、支える柱。電車の屋根の集電器が触れる線は、レールの頭から4.82m（散歩アプリの電車の集電器の頭とちょうど合う）。
   座標は senro.On と同じ: x は線路に沿う向き、y は左、高さは線路の地面から。まっすぐな所は約42mごと、曲がりは短く。
   柱は線路の右（y=-）。駅のまわりは2本の線をまたぐ門の形。鉄橋の中は橋の骨からつる。トンネルは口の壁に留めて、中へ低く入る。
   線路をまたぐ電柱の線は、架線より上を通るように、両わきの電柱を高くする（takai）"""
import math,functools
import city,kit,michi,senro
from michi import bar,drum
from senro import On
CZ=4.995; MZ=5.78; YB=-3.15; FZ=7.2                                          # 触れる線、つる線（支え点）、柱の位置、送りの線
def _off(q): t=abs(q-senro.eki()); a,b=senro.LOOP; u=max(0,min(1,(b-t)/(b-a))); return 1.9*u*u*(3-2*u)
def _kawa():
    a,b=senro.kawa_()
    if b<0: return (-9,-9)
    W=city.rail(); V=city.river(); m=min((V.near(*W.at(a+i))[2],a+i) for i in range(int(b-a)))[1]; return (m-32,m+32)
@functools.lru_cache(None)
def ten():
    """支え点: (道のり, 種類)。種類は 柱 / 門（駅） / 橋（鉄橋の骨） / 口（トンネル）"""
    W=city.rail(); q0=senro.eki(); T=senro.tunnel(); K=_kawa(); ST=[q0+x for x in(-82,-47,-12.5,12.5,47,82)]
    NG=[(q-w-2.2,q+w+2.2) for q,t,r,w,k in senro.kiri()]+[(a-1.2,b+1.2) for a,b in senro.spans()[:-1]]; fixed=[(q,"門") for q in ST]+[(T[0]-.35,"口"),(T[1]+.35,"口")]+([(K[0]+64*i/4,"橋") for i in range(5)] if K[1]>0 else [])
    fixed=[f for f in fixed if 0<=f[0]<=W.L]; out=sorted(fixed); E=[0.]+[f[0] for f in out]+[W.L]; add=[]
    def r(q):
        a,b=W.ang(max(0,q-12)),W.ang(min(W.L,q+12)); d=abs(math.atan2(math.sin(b-a),math.cos(b-a))); return 24/d if d>1e-4 else 1e9
    for a,b in zip(E,E[1:]):
        if b-a<30 or T[0]-1<a<T[1]: 
            if a==0. and b-a>8: add.append((max(2.,b-28),"柱"))
            continue
        q=a if a>0 else 3.; a==0. and add.append((3.,"柱"))
        while 1:
            s=max(20,min(42,math.sqrt(2.2*r(min(b,q+18))))); left=b-q
            if left<=s*1.12: break
            s=left/math.ceil(left/s) if left<s*3 else s; p=q+s
            for u,v in NG:
                if u<p<v: p=u if u-q>14 else v
            if b-p<9: break
            add.append((p,"柱")); q=p
    if W.L-2-max(q for q,_ in out+add)>9: add.append((W.L-2,"柱"))
    return sorted(out+add)
@functools.lru_cache(None)
def hikui():
    """送りの線を低くする支え点（上を道がまたぐ所の前後）と、送りの線の切れ目（トンネル）"""
    S=ten(); U=[q for q,t,r,w,k in senro.kiri() if t=="上"]; T=senro.tunnel(); low=set()
    for i,((a,_),(b,_2)) in enumerate(zip(S,S[1:])):
        if any(a<u<b for u in U) and not T[0]-5<a<T[1]: low|={i,i+1}
    return low
def yoko(q,i,g): return (g*_off(q) if g else 0)+(.16 if i%2 else -.16)
def gaishi(W,a,b,r=.055,l=.34):
    """線の途中の碍子。a の近くに l の長さ"""
    d=math.dist(a,b); f=lambda t:tuple(a[k]+(b[k]-a[k])*t/d for k in range(3)); bar(W,"碍子",f(.16),f(.16+l),r*.55,6); [bar(W,"碍子",f(.2+l*j/4),f(.2+l*j/4+.035),r,8) for j in range(4)]
def ude(P,W,yb,yt,L,n):
    """柱から線路の上へのびる腕。yb は柱の面、yt は触れる線の横の位置"""
    s=1 if yt>yb else -1; f=lambda y,z:P.p(0,y,z); m="鉄_灰"; A,B,C,D=(yb,5.12),(yt-s*.0,MZ-.07),(yb,6.62),(yt+s*.0-s*.12,MZ+.02)
    bar(W,m,f(*A),f(*B),.026,6); bar(W,m,f(*C),f(*D),.014,5); e=yt+s*.62 if n%2 else yt-s*.62; bar(W,m,f(yb+s*.35,5.24),f(max(e,yt)+.12 if s>0 else min(e,yt)-.12,5.30),.019,5)
    if L>=3: gaishi(W,f(*A),f(*B)); gaishi(W,f(*C),f(*D),.045); bar(W,m,f(e,5.30),f(yt,CZ+.012),.011,4); bar(W,m,f(e,5.30),f(e,5.30-.10),.016,4); [P.box("鉄",-.2,.2,*sorted((yb,yb-s*.36)),z-.04,z+.04,bottom=True) for z in(5.12,6.62)]
def hashira(M,q,i,L):
    """1本の柱"""
    P=On(M,q); W=michi.World(M); low=i in hikui(); iron=any(a-2<q<b+2 for a,b in senro.spans()); top=6.95 if low else 8.0; y=YB
    if iron: P.box("鉄_灰",-.11,.11,y-.11,y+.11,-.75,top,bottom=True); P.box("鉄_灰",-.2,.2,y-.15,-1.9,-.75,-.5,bottom=True)
    else: drum(P,"電柱",0,y,.17,.125,-1.3,top,10 if L>=3 else 6)
    ude(P,W,y+.14,yoko(q,i,0),L,i); fz=5.95 if low else FZ
    P.box("鉄",-.045,.045,y-.95,y+.25,fz-.13,fz-.05,bottom=True)
    if L>=3:
        [drum(P,"碍子",0,y+o,.05,.035,fz-.05,fz+.04,8) for o in(-.85,-.45)]; bar(P,"鉄",(0,y-.8,fz-.1),(0,y-.12,fz-.65),.016,4)
        if not low: drum(P,"碍子",0,y,.045,.03,top,top+.09,8)
        import hashira as H,omote                                            # 番号の札
        k="%d"%(i+1); Q=kit.Put(M,*P.p(0,y,0)[:2],city.rail().ang(q)+math.pi/2,P.p(0,y,0)[2])
        for g in(1,-1): R=_men(Q,g); R.poly("看板_白",[(.10,.185,1.72),(-.10,.185,1.72),(-.10,.185,2.02),(.10,.185,2.02)]); omote.text(R,"鉄",k,omote.width(k,.085)/2,1.93,.11,.188,w=.6,gap=.15,bold=.14)
class _men:
    def __init__(s,Q,g): s.Q,s.g=Q,g
    def poly(s,m,A): s.Q.poly(m,[(x*s.g,y*s.g,z) for x,y,z in A])
def mon(M,q,i,L):
    """駅の、2本の線をまたぐ門。ホームのうしろに柱"""
    P=On(M,q); W=michi.World(M); w=7.2 if abs(q-senro.eki())<62 else 4.3; z=6.75; m="鉄_灰"
    for s in(-1,1): P.box(m,-.14,.14,*sorted((s*w-.14,s*w+.14)),-1.0,8.0 if s<0 else z+.5,bottom=True); P.box("側溝",-.35,.35,s*w-.35,s*w+.35,-1.0,.12)
    n=max(6,round(w*2/.9)); [bar(P,m,(0,-w,h),(0,w,h),.045,5) for h in(z,z+.45)]; Y=[-w+2*w*j/n for j in range(n+1)]
    if L>=3: [bar(P,m,(0,a,z if j%2 else z+.45),(0,b,z+.45 if j%2 else z),.022,4) for j,(a,b) in enumerate(zip(Y,Y[1:]))]
    for g in(-1,1):
        y=yoko(q,i,g); c=g*_off(q)-g*1.05 if _off(q)>1.2 else y+g*1.0; bar(P,m,(0,c,z),(0,c,4.95),.035,6); f=lambda a,b:P.p(0,a,b); s=1 if y>c else -1
        bar(W,m,f(c,5.18),f(y,MZ-.07),.022,5); bar(W,m,f(c,6.35),f(y-s*.1,MZ+.02),.013,4); bar(W,m,f(c,5.30),f(y+s*.5,5.30),.017,4); bar(W,m,f(y+s*.5,5.30),f(y,CZ+.012),.011,4)
        if L>=3: gaishi(W,f(c,5.18),f(y,MZ-.07),.045,.24)
    P.box("鉄",-.045,.045,-w-.95,-w+.25,FZ-.13,FZ-.05,bottom=True)
def tsuri(M,q,i,L):
    """鉄橋の骨からつる"""
    P=On(M,q); y=yoko(q,i,0); bar(P,"鉄_灰",(0,-2.6,5.6),(0,2.6,5.6),.06,5); [bar(P,"碍子",(0,y+o,5.6),(0,y,5.36),.03,5) for o in(-.25,.25)]; bar(P,"鉄_灰",(0,y+.8,5.6),(0,y+.55,5.2),.018,4); bar(P,"鉄_灰",(0,y+.55,5.2),(0,y,CZ+.012),.011,4)
def kuchi(M,q,i,L): P=On(M,q); y=yoko(q,i,0); bar(P,"鉄_灰",(0,y-.5,5.62),(0,y+.5,5.62),.03,5); bar(P,"碍子",(0,y,5.62),(0,y,5.5),.03,6)
def mz(k): return {"柱":MZ,"門":MZ,"橋":5.33,"口":5.48}[k]
def sen(M,i,L):
    """支え点 i から次までの線"""
    S=ten(); (a,ka),(b,kb)=S[i],S[i+1]; W=city.rail(); O=michi.World(M); T=senro.tunnel(); ton=T[0]-1<a and b<T[1]+1
    if ton:                                                                  # トンネルの中は、口から14mだけ
        for q,d in((a,1),(b,-1)): y=yoko(q,i if d>0 else i+1,0); p=[(*W.at(q+d*t,y*(1-t/14)),W.h(q+d*t)+CZ) for t in(0,7,13.8)]; [bar(O,"電線",u,v,.0085,3) for u,v in zip(p,p[1:])]
        return
    q0=senro.eki(); X=senro.LOOP[1]; G=(-1,1) if a>=q0-X and b<=q0+X else(0,)
    G=(-1,1) if ka=="門" or kb=="門" else (0,)
    n=max(2,round((b-a)/(5 if L>=3 else 14)))
    for g in G:
        (xa,ya),(xb,yb)=W.at(a,yoko(a,i,g if ka=="門" else 0)),W.at(b,yoko(b,i+1,g if kb=="門" else 0)); f=lambda t,z:(xa+(xb-xa)*t,ya+(yb-ya)*t,W.h(a+(b-a)*t)+z); sag=min(.42,(b-a)**2*.00026); m=lambda t:mz(ka)+(mz(kb)-mz(ka))*t-4*sag*t*(1-t)
        [bar(O,"電線",f(j/n,CZ),f((j+1)/n,CZ),.0085 if L>=3 else .012,3) for j in range(n)]; [bar(O,"電線",f(j/n,m(j/n)),f((j+1)/n,m((j+1)/n)),.0075 if L>=3 else .012,3) for j in range(n)]
        if L>=3: [bar(O,"電線",f((j+.5)/n,CZ),f((j+.5)/n,m((j+.5)/n)),.0035,3) for j in range(n)]
    H=hikui(); ya_=lambda q,k:(-(7.2 if abs(q-q0)<62 else 4.3) if k=="門" else YB); fz=lambda j:5.95 if j in H else FZ
    if "口" in(ka,kb): return
    for o,top in((-.85,0),(-.45,0),(0,1)):                                   # 送りの線
        if top and (i in H or i+1 in H or "橋" in(ka,kb)): continue
        A,B=(ka,a,i),(kb,b,i+1); P=[]
        for k,q,j in(A,B): P.append((*W.at(q,ya_(q,k)+o),W.h(q)+(8.1 if top else fz(j)+.05)))
        michi.wire(M,P[0],P[1],(b-a)*.011,.012 if not top else .008,6 if L>=3 else 3)
def side(M,x,L):
    if L<2: return
    S=ten(); I=city.rail().inside(*x); on=lambda q:any(a<=q<b for a,b in I)
    for i,(q,k) in enumerate(S):
        if not on(q): continue
        {"柱":hashira,"門":mon,"橋":tsuri,"口":kuchi}[k](M,q,i,L); i<len(S)-1 and sen(M,i,L)
# ---- 線路をまたぐ電柱の線
@functools.lru_cache(None)
def takai():
    """高くする電柱と、足す高さ {(x,y):m}。またぐ線が、架線の送りの線より上（線路から8.6m）を通るようにする"""
    W=city.rail(); out={}; C={(int(x//60)+i,int(y//60)+j) for x,y in(W.at(k*20.) for k in range(int(W.L/20)+1)) for i in(-1,0,1) for j in(-1,0,1)}; chikai=lambda p:(int(p[0]//60),int(p[1]//60)) in C
    for c in city.chizu()["電柱"]:
        for p,q in zip(c,c[1:]):
            l=math.dist(p[:2],q[:2])
            if not chikai(p) and not chikai(q): continue
            a,b=W.near(*p[:2]),W.near(*q[:2])
            if a[1]*b[1]<0 and max(a[2],b[2])<l+4 and 1<a[0]<W.L-1:
                t=a[2]/(a[2]+b[2]); s=a[0]+(b[0]-a[0])*t; T=senro.tunnel()
                if T[0]-4<s<T[1]+4: continue
                z=p[2]+(q[2]-p[2])*t+michi.arms(p[5])[-1][0]-l*.015; e=W.h(s)+8.6-z
                if e>0:
                    for u in(p,q): k=(u[0],u[1]); out[k]=max(out.get(k,0),round(min(7.5,e),2))
    return out
