"""道ばた。側溝、歩道、白線、止まれ、横断歩道、信号、電柱と電線、自販機、植木鉢、自転車。
   場所は「どの道の、どこまで進んだ所（q）で、中心からどれだけ横（o）」で決める。道の曲がりにはそのまま沿う"""
import math,city,kit
from city import R,G,warp,lines
WALK=2.6; ARMS=((8.55,(-.75,0,.75)),(7.75,(-.75,.75)),(6.6,(.12,)),(6.25,(.12,)),(5.9,(.12,)))       # 歩道の幅 / 電線の高さと横の位置
def at(ax,p,q,o): return warp(p+o,q) if ax=="x" else warp(q,p+o)
def ok(ax,p,q):
    x,y=(p,q) if ax=="x" else (q,p); H=city.HOME
    return not(H[0]-1<x<H[1]+1 and H[2]-1<y<H[3]+1) and abs(y-6.55)>6.6 and abs(y-city.RIVER)>13.5
def cuts(ax,p,a,b,wet=False):
    """a〜b から、アパートの範囲（wet なら線路と川も）をぴったり除いた残り"""
    H=city.HOME; u,v,s,t=(H[2],H[3],H[0],H[1]) if ax=="x" else H; X=[(u,v)] if s<p<t else []
    if wet and ax=="x": X+=[(6.55-3.2,6.55+3.2),(city.RIVER-13.5,city.RIVER+13.5)]
    out=[(a,b)]
    for u,v in X: out=[q for c,d in out for q in((c,min(d,u)),(max(c,v),d)) if q[1]-q[0]>.01]
    return out
class Way(kit.Put):
    """道の上の1点。x は進む向き（d=1 で数字が増える方）、y は左"""
    def __init__(s,M,ax,p,q,o,d=1):
        s.M=M; s.x,s.y=at(ax,p,q,o); a,b=at(ax,p,q-1,o),at(ax,p,q+1,o); t=math.atan2((b[1]-a[1])*d,(b[0]-a[0])*d); s.c,s.s=math.cos(t),math.sin(t)
def left(ax,d): return -d if ax=="x" else d        # 左が、o のどちら側か
def band(M,m,ax,p,a,b,o0,o1,z,z1=None,step=12):
    """道に沿う帯。z1 を書くと、o0 の所に立つ面（縁石の横など）"""
    for c,d in cuts(ax,p,a,b,True): _band(M,m,ax,p,c,d,o0,o1,z,z1,step)
def _band(M,m,ax,p,a,b,o0,o1,z,z1,step):
    n=max(1,math.ceil((b-a)/step))
    for i in range(n):
        s,e=a+(b-a)*i/n,a+(b-a)*(i+1)/n
        A,B=at(ax,p,s,o0),at(ax,p,e,o0)
        if z1 is not None: M.quad(m,[(*A,G+z),(*B,G+z),(*B,G+z1),(*A,G+z1)]); continue
        C,D=at(ax,p,e,o1),at(ax,p,s,o1); M.quad(m,[(*q,G+z) for q in((A,D,C,B) if (o1>o0)==(ax=="x") else (A,B,C,D))][::-1 if ax=="x" else 1])
def bar(P,m,a,b,t,n=4):
    """2点をつなぐ細い棒"""
    d=[b[i]-a[i] for i in range(3)]; l=math.sqrt(sum(k*k for k in d)) or 1; d=[k/l for k in d]; u=(-d[1],d[0],0) if abs(d[2])<.95 else (1,0,0); k=math.sqrt(sum(i*i for i in u)); u=[i/k for i in u]; v=[d[1]*u[2]-d[2]*u[1],d[2]*u[0]-d[0]*u[2],d[0]*u[1]-d[1]*u[0]]
    O=[[t*(math.cos(6.2832*i/n)*u[j]+math.sin(6.2832*i/n)*v[j]) for j in range(3)] for i in range(n)]
    for i in range(n): p,q=O[i],O[(i+1)%n]; P.poly(m,[tuple(a[j]+p[j] for j in range(3)),tuple(a[j]+q[j] for j in range(3)),tuple(b[j]+q[j] for j in range(3)),tuple(b[j]+p[j] for j in range(3))])
