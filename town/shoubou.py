"""消防署「ナシノ消防署」。昭和44年、団地と工場がふえて、水の出やすい低地と台地の両方へ行きやすい産業道路ぞいに建った3階建て
   1階の車庫は中まで歩ける: ポンプ車、救急車、はしごを積んだ車、壁ぎわの防火服とヘルメットと長ぐつ、ホースの棚、2階からのすべり棒。シャッターは4つのうち3つがあいている。横の高い塔は、ぬれたホースを干す所"""
import math,random
import kit,omote,share,michi,kuruma
from michi import bar,drum
from yakuba import F,T,tokei
from gakko import lamp
import keisatsu
G={"消":(((.06,.92),(.20,.80)),((.02,.62),(.16,.50)),((.04,.04),(.22,.34)),((.62,1.),(.62,.68)),((.40,.92),(.48,.76)),((.88,.92),(.76,.76)),((.40,.66),(.40,.0)),((.40,.66),(.88,.66),(.88,.04),(.74,.06)),((.40,.46),(.88,.46)),((.40,.26),(.88,.26))),
   "防":(((.08,.95),(.08,.0)),((.08,.95),(.34,.95),(.20,.68),(.36,.44),(.28,.26),(.16,.32)),((.70,1.),(.70,.84)),((.42,.82),(1.,.82)),((.64,.82),(.60,.40),(.40,.02)),((.64,.54),(.93,.54),(.88,.06),(.72,.08))),
   "救":(((.22,1.),(.22,.0),(.12,.08)),((.02,.80),(.44,.80)),((.32,.96),(.40,.86)),((.04,.62),(.14,.50)),((.02,.20),(.20,.42)),((.42,.60),(.26,.48)),((.24,.46),(.46,.22)),((.64,1.),(.52,.68)),((.58,.84),(1.,.84)),((.86,.84),(.76,.40),(.48,.02)),((.60,.66),(.76,.30),(1.,.02))),
   "急":(((.40,1.),(.10,.72)),((.36,.90),(.70,.90),(.56,.76)),((.16,.74),(.84,.74),(.84,.40),(.14,.40)),((.16,.57),(.84,.57)),((.12,.26),(.04,.06)),((.30,.28),(.34,.04),(.70,.04),(.72,.14)),((.52,.30),(.58,.18)),((.82,.26),(.94,.08)))}
omote.K.update({k:v for k,v in G.items() if k not in omote.K})
def wa(P,x,y,r,w,o):
    """横を向いた車輪"""
    n=18; V=[(math.cos(math.tau*i/n),math.sin(math.tau*i/n)) for i in range(n)]; z=r; a,b=x,x+o*w
    [P.poly("タイヤ",[(a,y+r*p,z+r*q),(a,y+r*u,z+r*v),(b,y+r*u,z+r*v),(b,y+r*p,z+r*q)][::o]) for (p,q),(u,v) in zip(V,V[1:]+V[:1])]; P.poly("タイヤ",[(b,y+r*p,z+r*q) for p,q in V][::o]); P.poly("車_銀",[(b+o*.004,y+r*.62*p,z+r*.62*q) for p,q in V][::o]); P.poly("車_樹脂",[(b+o*.008,y+r*.30*p,z+r*.30*q) for p,q in V][::o]); [P.poly("車_樹脂",[(b+o*.008,y+r*(.46*p+.07*u),z+r*(.46*q+.07*v)) for u,v in V[::3]][::o]) for p,q in V[::3]]
def katachi(P,m,x,Y):
    """横から見た形 Y=[(y,z)…] を、幅 2x の胴にする"""
    n=len(Y); [P.poly(m,[(-x,*Y[i]),(x,*Y[i]),(x,*Y[(i+1)%n]),(-x,*Y[(i+1)%n])]) for i in range(n)]; P.poly(m,[(x,*q) for q in Y]); P.poly(m,[(-x,*q) for q in Y][::-1])
