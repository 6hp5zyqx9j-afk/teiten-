"""根岸保育園。アパートの向こう側（線路のすぐ先）にある、中まで歩ける平屋の保育園。平成30年の建物
   左から もも組、さくら組、玄関の間、職員室と手洗い、ゆうぎ室。裏は通しの廊下。表は縁側と、細長い園庭
   原点は建物の真ん中、+y が道と園庭の側。床: 土間 .16、部屋と廊下 .32、縁側 .30"""
import math,random
import kit,ie,omote,share
from michi import bar,drum
from yuya import wall,sash
F0,F1=.16,.32; X0,X1,Y0,Y1=-16.,15.,-3.3,3.3; YC=-1.95; H=3.15; ZC=2.86; T=.06    # 外の壁、廊下の境、壁の高さ、天井
XA,XB,XC,XD=-9.1,-2.2,2.4,5.6                                             # もも｜さくら｜玄関｜職員室と手洗い｜ゆうぎ室
IRO=("看板_赤","看板_黄","看板_青","看板_緑","橙","布_桃")
DOOR=(-1.0,1.0,F0,2.3)
SOTO=[(-15.2,-9.95,F1,2.42),(-8.25,-3.05,F1,2.42),(3.05,4.95,1.15,2.3),(6.5,14.1,F1,2.42)]      # 園庭に向いた硝子。2つめは戸が1枚あいている
OPEN=(-4.33,-3.10)                                                         # さくら組から縁側へ出られる所
URA=[(x,x+1.7,1.25,2.2) for x in(-15.0,-12.2,-9.4,-6.6,-3.8,-1.0,1.8)]+[(6.7,9.0,1.6,2.4),(11.0,13.3,1.6,2.4)]
def sd(a,b): return sorted((a,b))
def marui(P,m,x,y,z,r,o=1,n=16): P.poly(m,[(x+r*math.cos(math.tau*i/n),y,z+r*math.sin(math.tau*i/n)) for i in range(n)][::-o])
# ---- 使い回す家具
def isu(m):
    def f(P): P.box(m,-.14,.14,-.14,.14,.25,.275,bottom=True); P.box(m,-.14,.14,-.15,-.13,.38,.52,bottom=True); [bar(P,"木",(a*.12,b*.12,0),(a*.12,b*.12-(.02 if b<0 else 0),.25 if b>0 else .52),.012,4) for a in(-1,1) for b in(-1,1)]
    return f
def tsukue(P): P.box("木",-.6,.6,-.3,.3,.45,.48,bottom=True); P.box("戸袋",-.57,.57,-.27,.27,.41,.45,bottom=True); [bar(P,"木",(a*.53,b*.23,0),(a*.53,b*.23,.42),.02,6) for a in(-1,1) for b in(-1,1)]
def bed(P):
    """さくのある赤ちゃんの寝台"""
    P.box("布_白",-.58,.58,-.33,.33,.45,.55,bottom=True); P.box("布_桃",-.2,.56,-.31,.31,.55,.60); P.box("布_白",-.54,-.3,-.2,.2,.55,.61)
    for y in(-.36,.36): [bar(P,"木",(-.62,y,z),(.62,y,z),.016,4) for z in(.38,.95)]; [bar(P,"木",(-.62+1.24*i/11,y,.38),(-.62+1.24*i/11,y,.95),.007,4) for i in range(12)]
    for x in(-.62,.62): [bar(P,"木",(x,-.36,z),(x,.36,z),.016,4) for z in(.38,.95)]; [bar(P,"木",(x,-.36+.72*i/6,.38),(x,-.36+.72*i/6,.95),.007,4) for i in range(7)]; [bar(P,"木",(x,y,0),(x,y,.97),.022,5) for y in(-.36,.36)]
def piano(P):
    P.box("車_黒",-.74,.74,-.3,.02,0,1.2); P.box("車_黒",-.74,.74,.02,.3,.6,.72,bottom=True); P.box("布_白",-.64,.64,.12,.28,.72,.735); [P.box("車_黒",-.6+.0495*i-.008,-.6+.0495*i+.008,.12,.21,.735,.748) for i in range(25) if i%7 not in(2,6)]; [P.box("車_黒",s*.7-.03,s*.7+.03,.22,.28,0,.6) for s in(-1,1)]; P.box("布_白",-.2,.2,.0,.03,.98,1.18); P.box("車_黒",-.36,.36,.55,.88,.42,.5,bottom=True); [bar(P,"車_黒",(a*.3,b,0),(a*.3,b,.42),.02,5) for a in(-1,1) for b in(.6,.83)]
def tobibako(P):
    for i in range(4): k=.02*i; P.box("木",-.5+k,.5-k,-.3+k*1.5,.3-k*1.5,.17*i,.17*i+.16)
    P.box("布_白",-.43,.43,-.2,.2,.67,.75)
def sanrin(m):
    def f(P):
        for x,y,r in((0,.34,.15),(-.17,-.2,.1),(.17,-.2,.1)): [P.poly("タイヤ",[(x+o,y+r*math.cos(math.tau*i/12),r+r*math.sin(math.tau*i/12)) for i in range(12)][::k]) for o,k in((.02,1),(-.02,-1))]; [P.poly("タイヤ",[(x-.02,y+r*math.cos(math.tau*i/12),r+r*math.sin(math.tau*i/12)),(x+.02,y+r*math.cos(math.tau*i/12),r+r*math.sin(math.tau*i/12)),(x+.02,y+r*math.cos(math.tau*(i+1)/12),r+r*math.sin(math.tau*(i+1)/12)),(x-.02,y+r*math.cos(math.tau*(i+1)/12),r+r*math.sin(math.tau*(i+1)/12))]) for i in range(12)]
        bar(P,m,(0,-.2,.16),(0,.22,.34),.02,6); bar(P,m,(0,.34,.15),(0,.26,.55),.016,6); bar(P,"車_銀",(-.18,.22,.56),(.18,.22,.56),.012,5); bar(P,"車_銀",(-.17,-.2,.1),(.17,-.2,.1),.012,5); P.box("鉄",-.09,.09,-.14,.06,.30,.34,bottom=True)
    return f
