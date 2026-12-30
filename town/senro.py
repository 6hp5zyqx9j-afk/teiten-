"""線路。砕石と枕木とレール、駅ですれ違う2本の線、踏切、道をまたぐ鉄橋、川の鉄橋、トンネルの口、駅のホーム、線路ぎわの柵と草。
   座標は線路の中心から: x は線路に沿って進む向き、y は左（北）へ。高さは線路の地面から。曲がりと坂には、そのまま沿う"""
import math,city,kit,michi,parts,functools,kidou
KEI,SHA="TOWN_踏切警報機","TOWN_踏切遮断機"                               # dotsくんの形。届いていれば、簡単な形の代わりに置く
from city import R
HALF=1.62; RISE=3.2; FENCE=4.5; TOP=.158; GA=.55      # 渡り板の半分の幅、坂の始まり、柵の位置、板の高さ（レールの頭は .1735）、レールまで
LOOP=(56,88); HOME=(3.35,6.75,1.10,50)               # 駅のポイントの場所（まん中から）、ホームの線路ぎわ・裏・高さ・長さの半分
class On(kit.Put):
    """線路に沿って置く。k は、斜めに渡る道のずれ。soil=True なら、地面の高さに置く"""
    def __init__(s,M,q,o=0.,k=0.,z=0.,soil=False): W=city.rail(); s.W,s.q,s.o,s.k,s.dz,s.soil=W,q,o,k,z,soil; kit.Put.__init__(s,M,*W.at(q,o),W.ang(q),W.h(q)+z)
    def p(s,x,y,z): x+=s.q+y*s.k; y+=s.o; a=s.W.at(x,y); return (*a,(city.ground(*a) if s.soil else s.W.h(x))+s.dz+z)
@functools.lru_cache(None)
def eki(): return city.rail().near(*city.chizu()["線路"]["駅"])[0]
@functools.lru_cache(None)
def tunnel():
    """トンネルの両方の口の道のり"""
    W=city.rail(); X=sorted(city.chizu()["線路"]["tunnel"]); q=[]; i=0.
    for x in X: q.append(min((abs(W.at(i/2)[0]-x),i/2) for i in range(int(W.L*2)))[1])
    return tuple(sorted(q))
@functools.lru_cache(None)
def kiri():
    """線路と道が出会う所: (道のり, 種類, 道, 線路に沿った道の幅の半分, ずれ)"""
    W=city.rail(); out=[]
    for k in city.chizu()["線路と道"]:
        r=city.roads()[k["e"]]; q=W.near(*k["c"])[0]; a=r.ang(r.near(*k["c"])[0])-W.ang(q); out.append((q,k["k"],r,r.w/2/abs(math.sin(a)),math.cos(a)/math.sin(a)))
    return sorted(out,key=lambda t:t[0])
@functools.lru_cache(None)
def kawa_():
    """川をまたぐ区間の道のり"""
    W=city.rail(); V=city.river(); Q=[i*4. for i in range(int(W.L/4)) if V.near(*W.at(i*4.))[2]<64]; return (Q[0],Q[-1]) if Q else (-1,-1)
@functools.lru_cache(None)
def tracks():
    """レールの線: (Line, 使う道のりの始め, 終わり)"""
    W=city.rail(); s=eki(); a,b=LOOP; f=lambda t:(lambda u:u*u*(3-2*u))(max(0,min(1,(b-abs(t))/(b-a)))); out=[(W,0,s-b),(W,s+b,W.L)]
    for g in(-1,1):
        T=[-b+i*2. for i in range(int(b)+1)]; q=[W.at(s+t,g*1.9*f(t)) for t in T]; l=city.Line(q,[W.h(s+t) for t in T]); out.append((l,0,l.L))
    return out
def clear(a,b,X):
    out=[(a,b)]
    for u,v in X: out=[q for c,d in out for q in((c,min(d,u)),(max(c,v),d)) if q[1]-q[0]>.4]
    return out
def spans():
    """地面の無い区間（鉄橋）"""
    return [(q-w-abs(k)*2.2-.7,q+w+abs(k)*2.2+.7) for q,t,r,w,k in kiri() if t=="下"]+[kawa_()]
def along(x0,x1,n0=2.0):
    n=max(1,round((x1-x0)/n0)); return [x0+(x1-x0)*i/n for i in range(n+1)]
def deck(P,w,r):
    """レールの間と外の板。車輪の通るすき間を空ける"""
    a,b=-w/2-.35,w/2+.35; n=max(3,round((b-a)/1.15))
    for y0,y1,m in((-HALF,-.55-.055,"側溝"),(-.55+.10,.55-.10,"側溝"),(.55+.055,HALF,"側溝")):
        for i in range(n):
            u,v=a+(b-a)*i/n+.008,a+(b-a)*(i+1)/n-.008; z=TOP+r.uniform(-.004,.003); P.box(m if r.random()<.86 else "歩道",u,v,y0+.006,y1-.006,.04,z)
        P.box("鉄",a,b,y0+.02,y1-.02,.03,TOP-.03)
    for s in(-1,1):                                                          # 道からの、ゆるい坂。継ぎ足した黒い舗装
        y0,y1=s*RISE,s*HALF; Q=[(a+.2,y0,.004),(b-.2,y0,.004),(b,y1,TOP-.006),(a,y1,TOP-.006)]; P.poly("道_古い",Q if s<0 else Q[::-1])
        for x,x0 in((a,a+.2),(b,b-.2)): T=[(x0,y0,0),(x,y1,0),(x,y1,TOP-.006)]; P.poly("道_古い",T); P.poly("道_古い",T[::-1])