def drum(P,m,x,y,r0,r1,z0,z1,n=10,top=True):
    c=[(math.cos(6.2832*i/n),math.sin(6.2832*i/n)) for i in range(n)]
    for i in range(n): a,b=c[i],c[(i+1)%n]; P.poly(m,[(x+r0*a[0],y+r0*a[1],z0),(x+r0*b[0],y+r0*b[1],z0),(x+r1*b[0],y+r1*b[1],z1),(x+r1*a[0],y+r1*a[1],z1)])
    if top: P.poly(m,[(x+r1*a,y+r1*b,z1) for a,b in c])
class World:
    """電線のように、街の座標をそのまま使う物"""
    def __init__(s,M): s.M=M
    def poly(s,m,P): s.M.quad(m,P)
def wire(M,a,b,sag,t=.011,n=7):
    W=World(M); P=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,a[2]+(b[2]-a[2])*i/n-sag*4*(i/n)*(1-i/n)) for i in range(n+1)]
    for p,q in zip(P,P[1:]): bar(W,"電線",p,q,t,3)
# ---- 電柱
def poles(ax,p,w,c,d):
    """c から d までの電柱の場所。ますが変わっても同じ所に立つ"""
    out=[]; s=1 if ax=="x" else -1; o=s*(w/2-.3); k=math.floor((c-9)/31.25)-1
    while 9+31.25*k<d:
        q=9+31.25*k+R("電柱",ax,round(p),k).uniform(-3,3); k+=1; e=(p+o,q) if ax=="x" else (q,p+o)
        if c<=q<d and ok(ax,p,q) and city.free(*e,1,1) and not any(abs(q-u)<v/2+1.2 for u,v in lines("y" if ax=="x" else "x")): out.append((q,o))
    return out
def arms(ax,w): return ARMS[1:] if ax=="x" and w<5 else ARMS
def pole(M,ax,p,w,q,o,seed):
    r=R("柱",seed); P=Way(M,ax,p,q,o,1); s=1 if P_side(ax,o)>0 else -1; A=arms(ax,w); h=A[0][0]+.65
    drum(P,"電柱",0,0,.165,.105,0,h,10)
    for z,a in((8.55,1.0),(7.75,.9))[-len(A)+3:]:
        P.box("鉄",-.045,.045,-a,a,z-.13,z-.05)
        for y in((-.75,0,.75) if a==1 else (-.75,.75)): drum(P,"碍子",0,y,.045,.03,z-.05,z+.02,6)
    if r.random()<.55: drum(P,"変圧器",.0,s*.42,.27,.27,6.75,7.5,12); P.box("鉄",-.04,.04,min(0,s*.4),max(0,s*.4),6.7,6.76)
    if r.random()<.6: P.box("変圧器",.12,.5,-.12,.12,5.35,5.72); P.box("鉄",-.03,.4,-.03,.03,5.5,5.55)
    for i in range(9): z=2.1+i*.45; y=.17 if i%2 else -.17; P.box("鉄",-.012,.012,min(y,y*1.9),max(y,y*1.9),z,z+.02)
    if r.random()<.6:                                                                     # 足もとの黄と黒
        for i in range(6): drum(P,"黄" if i%2 else "鉄",0,0,.172,.171,.35+i*.2,.55+i*.2,10,False)
    if r.random()<.5: P.box(r.choice(("看板_白","看板_緑","看板_青","看板_黄")),-.19,.19,s*-.2-.012,s*-.2+.012,1.9,2.9)    # 巻き看板
    if r.random()<.55: bar(P,"鉄",(0,0,5.0),(0,s*-1.1,5.25),.02); P.box("看板_白",-.09,.09,min(s*-1.0,s*-1.5),max(s*-1.0,s*-1.5),5.2,5.29)       # 街灯
    if r.random()<.7: bar(P,"鉄",(-.13,s*.05,0),(-.13,s*.05,6),.025)                          # 引き下げの管
def P_side(ax,o): return o*left(ax,1)
def ends(ax,p,w,q,o):
    P=Way(None,ax,p,q,o,1); return [P.p(0,y,z) for z,Y in arms(ax,w) for y in Y]