def ponpu(P,hashigo=0):
    """ポンプ車。+y が前。長さ7.2m（はしごの車は8.6m）"""
    L=8.6 if hashigo else 7.2; X=1.15; m="消防"; y1=L/2; y0=-L/2; c0=y1-2.15
    P.box("車_樹脂",-X+.12,X-.12,y0+.15,y1-.1,.45,.72,bottom=True)
    katachi(P,m,X,[(c0,.62),(y1-.02,.62),(y1,1.25),(y1-.10,1.42),(y1-.42,2.48),(y1-.60,2.56),(c0,2.56)][::1])      # 運転席
    P.poly("車_窓",[(-X+.12,y1-.115,1.50),(X-.12,y1-.115,1.50),(X-.22,y1-.40,2.40),(-X+.22,y1-.40,2.40)][::-1])
    [P.poly("車_窓",[(o*(X+.004),c0+.10,1.50),(o*(X+.004),y1-.26,1.50),(o*(X+.004),y1-.52,2.36),(o*(X+.004),c0+.10,2.36)][::o]) for o in(1,-1)]; [P.box("車_銀",*sorted((o*X,o*(X+.03))),c0+.25,c0+.45,1.28,1.32,bottom=True) for o in(1,-1)]
    P.box("車_銀",-X-.03,X+.03,y1-.06,y1+.12,.48,.86,bottom=True); [P.box("前照灯",u-.14,u+.14,y1-.02,y1+.02,.96,1.16,bottom=True) for u in(-.85,.85)]; [P.box("橙",*sorted((s*1.0,s*1.12)),y1-.03,y1+.015,1.18,1.28,bottom=True) for s in(-1,1)]; P.front("車_銀",-.55,.55,.98,1.14,y1+.004)
    P.box("車_銀",-.95,.95,y1-1.35,y1-1.0,2.56,2.66,bottom=True); [P.box("看板灯_赤",*sorted((s*.25,s*.93)),y1-1.36,y1-.99,2.66,2.86,bottom=True) for s in(-1,1)]; [(bar(P,"車_樹脂",(s*X,y1-.35,2.2),(s*(X+.28),y1-.18,2.1),.015,4),P.box("車_樹脂",*sorted((s*(X+.18),s*(X+.36))),y1-.22,y1-.16,1.62,2.1,bottom=True)) for s in(-1,1)]
    e=c0-.06; P.box(m,-X,X,y0+.05,e,.78,1.0,bottom=True); h=2.15 if hashigo else 2.45; P.box(m,-X,X,y0+.05,e,1.0,h)                                    # 後ろの箱
    P.box("看板_白",-X-.006,X+.006,y0+.045,y1-.3,1.02,1.12,bottom=True)
    k=3
    for s in(1,-1):
        for i in range(k):
            a,b=y0+.25+(e-y0-.4)*i/k+.05,y0+.25+(e-y0-.4)*(i+1)/k-.05; P.side("シャッター",a,b,1.18,h-.12,s*(X+.005),s); P.side("車_銀",a,b,1.18,1.24,s*(X+.01),s); [P.side("鉄_灰",a,b,1.34+.14*j,1.355+.14*j,s*(X+.008),s) for j in range(int((h-1.5)/.14))]
    for s in(1,-1):                                                          # 左右の口金と、横の字
        for y in(e-.35,e-.75): drum2(P,"車_銀",s*X,y,.90,.07,.12,s)
    P.box(m,-X+.02,X-.02,y0,y0+.05,.78,h,bottom=True); P.box("シャッター",-.75,.75,y0-.012,y0,1.15,h-.15,bottom=True); [P.box("尾灯",*sorted((s*.88,s*1.08)),y0-.02,y0,.95,1.25,bottom=True) for s in(-1,1)]; P.box("車_銀",-X,X,y0-.32,y0,.55,.62,bottom=True)
    r=.46; [wa(P,s*(X-.30),y,r,.30,s) for s in(1,-1) for y in(y1-1.25,y0+1.55)]; [P.box("車_樹脂",*sorted((s*(X-.32),s*(X+.012))),y-.56,y+.56,.62,.98) for s in(1,-1) for y in(y0+1.55,)]
    if hashigo:
        for k,(z,x,a,b) in enumerate(((2.45,.52,y0-.2,y1-.3),(2.62,.42,y0+.1,y1+.1),(2.78,.33,y0+.4,y1+.35))):
            [(bar(P,"車_銀",(s*x,a,z),(s*x,b,z),.035,4),bar(P,"車_銀",(s*x,a,z+.24),(s*x,b,z+.24),.025,4)) for s in(1,-1)]; n=int((b-a)/.42); [bar(P,"車_銀",(-x,a+.2+.42*i,z),(x,a+.2+.42*i,z),.016,4) for i in range(n)]; [bar(P,"車_銀",(s*x,a+.2+.42*i,z+.24*(i%2)),(s*x,a+.62+.42*i,z+.24*((i+1)%2)),.012,4) for s in(1,-1) for i in range(n-1)]
        drum(P,"車_銀",0,y0+1.4,.62,.55,2.15,2.45,18); P.box("車_銀",-.55,.55,y1+.28,y1+.95,2.62,2.68,bottom=True); [bar(P,"看板_黄",a,b,.02,5) for a,b in(((-.55,y1+.95,3.55),(.55,y1+.95,3.55)),((-.55,y1+.95,2.65),(-.55,y1+.95,3.55)),((.55,y1+.95,2.65),(.55,y1+.95,3.55)),((-.55,y1+.28,3.55),(-.55,y1+.95,3.55)),((.55,y1+.28,3.55),(.55,y1+.95,3.55)))]
    else:
        [(bar(P,"車_銀",(-.75+s*.21,y0+.1,h+.18),(-.75+s*.21,e+1.2,h+.18),.028,5)) for s in(1,-1)]; [bar(P,"車_銀",(-.96,y0+.3+.35*i,h+.18),(-.54,y0+.3+.35*i,h+.18),.014,4) for i in range(int((e+1-y0)/.35))]; [P.box("車_銀",-1.0,-.5,y,y+.05,h,h+.16) for y in(y0+.5,e-.4)]; drum2(P,"鼻_茶",.2,y0+1.2,h+.32,.32,.5,1); drum2(P,"布_黄",.75,y0+1.2,h+.22,.20,.3,1); [bar(P,"鉄_灰",(1.0,y0+.3+.8*i,h),(1.0,y0+.3+.8*i,h+.28),.014,4) for i in range(int((e-y0-.3)/.8)+1)]; bar(P,"鉄_灰",(1.0,y0+.3,h+.28),(1.0,e-.2,h+.28),.014,4)