def stripe(P,x,y,r0,z0,z1,step=.32,n=10):
    z=z0; k=0
    while z<z1-.01: michi.drum(P,"黄" if k%2==0 else "鉄",x,y,r0,r0,z,min(z1,z+step),n,False); z+=step; k+=1
    michi.drum(P,"鉄",x,y,r0,r0*.6,z1,z1+.03,n)
def disc(P,m,x,y,z,r,s,n=14):
    q=[(x+r*math.cos(6.2832*i/n),y,z+r*math.sin(6.2832*i/n)) for i in range(n)]; P.poly(m,q if s<0 else q[::-1])
def beam(P,m,a,b,h,y0,y1):
    """斜めの板。a,b は (x,z)、y0〜y1 が厚み"""
    d=math.hypot(b[0]-a[0],b[1]-a[1]); u,v=-(b[1]-a[1])/d*h/2,(b[0]-a[0])/d*h/2; q=[(a[0]-u,a[1]-v),(b[0]-u,b[1]-v),(b[0]+u,b[1]+v),(a[0]+u,a[1]+v)]
    P.poly(m,[(x,y0,z) for x,z in q]); P.poly(m,[(x,y1,z) for x,z in q][::-1])
    for (x,z),(c,e) in zip(q,q[1:]+q[:1]): P.poly(m,[(x,y0,z),(x,y1,z),(c,y1,e),(c,y0,e)])
def warn(P,x,s,r):
    """警報機。s の向き（-1=北、1=南）から来る人に見せる"""
    if parts.has(KEI): parts.on(P,KEI,x,s*2.95,turn=0 if s>0 else math.pi); return
    y=s*2.95; P.box("側溝",x-.24,x+.24,y-.24,y+.24,-.05,.10); stripe(P,x,y,.055,.1,3.35)
    for g in(-1,1):                                                          # ばってん。黄と黒
        for i in range(6): t=lambda k:(x+g*(-.5+k/6),2.72+(k/6)*.62); beam(P,"黄" if i%2 else "鉄",t(i),t(i+1),.13,y+s*(.075+.012*g)-.008,y+s*(.075+.012*g)+.008)
    P.box("鉄",x-.46,x+.46,y-.03,y+.03,2.26,2.31)
    for g in(-1,1):                                                          # 赤い灯と、ひさしと、丸い黒板。両面
        for f in(s,-s): disc(P,"鉄",x+g*.33,y+f*.055,2.28,.19,f); disc(P,"信号_赤",x+g*.33,y+f*.075,2.28,.088,f); q=[(x+g*.33+.105*math.cos(.35+.408*i),2.28+.105*math.sin(.35+.408*i)) for i in range(7)]; [P.poly("鉄",[(a[0],y+f*.06,a[1]),(b[0],y+f*.06,b[1]),(b[0],y+f*.24,b[1]),(a[0],y+f*.24,a[1])][::k]) for a,b in zip(q,q[1:]) for k in(1,-1)]
    michi.drum(P,"鉄_灰",x,y,.11,.15,3.38,3.56,10); P.box("看板_黄",x-.2,x+.2,y+s*.06-.006,y+s*.06+.006,1.35,1.75); P.box("鉄_灰",x-.13,x+.13,y-s*.06-.1,y-s*.06+.1,.75,1.2)      # 鐘、注意の札、非常ボタンの箱
def gate(P,x,s,out,l):
    """遮断機。竿は上がっている。out は竿の倒れる向き"""
    if parts.has(SHA): parts.on(P,SHA,x,s*2.75,turn=0 if s>0 else math.pi,flip=out*s<0); return      # 竿は道の側へ倒れる向き
    y=s*2.75; P.box("側溝",x-.26,x+.26,y-.26,y+.26,-.05,.12); P.box("看板_黄",x-.17,x+.17,y-.15,y+.15,.12,1.02); P.box("鉄",x-.175,x+.175,y-.155,y+.155,.62,.72); P.box("鉄",x-.10,x+.10,y+s*.151-.02,y+s*.151+.02,.8,1.0)
    a=math.radians(83); n=max(4,round(l/.45)); t=lambda k:(x+out*l*k/n*math.cos(a),y+s*.2,.92+l*k/n*math.sin(a))
    for i in range(n): michi.bar(P,"黄" if i%2 else "鉄",t(i),t(i+1),.026-.010*i/n,6)
    b=(x-out*.55*math.cos(a),y+s*.2,.92-.55*math.sin(a)); michi.bar(P,"鉄",t(0),b,.022,5); P.box("鉄_灰",b[0]-.08,b[0]+.08,b[1]-.05,b[1]+.05,b[2]-.05,b[2]+.13)