# ---- 道の面
TOMARE=([[(.55,.97),(.55,.08)],[(.55,.55),(.9,.55)],[(.22,.64),(.22,.08)],[(.03,.08),(.97,.08)]],
 [[(.12,.8),(.88,.8)],[(.17,.58),(.83,.58)],[(.53,.98),(.53,.28),(.42,.1),(.22,.08),(.12,.18),(.22,.3),(.5,.27),(.9,.07)]],
 [[(.27,.98),(.27,.02)],[(.05,.74),(.42,.74),(.05,.26)],[(.05,.3),(.4,.62),(.58,.78),(.69,.68),(.65,.25),(.73,.09),(.97,.24)]])
def paint(M,ax,p,q0,o0,d,u0,u1,v0,v1,z=.0125):
    """路面の白。u は前へ、v は左へ。q0,o0 が起点"""
    l=left(ax,d); M.quad("線",[(*at(ax,p,q0+d*u,o0+l*v),G+z) for u,v in((u0,v0),(u1,v0),(u1,v1),(u0,v1))])
def tomare(M,ax,p,q,o,d,w=1.25,h=1.75):
    l=left(ax,d); z=.0125                              # 重なる所が黒くならないように、1画ずつわずかに高くする
    for k,S in enumerate(TOMARE):
        b=-(k+1)*(h+.45)
        for s in S:
            for (a0,c0),(a1,c1) in zip(s,s[1:]):
                z+=.0003; x0,y0,x1,y1=a0*w,c0*h,a1*w,c1*h; n=math.hypot(x1-x0,y1-y0); tx,ty=(x1-x0)/n,(y1-y0)/n; e=.05; Q=[(x0-tx*e-ty*.085,y0-ty*e+tx*.085*1.3),(x1+tx*e-ty*.085,y1+ty*e+tx*.085*1.3),(x1+tx*e+ty*.085,y1+ty*e-tx*.085*1.3),(x0-tx*e+ty*.085,y0-ty*e-tx*.085*1.3)]
                M.quad("線",[(*at(ax,p,q+d*(b+y),o+l*(w/2-x)),G+z) for x,y in Q][::-1])
