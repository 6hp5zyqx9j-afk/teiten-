"""コンビニの中。同じ品が3つ4つずつ並ぶ棚、硝子戸の冷蔵ケース、弁当の棚、レジと揚げ物のケース、複写機と現金の機械、雑誌。
   棚は90cmごとの形を使い回す（share.put）。どれも +Y がお客の側"""
import math,random
import omote,share
from michi import drum,bar
C=omote.GOODS+("布_桃","布_青","葉_明"); W=.9
def bottle(P,m,x,y,z,h=.21,r=.032): drum(P,m,x,y,r,r,z,z+h*.62,6,False); drum(P,m,x,y,r,.012,z+h*.62,z+h*.86,6,False); drum(P,"看板_白",x,y,.014,.014,z+h*.86,z+h,5); drum(P,"看板_白",x,y,r*1.02,r*1.02,z+h*.22,z+h*.46,6,False)
def can(P,m,x,y,z,h=.122): drum(P,m,x,y,.031,.031,z,z+h,8,False); drum(P,"車_銀",x,y,.031,.026,z+h,z+h+.004,8)
def cup(P,m,x,y,z): drum(P,m,x,y,.038,.05,z,z+.095,9,False); drum(P,"看板_白",x,y,.053,.053,z+.095,z+.10,9); drum(P,"看板_白",x,y,.0435,.0475,z+.035,z+.062,9,False)
def bag(P,m,x,y,z,w=.13,h=.19):
    f=lambda u,v,t:(x+u*w/2,y+v,z+t*h); a,b,c,d=(-1,-.005,1),(1,-.005,1),(.96,.035,.55),(-.96,.035,.55); P.poly(m,[f(*a),f(*b),f(*c),f(*d)][::-1] if 0 else [f(*d),f(*c),f(*b),f(*a)][::-1]); P.poly(m,[f(-.96,.035,.55),f(.96,.035,.55),f(.9,.02,0),f(-.9,.02,0)]); P.poly("看板_白",[f(-.6,.036,.62),f(.6,.036,.62),f(.6,.0365,.42),f(-.6,.0365,.42)])
    for s in(1,-1): P.poly(m,[f(s,-.005,1),f(.96*s,.035,.55),f(.9*s,.02,0),f(.9*s,-.03,0),f(.96*s,-.035,.55)][::s])
def box(P,m,x,y,z,w=.11,h=.17,d=.05): P.box(m,x-w/2,x+w/2,y-d,y,z,z+h); P.front("看板_白",x-w*.36,x+w*.36,z+h*.55,z+h*.82,y+.001); P.front("鉄",x-w*.3,x+w*.1,z+h*.25,z+h*.30,y+.001)
def bento(P,m,x,y,z): P.box("鉄",x-.1,x+.1,y-.15,y,z,z+.035); P.poly("看板_白",[(x-.09,y-.14,z+.037),(x,y-.14,z+.037),(x,y-.01,z+.037),(x-.09,y-.01,z+.037)]); P.poly(m,[(x+.005,y-.14,z+.037),(x+.09,y-.14,z+.037),(x+.09,y-.01,z+.037),(x+.005,y-.01,z+.037)])
def onigiri(P,m,x,y,z): P.poly("鉄",[(x-.045,y,z),(x+.045,y,z),(x,y,z+.08)]); P.poly("看板_白",[(x-.02,y+.001,z+.045),(x+.02,y+.001,z+.045),(x,y+.001,z+.08)]); [P.poly("看板_白",[(x+.045*s,y,z),(x+.045*s,y-.03,z),(x,y-.03,z+.08),(x,y,z+.08)][::s]) for s in(1,-1)]; P.front(m,x-.015,x+.015,z+.01,z+.03,y+.002)
KIND=dict(麺=((cup,.112,.105),),菓子=((bag,.145,.10),),日用品=((box,.125,.09),),飲み物=((bottle,.072,.075),(can,.07,.075)),パン=((bag,.17,.12),),弁当=((bento,.215,.17),(onigiri,.105,.07)))
def row(P,kind,x0,x1,y,z,r,deep=2):
    """1段。同じ品を3つから5つずつ"""
    x=x0
    while x<x1-.05:
        f,s,b=r.choice(KIND[kind]); m=r.choice(C); n=r.randint(3,5); ex=dict(h=r.uniform(.15,.2)) if f is bag else dict(h=r.uniform(.11,.23)) if f is box else {}
        for i in range(n):
            if x+s>x1+.004: x=x1; break
            if r.random()>.05: [f(P,m,x+s/2,y-b*j,z,**ex) for j in range(deep if r.random()>.12 else 1)]
            x+=s