def cross(M,q,r,w,k,L):
    """踏切。w は線路に沿った道の幅の半分"""
    d=R("踏切",round(q)); P=On(M,q,0,k); w*=2; deck(P,w,d); lane=r.w>=5
    if L<3: return
    for s in(-1,1):                                                          # 左側通行
        l=s; x=l*(w/2+.42); warn(P,x,s,d); gate(P,x,s*1.32,-l,w*.92); q_=s*4.55; e=w/2-.55; a,b=(.1*l,l*e) if lane else (-e,e); a,b=min(a,b),max(a,b); P.poly("線",[(a,q_-.22,.0128),(b,q_-.22,.0128),(b,q_+.22,.0128),(a,q_+.22,.0128)])      # 停止線
        for x in(-w/2-.62,w/2+.62): stripe(P,x,s*1.75,.04,0,.8,.2,8)           # 板の端に落ちないための杭
    P.box("鉄_灰",w/2+1.3,w/2+1.95,-3.35,-2.95,0,1.45); P.box("鉄_灰",w/2+1.25,w/2+2.0,-3.4,-2.9,1.45,1.5); P.front("サッシ",w/2+1.36,w/2+1.89,.15,1.38,-2.945)      # 器具箱
    for s in(-1,1):                                                          # 非常ボタン。遮断機と反対の道ばた、手の届く高さ。上に黄色い案内板
        x,y=-s*(w/2+.95),s*2.3; michi.drum(P,"鉄_灰",x,y,.035,.035,0,2.15,8); P.box("看板_黄",x-.13,x+.13,y+s*.05-.05,y+s*.05+.05,.98,1.32,bottom=True); P.box("看板_赤",x-.045,x+.045,y+s*.115-.02,y+s*.115+.02,1.09,1.19,bottom=True)
        P.box("看板_赤",x-.24,x+.24,y+s*.05-.008,y+s*.05+.008,1.55,2.1,bottom=True); P.front("看板_白",x-.21,x+.21,1.58,1.86,y+s*.062,s); [P.front("鉄",x-.16,x+.16-.09*i,1.79-.075*i,1.82-.075*i,y+s*.065,s) for i in range(3)]; P.front("看板_黄",x-.07,x+.07,1.90,2.05,y+s*.062,s)
def _shut(P,a,b,s,r):
    y=s*(FENCE+.32)
    for x in along(a,b,1.7): P.box("柵",x-.05,x+.05,y-.05,y+.05,0,.82)
    P.box("サッシ",a,b,y+s*.06-.015,y+s*.06+.015,.42,.74); P.box("サッシ",a,b,y+s*.085-.012,y+s*.085+.012,.49,.55); P.box("サッシ",a,b,y+s*.085-.012,y+s*.085+.012,.62,.68)
def tuft(P,x,y,r,k=1,z=0):
    """草のひと株。形は kusa.py"""
    import kusa; kusa.tuft(P,x,y,r,k,z)
def fence(M,a,b,s,r):
    """古い枕木に針金 / コンクリートの柱に鉄の管 / 金網"""
    y=s*FENCE; q=r.random(); W=michi.World(M); Q=along(a,b); soil=On(M,0,y,soil=True); pt=lambda x,z:soil.p(x,0,z)
    for i,x in enumerate(Q):
        P=On(M,x,y,soil=True)
        if q<.45: h=r.uniform(.98,1.16); t=r.uniform(-.03,.03); P.box("枕木",-.10,.10,-.07+t,.07+t,0,h)
        elif q<.75: P.box("側溝",-.06,.06,-.06,.06,0,1.12)
        else: michi.drum(P,"柵",0,0,.03,.03,0,1.5,6)
        if i==len(Q)-1: break
        u=Q[i+1]
        if q<.45: [michi.bar(W,"鉄",pt(x,z-.0),pt(u,z+r.uniform(-.03,.03)),.006,3) for z in(.3,.6,.88)]
        elif q<.75: [michi.bar(W,"鉄_灰",pt(x,z),pt(u,z),.024,6) for z in(.5,.98)]
        else:
            [michi.bar(W,"柵",pt(x,z),pt(u,z),.017,4) for z in(.1,1.47)]; f=lambda k,z:pt(x+(u-x)*k,z)
            for k in range(-6,10):                                           # 金網は、斜めの細い針金
                for g in(1,-1):
                    c,d=(k/10,0),(k/10+.6,1); c0=max(0,-c[0]/.6) if c[0]<0 else 0; d0=min(1,(1-c[0])/.6); A,B=c[0]+.6*c0,c[0]+.6*d0
                    if B>A: michi.bar(W,"柵",f(A if g>0 else 1-A,.1+1.37*c0),f(B if g>0 else 1-B,.1+1.37*d0),.0028,3)