def drum2(P,m,x,y,z,r,w,o,n=14):
    """横を向いた筒"""
    V=[(math.cos(math.tau*i/n),math.sin(math.tau*i/n)) for i in range(n)]; [P.poly(m,[(x,y+r*p,z+r*q),(x,y+r*u,z+r*v),(x+o*w,y+r*u,z+r*v),(x+o*w,y+r*p,z+r*q)][::o]) for (p,q),(u,v) in zip(V,V[1:]+V[:1])]; P.poly(m,[(x+o*w,y+r*p,z+r*q) for p,q in V][::o]); P.poly(m,[(x,y+r*p,z+r*q) for p,q in V][::-o])
def kyukyu(P,x,y,a):
    """救急車"""
    share.MARU["救急車"]=36; share.put(P,"救急車",lambda Q:kuruma.make(Q,"箱バン","車_白"),x,y,0,a); share.put(P,"救急車の灯り",akari,x,y,0,a); kuruma.fuda(P,"箱バン",x,y,a,random.Random(9))
def akari(P):
    t=kuruma.T["箱バン"]; h=t["H"]; f=t["L"]/2; P.box("看板_白",-.72,.72,f-1.55,f-1.05,h-.03,h+.14,bottom=True); [P.box("看板灯_赤",*sorted((s*.22,s*.70)),f-1.53,f-1.02,h+.02,h+.15,bottom=True) for s in(-1,1)]; P.box("看板_白",-.6,.6,-f+.1,-f+.4,h-.03,h+.12,bottom=True); P.box("看板灯_赤",-.55,.55,-f+.08,-f+.2,h+.0,h+.11,bottom=True)
    [P.side("消防",-f+.10,f-.62,.86,1.06,s*(t["W"]/2+.014),s) for s in(1,-1)]; P.front("消防",-.72,.72,.86,1.02,-f-.012,-1)
    for s in(1,-1): Q=kit.Put(P.M,s*(t["W"]/2+.012),-.55,-s*math.pi/2,0); omote.text(Q,"消防","救急",.36,1.62,.30,.006)