def price(P,x0,x1,y,z,r): P.box("サッシ",x0,x1,y-.012,y,z-.045,z,bottom=True); [P.front(r.choice(("看板_白","看板_白","看板_黄")),x0+.05+.145*i,x0+.12+.145*i,z-.038,z-.007,y+.001) for i in range(int((x1-x0)/.145))]
def tana(kind,v):
    """両がわの棚の、片がわ90cm"""
    def make(P):
        r=random.Random(f"棚/{kind}/{v}"); a,b=-W/2,W/2; P.box("サッシ",a,b,0,.42,0,.17); P.box("布_白",a,b,-.01,.012,.17,1.5)
        for z,d in((.20,.42),(.56,.38),(.89,.34),(1.21,.30)): P.box("布_白",a,b,0,d,z-.02,z,bottom=True); price(P,a,b,d+.012,z,r); row(P,kind,a+.02,b-.02,d-.055,z,r,3 if d>.4 else 2)
    return make
def reizo(v):
    """硝子戸の冷蔵ケース 75cm"""
    def make(P):
        r=random.Random(f"冷蔵/{v}"); a,b=-.375,.375; P.box("壁_灰",a,b,0,.62,0,.2); P.box("壁_灰",a,b,0,.7,2.02,2.3,bottom=True); P.front("布_白",a,b,.2,2.02,.02); P.front("店の灯_夜通し",a+.02,b-.02,2.06,2.26,.702)
        for z in(.24,.58,.92,1.26,1.60): P.box("サッシ",a,b,.02,.60,z-.015,z,bottom=True); price(P,a+.03,b-.03,.61,z,r); row(P,"飲み物",a+.04,b-.04,.55,z,r,2)
        for x,y in((a,a+.035),(b-.035,b)): P.box("鉄",x,y,.64,.70,.2,2.02)
        P.box("鉄",a,b,.64,.70,.2,.26); P.box("鉄",a,b,.64,.70,1.96,2.02,bottom=True); P.front("硝子",a+.035,b-.035,.26,1.96,.67); s=1 if v%2 else -1; P.box("車_銀",*sorted((s*.29,s*.31)),.72,.75,.85,1.35,bottom=True)
    return make
def hira(v):
    """弁当とおにぎりの、戸の無い冷たい棚 90cm"""
    def make(P):
        r=random.Random(f"弁当/{v}"); a,b=-W/2,W/2; P.box("布_白",a,b,0,.72,0,.42); P.front("布_白",a,b,.42,2.05,.05); P.box("布_白",a,b,0,.55,2.05,2.3,bottom=True); P.front("店の灯_夜通し",a,b,2.09,2.26,.552)
        for z,d in((.45,.70),(.85,.52),(1.22,.46),(1.58,.40)): P.box("サッシ",a,b,.05,d,z-.02,z,bottom=True); price(P,a,b,d+.012,z,r); row(P,"弁当" if z<1.3 else "パン",a+.02,b-.02,d-.03,z,r,3 if z<.5 else 2)
    return make
def regi(P):
    """勘定の機械。お客は +Y、店の人は -Y"""
    P.box("鉄",-.2,.2,-.2,.16,0,.09); P.box("鉄",-.03,.03,-.03,.03,.09,.24); q=lambda x,t:(x,.02-.05*t,.22+.24*t); P.poly("鉄",[q(-.17,0),q(.17,0),q(.17,1),q(-.17,1)]); f=lambda x,t:(x,-.0-.05*t,.22+.24*t); P.poly("看板_青",[f(-.16,.05),f(.16,.05),f(.16,.95),f(-.16,.95)][::-1]); P.box("看板_白",.24,.4,-.1,.08,0,.13); P.box("車_銀",-.5,-.26,-.02,.16,0,.02)
def ageru(P):
    """揚げ物のケース"""
    P.box("車_銀",-.4,.4,-.22,.22,0,.08); P.box("車_銀",-.4,.4,-.22,.22,.56,.62,bottom=True); [P.box("車_銀",x-.012,x+.012,y-.012,y+.012,.08,.56) for x in(-.388,.388) for y in(-.208,.208)]; P.poly("店の灯_夜通し",[(-.3,-.05,.558),(.3,-.05,.558),(.3,.05,.558),(-.3,.05,.558)][::-1]); P.front("硝子",-.376,.376,.08,.56,.21); r=random.Random(4)
    for z in(.09,.32): P.box("鉄_灰",-.37,.37,-.19,.19,z-.01,z,bottom=True); [drum(P,r.choice(("素焼き","壁_茶","橙")),-.3+.12*i,-.1+.12*j,.045,.03,z,z+r.uniform(.03,.05),7) for i in range(6) for j in range(3) if r.random()<.75]
def fukusha(P):
    """複写機"""
    P.box("壁_白",-.32,.32,-.32,.3,0,.92); P.box("鉄_灰",-.33,.33,-.33,.31,.92,1.0); P.box("鉄",-.2,.12,.3,.36,.98,1.2,bottom=True); P.front("看板_青",-.18,.10,1.0,1.18,.362); [P.front("鉄_灰",-.28,.28,.12+.24*i,.13+.24*i,.301) for i in range(3)]; P.box("看板_白",.33,.5,-.25,.1,.62,.65,bottom=True)