def bed(M,L,x):
    """砕石、枕木、レール。x はますの四角"""
    out=[]; W=city.rail(); s=eki()
    for t,a,b in tracks():
        for u,v in t.inside(*x):
            u,v=max(a,u),min(b,v)
            if t is city.rail(): out+=[(t,c,d) for c,d in clear(u,v,[(tunnel()[0]+14,tunnel()[1]-14)]) if d>c]
            elif v>u: out.append((t,u,v))
    for u,v in W.inside(*x):                                                 # 2本の線の間も砕石
        u,v=max(u,s-LOOP[1]+14),min(v,s+LOOP[1]-14); v>u and michi.band(M,"道床" if L>=3 else "砕石",W,u,v,-1.0,1.0,.04,None,6)
    for t,a,b in out:
        gap=spans() if t is city.rail() else []
        for u,v in clear(a,b,gap):
            if L>=3: kidou.sweep(M,t,u,v,kidou.TOKO,lambda i:"道床"); continue
            michi.band(M,"砕石",t,u,v,-1.47,1.47,.05,None,8)
            for s in(-1,1): skirt(M,t,u,v,s)
        if L>=3:                                                             # 近くは、レールの断面、枕木、石の粒まで（kidou.py）
            kidou.rails(M,t,a,b); no=[k[0] for k in tracks()].index(t); kidou.ties(M,t,a,b,no,t is not W,gap+[(q-w-.6,q+w+.6) for q,k,_,w,_ in kiri() if k=="踏切" and t is W]+[tunnel()]); continue
        for c in(-GA,GA): michi.band(M,"レール",t,a,b,c-.031,c+.031,.1735,None,8)
        if L>=2:
            n=max(1,round((b-a)/1.24))
            for i in range(n): P=michi.Way(M,t,a+(b-a)*(i+.5)/n,0); P.box("枕木",-.11,.11,-1.0,1.0,.02,.095)
def skirt(M,t,a,b,s):
    """砕石のすそ"""
    K=michi.stops(t,a,b,8)
    for u,v in zip(K,K[1:]): A,B,C,D=t.at(u,s*1.47),t.at(v,s*1.47),t.at(v,s*1.95),t.at(u,s*1.95); g,h=t.h(u),t.h(v); q=[(*A,g+.05),(*B,h+.05),(*C,h-.12),(*D,g-.12)]; M.quad("砕石",q if s>0 else q[::-1])
def girder(M,a,b,L,deep=.55,up=.75,W=2.0):
    """下を通る道をまたぐ、鉄の桁。線路は床の上。a〜b は道のり"""
    P=On(M,(a+b)/2); h=(b-a)/2; m="屋根_青"; n=max(2,round((b-a)/2))
    for s in(-1,1):
        P.box("鉄橋",-h,h,*sorted((s*W,s*(W+.05))),-deep,up,bottom=True); [P.box("鉄橋",-h,h,*sorted((s*(W-.14),s*(W+.19))),z-.03,z+.03,bottom=True) for z in(-deep,up)]
        if L>=2: [P.box("鉄橋",-h+2*h*i/n-.02,-h+2*h*i/n+.02,*sorted((s*(W+.05),s*(W+.17))),-deep,up) for i in range(n+1)]
    P.box("鉄橋",-h,h,-W,W,-deep+.05,-.02,bottom=True)
    for e in(-1,1): P.box("護岸",*sorted((e*h,e*(h+.5))),-W-.5,W+.5,-deep-.35,-.02,bottom=True)
def truss(M,a,b,L,H=5.6,W=2.6):
    """川のまん中の、三角に組んだ鉄橋。列車は中を通る"""
    P=On(M,(a+b)/2); h=(b-a)/2; n=max(4,2*round((b-a)/2/6.4)); X=[-h+2*h*i/n for i in range(n+1)]; g=lambda A,B,t=.13:michi.bar(P,"鉄橋",A,B,t,4)
    for s in(-1,1):
        P.box("鉄橋",-h,h,*sorted((s*(W-.16),s*(W+.16))),-.75,-.3,bottom=True); g((X[1],s*W,H),(X[-2],s*W,H),.2)
        for i in range(n): up=i%2==0; g((X[i],s*W,-.5 if up else H),(X[i+1],s*W,H if up else -.5),.16)
        for i in range(1,n): g((X[i],s*W,-.5),(X[i],s*W,H),.09)
    for i in range(1,n): g((X[i],-W,H),(X[i],W,H),.1); (g((X[i],-W,H),(X[i+1],W,H),.05),g((X[i],W,H),(X[i+1],-W,H),.05)) if i<n-1 else 0
    for x in X: P.box("鉄橋",x-.14,x+.14,-W,W,-.8,-.4,bottom=True)
    for y in(-.9,.9): P.box("鉄橋",-h,h,y-.12,y+.12,-.45,-.03,bottom=True)
def river(M,L):
    """川の鉄橋。まん中がトラス、両がわは低い桁"""
    W=city.rail(); V=city.river(); a,b=kawa_(); m=min((V.near(*W.at(a+i))[2],a+i) for i in range(int(b-a)))[1]; c,d=m-32,m+32; truss(M,c,d,L); E=[]
    for u,v in((a,c),(d,b)): n=max(1,round((v-u)/16)); [girder(M,u+(v-u)*i/n+.1,u+(v-u)*(i+1)/n-.1,L,.8,.3) for i in range(n)]; E+=[u+(v-u)*i/n for i in range(n+1)]
    for q in sorted(set(round(e,2) for e in E)):
        P=On(M,q); g=min(city.ground(*W.at(q)),V.h(V.near(*W.at(q))[0]))-W.h(q); big=q in(round(c,2),round(d,2)); t=1.1 if big else .8
        if q in(round(a,2),round(b,2)): P.box("護岸",-.7,.7,-3.2,3.2,min(g,-1)-1,-.02); continue
        P.box("煉瓦壁",-t,t,-3.0 if big else -2.2,3.0 if big else 2.2,g-1.5,-1.5); P.box("護岸",-t-.2,t+.2,-3.3 if big else -2.5,3.3 if big else 2.5,-1.5,-.86,bottom=True)