def road(M,ax,p,w,c,d,L):
    """1本の道の、このますの分"""
    other="y" if ax=="x" else "x"; X=[(u,v) for u,v in lines(other) if c-20<u<d+20 and not(ax=="x" and abs(u-city.RIVER)<14)]; big=w>=14; key=(ax,round(p)); e=w/2-(WALK if big else 0)
    cut=sorted([(u-v/2,u+v/2) for u,v in X]); a=c; runs=[]; wide={round(z,2) for u,v in X if v>=6 and w>=6 for z in(u-v/2,u+v/2)}; pad=lambda z: 3.7 if round(z,2) in wide else 1.2
    for s,t in cut:
        if s>a: runs.append((a,min(s,d)))
        a=max(a,t)
        if a>=d: break
    if a<d: runs.append((a,d))
    for a,b in runs:
        if b-a<1: continue
        r=R("道ばた",*key,round(a)); A,B=a+(pad(a) if a>c else 0),b-(pad(b) if b<d else 0)
        for s in(-1,1):
            band(M,"側溝",ax,p,a,b,s*(e-.42),s*e,.009)
            if big: band(M,"歩道",ax,p,a,b,s*e,s*w/2,.13); band(M,"側溝",ax,p,a,b,s*e,0,0,.13); band(M,"側溝",ax,p,a,b,s*e,s*(e+.16),.134); band(M,"側溝",ax,p,a,b,s*w/2,0,-.03,.13); [M.quad("側溝",[(*at(ax,p,z,s*e),G),(*at(ax,p,z,s*w/2),G),(*at(ax,p,z,s*w/2),G+.13),(*at(ax,p,z,s*e),G+.13)]) for z in(a,b) if ok(ax,p,z)]
            else: band(M,"側溝",ax,p,a,b,s*e,0,-.04,.009)
            if (big or w>=5 or r.random()<.55) and B>A: band(M,"線",ax,p,A,B,s*(e-(.62 if w<5 else .95)),s*(e-(.62 if w<5 else .95)+.14),.012)
        if w>=8 and B>A:                                                                  # 中央の線
            q=A+3
            while q+3<B-3: band(M,"線",ax,p,q,q+3.2,-.07,.07,.012); q+=8
        if L<3: continue
        for s in(-1,1):                                                                   # 側溝のふたの継ぎ目と、ます目の鉄ぶた
            q=a+r.uniform(.3,2)
            while q<b-.6: band(M,"鉄",ax,p,q,q+.018,s*(e-.42),s*e,.0105); q+=2
            q=a+r.uniform(2,9)
            while q<b-1: band(M,"鉄",ax,p,q,q+.55,s*(e-.38),s*(e-.05),.0118); q+=r.uniform(12,20)
        for i in range(int((b-a)/16+r.random())):                                          # 掘り返した跡
            q=r.uniform(a,b-3); l=min(b-q,r.uniform(1.5,11)); o=r.uniform(-e+.6,e-1.6); band(M,r.choice(("道_継ぎ","道_継ぎ","道_古い")),ax,p,q,q+l,o,o+r.uniform(.6,1.3),.0052+.0003*(i%12))      # 重なっても黒く抜けないように、高さを変える
        for _ in range(int((b-a)/26+r.random())):                                          # マンホール
            P=Way(M,ax,p,r.uniform(a+1,b-1),r.uniform(-e*.6,e*.6))
            if ok(ax,p,(a+b)/2): P.poly("鉄ぶた",[(.31*math.cos(i*.4488),.31*math.sin(i*.4488),.0135) for i in range(14)])
        if big and b-a>14: walk(M,ax,p,w,a,b,r)
    if L<3: return
    for u,v in X:                                                                         # 交差点
        if not(c<=u<d): continue
        r=R("角",*key,round(u)); yld=v>w+.6 or (abs(v-w)<=.6 and ax=="x"); zeb=w>=6 and v>=6
        for t in(1,-1):
            q=u-t*(v/2+.7); l=left(ax,t)
            if not(ok(ax,p,q-t*9) and ok(ax,p,q)): continue
            if zeb:
                o=-e+.55
                while o+.45<e-.4: band(M,"線",ax,p,min(q,q-t*2.6),max(q,q-t*2.6),o,o+.45,.0122); o+=.92
                q-=t*3.6
            if zeb or (yld and r.random()<.75):
                band(M,"線",ax,p,min(q,q-t*.4),max(q,q-t*.4),l*.12,l*(e-(1 if w>=5 else .5)),.0121)
                if not zeb: tomare(M,ax,p,q-t*.7,l*min(e*.5,e-1.15),t)
            if yld and not zeb and r.random()<.6: stop(Way(M,ax,p,q,l*(w/2-.12),t))
            if v>=14 and w>=6 or w>=14 and v>=6: signal(Way(M,ax,p,u+t*(v/2+.9),l*(w/2-.35),t),min(4.2,e*.75))
        if not zeb and w<7 and v<7 and r.random()<.22 and ax=="x" and ok(ax,p,u+v/2+.5):
            s=r.choice((-1,1)); mirror(Way(M,ax,p,u+v/2+.25,s*(w/2+.2),1),-s*left(ax,1))
def walk(M,ax,p,w,a,b,r):
    """大通りの歩道。防護柵、街路樹、街灯"""
    for s in(-1,1):
        o=s*(w/2-WALK+.32); q=a+3; n=0; S=s*left(ax,1)
        while q<b-3:
            if n%6==3 and ok(ax,p,q): T=Way(M,ax,p,q,o+s*.25); T.box("土",-.5,.5,-.45,.45,.1,.137); kit.tree(T,0,0,r.uniform(4.6,6.6),r)
            elif n%6!=0 and q+2<b-3 and ok(ax,p,q) and ok(ax,p,q+2):
                A,B=Way(M,ax,p,q,o),at(ax,p,q+2,o); W=World(M); drum(A,"柵",0,0,.03,.03,.13,.93,6)
                for z in(.5,.88): bar(W,"柵",(A.x,A.y,G+z),(*B,G+z),.022,5)
            if n%16==8 and ok(ax,p,q): T=Way(M,ax,p,q,o); drum(T,"柵",0,0,.08,.05,.1,7,8); bar(T,"柵",(0,0,6.9),(0,-S*1.7,7.3),.035); T.box("看板_白",-.12,.12,min(-S*1.5,-S*2.2),max(-S*1.5,-S*2.2),7.24,7.36)
            q+=2; n+=1