def fuku(P,x,y,r):
    """防火服、ヘルメット、長ぐつの一組。壁（-y）に掛ける"""
    P.box("車_銀",x-.02,x+.02,y,y+.16,1.68,1.72); P.poly("壁_茶",[(x-.10,y+.12,1.66),(x+.10,y+.12,1.66),(x+.29,y+.15,1.46),(x+.24,y+.17,.82),(x-.24,y+.17,.82),(x-.29,y+.15,1.46)][::-1]); [P.box("布_黄",x-.25,x+.25,y+.168,y+.172,z,z+.05,bottom=True) for z in(.92,1.18)]; [P.poly("壁_茶",[(x+s*.27,y+.15,1.48),(x+s*.36,y+.16,.98),(x+s*.27,y+.165,.96),(x+s*.20,y+.165,1.36)][::-s]) for s in(1,-1)]
    P.box("鉄_灰",x-.24,x+.24,y,y+.30,1.84,1.86,bottom=True); drum(P,"車_銀",x,y+.15,.165,.15,1.86,1.90,14); drum(P,"車_銀",x,y+.15,.135,.05,1.90,2.04,14); [(drum(P,"タイヤ",x+s*.09,y+.24,.055,.065,.02,.34,8,False),P.box("タイヤ",x+s*.09-.05,x+s*.09+.05,y+.18,y+.42,.0,.09)) for s in(1,-1)]