def portal(M,q,s,L):
    """トンネルの口。煉瓦の馬蹄形。s は外の向き"""
    P=On(M,q); b,h,r=2.35,2.7,2.35; W,T=6.6,7.4; n=14; A=[(-b,-.3),(-b,h)]+[(-r*math.cos(math.pi*i/n),h+r*math.sin(math.pi*i/n)) for i in range(1,n)]+[(b,h),(b,-.3)]; f=lambda y,z,x=0:(s*x,y,z); face=lambda m,p:(P.poly(m,p),P.poly(m,p[::-1]))
    face("煉瓦壁",[f(-W,-.3),f(-b,-.3),f(-b,T),f(-W,T)]); face("煉瓦壁",[f(b,-.3),f(W,-.3),f(W,T),f(b,T)])
    for (y0,z0),(y1,z1) in zip(A[1:-1],A[2:-1]): face("煉瓦壁",[f(y0,z0),f(y1,z1),f(y1,T),f(y0,T)])
    for (y0,z0),(y1,z1) in zip(A,A[1:]):                                       # 口のふちの石と、中の壁
        c,d=(y0,z0),(y1,z1); o=lambda y,z:(y*(1+.5/r) if z<=h else y*(1+.5/r),z if z<=h else h+(z-h)*(1+.5/r)); e,g=o(*c),o(*d); face("側溝",[f(*c,.12),f(*d,.12),f(*g,.12),f(*e,.12)]); face("側溝",[f(*c,0),f(*d,0),f(*d,.12),f(*c,.12)]); face("煤",[f(*c,0),f(*d,0),f(*d,-14),f(*c,-14)])
    P.poly("煤",[f(-b-.1,-.03,.1),f(b+.1,-.03,.1),f(b+.1,-.03,-14),f(-b-.1,-.03,-14)][::s])                       # 中の床。壁と土のすき間から空が見えないように
    face("煤",[f(y,z,-14) for y,z in A]); P.box("側溝",*sorted((s*-.5,s*.3)),-W-.2,W+.2,T,T+.45,bottom=True); P.box("側溝",*sorted((s*-.3,s*.18)),-W,W,T-1.0,T-.8,bottom=True); P.box("芝",*sorted((s*-7,s*-.3)),-W,W,T-2.5,T-.15)
    W_=city.rail(); g=lambda t,y:max(T-.2,city.ground(*W_.at(q-s*t,y))-W_.h(q-s*t))                                                                      # 口の上の土
    for t in range(0,9,2): u=t+2; [face("草地",[f(y0,g(t,y0),-t-.3),f(y1,g(t,y1),-t-.3),f(y1,g(u,y1),-u-.3),f(y0,g(u,y0),-u-.3)]) for y0,y1 in((-2.7,0),(0,2.7))]
    P.poly("側溝",[f(-.9,6.25,.14),f(.9,6.25,.14),f(.9,6.25+.55,.14),f(-.9,6.25+.55,.14)][::s])
    for e in(-1,1): face("煉瓦壁",[f(e*W,-.3),f(e*(W+2.6),-.3,4.6),f(e*(W+2.6),1.2,4.6),f(e*W,T)])      # 土をおさえる袖の壁