def benki(P): drum(P,"看板_白",0,0,.11,.14,0,.24,12); drum(P,"看板_白",0,.02,.17,.17,.24,.27,14); drum(P,"鉄_灰",0,.02,.10,.10,.271,.272,12); P.box("看板_白",-.17,.17,-.27,-.14,.1,.55)
def kutsu(m): return lambda P: [(P.box(m,s*.045-.032,s*.045+.032,-.08,.08,0,.035),P.box(m,s*.045-.03,s*.045+.03,-.08,-.02,.035,.06)) for s in(-1,1)]
def kaban(m):
    """かべの釘にかけた、かばんと帽子"""
    def f(P): P.box(m,-.12,.12,.01,.1,-.42,-.16,bottom=True); P.box("看板_白",-.05,.05,.1,.104,-.30,-.24,bottom=True); bar(P,m,(-.08,.03,-.17),(0,.03,0),.008,4); bar(P,m,(.08,.03,-.17),(0,.03,0),.008,4); drum(P,"布_黄",0,.13,.115,.07,-.12,-.04,12); bar(P,"車_銀",(0,0,.0),(0,.06,.01),.006,4)
    return f
def e_(P,ax,at,u,z,k,r,o):
    """子どもの絵。家と太陽、花、顔のどれか。ax は壁の向き、o は表の向き"""
    f=(lambda a,b,d:(u+a*k,at+o*(.004+d),z+b*k)) if ax=="y" else (lambda a,b,d:(at+o*(.004+d),u+a*k,z+b*k)); g=lambda m,L,d: P.poly(m,[f(a,b,d) for a,b in L][::(-o if ax=="y" else o)]); C=lambda x,y,q,n=10:[(x+q*math.cos(math.tau*i/n),y+q*math.sin(math.tau*i/n)) for i in range(n)]
    g("看板_白",[(-.5,-.36),(.5,-.36),(.5,.36),(-.5,.36)],0); t=r.randrange(4); c=r.sample(IRO,3)
    if t==0: g("葉_明",[(-.5,-.36),(.5,-.36),(.5,-.24),(-.5,-.24)],.001); g(c[0],[(-.3,-.24),(.05,-.24),(.05,.02),(-.3,.02)],.002); g(c[1],[(-.36,.02),(.11,.02),(-.12,.2)],.003); g("看板_赤",C(.32,.2,.09),.002); g("鼻_茶",[(-.17,-.24),(-.07,-.24),(-.07,-.08),(-.17,-.08)],.003)
    elif t==1: g("壁_クリーム",C(0,0,.25,14),.001); g("鉄",C(-.09,.04,.028,8),.002); g("鉄",C(.09,.04,.028,8),.002); g("看板_赤",[(-.1,-.09),(-.04,-.14),(.04,-.14),(.1,-.09),(.04,-.115),(-.04,-.115)],.002); g("鼻_茶",[(-.25,.05),(-.2,.24),(0,.3),(.2,.24),(.25,.05),(.12,.16),(-.12,.16)],.002)
    elif t==2:
        for i in range(3): x=-.28+.28*i; g("葉",[(x-.012,-.3),(x+.012,-.3),(x+.012,0),(x-.012,0)],.001); [g(c[i],C(x+.075*math.cos(a),.06+.075*math.sin(a),.05,7),.002) for a in[math.tau*j/5 for j in range(5)]]; g("看板_黄",C(x,.06,.04,8),.003)
    else: g("空_下",[(-.5,-.36),(.5,-.36),(.5,.36),(-.5,.36)],.001); g(c[0],[(-.36,-.18),(.32,-.18),(.32,.0),(.16,.02),(.08,.16),(-.2,.16),(-.26,.02),(-.36,.0)],.002); g("看板_白",[(-.18,.02),(.06,.02),(.04,.12),(-.17,.12)],.003); [g("鉄",C(x,-.19,.07,9),.003) for x in(-.2,.17)]
def kazari(P,x0,x1,y,z,r):
    """折り紙の輪かざりと三角の旗"""
    n=max(3,round((x1-x0)/.32))
    for i in range(n):
        s=lambda t:z-.22*math.sin(math.pi*t); a,b=i/n,(i+.8)/n; p,q=x0+(x1-x0)*a,x0+(x1-x0)*b; T=[(p,y,s(a)),(q,y,s(b)),((p+q)/2,y,s((a+b)/2)-.22)]; m=IRO[i%6]; P.poly(m,T); P.poly(m,T[::-1])
def tana(P,x0,x1,y,o,r,z=F1,rows=2):
    """腰の高さの棚。色の箱とおもちゃが入る。y の壁から o の向きへ .36"""
    a,b=sd(y,y+o*.36); h=.05+.34*rows; P.box("木",x0,x1,a,b,z,z+.05); P.box("木",x0,x1,a,b,z+h,z+h+.035,bottom=True); P.front("戸袋",x0,x1,z+.05,z+h,y+o*.012,o); n=max(1,round((x1-x0)/.45)); s=(x1-x0)/n
    [P.box("木",x0+s*i-.012 if i else x0,x0+s*i+.012 if i<n else x1,a,b,z+.05,z+h) for i in range(n+1)]; [P.box("木",x0,x1,a,b,z+.05+.34*j-.012,z+.05+.34*j+.012,bottom=True) for j in range(1,rows)]
    for i in range(n):
        for j in range(rows):
            q=r.random(); u=x0+s*i+.04; v=u+s-.08; w=z+.063+.34*j; f0,f1=sd(y+o*.05,y+o*.33)
            if q<.55: P.box(r.choice(IRO),u,v,f0,f1,w,w+.2)
            elif q<.85:
                t=u
                while t<v-.04: k=r.uniform(.015,.035); P.box(r.choice(IRO+("看板_白","布_白")),t,t+k,f0+.04,f1-.02,w,w+r.uniform(.19,.27)); t+=k+.002
def tokei(P,x,y,z,o):
    marui(P,"看板_黄",x,y+o*.02,z,.19,o,20); marui(P,"看板_白",x,y+o*.025,z,.165,o,20)
    for l,a,w in((.09,2.3,.012),(.14,.9,.008)): c,s=math.cos(a),math.sin(a); q=[(x+p*c-k*s,y+o*.03,z+p*s+k*c) for p,k in((-.02,-w),(l,-w),(l,w),(-.02,w))]; P.poly("鉄",q); P.poly("鉄",q[::-1])
def koshi(P,ax,at,a,b,holes,o,m="戸袋",z=F1,h=.82):
    """腰の板。穴と扉はよける。o は部屋の向き"""
    U=sorted({a,b,*(v for q in holes for v in q[:2] if a<v<b)}); t=T+.006
    for u,v in zip(U,U[1:]):
        c=(u+v)/2; e=min([z+h]+[q[2] for q in holes if q[0]<c<q[1]])
        if e<z+.05: continue
        k=sd(at+o*T,at+o*t); r_=((u,v,*k) if ax=="y" else (*k,u,v)); P.box(m,*r_,z,e); P.box("木",*((u,v,*sd(at+o*T,at+o*(t+.012))) if ax=="y" else (*sd(at+o*T,at+o*(t+.012)),u,v)),e,e+.035,bottom=True)