def make(P,l,w,d,r,L):
    import shisetsu
    r=random.Random("消防署"); W=min(w-14,34); D=15; y1=d/2-8.6; y0=y1-D; x1=W/2+1; x0=x1-W; FH=3.5; G1=4.7; H=G1+FH*2; O="壁_クリーム"; B=4; bw=4.7; gx1=x0+.6+B*bw+.0; TH=.1
    shisetsu.ground(P,"側溝",-w/2+.2,w/2-.2,-d/2+.2,d/2,.012); up=G1
    P.front(O,x0,x1,G1,H,y1); P.front(O,x0,x1,0,H,y0,-1); [P.side(O,y0,y1,0,H,x,o) for x,o in((x0,-1),(x1,1))]; P.poly("屋上",[(x0,y0,H),(x1,y0,H),(x1,y1,H),(x0,y1,H)]); [P.box(O,*q,H,H+.9,"側溝") for q in((x0-.05,x1+.05,y1-.15,y1+.06),(x0-.05,x1+.05,y0-.06,y0+.15),(x0-.05,x0+.15,y0+.15,y1-.15),(x1-.15,x1+.05,y0+.15,y1-.15))]
    n=int((W-1)/3.3); g=(W-1)/n
    for f in range(2):
        z=G1+FH*f+.95; P.box("側溝",x0-.05,x1+.05,y1,y1+.35,G1+FH*f-.18,G1+FH*f+.08,bottom=True)
        for i in range(n): a,b=x0+.5+g*i+.35,x0+.5+g*(i+1)-.35; kit.window(P,a,b,z,z+1.55,y1,1,L); kit.window(P,a,b,z,z+1.55,y0,-1,L)
    P.box("消防",x0-.04,x1+.04,y1,y1+.05,G1-.62,G1-.20,bottom=True); s="ナシノ消防署"; h=.78; c=(x0+gx1)/2; omote.text(P,"消防",s,c+(len(s)*1.08-.22)*h/2,H+.82,h,y1+.066,gap=.22,bold=.14)
    # 1階の右: 事務の部屋と玄関（外だけ）
    P.front(O,gx1+.32,x1,0,G1,y1); ex=(gx1+x1)/2; P.box("側溝",ex-1.7,ex+1.7,y1,y1+1.6,2.75,2.95,bottom=True); P.box("サッシ",ex-1.0,ex+1.0,y1,y1+.04,.1,2.4,bottom=True); [P.front("窓",ex+a,ex+b,.15,2.35,y1+.045) for a,b in((-.95,-.03),(.03,.95))]; [kit.window(P,a,b,.9,2.3,y1,1,L) for a,b in((gx1+.6,ex-2.0),(ex+2.0,x1-.6)) if b-a>1]
    # 車庫の口。柱と、上がったシャッター
    q=.32; [P.box("側溝",x0+.6+bw*i-q-.0,x0+.6+bw*i+q,y1-.5,y1,0,G1-.62) for i in range(1,B+1)]; P.box("側溝",x0,x0+.92,y1-.5,y1,0,G1-.62); P.box(O,x0,gx1+.32,y1-.5,y1,G1-.62,G1,bottom=True)
    for i in range(B):
        a,b=x0+.6+bw*i+(q if i else .32),x0+.6+bw*(i+1)-q; z=[G1-.95,G1-.95,.04,G1-.95][i]; P.box("シャッター",a,b,y1-.34,y1-.28,z,G1-.62,bottom=True); [P.box("看板_黄" if j%2 else "鉄",*sorted((u,u+(.06 if u==a else -.06))),y1+.002,y1+.012,.05+.3*j,.35+.3*j) for u in(a,b) for j in range(5)] if L>=3 else 0
        P.poly("線",[(a,y1+.1,.016),(a+.12,y1+.1,.016),(a+.12,d/2-.4,.016),(a,d/2-.4,.016)])
    # ホースを干す塔
    tx=x0-3.4; T4=16; [P.box(O,tx-1.6,tx+1.6,y0+2,y0+5.2,0,T4,"屋上"),P.box("側溝",tx-1.75,tx+1.75,y0+1.85,y0+5.35,T4,T4+.3,bottom=True)]; [kit.window(P,tx-.4,tx+.4,z,z+.9,y0+5.2,1,L) for z in(2.5,6,9.5,13)]; bar(P,"鉄_灰",(tx,y0+5.2,T4-1.2),(tx,y0+6.6,T4-1.2),.06,6); [bar(P,"布_黄" if i%2 else "布_白",(tx-.35+.23*i,y0+6.2,T4-1.25),(tx-.35+.23*i,y0+6.2,T4-11.5),.035,5) for i in range(4)] if L>=2 else 0; [bar(P,"鉄_灰",(tx-.6,y0+u,T4-1.2),(tx+.6,y0+u,T4-1.2),.03,5) for u in(6.2,)]
    keisatsu.tou(P,x1-3,y0+3,H,9) if L>=2 else 0
    if L<2: [P.front("窓_昼",x0+1+bw*i,x0+4.6+bw*i,.1,G1-.8,y1-.3) for i in range(B)]; return
    # 車庫の中
    lo,hi=x0+TH,gx1+.25; b,t=y1-11.6,y1-.5; C=G1-.25; P.poly("側溝",[(lo,b,.03),(hi,b,.03),(hi,y1,.03),(lo,y1,.03)]); P.poly("内_白",[(lo,t,C),(hi,t,C),(hi,b,C),(lo,b,C)]); P.front("内_白",lo,hi,0,C,b); [(P.side("内_白",b,t,1.2,C,x,o),P.side("壁_薄緑",b,t,0,1.2,x,o)) for x,o in((lo,1),(hi,-1))]; P.front("壁_薄緑",lo,hi,0,1.2,b+.003); P.poly(O,[(lo-TH,y1-.5,0),(lo,y1-.5,0),(lo,y1-.5,C),(lo-TH,y1-.5,C)])
    [lamp(P,x0+.6+bw*(i+.5),v,C,1.3) for i in range(B) for v in(b+1.6,b+5.6,b+9.4)]
    if L<3: return
    X=[x0+.6+bw*(i+.5) for i in range(B)]; share.put(P,"ポンプ車",lambda Q:ponpu(Q),X[0],b+5.9,.03); share.put(P,"はしごの車",lambda Q:ponpu(Q,1),X[1],b+6.0,.03); kyukyu(P,X[3],b+6.3,0)
    for k,x in ((0,X[0]),(1,X[1])):                                          # 腹に署の名
        for s in(1,-1): Q=kit.Put(P.M,*P.p(x+s*1.158,b+5.9+(2.45 if k==0 else 3.0),0)[:2],math.atan2(P.s,P.c)-s*math.pi/2,P.z); omote.text(Q,"看板_白","ナシノ",.42,1.42,.24,.004)
    # 奥の壁: 服とヘルメット、黒板。右の壁: ホースの棚。すべり棒
    m=int((X[2]+1.6-lo-.6)/.72); [fuku(P,lo+.7+.72*i,b,r) for i in range(m) if r.random()<.9]; P.box("木",X[3]-1.5,X[3]+1.5,b,b+.05,1.2,2.4,bottom=True); P.front("葉_暗",X[3]-1.44,X[3]+1.44,1.26,2.34,b+.052); [P.front("看板_白",X[3]-1.3+.52*i,X[3]-1.3+.52*i+r.uniform(.2,.42),2.12-.17*j,2.145-.17*j,b+.054) for i in range(5) for j in range(5) if r.random()<.75]; tokei(P,X[3],b,2.95,1)
    px,py=X[2]+.2,b+2.2; drum(P,"車_銀",px,py,.045,.045,.03,C+.0,12,False); drum(P,"布_青",px,py,.8,.8,.03,.12,22); drum(P,"鉄",px,py,.62,.62,C-.012,C-.004,22,False); P.poly("鉄",[(px+.62*math.cos(math.tau*i/22),py+.62*math.sin(math.tau*i/22),C-.006) for i in range(22)][::-1]); [bar(P,"看板_黄",(px+.66*math.cos(math.tau*i/22),py+.66*math.sin(math.tau*i/22),C-.02),(px+.66*math.cos(math.tau*(i+1)/22),py+.66*math.sin(math.tau*(i+1)/22),C-.02),.03,5) for i in range(22)]
    for j in range(3):                                                       # ホースの棚
        z=.35+.62*j; P.box("鉄_灰",hi-.55,hi-.02,b+.6,b+4.4,z-.03,z,bottom=True); [(drum2(P,"布_白" if (i+j)%4 else "布_黄",hi-.50,b+.95+.52*i,z+.24,.235,.09,1,18),drum2(P,"車_銀",hi-.505,b+.95+.52*i,z+.24,.06,.10,1,10)) for i in range(7) if r.random()<.9]
    [bar(P,"鉄_灰",(hi-u,b+v,0),(hi-u,b+v,2.2),.02,4) for u in(.53,.04) for v in(.6,2.5,4.4)]
    [drum(P,"看板_赤",X[2]-1.5+.32*i,t-.9,.09,.09,.03,.62,10) for i in range(4)]; [P.box("看板_赤",X[2]+.6+.34*i,X[2]+.86+.34*i,b+5.0,b+5.4,.03,.45) for i in range(3)]; [drum(P,"橙",X[2]-1.2,t-2.4,.17-.0,.17,.03+.12*k,.07+.12*k,12) or drum(P,"橙",X[2]-1.2,t-2.4,.13,.04,.07+.12*k,.55+.12*k,12) for k in range(4)]
    # 前庭: 旗の柱、車、鏡
    [drum(P,"車_銀",x1+2+1.2*i,y1+1.2,.06,.035,0,9-.7*(i%2),10) for i in range(3)]; [kit.car(P,x1+4.2+2.8*i,y0+5.0,random.Random(f"消の車{i}")) for i in range(int((w/2-x1-5)/2.8)) if i%3]; shisetsu.trees(P,L,[(w/2-1.8,d/2-2),(-w/2+2,-d/2+2.5)],r,(5,7)); michi.vending(P,ex+3.6 if ex+4.4<x1 else x1-.7,y1+.45,random.Random(4))