def stop(P):
    drum(P,"看板_白",0,0,.03,.03,0,2.75,6)
    for m,k,x in(("看板_白",.40,-.045),("看板_赤",.345,-.052)): P.poly(m,[(x,0,2.42-k*1.0),(x,-k,2.42+k*.72),(x,k,2.42+k*.72)][::-1])
def mirror(P,s):
    drum(P,"橙",0,0,.045,.045,0,2.9,8); n=16
    for m,k,x in(("橙",.36,.07),("鏡",.31,.085)):
        for g in(1,-1): P.poly(m,[(.12*g+x*g+.0,k*math.cos(6.2832*i/n)*1.0,2.55+k*math.sin(6.2832*i/n)) for i in range(n)][::g])
def signal(P,a):
    drum(P,"鉄_灰",0,0,.1,.08,0,5.7,8); bar(P,"鉄_灰",(0,0,5.45),(0,-a,5.55),.045,6); x=-.1; P.box("鉄_灰",x-.1,x+.1,-a-.6,-a+.6,5.2,5.62,bottom=True)
    for i,m in enumerate(("信号_青","信号_黄","信号_赤")): P.poly(m,[(x-.11,-a+(.38-.38*i)+.15*math.cos(k*.6283),5.41+.15*math.sin(k*.6283)) for k in range(10)][::-1])
    P.box("鉄_灰",-.3,-.1,-.16,.16,2.5,3.1); P.poly("信号_赤",[(-.305,-.11,2.84),(-.305,.11,2.84),(-.305,.11,3.04),(-.305,-.11,3.04)][::-1])
# ---- 建物の前
def vending(P,x,y,r):
    m=r.choice(("看板_白","看板_赤","看板_白","看板_青")); P.box(m,x-.5,x+.5,y-.36,y+.36,.06,1.86); P.front("サッシ",x-.44,x+.44,.92,1.76,y+.364); P.front("灯",x-.41,x+.41,.95,1.73,y+.368)
    for j in range(3):
        for i in range(9): u=x-.37+i*.0925; P.front(r.choice(("看板_赤","看板_青","看板_緑","看板_黄","鉄","看板_白","壁_茶")),u-.03,u+.03,1.02+j*.25,1.16+j*.25,y+.373)
        P.front("鉄",x-.4,x+.4,.985+j*.25,1.0+j*.25,y+.375)
    P.front("鉄",x-.36,x+.2,.2,.42,y+.366); P.front("サッシ",x+.25,x+.42,.5,.85,y+.366)
    if r.random()<.6: P.box("変圧器",x+.56,x+.9,y-.3,y+.1,0,.85); P.box("鉄",x+.62,x+.84,y+.101,y+.105,.6,.72)
def pots(P,x0,x1,y,r):
    x=x0
    while x<x1:
        k=r.uniform(.1,.17); h=k*r.uniform(1.5,2); drum(P,r.choice(("素焼き","素焼き","看板_白","壁_茶")),x,y,k*.72,k,0,h,9); bush(P,x,y,h,k*r.uniform(1.3,2.2),r); x+=k*2+r.uniform(.05,.5)
def bush(P,x,y,z,s,r,n=22,m="葉"):
    """小さな葉のあつまり"""
    for _ in range(n):
        a,b,c=r.uniform(0,6.283),r.uniform(-.5,1),r.random()**.4*s; u,v,w=x+c*math.cos(a)*(1-abs(b)*.5),y+c*math.sin(a)*(1-abs(b)*.5),z+s*.75+b*s*.8; t=r.uniform(.22,.4)*s; g,h=r.uniform(0,6.283),r.uniform(-.9,.9); p=(t*math.cos(g),t*math.sin(g),0); q=(-t*math.sin(g)*math.cos(h)*.6,t*math.cos(g)*math.cos(h)*.6,t*math.sin(h)*.6)
        P.poly(m,[(u-p[0],v-p[1],w),(u-q[0],v-q[1],w-q[2]),(u+p[0],v+p[1],w),(u+q[0],v+q[1],w+q[2])])