def platform(M,q,L):
    """向かい合う2つのホーム、屋根、渡る橋、駅舎"""
    import omote
    W=city.rail(); a,b,h,l=HOME; P=On(M,q)
    for s in(-1,1):
        for u,v in zip(range(-l,l,4),range(-l+4,l+1,4)):
            P.box("側溝",u,v,*sorted((s*a,s*(a+.75))),-.1,h,bottom=False); P.box("歩道",u,v,*sorted((s*(a+.75),s*b)),-.1,h-.002)
            for k0,k1,m in((.0,.10,"看板_白"),(.82,1.12,"黄")): y=sorted((s*(a+k0),s*(a+k1))); P.poly(m,[(u,y[0],h+.004),(v,y[0],h+.004),(v,y[1],h+.004),(u,y[1],h+.004)])
        for e in(-1,1): P.poly("歩道",[(e*l,s*a,h),(e*l,s*b,h),(e*(l+8),s*b,.02),(e*(l+8),s*a,.02)][::e*s]); [P.poly("側溝",[(e*l,s*y,-.1),(e*(l+8),s*y,-.1),(e*(l+8),s*y,.02),(e*l,s*y,h)][::g]) for y in(a,b) for g in(1,-1)]                                   # 端の坂
        if L<2: continue
        for u,v in zip(range(-24,24,4),range(-20,25,4)): P.box("屋根_灰",u,v,*sorted((s*(a+.05),s*(b+.1))),4.3,4.42,bottom=True); P.box("鉄_灰",u,v,*sorted((s*(a+.05),s*(a+.13))),4.05,4.42,bottom=True)
        for x in range(-24,25,8): y=s*(a+b)/2; michi.drum(P,"壁_薄緑",x,y,.09,.09,h,4.3,8); [michi.bar(P,"壁_薄緑",(x,y,3.6),(x,y+g*1.3,4.28),.05,4) for g in(-1,1)]
        if L<3: continue
        for x in(-20,-12,-4,12,20): P.box("木",x+1.2,x+3.2,*sorted((s*(b-.9),s*(b-.45))),h+.38,h+.44,bottom=True); P.box("木",x+1.2,x+3.2,*sorted((s*(b-.47),s*(b-.42))),h+.5,h+.85,bottom=True); [P.box("鉄",x+u,x+u+.05,*sorted((s*(b-.85),s*(b-.5))),h,h+.4) for u in(1.4,2.95)]
        for x in(-34,-2,34): y=s*(b-.25); P.box("看板_白",x-1.1,x+1.1,y-.04,y+.04,h+1.05,h+1.85,bottom=True); [P.box("鉄_灰",x+u-.035,x+u+.035,y-.035,y+.035,h,h+1.9) for u in(-1.1,1.1)]; Q=On(M,q+x,s*(b-.25)); omote.text(Flip(Q,-s),"鉄","ナシノ",.62,h+1.72,.36,.045); P.box("変圧器",x-1.1,x+1.1,*sorted((y+s*.04,y+s*.05)),h+1.05,h+1.85,bottom=True); [P.box("変圧器",x-1.1,x+1.1,*sorted((y+s*.05,y+s*.085)),h+z,h+z+.045,bottom=True) for z in(1.05,1.42,1.805)]; y_=-s*.046; P.poly("看板_緑",[(x-1.05,y+y_,h+1.12),(x+1.05,y+y_,h+1.12),(x+1.05,y+y_,h+1.2),(x-1.05,y+y_,h+1.2)][::s])
        for u,v in clear(-l,l,[(-7,7)] if s==SOUTH() else []):                                                                              # 裏の柵
            X=along(u,v,2.0); y=s*(b-.06); [P.box("柵",x-.03,x+.03,y-.03,y+.03,h,h+1.1) for x in X]; [michi.bar(P,"柵",(c,y,h+z),(d,y,h+z),.02,5) for c,d in zip(X,X[1:]) for z in(.35,.7,1.08)]
    x0=30; S=[(s*(a+.9),s*(b-.35)) for s in(-1,1)]; z1=h+5.3                                                                                  # 渡る橋と、両がわの階段
    P.box("壁_薄緑",x0-1.0,x0+1.0,-b+.3,b-.3,z1-.35,z1,bottom=True); P.box("屋根_灰",x0-1.2,x0+1.2,-b,b,z1+2.35,z1+2.45,bottom=True)
    for e in(-1,1): P.box("壁_薄緑",*sorted((x0+e*.95,x0+e*1.02)),-b+.3,b-.3,z1,z1+1.1,bottom=True); [michi.bar(P,"壁_薄緑",(x0+e*.98,y,z1),(x0+e*.98,y,z1+2.4),.04,4) for y in(-6.3,-3.2,0,3.2,6.3)]
    for u,v in S:
        c,d=sorted((u,v)); n=32
        for i in range(n): x=x0-1.0-.29*(i+1); z=z1-(z1-h)*(i+1)/n; P.box("側溝",x,x+.30,c,d,z-.16,z,bottom=True)
        for y in(c,d): f=lambda x,z:(x,y,z); x1=x0-1.0-.29*n; m="壁_薄緑"; Q=[f(x0-1,z1-.35),f(x1,h-.1),f(x1,h+1.0),f(x0-1,z1+1.05)]; P.poly(m,Q); P.poly(m,Q[::-1])
        for x in(x0-.9,x0+.9,x0-5.4): [michi.drum(P,"壁_薄緑",x,y,.1,.1,h,z1-.35 if x>x0-2 else h+2.6,8) for y in(c+.1,d-.1)]
        for i in range(4): x=x0-1.2-2.35*i; z=z1-(z1-h)*(2.35*i+.2)/(.29*n); [michi.bar(P,"壁_薄緑",(x,y,z),(x,y,z+2.35),.035,4) for y in(c,d)]
        P.poly("屋根_灰",[(x0-1.2,c-.15,z1+2.4),(x0-1.2,d+.15,z1+2.4),(x0-9.6,d+.15,h+2.55),(x0-9.6,c-.15,h+2.55)]); P.poly("屋根_灰",[(x0-1.2,c-.15,z1+2.38),(x0-1.2,d+.15,z1+2.38),(x0-9.6,d+.15,h+2.53),(x0-9.6,c-.15,h+2.53)][::-1])
    s=SOUTH(); T="TOWN_駅舎"                                                                                                                 # 駅舎。dotsくんの形
    Q=On(M,q,s*(b+2.1)); turn=0 if s>0 else math.pi
    if parts.has(T): parts.on(Q,T,0,0,turn=turn); E=Flip(Q,s); E.box("側溝",-1.035,1.035,-2.12,-1.975,1.03,1.1015,bottom=True)              # 駅舎の7段とホームのすき間（10cm）をふさぐ敷板
    else: E=Flip(Q,s); E.box("基礎",-5.4,5.4,-2,2,0,.4); E.box("壁_白",-5.3,5.3,-2,2,.4,3.2); kit.hip(E,"屋根_茶",-5.3,5.3,-2,2,3.2,1.3,.6); E.front("玄関戸",-1.2,1.2,.1,2.4,2.02)
    y0,y1=sorted((s*b,s*(b+11))); P.box("歩道",-28,28,*sorted((s*(b+.05),s*(b+11.4))),-.1,.035); [michi.drum(P,"側溝",x,s*(b+10.6),.09,.09,0,.8,8) for x in range(-26,27,3) if abs(x)>3]; [michi.bike(P,x+.6*i,s*(b+1.4),1.57,R("駅の自転車",i,x)) for x in(-24,10) for i in range(16)] if L>=3 else 0                                                                         # 駅舎の前の敷石
    if L>=2: kaidan(Flip(On(M,q),s),b)
    if L>=3:                                                                                                                                  # 自転車の列のはしにスクーター。駅舎のわきに公衆電話（dotsくんの形）。戸は広場の側で、前は柱まで7m以上あいている
        [michi.scooter(P,x,s*(b+1.75),0 if s>0 else math.pi,f"駅{x}",.035) for x in(-13.4,-11.6,20.9)]
        if parts.has("TOWN_公衆電話ボックス"): parts.on(On(M,q-8.2,s*(b+1.5)),"TOWN_公衆電話ボックス",0,0,.035,turn=turn)