def genkin(P):
    """現金の機械"""
    P.box("看板_青",-.3,.3,-.32,.2,0,1.5); P.box("看板_白",-.3,.3,-.32,.28,0,.95); P.front("鉄",-.18,.18,1.06,1.34,.202); P.front("看板_緑",-.16,.16,1.08,1.32,.204); P.poly("鉄_灰",[(-.2,.05,.953),(.2,.05,.953),(.2,.24,.953),(-.2,.24,.953)]); [P.box(m,.215*s-.03,.215*s+.03,.2,.215,1.1,1.16,bottom=True) for s,m in((1,"看板_緑"),(-1,"鉄"))]
def kago(P):
    """買い物かごの山"""
    [P.box("看板_緑",-.22-.012*(i%2),.22+.012*(i%2),-.15,.15,.05+.05*i,.09+.05*i,bottom=True) for i in range(8)]; P.box("鉄_灰",-.24,.24,-.17,.17,0,.05); [P.poly("鉄",[(-.2,-.13,.455),(.2,-.13,.455),(.2,.13,.455),(-.2,.13,.455)])]
def tabako(P):
    """レジの後ろの、細かい箱の棚"""
    r=random.Random(9); P.box("布_白",-1.0,1.0,0,.12,1.0,2.2,bottom=True)
    for j in range(5): z=1.05+.22*j; P.box("サッシ",-.98,.98,.12,.2,z-.012,z,bottom=True); [P.box(r.choice(C),-.96+.0645*i,-.904+.0645*i,.125,.19,z,z+.088) for i in range(30)]
def naka(P,x0,x1,y0,y1,z,r,da,db,F):
    """F は床の高さ。da..db は入口"""
    import shisetsu,tenpo
    S=lambda n,f,x,y,a=0,h=0: share.put(P,"コンビニ/"+n,f,x,y,F+h,a)
    a,b=x0+.12,x1-3.0; n=int((b-a)/.75); k=max(2,int(n*.6)); x=a+.375
    o=r.randrange(5)
    for i in range(k): v=(o+i*2)%5; S(f"冷蔵{v}",reizo(v),x,y0+.03); x+=.75
    x+=.09-.0; m=int((b-(x-.375))/W); P.box("布_白",x-.465,x-.375,y0+.02,y0+.72,F,2.3)
    for i in range(m): v=(o+i)%3; S(f"弁当{v}",hira(v),x+.075,y0+.03); x+=W
    y=y0+2.6; a,b=x0+1.4,x1-3.4; m=int((b-a)/W); a+=(b-a-m*W)/2; j=0
    while y<y1-2.2 and m>=2:
        for s in(1,-1):
            kind=("菓子","麺","パン","日用品")[(j+(s<0))%4]
            o=r.randrange(4)
            for i in range(m): v=(o+i)%4; S(f"{kind}{v}",tana(kind,v),a+W*(i+.5),y,0 if s>0 else math.pi)
        for x,o in((a,-1),(a+m*W,1)): P.box("布_白",*sorted((x,x+.03*o)),y-.42,y+.42,F,1.5)
        y+=2.1; j+=1
    ya,yb=y0+2,y1-1.4; P.box("壁_クリーム",x1-2.6,x1-1.9,ya,yb,F,F+.93,"壁_白"); P.box("看板_緑",x1-2.612,x1-2.6,ya,yb,F+.62,F+.74,bottom=True)       # レジの台。お客は x の小さい側
    q=[ya+(yb-ya)*t for t in((.32,.72) if yb-ya>3 else (.5,))]; [S("レジ",regi,x1-2.2,v,math.pi/2,.93) for v in q]; S("揚げ物",ageru,x1-2.3,ya+(yb-ya)*(.52 if len(q)>1 else .85),math.pi/2,.93); [S("たばこの棚",tabako,x1-.02,v,math.pi/2) for v in([ya+1.05,ya+3.1] if yb-ya>4 else [(ya+yb)/2])]
    x=da-(db-da)/2-.4; j=0
    while x-.66>x0+.1:                                                       # 入口の側から、雑誌の台が4つ、その先はアイスの箱
        (share.put(P,"雑誌の台",tenpo.rack,x,y1-.42,F,math.pi) if j<4 else share.put(P,"アイスの箱",tenpo.ice,x,y1-.45,F,math.pi)); x-=1.28; j+=1
    S("かご",kago,da-.32,y1-.75,math.pi/2) ; u=db+.75
    for nme,f in(("現金の機械",genkin),("複写機",fukusha)):
        if u+.35<x1-1.2: S(nme,f,u,y1-.45,math.pi); u+=.85