def bike(P,x,y,a,r):
    import share; m=r.choice(("鉄","車_銀","看板_赤","看板_青","車_銀")); share.put(P,"自転車"+m,lambda Q: _bike(Q,m),x,y,0,a)
def _bike(P,m,x=0,y=0,a=0):
    c,s=math.cos(a),math.sin(a); f=lambda u,z,k=0:(x+u*c-k*s,y+u*s+k*c,z)
    for u in(-.54,.54):
        O=[f(u+.32*math.cos(.4488*i),.33+.32*math.sin(.4488*i)) for i in range(15)]
        for p,q in zip(O,O[1:]): bar(P,"タイヤ",p,q,.018,3)
        for i in range(0,14,3): P.poly("車_銀",[f(u-.004,.33),f(u+.004,.33),O[i]])
    for A,B in((f(-.54,.33),f(-.1,.3)),(f(-.1,.3),f(-.22,.86)),(f(-.1,.3),f(.4,.78)),(f(.54,.33),f(.36,.98)),(f(-.54,.33),f(-.2,.7))): bar(P,m,A,B,.016,5)
    bar(P,"車_銀",f(.34,1.0,-.27),f(.34,1.0,.27),.012,4); P.poly("鉄",[f(-.36,.9,-.08),f(-.08,.9,-.03),f(-.08,.9,.03),f(-.36,.9,.08)])
    for k in(-.16,.16): P.poly("鉄",[f(.42,.68,k),f(.75,.68,k),f(.78,.92,k*1.15),f(.42,.92,k*1.15)])
    P.poly("鉄",[f(.42,.68,-.16),f(.42,.68,.16),f(.75,.68,.16),f(.75,.68,-.16)]); P.poly("鉄",[f(.75,.68,-.16),f(.75,.68,.16),f(.78,.92,.18),f(.78,.92,-.18)])
def shopfront(P,x0,x1,y,d,r,shop):
    """店やビルの入口。y は表の壁、d は敷地の端"""
    x=x0+r.uniform(.5,1.5)
    if r.random()<(.5 if shop else .35): vending(P,x+.2,y+.4,r); x+=2
    if r.random()<.45: [bike(P,x+.4+i*.62,y+.55,1.57+r.uniform(-.12,.12),r) for i in range(r.randint(1,4)) if x+i*.62<x1-1.2]
    elif r.random()<.5: pots(P,max(x,x1-r.uniform(1.5,4)),x1-.4,y+.22,r)
    if shop and r.random()<.5: u=r.uniform(x0+1,x1-1); m=r.choice(("看板_白","看板_黄","看板_緑","看板_赤")); P.poly(m,[(u-.28,y+.85,.05),(u+.28,y+.85,.05),(u+.28,y+.7,.95),(u-.28,y+.7,.95)][::-1]); P.poly("鉄",[(u-.28,y+.45,.05),(u+.28,y+.45,.05),(u+.28,y+.7,.95),(u-.28,y+.7,.95)])      # 立て看板
    if shop and r.random()<.35:                                                          # 日よけ
        m=r.choice(("看板_赤","看板_緑","看板_青","壁_茶")); P.poly(m,[(x0+.3,y+.05,2.60),(x1-.3,y+.05,2.60),(x1-.3,y+1.05,2.24),(x0+.3,y+1.05,2.24)][::-1]); P.front(m,x0+.3,x1-.3,2.06,2.24,y+1.05)
def yard(P,x0,x1,y,d,r):
    """家の前。植木鉢、自転車、郵便受け、メーター"""
    if r.random()<.6: pots(P,x0+2.1,min(x1-.3,x0+2.1+r.uniform(.6,3)),y+.24,r)
    if r.random()<.45: bike(P,min(x1-1,x0+r.uniform(2.8,4.6)),y+.62,r.choice((0,3.14))+r.uniform(-.1,.1),r)
    P.box("変圧器",x0+.1,x0+.34,y,y+.14,1.5,1.9); P.box(r.choice(("鉄","看板_赤","サッシ")),x0+1.6,x0+1.95,y,y+.16,1.15,1.42)