def kaidan(E,b):
    """駅舎の前の敷石（.035）から、一段高い駅前広場の歩道（.95）へ上がる、広い段とスロープ。スロープは12分の1より少しゆるい"""
    y=b+11.42; lo,hi=.035,.95; n=6; k=(hi-lo)/n; t=.33; o=E.o; Y=lambda x:19.25+(x*o+32)*.0738      # Y は、広場の敷地のふち。x*o が線路の向きの位置
    E.box("歩道",*sorted((-9.2*o,23*o)),y-.3,y+.05,-.12,lo)
    for i in range(n): u=y+t*i; v=u+t if i<n-1 else y+t*(n-1)+.4; E.box("側溝",-9,9,u,v,lo-.1,lo+k*(i+1),"歩道"); E.poly("看板_白",[(-9,u+.02,lo+k*(i+1)+.002),(9,u+.02,lo+k*(i+1)+.002),(9,u+.055,lo+k*(i+1)+.002),(-9,u+.055,lo+k*(i+1)+.002)])
    c=y+t*(n-1)+.35; D=lambda m,q:(E.poly(m,q),E.poly(m,q[::-1])); f=lambda m,a,d,z: D(m,[(a,c,z),(d,c,z),(d,Y(d)+.12,z),(a,Y(a)+.12,z)]); f("歩道",-9,9,hi); [E.poly("側溝",[(x,c,-.1),(x,Y(x)+.1,-.1),(x,Y(x)+.1,hi),(x,c,hi)][::g]) for x in(-9,9) for g in(1,-1)]; E.box("黄",-8.6,8.6,c+.05,c+.35,hi-.02,hi+.004)
    x0,x1,x2=(v*o for v in(10.2,21.4,23.0)); y1=y+1.6                                                             # スロープと、上の踊り場
    D("歩道",[(x0,y,lo+.002),(x1,y,hi),(x1,y1,hi),(x0,y1,lo+.002)]); D("歩道",[(x1,y,hi),(x2,y,hi),(x2,Y(x2)+.12,hi),(x1,Y(x1)+.12,hi)])
    for v,g in((y,1),(y1,-1)): E.poly("側溝",[(x0,v,-.1),(x1,v,-.1),(x1,v,hi),(x0,v,lo)][::g]); E.poly("側溝",[(x0,v,-.1),(x1,v,-.1),(x1,v,hi),(x0,v,lo)][::-g])
    [E.poly("側溝",q[::g]) for q in([(x1,y,-.1),(x2,y,-.1),(x2,y,hi),(x1,y,hi)],[(x2,y,-.1),(x2,Y(x2)+.1,-.1),(x2,Y(x2)+.1,hi),(x2,y,hi)],[(x1,y1,-.1),(x1,Y(x1)+.1,-.1),(x1,Y(x1)+.1,hi),(x1,y1,hi)]) for g in(1,-1)]
    def rail(P): [michi.bar(E,"車_銀",(p[0],p[1],p[2]+z),(q[0],q[1],q[2]+z),.02,6) for p,q in zip(P,P[1:]) for z in(.65,.85)]; [michi.bar(E,"車_銀",(p[0]+(q[0]-p[0])*i/m,p[1]+(q[1]-p[1])*i/m,p[2]+(q[2]-p[2])*i/m),(p[0]+(q[0]-p[0])*i/m,p[1]+(q[1]-p[1])*i/m,p[2]+(q[2]-p[2])*i/m+.85),.02,6) for p,q in zip(P,P[1:]) for m in(max(1,round(math.dist(p,q)/1.5)),) for i in range(m+1)]
    rail([(x0,y+.08,lo),(x1,y+.08,hi),(x2-.08*o,y+.08,hi),(x2-.08*o,Y(x2),hi)]); rail([(x0,y1-.08,lo),(x1+.08*o,y1-.08,hi),(x1+.08*o,Y(x1),hi)]); [rail([(x,y+.05,lo),(x,c,hi)]+([(x,Y(x),hi)] if abs(x)>8 else [])) for x in(-8.9,0,8.9)]