# ---- 外
def sode(P,L):
    """縁側と、その屋根、柱、ふみ段"""
    y1=Y1+1.35; [P.box("木",a,b,Y1+.03,y1,.20,.30,bottom=True) for a,b in((X0,-1.75),(1.75,X1))]; P.box("屋根_灰",X0-.3,X1+.3,Y1-.02,y1+.35,2.72,2.80,bottom=True); P.box("鼻_白",X0-.3,X1+.3,y1+.35,y1+.38,2.66,2.84,bottom=True)
    [P.box("基礎",a+.1,b-.1,Y1+.03,y1-.12,0,.2) for a,b in((X0,-1.75),(1.75,X1))]; xs=[X0+.15,-12.6,-9.1,-5.6,-1.9,1.9,5.6,8.7,11.8,X1-.15]; [P.box("木",x-.055,x+.055,y1-.16,y1-.05,.0,2.72) for x in xs]
    if L>2: [P.box("鼻_茶",a,b,Y1+.03+.105*i-.003,Y1+.03+.105*i+.003,.30,.302) for a,b in((X0,-1.75),(1.75,X1)) for i in range(1,13)]
    [P.box("側溝",a,b,y1,y1+.34,-.05,.15) for a,b in((-5.0,-2.6),(9.0,11.6),(-13.8,-11.4))]
def outer(P,L,r):
    O="壁_クリーム"; I="布_白"; P.box("基礎",X0-.03,X1+.03,Y0-.03,Y1+.03,-.25,F0-.02)
    wall(P,"y",Y1,X0,X1,0,H,[DOOR]+SOTO,O,I,T); wall(P,"y",Y0,X0,X1,0,H,URA,I,O,T); yk=[(-1.6,1.2,1.15,2.3)]
    wall(P,"x",X0,Y0,Y1,0,H,yk,I,O,T); wall(P,"x",X1,Y0,Y1,0,H,yk,O,I,T)
    g="硝子" if L>2 else "窓_昼"
    for a,b,z0,z1 in SOTO:
        if z0>F1: sash(P,"y",Y1,a,b,z0,z1,g,2,"サッシ"); continue
        n=max(2,round((b-a)/1.3)); s=(b-a)/n
        for i in range(n):
            u,v=a+s*i,a+s*(i+1); y=Y1+(.03 if i%2 else -.03)
            if L>2 and a<OPEN[0]<b and i==n-1: u,v=u-s+.06,v-s+.06; y=Y1-.05      # 左の戸の裏へ引いてある
            sash(P,"y",y,u,v,z0+.01,z1,g,1,"サッシ"); [P.front("看板_白",u+.1,v-.1,z0+.72,z0+.80,y+k*.006,k) for k in(1,-1)]
        P.box("サッシ",a,b,Y1-.06,Y1+.06,F1-.02,F1+.012,bottom=True)
    for h in URA: sash(P,"y",Y0,*h,g,2,"サッシ")
    for x in(X0,X1): [sash(P,"x",x,*h,g,2,"サッシ") for h in yk]
    # 色の帯と、角、窓の上の小びさし
    for y,o in((Y1+T,1),(Y0-T,-1)): P.box("壁_ベージュ",X0-T,X1+T,*sd(y,y+o*.02),2.93,H,bottom=True)
    P.box("タイル_茶",X0-T-.02,X1+T+.02,Y0-T-.02,Y0-T,F0-.05,.95); [P.box("タイル_茶",*sd(x+o*T,x+o*(T+.02)),Y0-T,Y1+T,F0-.05,.95) for x,o in((X0,-1),(X1,1))]
    for i,x in enumerate((-9.1,-2.55,2.3,5.75,14.6)): P.box(IRO[i],x-.18,x+.18,Y1+T,Y1+T+.025,F1,2.62)
    [P.box("屋根_灰",h[0]-.12,h[1]+.12,Y0-.5,Y0-T,h[3]+.1,h[3]+.15,bottom=True) for h in URA]
    kit.gable(P,"屋根_茶",O,X0,X1,Y0,Y1,H,1.55,.55); ie.roof(P,"切妻","屋根_茶",X0,X1,Y0,Y1,H,1.55,random.Random(12),.55) if L>2 else 0; sode(P,L)
    # 屋根の上の明かり取りと、裏の室外機、縦どい
    for x in(-12.5,-5.6,10.3): P.box("鼻_白",x-.8,x+.8,.55,1.55,H+.75,H+1.62); P.front("窓_昼",x-.7,x+.7,H+1.05,H+1.52,1.555); P.box("屋根_茶",x-.92,x+.92,.35,1.72,H+1.62,H+1.69,bottom=True)
    for x in(-13.7,-6.9,10.0): P.box("側溝",x-.45,x+.45,Y0-.62,Y0-.2,-.1,.1); P.box("室外機",x-.4,x+.4,Y0-.56,Y0-.24,.1,.72); marui(P,"鉄",x-.1,Y0-.565,.42,.22,-1); bar(P,"雨どい",(x+.36,Y0-.14,.4),(x+.36,Y0-.14,2.55),.03,5)
    # 玄関の屋根と看板
    y=Y1+2.3; P.box("側溝",-1.7,1.7,Y1+.02,y,-.05,F0-.02); P.box("側溝",-1.7,1.7,y,y+.36,-.05,.07); [P.box("木",u-.08,u+.08,y-.32,y-.16,F0-.02,2.72) for u in(-1.5,1.5)]; kit.gable(P,"屋根_茶","壁_ベージュ",-1.75,1.75,Y1-2.2,y,3.2,.95,.3); [P.box("壁_ベージュ",*sorted((u*1.75,u*1.63)),Y1+.55,y,2.82,3.2,bottom=True) for u in(-1,1)]; P.poly("軒裏",[(-1.63,y,2.83),(1.63,y,2.83),(1.63,Y1+1.7,2.83),(-1.63,Y1+1.7,2.83)]); P.box("木",-1.75,1.75,y-.34,y-.12,2.66,2.82,bottom=True)
    P.box("看板_白",-1.75,1.75,y+.0,y+.05,2.79,3.21,bottom=True); s="ネギシホイクエン"; [omote.text(P,IRO[i%6 if i%6!=1 else 4],c,omote.width(s,.32)/2-.3136*i,3.16,.32,y+.053,bold=.14) for i,c in enumerate(s)]; marui(P,"看板_黄",0,y+.03,3.60,.24); marui(P,"看板_赤",0,y+.034,3.60,.16)