def drop(M,P,x,y,z,ps):
    """いちばん近い電柱から建物へ引く線"""
    b=P.p(x,y,z); near=sorted(ps,key=lambda q:(q[0]-b[0])**2+(q[1]-b[1])**2)[:1]
    for a in near:
        l=math.hypot(a[0]-b[0],a[1]-b[1])
        if 1.5<l<30: wire(M,(a[0],a[1],G+7.3),b,l*.022,.009,6); wire(M,(a[0],a[1],G+6.1),(b[0]+.15,b[1],b[2]-.25),l*.028,.007,6)
def leafy(P,x,y,h,r,n=1):
    """木。高さごとに3つの形を使い回し、向きと大きさを変えて並べる"""
    import share; H=max(2,round(h)); k=r.randrange(3); share.put(P,f"木{H}_{n}_{k}",lambda Q: _leafy(Q,0,0,H,R("木",H,n,k),n),x,y,0,r.uniform(0,6.283),h/H)
def _leafy(P,x,y,h,r,n):
    """近くで見る木。幹と枝、暗い芯、そのまわりに小さな葉。n は葉の多さ"""
    drum(P,"幹",x,y,.022*h,.012*h,0,h*.6,7,False); B=[]
    for i in range(8):
        a=i*2.4+r.uniform(-.4,.4); k=r.uniform(.10,.24)*h; z=h*(.52+.045*i+r.uniform(-.04,.04)); q=.13*h if i==7 else k; B.append((x+(0 if i==7 else k*math.cos(a)),y+(0 if i==7 else k*math.sin(a)),z,h*r.uniform(.13,.19)))
        bar(P,"幹",(x,y,h*r.uniform(.3,.5)),B[-1][:3],.007*h,4)
    for u,v,z,k in B:
        o=[(math.cos(1.0472*i),math.sin(1.0472*i)) for i in range(6)]
        for i in range(6): a,b=o[i],o[(i+1)%6]; P.poly("葉_暗",[(u+a[0]*k*.38,v+a[1]*k*.38,z),(u+b[0]*k*.38,v+b[1]*k*.38,z),(u,v,z+k*.38)]); P.poly("葉_暗",[(u+b[0]*k*.38,v+b[1]*k*.38,z),(u+a[0]*k*.38,v+a[1]*k*.38,z),(u,v,z-k*.32)])
        for _ in range(int(min(118,34+17*h)*n)): leaf(P,u,v,z,k,r,(.021*h+.05)/n**.5)
def leaf(P,u,v,z,k,r,t):
    a,b=r.uniform(0,6.283),math.asin(r.uniform(-.8,1)); c=k*r.uniform(.45,1.2); X=(u+c*math.cos(a)*math.cos(b),v+c*math.sin(a)*math.cos(b),z+c*math.sin(b)*.85); g,h=r.uniform(0,6.283),r.uniform(-1,1); t*=r.uniform(.7,1.2); p=(t*math.cos(g),t*math.sin(g),t*r.uniform(-.4,.4)); q=(-t*.55*math.sin(g)*math.cos(h),t*.55*math.cos(g)*math.cos(h),t*.55*math.sin(h))
    P.poly(r.choice(("葉","葉","葉_明","葉_明","葉_暗")),[tuple(X[i]-p[i] for i in range(3)),tuple(X[i]-q[i] for i in range(3)),tuple(X[i]+p[i] for i in range(3)),tuple(X[i]+q[i] for i in range(3))])
def hedge(P,x0,x1,y0,y1,h,r):
    """生垣の表と上に葉を出す"""
    for _ in range(int((x1-x0)*(y1-y0+h)*24)):
        k=r.uniform(0,h+y1-y0); g=r.uniform(0,6.283); t=r.uniform(.05,.09); m=r.choice(("葉","葉_明","生垣")); u=r.uniform(x0,x1); c,s=t*math.cos(g),t*math.sin(g); j=r.uniform(-.05,.05)
        if k<h: P.poly(m,[(u-c,y1+.03+j,k-s),(u+s*.6,y1+.03,k-c*.6),(u+c,y1+.03-j,k+s),(u-s*.6,y1+.03,k+c*.6)])
        else: v=y1-(k-h); P.poly(m,[(u-c,v-s,h+.02+j),(u+s*.6,v-c*.6,h+.03),(u+c,v+s,h+.02-j),(u-s*.6,v+c*.6,h+.03)])