def forecourt(x,y):
    """駅舎の前の敷石の上か。ここには草を生やさない"""
    W=city.rail(); q=W.near(x,y)[0]; t=q-eki()
    if abs(t)<59 and abs(W.near(x,y)[1])<7: return True                        # ホームの上
    if abs(t)>28.2: return False
    c=W.at(q,0); u=W.at(q,1); d=((x-c[0])*(u[0]-c[0])+(y-c[1])*(u[1]-c[1]))*SOUTH(); return HOME[1]-.3<d<HOME[1]+11.6
@functools.lru_cache(None)
def SOUTH(): W=city.rail(); q=eki(); return 1 if W.at(q,5)[1]>W.at(q,-5)[1] else -1
class Flip(kit.Put):
    """Q の上で、+y が Q の o の向き（s=-1 なら裏返さずに半回転）"""
    def __init__(s,Q,o): s.M,s.Q,s.o=Q.M,Q,o; s.x,s.y,s.z=Q.x,Q.y,Q.z; s.c,s.s=Q.c*o,Q.s*o
    def p(s,x,y,z): return s.Q.p(x*s.o,y*s.o,z)
def side(M,x,L):
    """このますの線路ぎわ全部。x はますの四角 (x0,x1,y0,y1)"""
    W=city.rail(); I=W.inside(*x); on=lambda q:any(a<=q<b for a,b in I); q0=eki(); T=tunnel(); bed(M,L,x)
    for q,t,r,w,k in kiri():
        if not on(q): continue
        if t=="踏切": cross(M,q,r,w,k,L)
        elif t=="下": a,b=w+abs(k)*2.2+.7,0; girder(M,q-a,q+a,L)
    import kasen,rosen; kasen.side(M,x,L); rosen.side(M,x,L)                                          # 上の電気の線
    a,b=kawa_(); on((a+b)/2) and river(M,L); [portal(M,q,s,L) for q,s in((T[0],-1),(T[1],1)) if on(q)]; on(q0) and platform(M,q0,L)
    if L<3: return
    X=[(q-w-1.1,q+w+1.1) for q,t,r,w,k in kiri() if t=="踏切"]+spans()+[(T[0]-3,T[1]+3)]; loop=(q0-104,q0+104)
    for a,b in [c for i in I for c in clear(*i,X)]:
        for s in(-1,1):
            r=R("柵",round(a),s)
            for a_,b_ in clear(a,b,[loop]):
                c=a_
                while c<b_-.5: d=min(b_,c+r.uniform(22,60)); d=b_ if b_-d<8 else d; fence(M,c,d,s,r); c=d          # 柵は所どころで種類が変わる
            q=a
            while q<b:                                                       # 草は柵の足もとに多く、線路の近くは少ない
                q+=r.uniform(.10,.36) if math.sin(q*.21+s)+math.sin(q*.083)>-.6 else r.uniform(.5,1.6); wide=abs(q-q0)<92; y=s*(FENCE+r.gauss(0,.22) if r.random()<.6 and not wide else r.uniform(4.0,8.6) if wide and abs(q-q0)>60 else r.uniform(2.0,FENCE))
                if not(abs(q-q0)<61): tuft(On(M,min(b-.1,q),y,soil=True),0,0,r)
        for c,d in clear(a,b,[loop]):
            import kusa
            for s in(-1,1):                                                  # 砕石のすそから、草の上へこぼれた小石
                r=R("こぼれた石",round(c),s); q=c+r.random()
                while q<d: kusa.put(On(M,q,s*r.uniform(1.92,2.2),soil=True),"小石",0,0,r,.004,r.uniform(.9,1.5)); q+=r.uniform(.4,1.3)
            s=1; michi.band(M,"側溝",W,c,d,2.35,2.67,.075,None,8); [michi.band(M,"側溝",W,c,d,o,0,-.03,.075,8) for o in(2.35,2.67)]; [On(M,q,2.51).box("側溝",-.03,.03,-.16,.16,-.03,.074) for q in(c+.03,d-.03)]      # ケーブルを通す溝のふた
            q=math.ceil(c/.9)*.9
            while q<d-.05: P=On(M,q,2.51); P.poly("鉄",[(-.007,-.16,.0765),(.007,-.16,.0765),(.007,.16,.0765),(-.007,.16,.0765)]); q+=.9
        q=math.ceil(a/100)*100
        while q<b: P=On(M,q,-2.3 if abs(q-q0)>LOOP[1]+2 else 0 if abs(q-q0)<52 else -4.3); P.box("看板_白",-.06,.06,-.06,.06,0,.8); q+=100      # 距離の杭