def doors(P):
    """入口の引き違い。1枚は開けてある形にせず、x の範囲を返す"""
    LV=((-1.0,.03,Y1+.02),(-.03,1.0,Y1-.03))
    for a,b,y in LV: f=lambda p,q,z,t: P.box("サッシ",p,q,y-.018,y+.018,z,t,bottom=True); f(a,a+.06,F0+.004,2.295); f(b-.06,b,F0+.004,2.295); [f(a,b,z,t) for z,t in((F0+.004,F0+.16),(2.23,2.295))]; [P.front("硝子",a+.06,b-.06,F0+.16,2.23,y,g) for g in(1,-1)]; [P.front(m,x-.05,x+.05,1.05,1.15,y+.022) for x,m in((a+.3,"看板_赤"),(a+.5,"看板_黄"),(a+.7,"看板_青"))]
    return LV
# ---- 中
TO=[(-11.0,-9.75,F1,2.3),(-3.95,-2.7,F1,2.3),(-1.0,1.4,F1,2.45),(3.4,4.3,F1,2.3)]      # 廊下から部屋へ（あいたまま）
def inner(P,r):
    I="布_白"; W="板_脱衣"; a0,a1=X0+T,X1-T; b0,b1=Y0+T,Y1-T
    P.poly(W,[(a0,b0,F1),(a1,b0,F1),(a1,YC,F1),(a0,YC,F1)]); [P.poly(W,[(a,YC,F1),(b,YC,F1),(b,b1,F1),(a,b1,F1)]) for a,b in((a0,XB),(XC,a1))]; g=1.35; P.poly(W,[(XB,YC,F1),(XC,YC,F1),(XC,g,F1),(XB,g,F1)]); P.poly("タイル_灰",[(XB,g,F0),(XC,g,F0),(XC,b1,F0),(XB,b1,F0)]); P.box("木",XB+T,XC-T,g-.03,g+.03,F0,F1+.004)
    P.poly(I,[(a0,b1,ZC),(a1,b1,ZC),(a1,b0,ZC),(a0,b0,ZC)]); [P.box("木",x-.05,x+.05,b0,b1,ZC-.16,ZC,bottom=True) for x in(-13.7,-11.4,-6.8,-4.5,7.9,10.3,12.7)]
    wall(P,"y",YC,a0,XD,F0,ZC,TO,I,I,T); kx=[(-.9,.7,F1+.95,2.3)]
    wall(P,"x",XA,YC,Y1,F0,ZC,[(-.6,1.6,1.3,2.2)],I,I,T); sash(P,"x",XA,-.6,1.6,1.3,2.2,"硝子",2,"木"); wall(P,"x",XB,YC,Y1,F0,ZC,[],I,I,T); wall(P,"x",XC,YC,Y1,F0,ZC,[(-.1,.8,F1,2.3),(1.5,2.9,1.2,2.2)],I,I,T); sash(P,"x",XC,1.5,2.9,1.2,2.2,"硝子",2,"木"); wall(P,"x",XD,Y0,Y1,F0,ZC,[(-3.1,-2.1,F1,2.3)],I,I,T); wall(P,"y",-.45,XC+T,XD-T,F0,ZC,[],I,I,T)
    # 腰の板
    for a,b in((a0,XA-T),(XA+T,XB-T)): koshi(P,"y",YC,a,b,TO,1)
    koshi(P,"y",YC,a0,XD-T,TO,-1); koshi(P,"y",Y0,a0,XD-T,URA,1); koshi(P,"y",Y0,XD+T,a1,URA,1)
    for x,o,hs in((X0,1,[]),(XA,-1,[]),(XA,1,[]),(XB,-1,[])): koshi(P,"x",x,YC+T,Y1-T,hs,o)
    koshi(P,"x",XD,Y0+T,Y1-T,[(-3.1,-2.1,F1,2.3)],1); koshi(P,"x",X1,Y0+T,Y1-T,[],-1); koshi(P,"x",XB,YC+T,1.35,[],1); koshi(P,"x",XC,YC+T,1.35,[(-.1,.8,F1,2.3)],-1)
    # 灯り
    def lamp(x,y,w=1.2,d=.2,z=ZC): P.box("壁_白",x-w/2-.03,x+w/2+.03,y-d/2-.03,y+d/2+.03,z-.07,z); P.poly("店の灯",[(x-w/2,y+d/2,z-.071),(x+w/2,y+d/2,z-.071),(x+w/2,y-d/2,z-.071),(x-w/2,y-d/2,z-.071)])
    [lamp(x,y) for x in(-14.6,-12.5,-10.3,-7.9,-5.65,-3.5) for y in(-.4,1.8)]; [lamp(x,y) for x in(6.8,9.1,11.5,13.8) for y in(-1.7,1.6)]; [lamp(x,-2.6,1.0,.12) for x in(-14,-10,-6,-2,2)]; lamp(.1,.2); lamp(.1,2.3); lamp(4,1.4); lamp(4,-1.2,.6,.2)
    # 組の札と、廊下のかばん、絵
    for i,(x,c) in enumerate(((-9.45,"布_桃"),(-2.45,"看板_赤"),(4.6,"看板_青"))): P.box("看板_白",x-.16,x+.16,YC-T-.02,YC-T,2.36,2.6,bottom=True); marui(P,c,x,YC-T-.024,2.48,.085,-1)
    for x0,x1,o in((-15.6,-11.4,1),(-8.7,-4.3,1)):
        P.box("木",x0,x1,YC-T-.03,YC-T,F1+1.16,F1+1.24,bottom=True); n=round((x1-x0)/.42)
        for i in range(n): c=IRO[r.randrange(6)]; r.random()<.85 and share.put(P,"かばん"+c,kaban(c),x0+.2+.42*i,YC-T-.03,F1+1.2,math.pi)
    [e_(P,"y",YC-T,x,1.95,.42,r,-1) for x in[-15.3+.62*i for i in range(7)]+[-8.4+.62*i for i in range(7)]]
    share.put(P,"園の棚のかさ",kasa,2.0,Y1-.45,F0)
    # 玄関の間: くつ箱、掲示板、絵本
    for x,o in((XB+T,1),):
        a,b=x,x+.32; u0,u1=1.55,3.05
        P.box("木",a,b,u0,u1,F0,F0+.05); n=5; P.side("戸袋",u0,u1,F0+.05,F0+1.3,x+o*.01,o)
        [P.box("木",a,b,u0+(u1-u0)*i/n-.01,u0+(u1-u0)*i/n+.01,F0+.05,F0+1.3) for i in range(n+1)]
        for j in range(6):
            P.box("木",a,b,u0,u1,F0+.05+.25*j-.01,F0+.05+.25*j+.012,bottom=True)
            if j<5: [r.random()<.72 and share.put(P,"くつ"+c,kutsu(c),x+o*.17,u0+(u1-u0)*(i+.5)/n,F0+.062+.25*j,math.pi/2*o) for i in range(n) for c in(r.choice(IRO+("布_白",)),)]
    P.box("木",XB+T,XB+T+.03,-1.2,1.0,1.35,2.35,bottom=True); P.side("壁_薄緑",-1.16,.96,1.39,2.31,XB+T+.031,1); [P.side(r.choice(("看板_白","布_桃","布_黄","布_青")),u,u+.3,z,z+.38,XB+T+.034,1) for u in(-1.1,-.72,-.34,.04,.42) for z in(1.44,1.88) if r.random()<.85]
    x=XB+T; P.box("木",x,x+.3,-1.35,.95,F1,F1+.06)
    for j in range(3): z=F1+.08+.28*j; k=.3-.08*j; P.box("木",x,x+k,-1.35,.95,z+.0,z+.02,bottom=True); P.box("木",x+k-.015,x+k,-1.35,.95,z+.02,z+.08); [P.box(r.choice(IRO+("布_白","布_青")),x+k-.045,x+k-.025,-1.3+.32*i,-1.3+.32*i+.25,z+.02,z+.25) for i in range(7) if r.random()<.88]      # 表紙の見える絵本の棚
    kazari(P,-2.05,2.25,1.2,2.8,r); P.box("布_紺",-.8,.8,1.95,2.85,F0,F0+.012); tokei(P,.2,YC+T,2.62,1)
    # もも組: 寝台3つ、色のマット、低い棚
    for i in range(3): share.put(P,"赤ちゃんの寝台",bed,-15.2,-1.1+1.45*i,F1,math.pi/2)
    for i in range(6):
        for j in range(4): P.box(("布_桃","布_黄","壁_薄緑")[(i+j)%3],-13.6+.6*i,-13.0+.6*i,-.9+.6*j,-.3+.6*j,F1,F1+.012)
    tana(P,-14.0,-11.4,YC+T+.006,1,r); [ball(P,r.choice(IRO),-13.4+r.random()*3,-.8+r.random()*2.2,F1+.012,r.uniform(.05,.1)) for _ in range(7)]; tsumiki(P,-11.9,.6,F1+.012,r); kazari(P,-15.8,-9.3,2.6,2.78,r); tokei(P,-12.4,YC+T,2.45,1); [e_(P,"y",YC+T,x,1.75,.42,r,1) for x in(-15.5,-14.9,-14.3,-13.7,-13.1)]
    # さくら組: 机4つと いす、黒板、棚、絵
    for x,y in((-7.75,-.35),(-5.7,-.35),(-7.75,1.35),(-5.7,1.35)):
        share.put(P,"園の机",tsukue,x,y,F1)
        for u,s in((-.3,1),(.3,1),(-.3,-1),(.3,-1)): c=("看板_黄","壁_薄緑","布_桃","布_青")[r.randrange(4)]; share.put(P,"園のいす"+c,isu(c),x+u+r.uniform(-.04,.04),y-s*(.42+r.uniform(0,.1)),F1,(0 if s>0 else math.pi)+r.uniform(-.15,.15))
        if r.random()<.8: P.box("看板_白",x-.35,x-.05,y-.15,y+.07,F1+.48,F1+.483); [P.box(c,x+.1+.03*i,x+.118+.03*i,y-.05,y+.06,F1+.48,F1+.49) for i,c in enumerate(IRO[:4])]
    P.box("木",-8.4,-5.2,YC+T,YC+T+.03,1.12,2.2,bottom=True); P.front("葉_暗",-8.34,-5.26,1.18,2.14,YC+T+.031); P.box("木",-8.4,-5.2,YC+T,YC+T+.1,1.08,1.12,bottom=True); [P.box(c,-8.2+.13*i,-8.13+.13*i,YC+T+.05,YC+T+.065,1.12,1.135) for i,c in enumerate(("看板_白","看板_赤","看板_黄","布_青"))]
    P.front("看板_白",-7.8,-6.8,1.85,1.87,YC+T+.033); marui(P,"看板_黄",-6.1,YC+T+.033,1.75,.13); [P.front("看板_白",-7.8,-7.3+.25*i,1.66-.16*i,1.68-.16*i,YC+T+.033) for i in range(3)]
    for y,z in((-1.5,1.7),(1.95,1.7),(2.6,1.7)): e_(P,"x",XA+T,y,z,.46,r,1)
    [e_(P,"x",XB-T,-1.55+.6*i,z,.5,r,-1) for i in range(7) for z in(1.45,1.9)]; q=XB-T-.006
    for i in range(3): tana_x(P,q,-1.5+1.05*i,-.5+1.05*i,-1,r)
    tokei(P,-4.6,YC+T,2.5,1); kazari(P,-8.9,-2.4,2.5,2.78,r)
    # 職員室と手洗い
    share.put(P,"園の事務机",jimu,4.9,1.0,F1,math.pi/2); share.put(P,"園の事務机",jimu,4.9,2.3,F1,math.pi/2); P.box("鉄_灰",3.6,5.4,-.38,-.03,F1,F1+1.05); [P.box(r.choice(IRO+("看板_白","布_白")),3.65+.075*i,3.715+.075*i,-.33,-.08,F1+1.05,F1+1.05+r.uniform(.24,.31)) for i in range(22)]; P.box("看板_白",3.0,5.2,-.385,-.37,1.75,2.5,bottom=True); [P.box("鉄",3.05+.3*i,3.06+.3*i,-.37,-.368,1.8,2.45,bottom=True) for i in range(8)]
    P.poly("浴室床",[(XC+T,YC+T,F1+.003),(XD-T,YC+T,F1+.003),(XD-T,-.51,F1+.003),(XC+T,-.51,F1+.003)])
    for i,x in enumerate((4.65,5.2)): share.put(P,"園の便器",benki,x,-.80,F1,math.pi); P.box(("布_桃","布_青")[i],x-.30,x-.27,-1.30,-.51,F1+.05,F1+.95,bottom=True)
    P.box("看板_白",2.52,3.25,-1.05,-.51,F1+.36,F1+.5,bottom=True); P.box("浴室床",2.54,3.23,-.9,-.51,F1,F1+.36); [bar(P,"車_銀",(x,-.53,F1+.68),(x,-.75,F1+.66),.012,5) for x in(2.7,3.05)]; P.front("鏡",2.55,3.2,F1+.75,F1+1.25,-.52,-1)
    # ゆうぎ室: 舞台と幕、ピアノ、とび箱、マット、大きい積み木、ボール
    P.box("木",12.9,X1-T,-3.0,3.0,F1,F1+.22); P.box("鼻_茶",12.88,12.9,-3.0,3.0,F1,F1+.2,bottom=True); [P.box("鼻_茶",12.9,X1-T,-3.0+.3*i-.003,-3.0+.3*i+.003,F1+.22,F1+.222) for i in range(1,20)]
    for y0,y1 in((-3.0,-2.1),(2.1,3.0)):
        for i in range(6): u=y0+(y1-y0)*i/6; v=y0+(y1-y0)*(i+1)/6; k=.07 if i%2 else 0; q=[(13.0+k,u,F1+.24),(13.07-k,v,F1+.24),(13.07-k,v,2.72),(13.0+k,u,2.72)]; P.poly("看板_赤",q); P.poly("看板_赤",q[::-1])
    P.box("看板_赤",12.98,13.08,-3.1,3.1,2.45,ZC,bottom=True); P.box("看板_黄",12.97,13.09,-3.1,3.1,2.43,2.46,bottom=True)
    share.put(P,"園のピアノ",piano,12.0,-2.85,F1,0); share.put(P,"とび箱",tobibako,6.3,1.0,F1,math.pi/2); [P.box(c,5.75,6.95,2.0,2.75,F1+.08*i,F1+.075+.08*i) for i,c in enumerate(("布_青","看板_緑","布_青","布_紺","看板_緑"))]
    for x,y,a,m in((8.5,-2.7,.2,"看板_赤"),(9.1,-2.75,0,"看板_青"),(8.8,-2.72,.0,"看板_黄")): z=F1+(.4 if m=="看板_黄" else 0); P.box(m,x-.28,x+.28,y-.2,y+.2,z,z+.38)
    P.box("鉄_灰",7.0,7.7,-3.1,-2.6,F1,F1+.05); [bar(P,"鉄_灰",(x,y,F1),(x,y,F1+.7),.012,4) for x in(7.0,7.7) for y in(-3.1,-2.6)]; [bar(P,"鉄_灰",a,b,.01,4) for z in(F1+.35,F1+.7) for a,b in(((7.0,-3.1,z),(7.7,-3.1,z)),((7.0,-2.6,z),(7.7,-2.6,z)),((7.0,-3.1,z),(7.0,-2.6,z)),((7.7,-3.1,z),(7.7,-2.6,z)))]; [ball(P,IRO[i%6],7.13+.22*(i%3),-2.98+.24*(i//3%2),F1+.05+.19*(i//6),.1) for i in range(12)]
    [P.poly("看板_白",[(9.4+1.5*k*math.cos(a),.2+1.5*k*math.sin(a),F1+.003) for a,k in((math.tau*i/32,1),(math.tau*(i+1)/32,1),(math.tau*(i+1)/32,.975),(math.tau*i/32,.975))][::-1]) for i in range(32)]      # 床に貼った丸い線
    kazari(P,5.8,12.8,2.95,2.7,r); kazari(P,5.8,12.8,-2.95,2.7,r); tokei(P,10.0,Y0+T,2.6,1); [e_(P,"x",XD+T,-1.5+.62*i,z,.5,r,1) for i in range(4) for z in(1.55,2.05)]
def ball(P,m,x,y,z,R):
    def f(Q):
        n,k=10,5; p=lambda i,j:(math.cos(math.tau*i/n)*math.sin(math.pi*j/k),math.sin(math.tau*i/n)*math.sin(math.pi*j/k),1-math.cos(math.pi*j/k)); [Q.poly(m,[p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)] if 0<j<k-1 else ([p(0,0),p(i+1,1),p(i,1)][::-1] if j==0 else [p(i,j),p(i+1,j),p(0,k)])) for i in range(n) for j in range(k)]
    share.put(P,"ボール"+m,f,x,y,z,0,R)
def tsumiki(P,x,y,z,r):
    for i,(u,v,w,h,c) in enumerate(((0,0,.12,.12,"看板_赤"),(.16,.02,.12,.12,"看板_青"),(.08,.01,.24,.06,"木"),(.08,.01,.10,.10,"看板_黄"),(.42,.1,.10,.10,"看板_緑"),(.3,-.22,.2,.05,"木"))): t=z+(0,0,.12,.18,0,0)[i]; P.box(c,x+u-w/2,x+u+w/2,y+v-.05,y+v+.05,t,t+h)
def tana_x(P,x,y0,y1,o,r):
    """x の壁につけた低い棚"""
    Q=type(P).__new__(type(P)); Q.__dict__.update(P.__dict__); a=-math.pi/2 if o>0 else math.pi/2; f=P.poly; Q.poly=lambda m,q: f(m,[(x+(u*math.cos(a)-v*math.sin(a)),(y0+y1)/2+(u*math.sin(a)+v*math.cos(a)),w) for u,v,w in q]); tana(Q,-(y1-y0)/2,(y1-y0)/2,0,1,r)
def jimu(P):
    P.box("壁_灰",-.55,.55,-.3,.35,.68,.71,bottom=True); P.box("壁_灰",.18,.53,-.28,.33,.05,.68); [P.box("鉄_灰",.2,.51,-.285,-.28,z,z+.18,bottom=True) for z in(.08,.28,.48)]; [bar(P,"鉄_灰",(-.52,y,0),(-.52,y,.68),.018,5) for y in(-.27,.32)]
    P.box("鉄",-.28,.14,.12,.15,.82,1.10,bottom=True); P.front("窓_昼",-.265,.125,.835,1.085,.118,-1); P.box("鉄",-.10,-.04,.12,.18,.71,.84); P.box("鉄",-.25,.1,-.16,-.04,.71,.725); [P.box(m,.25,.46,-.1,.18,.71+.02*i,.728+.02*i) for i,m in enumerate(("看板_白","布_青","看板_白","布_桃"))]; drum(P,"看板_青",.4,.27,.035,.035,.71,.8,8)
    P.box("布_紺",-.32,.12,-.86,-.44,.42,.48,bottom=True); P.box("布_紺",-.3,.1,-.90,-.86,.55,.95,bottom=True); bar(P,"鉄",(-.1,-.65,.06),(-.1,-.65,.42),.025,6); [bar(P,"鉄",(-.1,-.65,.06),(-.1+.26*math.cos(a),-.65+.26*math.sin(a),.03),.015,4) for a in[math.tau*i/5 for i in range(5)]]
def kasa(P):
    drum(P,"鉄_灰",0,0,.15,.15,0,.42,12,False); [bar(P,c,(d,e,.02),(d*2.1,e*2.1,.68),.014,5) for c,d,e in(("看板_黄",.05,.03),("布_桃",-.05,.04),("布_青",.0,-.06),("看板_赤",.06,-.03))]
# ---- 園庭
def niwa(P,l,w,d,r,L):
    """細長い園庭。道の側に門、右に遊具と砂場と築山、左に花壇と物置と水場"""
    import shisetsu,akichi
    at=lambda x,y,a=0.: shisetsu.at(P,x,y,a)
    if L<2: return
    shisetsu.play(P,27,.6,r,L)
    Q=at(43,-.6); n=22; R_=3.2                                             # 土管のトンネルのある、芝の築山
    for i in range(n):
        a,b=math.tau*i/n,math.tau*(i+1)/n
        for (u,z),(v,t) in zip(((1,0),(.82,.38),(.55,.86),(.25,1.1)),((.82,.38),(.55,.86),(.25,1.1),(0,1.16))):
            q=[(R_*u*math.cos(a),R_*.8*u*math.sin(a),z),(R_*u*math.cos(b),R_*.8*u*math.sin(b),z),(R_*v*math.cos(b),R_*.8*v*math.sin(b),t),(R_*v*math.cos(a),R_*.8*v*math.sin(a),t)]; Q.poly("芝",q if v else q[:3])
    for s in(1,-1):                                                       # トンネルの口（中は通れない形。両側に土管の口）
        y=s*R_*.8*.93; c=[(.46*math.cos(math.tau*i/18),.5+.46*math.sin(math.tau*i/18)) for i in range(18)]; k=[(.38*u/.46,.5+(z-.5)*.38/.46) for u,z in c]
        for i in range(18): j=(i+1)%18; q=[(c[i][0],y,c[i][1]),(c[j][0],y,c[j][1]),(k[j][0],y,k[j][1]),(k[i][0],y,k[i][1])]; Q.poly("側溝",q[::-s]); g=[(c[i][0],y,c[i][1]),(c[j][0],y,c[j][1]),(c[j][0],y-s*.9,c[j][1]),(c[i][0],y-s*.9,c[i][1])]; Q.poly("側溝",g[::s]); g=[(k[i][0],y,k[i][1]),(k[j][0],y,k[j][1]),(k[j][0],y-s*.85,k[j][1]),(k[i][0],y-s*.85,k[i][1])]; Q.poly("側溝",g[::-s])
        Q.poly("電線",[(u,y-s*.85,z) for u,z in k][::-s])
    if L<3: return
    for i,h in enumerate((.6,.6,.8)): x=17.2+1.3*i; [bar(P,"看板_青",(u,-3.4,0),(u,-3.4,h),.03,6) for u in(x,x+1.3)]; bar(P,"車_銀",(x,-3.4,h),(x+1.3,-3.4,h),.014,6)      # 低い鉄棒
    [share.put(P,"タイヤとび",taiya,34.6,-3.6+1.0*i,0,0) for i in range(5)]
    for i,m in enumerate(("看板_赤","看板_青","看板_黄","看板_赤")): share.put(P,"三輪車"+m,sanrin(m),16.4+.55*i,1.0+r.uniform(-.1,.1),0,r.uniform(-.2,.2)+math.pi)
    S=at(-21.5,-2.6); S.box("壁_薄緑",-1.4,1.4,-.9,.9,.08,2.15); S.box("側溝",-1.45,1.45,-.95,.95,-.1,.08); S.box("屋根_灰",-1.55,1.55,-1.05,1.15,2.15,2.24,bottom=True); [S.front("壁_白",u,u+1.25,.14,2.05,.91) for u in(-1.3,.05)]; S.box("鉄",-.12,-.06,.91,.93,1.0,1.25,bottom=True)       # 物置
    M=at(-18.3,-2.4); M.box("タイル_灰",-.75,.75,-.35,.35,0,.55); M.box("浴室床",-.68,.68,-.28,.28,.551,.553); M.box("側溝",-.75,.75,-.06,.06,.55,.95); [bar(M,"車_銀",(u,s*.06,.82),(u,s*.2,.80),.014,5) for u in(-.45,0,.45) for s in(1,-1)]; [M.box(c,u-.04,u+.04,.07,.11,.62,.67,bottom=True) for u,c in((-.25,"看板_黄"),(.22,"布_桃"))]       # 外の手洗い
    for i in range(3):                                                    # 花壇
        B=at(-28.5-6.2*i,3.6); [B.box("煉瓦壁",*q,0,.22) for q in((-2.4,2.4,-.6,-.48),(-2.4,2.4,.48,.6),(-2.4,-2.28,-.48,.48),(2.28,2.4,-.48,.48))]; B.poly("土",[(-2.28,-.48,.16),(2.28,-.48,.16),(2.28,.48,.16),(-2.28,.48,.16)])
        for k in range(16):
            for j in range(3): x=-2.1+.28*k; y=-.3+.3*j; c=("看板_黄","布_桃","看板_白","看板_赤")[(k//4+j+i)%4]; share.put(P,"園の花"+c,hana(c),-28.5-6.2*i+x+r.uniform(-.04,.04),3.6+y+r.uniform(-.04,.04),.16,r.random()*6,r.uniform(.8,1.15))
    for i in range(9): share.put(P,"朝顔の鉢"+("青" if i%2 else "桃"),hachi("看板_青" if i%2 else "布_桃"),-15.4+.42*i,OY+Y1+1.75,0,r.uniform(-.2,.2))
    H_=at(-47,-1.2); [H_.box("木",u-.05,u+.05,v-.05,v+.05,0,2.2) for u in(-2.2,2.2) for v in(-1.4,1.4)]; [H_.box("木",-2.4,2.4,-1.6+.4*i-.03,-1.6+.4*i+.03,2.2,2.28,bottom=True) for i in range(9)]; [shisetsu.bench(at(-47+u,-1.9)) for u in(-1.1,1.1)]; H_.poly("歩道",[(-2.5,-1.7,.015),(2.5,-1.7,.015),(2.5,1.7,.015),(-2.5,1.7,.015)])       # 藤棚
def taiya(P):
    R_=.36; n=16
    for i in range(n): a,b=math.tau*i/n,math.tau*(i+1)/n; f=lambda t,k,x:(x,k*math.cos(t),.1+k*math.sin(t)); [P.poly(("看板_黄" if i%8<4 else "看板_青"),q) for q in([f(a,R_,-.1),f(a,R_,.1),f(b,R_,.1),f(b,R_,-.1)],)]; [P.poly("タイヤ",[f(a,R_,s*.1),f(b,R_,s*.1),f(b,.2,s*.1),f(a,.2,s*.1)][::s]) for s in(1,-1)]; P.poly("タイヤ",[f(a,.2,-.1),f(b,.2,-.1),f(b,.2,.1),f(a,.2,.1)])
def hana(m):
    def f(P):
        for i in range(5): a=math.tau*i/5; q=[(0,0,.02),(.07*math.cos(a-.4),.07*math.sin(a-.4),.06),(.1*math.cos(a),.1*math.sin(a),.05),(.07*math.cos(a+.4),.07*math.sin(a+.4),.06)]; P.poly("葉_明",q); P.poly("葉_明",q[::-1])
        for j in range(2):
            u,v=(.02,-.02) if j else (-.03,.03); z=.13+.03*j; bar(P,"葉",(u,v,.02),(u,v,z),.004,3)
            for i in range(5): a=math.tau*i/5; q=[(u,v,z),(u+.035*math.cos(a-.5),v+.035*math.sin(a-.5),z+.008),(u+.045*math.cos(a),v+.045*math.sin(a),z+.004),(u+.035*math.cos(a+.5),v+.035*math.sin(a+.5),z+.008)]; P.poly(m,q); P.poly(m,q[::-1])
    return f
def hachi(m):
    def f(P): drum(P,m,0,0,.1,.13,0,.22,10,False); P.poly("土",[(.12*math.cos(.628*i),.12*math.sin(.628*i),.19) for i in range(10)]); [bar(P,"看板_緑",(.09*math.cos(a),.09*math.sin(a),.18),(.09*math.cos(a),.09*math.sin(a),.8),.005,3) for a in(.5,2.6,4.7)]; [bar(P,"看板_白",(.09*math.cos(a),.09*math.sin(a),z),(.09*math.cos(b),.09*math.sin(b),z),.004,3) for z in(.45,.75) for a,b in((.5,2.6),(2.6,4.7),(4.7,.5))]; [bar(P,"鼻_茶",(.095*math.cos(a),.095*math.sin(a),.2+a*.09),(.095*math.cos(a+.7),.095*math.sin(a+.7),.2+(a+.7)*.09),.004,3) for a in[.7*i for i in range(8)]]
    return f
OX,OY=0.,-1.6                                                              # 敷地の中での建物の場所
def build(P,l,w,d,r,L):
    import shisetsu
    Q=shisetsu.at(P,OX,OY); Q.d=d; q=random.Random("根岸保育園"); shisetsu.ground(P,"校庭",-w/2+.5,w/2-.5,-d/2+.5,d/2-.4,.01); outer(Q,L,q)
    if L>1: doors(Q)
    if L>2: inner(Q,q)
    niwa(P,l,w,d,q,L); shisetsu.trees(P,L,[(x,d/2-1.4) for x in(-57,-50.5,-41.5,-24,18.5,38,50,56.5)]+[(x,-d/2+1.2) for x in(-54,-38,-30,31.5,48.5,54)],q,(3.5,5.5)); shisetsu.fence(P.M,l,L,r,"柵",4,1.1); return Q
def shell(l):
    """散歩アプリへ渡す。J: 床の高さ、部屋、入口、通る道すじ（建物の座標と、街への行列）"""
    import ireru
    x,y,a,w,d=l["r"]; B=kit.Put(None,x,y,a,l["z"]); gx,gy=B.p(OX,OY,0)[:2]; P=ireru.Rec(None,gx,gy,a,l["z"]); P.d=d; r=random.Random("根岸保育園"); outer(P,3,r); keep=P.F; P.F=leaf=[]; LV=doors(P); P.F=keep; inner(P,r); G=("硝子","すりガラス"); gl=[f for f in P.F if f[0] in G]; keep=[f for f in P.F if f[0] not in G]
    m=-2.6; hall=[(0,Y1+3.4),(0,Y1+1.6),(0,Y1+.4),(0,Y1-.8),(.2,.6),(.2,-1.4),(.2,m)]
    way=dict(もも組=hall+[(-10.4,m),(-10.4,-1.2),(-10.2,1.2),(-10.2,2.6)],さくら組=hall+[(-3.3,m),(-3.3,-1.2),(-3.7,1.2),(-3.7,2.6),(-3.7,Y1+.7),(-3.7,Y1+1.6),(-3.7,Y1+2.1)],手洗い=hall+[(3.85,m),(3.85,-1.3)],職員室=hall[:5]+[(1.4,.35),(3.2,.35),(3.4,1.6)],ゆうぎ室=hall+[(5.0,m),(6.3,m),(7.6,-1.6),(9.4,.2),(11.8,.2),(12.5,.2),(13.4,.2),(14.2,1.0)])
    R_=lambda n,x,y,z=F1: dict(name=n,x=x,y=y,z=z)
    J=dict(id="園_根岸保育園",kind="園",W=X1-X0,D=Y1-Y0,floors=[F0,F1],matrix=[[P.c,-P.s,0,gx],[P.s,P.c,0,gy],[0,0,1,l["z"]],[0,0,0,1]],s=l["s"],year=2018,room=[R_("土間",[XB,XC],[1.35,Y1],F0),R_("玄関の間",[XB,XC],[YC,1.35]),R_("廊下",[X0,XD],[Y0,YC]),R_("もも組",[X0,XA],[YC,Y1]),R_("さくら組",[XA,XB],[YC,Y1]),R_("職員室",[XC,XD],[-.45,Y1]),R_("手洗い",[XC,XD],[YC,-.45]),R_("ゆうぎ室",[XD,X1],[Y0,Y1]),R_("縁側",[X0,X1],[Y1,Y1+1.35],.30)],hinge=dict(how="引き違い",leaves=[[p,q] for p,q,_ in LV]),way=way)
    return ireru.pack(P,l,J,keep,leaf,gl)
