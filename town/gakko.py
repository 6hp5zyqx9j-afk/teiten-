"""学校の校舎と体育館。中まで歩ける。どの学校も同じ作り（9mほどの間が並ぶ片廊下）で、教室の中身は階と場所で変わる
   校舎 kousha: 原点は建物の真ん中、+y が校庭。裏（-y）が廊下、表が教室。真ん中の間が昇降口、そのとなりと、右のはしが階段と手洗い
   体育館 taiiku: 原点は真ん中、+y が入口、-y が舞台"""
import math,random
import omote,share
from michi import bar,drum
from yuya import wall,sash
from hoiku import tokei,marui,e_,IRO
F0,FH=.4,3.7; D=5.; YC=-2.45; T=.10; ZC=3.02                                   # 1階の床、階の高さ、奥行の半分、廊下の境、天井の高さ
SW=3.6                                                                    # 階段の間の幅
def plan(n,fl):
    """間ごとの使い道。[階][間]"""
    c=n//2; top=["理科室","音楽室","図工室","図書室"]; G=[["教室"]*n for _ in range(fl)]
    for f in range(fl): G[f][c+1]="階段"; G[f][n-1]="階段" if n>=7 else G[f][n-1]
    G[0][c]="昇降口"; G[0][c-1]="職員室"; G[0][c-2]="保健室" if c>=2 else "教室"
    if fl>1: G[1][c]="図書室"
    for i,k in zip([c]+[j for j in(0,c+2,1) if 0<=j<n and G[fl-1][j]=="教室"],top): 
        if fl>2 and k!="図書室": G[fl-1][i]=k
    return G
# ---- 使い回す家具
def tsukue(P):
    P.box("木",-.32,.32,-.22,.22,.66,.685,bottom=True); P.box("鉄_灰",-.29,.29,-.19,.19,.54,.555,bottom=True); [bar(P,"車_銀",(a*.28,b*.18,.02),(a*.28,b*.18,.66),.012,4) for a in(-1,1) for b in(-1,1)]; [bar(P,"車_銀",(a*.28,-.2,.03),(a*.28,.2,.03),.012,4) for a in(-1,1)]
def isu(P): P.box("木",-.19,.19,-.19,.17,.39,.41,bottom=True); P.box("木",-.19,.19,-.22,-.205,.58,.76,bottom=True); [bar(P,"車_銀",(a*.17,b*.17,0),(a*.17,b*.17-(.04 if b<0 else 0),.39 if b>0 else .74),.011,4) for a in(-1,1) for b in(-1,1)]
def kyoutaku(P): P.box("木",-.55,.55,-.25,.25,0,.92); P.box("鼻_茶",-.6,.6,-.3,.3,.92,.96,bottom=True); P.box("看板_白",-.3,.1,-.12,.16,.96,.975); P.box("看板_赤",.2,.34,-.1,.1,.96,.98)
def rokka(P):
    """うしろのランドセル棚。幅1.8m、3段"""
    P.box("木",-.9,.9,-.4,-.38,0,1.05); [P.box("木",x-.01,x+.01,-.38,0,0,1.05) for x in[-.89+.356*i for i in range(6)]]; [P.box("木",-.9,.9,-.38,0,z,z+.02,bottom=True) for z in(.0,.34,.69,1.03)]
def ransel(m): return lambda P:(P.box(m,-.12,.12,-.18,.0,0,.24),P.box(m,-.115,.115,0,.02,.02,.22),P.box("車_銀",-.02,.02,.02,.025,.03,.06))
def geta(P):
    """下駄箱。両側から使う。長さ1.8m（y）、幅 .7"""
    P.box("木",-.35,.35,-.9,.9,0,.08); P.box("木",-.35,.35,-.9,.9,1.42,1.45,bottom=True); P.box("戸袋",-.01,.01,-.9,.9,.08,1.42); [P.box("木",-.35,.35,y-.008,y+.008,.08,1.42) for y in[-.892+.2975*i for i in range(7)]]
    r=random.Random(4)
    for j in range(6):
        z=.08+.2233*j; P.box("木",-.35,.35,-.9,.9,z-.006,z+.008,bottom=True)
        for i in range(6):
            for s in(-1,1): r.random()<.7 and [P.box("看板_白" if r.random()<.6 else r.choice(("布_紺","看板_赤","布_桃","車_黒")),*sorted((s*.10,s*.31)),y-.035,y+.035,z+.01,z+.075) for y in(-.79+.2975*i,-.70+.2975*i)]
def piano(P):
    """グランドピアノ"""
    q=[(-.75,.5),(.75,.5),(.75,.1),(.62,-.3),(.3,-.6),(.05,-1.2),(-.3,-1.45),(-.65,-1.35),(-.75,-1.0)]; P.poly("車_黒",[(x,y,1.0) for x,y in q][::-1]); P.poly("車_黒",[(x,y,.66) for x,y in q]); [P.poly("車_黒",[(*b,.66),(*a,.66),(*a,1.0),(*b,1.0)]) or P.poly("車_黒",[(*a,.66),(*b,.66),(*b,1.0),(*a,1.0)]) for a,b in zip(q,q[1:]+q[:1])]
    P.box("車_黒",-.75,.75,.5,.72,.62,.72,bottom=True); P.box("布_白",-.62,.62,.53,.70,.72,.735); [P.box("車_黒",-.6+.0482*i-.007,-.6+.0482*i+.007,.53,.62,.735,.747) for i in range(26) if i%7 not in(2,6)]; [bar(P,"車_黒",(x,y,0),(x,y,.66),.04,6) for x,y in((-.62,.4),(.62,.4),(-.35,-1.2))]; P.box("車_黒",-.32,.32,1.0,1.32,.42,.5,bottom=True); [bar(P,"車_黒",(a*.27,b,0),(a*.27,b,.42),.02,4) for a in(-1,1) for b in(1.05,1.27)]
def jikken(P):
    """理科の実験台"""
    P.box("壁_灰",-.85,.85,-.5,.5,0,.72); P.box("車_黒",-.95,.95,-.6,.6,.72,.77,bottom=True); P.box("車_銀",.5,.88,-.25,.25,.771,.773); bar(P,"車_銀",(.86,0,.77),(.86,0,1.05),.014,5); bar(P,"車_銀",(.86,0,1.05),(.68,0,1.03),.014,5)
    [share_isu(P,x,y) for x in(-.55,.05) for y in(-.85,.85)]
def share_isu(P,x,y): P.box("木",x-.15,x+.15,y-.15,y+.15,.42,.46,bottom=True); [bar(P,"鉄_灰",(x+a*.12,y+b*.12,0),(x+a*.12,y+b*.12,.42),.012,4) for a in(-1,1) for b in(-1,1)]
def hone(P):
    """人の骨の模型"""
    b=lambda p,q,r=.014: bar(P,"看板_白",p,q,r,5); bar(P,"鉄",(0,-.1,.05),(0,-.1,1.75),.012,5); P.box("鉄",-.2,.2,-.28,.1,0,.05); b((0,0,.95),(0,0,1.45),.02); [P.box("看板_白",-.15+.006*i,.15-.006*i,-.05,.07,1.14+.05*i,1.155+.05*i,bottom=True) for i in range(6)]; P.box("看板_白",-.12,.12,-.05,.05,.88,.96,bottom=True)
    drum(P,"看板_白",0,.01,.05,.085,1.50,1.60,10); drum(P,"看板_白",0,.01,.085,.06,1.60,1.70,10); [drum(P,"鉄",x,.075,.014,.014,1.58,1.61,6) for x in(-.03,.03)]
    for s in(-1,1): b((s*.17,0,1.42),(s*.2,0,1.14)); b((s*.2,0,1.14),(s*.2,.05,.9)); b((0,0,1.43),(s*.17,0,1.42)); b((s*.09,0,.9),(s*.1,0,.5),.018); b((s*.1,0,.5),(s*.1,0,.1)); P.box("看板_白",s*.1-.03,s*.1+.03,-.03,.15,.05,.08)
def hondana(P):
    """本棚。幅1.8m、両側から。低い"""
    P.box("木",-.9,.9,-.28,.28,0,.06); P.box("木",-.9,.9,-.28,.28,1.2,1.23,bottom=True); P.box("木",-.9,.9,-.01,.01,.06,1.2); [P.box("木",x-.01,x+.01,-.28,.28,.06,1.2) for x in(-.89,0,.89)]; r=random.Random(9); C=IRO+("布_白","壁_茶","布_紺","壁_薄緑","看板_白")
    for j in range(3):
        z=.06+.38*j; P.box("木",-.9,.9,-.28,.28,z,z+.015,bottom=True)
        for s in(-1,1):
            x=-.87
            while x<.84: w=r.uniform(.025,.055); h=r.uniform(.2,.31); (P.box(r.choice(C),x,x+w-.002,*sorted((s*.06,s*r.uniform(.22,.26))),z+.015,z+.015+h) if r.random()<.93 and abs(x+w/2)>.03 else 0); x+=w
def tsukue6(P): P.box("木",-.9,.9,-.45,.45,.66,.70,bottom=True); [bar(P,"木",(a*.8,b*.36,0),(a*.8,b*.36,.66),.03,6) for a in(-1,1) for b in(-1,1)]; [share_isu(P,x,y) for x in(-.55,0,.55) for y in(-.68,.68)]
def jimu(P):
    P.box("壁_灰",-.6,.6,-.35,.35,.68,.72,bottom=True); P.box("壁_灰",.2,.58,-.33,.33,.05,.68); [bar(P,"鉄_灰",(-.57,y,0),(-.57,y,.68),.018,5) for y in(-.32,.32)]; P.box("鉄",-.3,.12,.1,.13,.82,1.1,bottom=True); P.box("鉄",-.12,-.06,.1,.16,.72,.84); P.box("鉄",-.28,.08,-.18,-.05,.72,.735); r=random.Random(2); [P.box(r.choice(IRO+("看板_白","布_白")),.2+.05*i,.245+.05*i,.05,.31,.72,.72+r.uniform(.22,.3)) for i in range(7)]; [P.box(m,.22,.48,-.28,-.06,.72+.02*i,.738+.02*i) for i,m in enumerate(("看板_白","布_青","看板_白"))]
    P.box("布_紺",-.3,.14,-.95,-.52,.42,.48,bottom=True); P.box("布_紺",-.28,.12,-.99,-.95,.55,.95,bottom=True); bar(P,"鉄",(-.08,-.73,.05),(-.08,-.73,.42),.025,6); [bar(P,"鉄",(-.08,-.73,.06),(-.08+.27*math.cos(a),-.73+.27*math.sin(a),.03),.015,4) for a in[math.tau*i/5 for i in range(5)]]
def bed(P): P.box("車_銀",-.5,.5,-1,1,.34,.38,bottom=True); P.box("布_白",-.48,.48,-.97,.97,.38,.52); P.box("布_白",-.3,.3,.6,.92,.52,.6); P.box("布_青",-.5,.5,-.95,.45,.52,.57); [bar(P,"車_銀",(a*.47,b*.97,0),(a*.47,b*.97,.8),.018,5) for a in(-1,1) for b in(-1,1)]; [bar(P,"車_銀",(-.47,b*.97,.8),(.47,b*.97,.8),.018,5) for b in(-1,1)]
def nagashi(P):
    """廊下の水道。長さ2.4m、じゃ口6つ。+y が使う側"""
    P.box("タイル_灰",-1.2,1.2,-.25,.25,0,.72); P.box("浴室床",-1.14,1.14,-.2,.2,.721,.723); P.box("タイル_灰",-1.2,1.2,-.25,-.2,.72,1.25); [(bar(P,"車_銀",(x,-.2,1.0),(x,-.04,.98),.014,5),bar(P,"車_銀",(x,-.04,.98),(x,-.04,.93),.012,5)) for x in[-1+.4*i for i in range(6)]]; [P.box(c,x-.035,x+.035,-.19,-.13,.85,.9,bottom=True) for x,c in((-.8,"看板_黄"),(0,"布_桃"),(.8,"看板_黄"))]; P.front("鏡",-1.1,1.1,1.35,1.8,-.235)
def lamp(P,x,y,z,w=1.2,d=.22): P.box("壁_白",x-w/2-.03,x+w/2+.03,y-d/2-.03,y+d/2+.03,z-.07,z); P.poly("店の灯",[(x-w/2,y+d/2,z-.071),(x+w/2,y+d/2,z-.071),(x+w/2,y-d/2,z-.071),(x-w/2,y-d/2,z-.071)])
def kokuban(P,x,y0,y1,z,o):
    """x の壁の黒板"""
    b=lambda m,k0,k1,a,c,s,e: P.box(m,*sorted((x+o*k0,x+o*k1)),a,c,s,e,bottom=True); b("木",0,.04,y0,y1,z,z+1.2); P.side("葉_暗",y0+.05,y1-.05,z+.05,z+1.15,x+o*.041,o); b("木",0,.12,y0,y1,z-.04,z); [b(c,.05,.065,y0+.3+.12*i,y0+.37+.12*i,z,z+.013) for i,c in enumerate(("看板_白","看板_黄","看板_赤"))]; b("布_青",.04,.1,y1-.5,y1-.34,z,z+.05)
# ---- 部屋の中身
def kyoshitsu(P,x0,x1,z,r,kumi=0):
    """教室。黒板は x の大きい側（表から見て左）"""
    kokuban(P,x1-T,-.9,3.1,z+.85,-1); share.put(P,"教卓",kyoutaku,x1-1.35,1.1,z,math.pi/2);
    X=[x1-2.7-.98*i for i in range(5)]; Y=[-1.35+.98*j for j in range(6)]
    for i,x in enumerate(X):
        for y in Y:
            if x<x0+1.7: continue
            share.put(P,"学校の机",tsukue,x+r.uniform(-.03,.03),y+r.uniform(-.03,.03),z,-math.pi/2+r.uniform(-.03,.03)); share.put(P,"学校のいす",isu,x-.36+r.uniform(-.08,.05),y+r.uniform(-.04,.04),z,-math.pi/2+r.uniform(-.1,.1))
            if r.random()<.25: P.box(r.choice(("看板_白","布_青","布_桃","看板_黄")),x-.12,x+.06,y-.1,y+.12,z+.686,z+.70)
    for i in range(3):
        y=-1.2+1.85*i; share.put(P,"ランドセル棚",rokka,x0+T+.40,y,z,-math.pi/2); [r.random()<.75 and share.put(P,"ランドセル"+c,ransel(c),x0+T+.30,y-.712+.356*k,z+.021+.346*j,-math.pi/2+r.uniform(-.1,.1)) for j in range(3) for k in range(5) for c in(r.choice(("看板_赤","車_黒","布_紺","壁_茶","布_桃","布_青")),)]
    P.box("木",x0+T,x0+T+.02,-2.1,4.2,z+1.25,z+2.45,bottom=True); P.side("壁_薄緑",-2.06,4.16,z+1.29,z+2.41,x0+T+.021,1); [e_(P,"x",x0+T+.022,-1.65+.72*i,z+1.58+.55*j,.6,r,1) for i in range(8) for j in range(2) if r.random()<.93]
    P.side("看板_白",1.1-.45,1.1+.45,z+2.25,z+2.62,x1-T-.012,-1); P.side("鉄",1.1-.3,1.1+.3,z+2.40,z+2.47,x1-T-.014,-1); P.box("木",x1-T-.05,x1-T,2.2,2.6,z+2.3,z+2.6,bottom=True); marui_x(P,x1-T-.02,-.4,z+2.45)
    P.box("鉄_灰",x0+.12,x0+.62,4.35,4.85,z,z+1.75); [lamp(P,x,y,z+ZC) for x in((x0+x1)/2-2.3,(x0+x1)/2,(x0+x1)/2+2.3) for y in(-.6,2.6)]; tele(P,x1-.6,4.1,z)
def marui_x(P,x,y,z,o=-1):
    for m,R,k in(("木",.19,0),("看板_白",.165,.004)): P.poly(m,[(x+o*k,y+R*math.cos(math.tau*i/20),z+R*math.sin(math.tau*i/20)) for i in range(20)][::o])
    for l,a,w in((.09,2.3,.01),(.14,.9,.007)): c,s=math.cos(a),math.sin(a); q=[(x+o*.008,y+p*c-k*s,z+p*s+k*c) for p,k in((-.02,-w),(l,-w),(l,w),(-.02,w))]; P.poly("鉄",q); P.poly("鉄",q[::-1])
def tele(P,x,y,z): P.box("鉄_灰",x-.35,x+.35,y-.25,y+.25,z,z+.05); [bar(P,"鉄_灰",(x+a*.32,y+b*.22,z),(x+a*.32,y+b*.22,z+1.1),.015,4) for a in(-1,1) for b in(-1,1)]; P.box("鉄_灰",x-.35,x+.35,y-.25,y+.25,z+1.08,z+1.1,bottom=True); P.box("鉄",x-.03,x+.03,y-.5,y+.5,z+1.2,z+1.78,bottom=True); P.box("鉄",x-.08,x+.08,y-.1,y+.1,z+1.1,z+1.2); P.side("窓_昼",y-.47,y+.47,z+1.23,z+1.75,x-.031,-1)
def heya(P,k,x0,x1,z,r):
    cx=(x0+x1)/2; L4=lambda: [lamp(P,x,y,z+ZC) for x in(cx-2.3,cx,cx+2.3) for y in(-.6,2.6)]
    if k=="教室": return kyoshitsu(P,x0,x1,z,r)
    L4()
    if k=="職員室":
        for i in range(4):
            for j in range(2): x=x0+1.9+1.25*i+.35; y=.55+2.35*j-.35; share.put(P,"先生の机",jimu,x,y-.36,z,0); share.put(P,"先生の机",jimu,x,y+.36,z,math.pi)
        kokuban(P,x1-T,-.3,3.3,z+.95,-1); [P.box("鉄_灰",x0+T,x0+T+.42,-1.6+1.0*i,-.62+1.0*i,z,z+1.8) for i in range(5)]; [P.box(r.choice(IRO+("看板_白",)),x1-.55,x1-.2,-2.2+.09*i,-2.12+.09*i,z+.9,z+1.2) for i in range(9)]; P.box("壁_灰",x1-.6,x1-T,-2.3,-1.0,z,z+.9)
    elif k=="保健室":
        [share.put(P,"学校の寝台",bed,x0+1.0+1.9*i,3.55,z,0) for i in range(2)]
        for x in(x0+1.95,x0+3.85):
            for i in range(8): a,b=2.3+.31*i,2.3+.31*(i+1); u,v=(.05 if i%2 else 0),(0 if i%2 else .05); q=[(x+u,a,z+.3),(x+v,b,z+.3),(x+v,b,z+2.0),(x+u,a,z+2.0)]; P.poly("布_白",q); P.poly("布_白",q[::-1])
            bar(P,"車_銀",(x,2.3,z+2.02),(x,4.85,z+2.02),.012,5)
        share.put(P,"先生の机",jimu,x1-1.6,2.6,z,math.pi/2); P.box("看板_白",x1-T-.42,x1-T,-1.9,-.3,z,z+1.8); P.side("硝子",-1.85,-.35,z+.8,z+1.75,x1-T-.43,-1); P.box("布_青",x0+.4,x0+2.2,-1.9,-1.3,z+.28,z+.42,bottom=True); P.box("木",x0+.42,x0+2.18,-1.88,-1.32,z,z+.28); P.box("壁_灰",cx+.4,cx+.8,-2.2,-1.8,z,z+.06); bar(P,"車_銀",(cx+.6,-2.2,z),(cx+.6,-2.2,z+2.0),.03,6); P.box("車_銀",cx+.48,cx+.72,-2.25,-1.95,z+1.45,z+1.48,bottom=True)      # 身長計
        P.front("看板_白",cx+1.4,cx+1.8,z+1.1,z+2.0,YC+T+.012); [P.front("鉄",cx+1.6-.012*(7-i),cx+1.6+.012*(7-i),z+1.92-.12*i-.012*(7-i),z+1.92-.12*i,YC+T+.014) for i in range(7)]      # 目の検査の表
    elif k=="図書室":
        [share.put(P,"図書室の棚",hondana,x0+1.6+2.2*i,y,z,0) for i in range(2) for y in(-.5,1.3,3.1)]; [share.put(P,"図書室の机",tsukue6,x1-1.8,y,z,0) for y in(.0,2.6)]; P.box("木",x0+T,x0+T+.3,-1.6,4.6,z,z+1.9); P.side("戸袋",-1.56,4.56,z+.05,z+1.86,x0+T+.301,1)
        for j in range(5):
            y=-1.55; zz=z+.06+.365*j; P.box("木",x0+T+.3,x0+T+.32,-1.6,4.6,zz-.02,zz+.01,bottom=True)
            while y<4.5: w=r.uniform(.03,.07); P.box(r.choice(IRO+("布_白","壁_茶","布_紺","看板_白","壁_薄緑")),x0+T+.30,x0+T+.315,y,y+w-.004,zz+.01,zz+r.uniform(.2,.3)); y+=w
    elif k=="理科室":
        [share.put(P,"実験台",jikken,x0+2.0+2.5*i,-.3+2.6*j,z,0) for i in range(2) for j in range(2)]; share.put(P,"実験台",jikken,x1-1.5,1.0,z,math.pi/2); share.put(P,"骨の模型",hone,x1-.6,4.2,z,math.pi/2); kokuban(P,x1-T,-.9,3.1,z+.95,-1); P.box("木",x0+T,x0+T+.4,-1.8,4.2,z,z+1.9); P.side("硝子",-1.7,4.1,z+.9,z+1.8,x0+T+.41,1); P.side("鼻_茶",-1.7,4.1,z+.95,z+1.8,x0+T+.401,1)
        for i in range(26): P.side(r.choice(("看板_白","壁_茶","瓶","布_青","看板_緑")),-1.6+.21*i,-1.48+.21*i,z+(1.0 if i%2 else 1.42),z+(1.0 if i%2 else 1.42)+r.uniform(.14,.3),x0+T+.405,1)
    elif k=="音楽室":
        share.put(P,"グランドピアノ",piano,x1-1.9,3.0,z,-math.pi/2); kokuban(P,x1-T,-1.8,1.4,z+.85,-1); [P.box("看板_白",x1-T-.045,x1-T-.043,-1.6,1.2,z+1.15+.2*i+.03*j,z+1.153+.2*i+.03*j,bottom=True) for i in range(3) for j in range(5)]; [share.put(P,"学校のいす",isu,x0+1.0+.75*i,-1.5+.75*j,z,-math.pi/2+r.uniform(-.08,.08)) for i in range(6) for j in range(7)]; [e for i in range(6) for e in(P.side("鼻_茶",-1.6+.95*i,-1.0+.95*i,z+2.0,z+2.75,x0+T+.01,1),P.side("壁_クリーム",-1.55+.95*i,-1.05+.95*i,z+2.05,z+2.7,x0+T+.013,1),P.side("車_黒",-1.42+.95*i,-1.18+.95*i,z+2.1,z+2.35,x0+T+.015,1),P.side("素焼き",-1.38+.95*i,-1.22+.95*i,z+2.33,z+2.55,x0+T+.017,1),P.side("看板_白" if i%2 else "壁_灰",-1.41+.95*i,-1.19+.95*i,z+2.49,z+2.6,x0+T+.019,1))]
    elif k=="図工室":
        [share.put(P,"図書室の机",tsukue6,x0+2.0+2.7*i,-.4+2.7*j,z,0) for i in range(2) for j in range(2)]; kokuban(P,x1-T,-.9,3.1,z+.85,-1); share.put(P,"教卓",kyoutaku,x1-1.35,1.1,z,math.pi/2); [e_(P,"x",x0+T+.004,-1.6+.85*i,z+1.0+.62*j,.74,r,1) for i in range(7) for j in range(3)]
def kaidan(P,x0,z,up,down,r):
    """折り返しの階段。x0 から幅 SW。廊下から左で上がり、踊り場で折り返して、右で上の階へ。up: 上へ続く / down: 下から来る"""
    n=11; h=FH/22; t=.27; y0=YC+.55; yl=y0+t*(n-1); xm=x0+SW/2; L=yl+1.45
    if up:
        for i in range(n-1): P.box("段石",x0+T,xm-.06,y0+t*i,yl,z+h*i if i else z,z+h*(i+1)); P.box("看板_緑",x0+T,xm-.06,y0+t*i-.002,y0+t*i+.03,z+h*(i+1)-.02,z+h*(i+1)+.002)
        P.box("段石",x0+T,x0+SW-T,yl,L,z+h*n-.16,z+h*n,bottom=True); P.box("壁_灰",x0+T,xm-.06,yl,yl+.1,z,z+h*n-.16)
        for i in range(n): P.box("段石",xm+.06,x0+SW-T,yl-t*(i+1),yl-t*i,z+h*(n+i)-.12,z+h*(n+i+1),bottom=True) if i<n-1 else 0; (P.box("看板_緑",xm+.06,x0+SW-T,yl-t*i-.03,yl-t*i+.002,z+h*(n+i+1)-.02,z+h*(n+i+1)+.002) if i<n-1 else 0)
        rail=lambda a,b: (bar(P,"木",(xm,a[0],a[1]+.85),(xm,b[0],b[1]+.85),.03,6),[bar(P,"鉄_灰",(xm,a[0]+(b[0]-a[0])*i/9,a[1]+(b[1]-a[1])*i/9),(xm,a[0]+(b[0]-a[0])*i/9,a[1]+(b[1]-a[1])*i/9+.85),.01,4) for i in range(10)]); rail((y0,z+h),(yl,z+h*n)); rail((yl,z+h*n+h),(y0,z+FH))
def toire(P,x0,x1,z,r):
    """手洗い。左右で男女。入口はのれんの無い、あいた口"""
    xm=(x0+x1)/2; wall(P,"x",xm,YC+T,D-T,z,z+ZC,[],"浴室タイル","浴室タイル",.05); P.poly("浴室床",[(x0+T,YC+T,z+.004),(x1-T,YC+T,z+.004),(x1-T,D-T,z+.004),(x0+T,D-T,z+.004)])
    for a,b,m in((x0+T,xm-.05,"布_青"),(xm+.05,x1-T,"布_桃")):
        for i in range(3):
            y=4.75-1.0*(i+1); P.box(m,a,a+1.15,y,y+.025,z+.08,z+1.95,bottom=True); P.box(m,a+1.13,a+1.155,y+.07,y+.72,z+.08,z+1.95,bottom=True); drum(P,"看板_白",a+.45,y+.5,.15,.17,z,z+.38,12); P.box("看板_白",a+.02,a+.2,y+.3,y+.7,z+.3,z+.8)
        P.box(m,a+1.13,a+1.155,4.72,4.75,z+.08,z+1.95,bottom=True); P.box("看板_白",b-.48,b,.4,1.9,z+.62,z+.74,bottom=True); P.side("鏡",.5,1.8,z+1.1,z+1.75,b-.012,-1); [bar(P,"車_銀",(b,y,z+.95),(b-.22,y,z+.93),.012,5) for y in(.75,1.5)]
    lamp(P,(x0+xm)/2,2,z+ZC,.6); lamp(P,(x1+xm)/2,2,z+ZC,.6)
# ---- 校舎
def bays(a): n=round(a/9); return [-a/2+a*i/n for i in range(n+1)]
def kousha(P,a,fl,L,r,O,inn=True):
    """a 長さ、fl 階、O 外の壁の材質。戻す: 間取り"""
    B=bays(a); n=len(B)-1; G=plan(n,fl); c=n//2; xc=(B[c]+B[c+1])/2; h=F0+FH*fl; I="布_白"; g="硝子" if L>2 else "窓_昼"; mid=(B[c]+B[c+1])/2
    P.box("基礎",-a/2-.03,a/2+.03,-D-.03,D+.03,-.25,F0-.02)
    for f in range(fl):
        z=F0+FH*f; zt=z+FH; F_=[]; R=[]
        for i in range(n):
            x0,x1=B[i],B[i+1]
            if f==0 and i==c: F_.append((mid-2.6,mid+2.6,z,z+2.55)); R.append((x0+2.2,x1-2.2,z+1.15,z+2.45)); continue
            if G[f][i]=="階段": F_+=[(x0+1.0,x0+2.6,z+FH/2+.9 if f<fl-1 else z+1.0,z+FH/2+1.6 if f<fl-1 else z+2.3),(x0+SW+.6,x1-.7,z+1.7,z+2.5)]
            else: F_.append((x0+.55,x1-.55,z+.85,z+2.85))
            R+=[(x0+.6,x0+4.1,z+1.1,z+2.55),(x1-4.1,x1-.6,z+1.1,z+2.55)]
        wall(P,"y",D,-a/2,a/2,z if f else 0,zt,F_,O,I,T); wall(P,"y",-D,-a/2,a/2,z if f else 0,zt,R,I,O,T); E=[(-4.2,-3.1,z+1.1,z+2.4)]
        for x,(A,Bm) in((-a/2,(I,O)),(a/2,(O,I))): wall(P,"x",x,-D,D,z if f else 0,zt,E,A,Bm,T); sash(P,"x",x,*E[0],g,1,"サッシ")
        for q in F_:
            if q[2]==z: continue
            sash(P,"y",D,*q,g,max(2,round((q[1]-q[0])/1.95)),"サッシ"); L>=2 and q[1]-q[0]>5 and P.box("サッシ",q[0],q[1],D-.03,D+.03,z+2.2,z+2.25,bottom=True)
        for q in R: sash(P,"y",-D,*q,g,2,"サッシ")
        P.box("壁_灰",-a/2,a/2,D+T,D+.55,z+3.35,z+3.7,bottom=True); L>2 and [P.box("鉄_灰",B[i]+.5,B[i+1]-.5,D+.16,D+.18,z+1.0,z+1.03,bottom=True) for i in range(n) if f and G[f][i]!="階段"]
    P.poly("屋上",[(-a/2,-D,h),(a/2,-D,h),(a/2,D,h),(-a/2,D,h)]); [P.box(O,*q,h,h+1.1,"側溝") for q in((-a/2,a/2,-D-T,-D+.12),(-a/2,a/2,D-.12,D+T),(-a/2,-a/2+.12,-D+.12,D-.12),(a/2-.12,a/2,-D+.12,D-.12))]; [P.box(O,x-.18,x+.18,D+T,D+.36,0,h) for x in B]
    # 真ん中の塔と時計、玄関の屋根
    P.box(O,mid-3,mid+3,D+T,6.6,3.25,h+3.6,"屋上",bottom=True); [P.box(O,*sorted((mid+s*3,mid+s*2.75)),D+T,6.6,0,3.25) for s in(-1,1)]; marui(P,"看板_白",mid,6.62,h+1.9,1.05,1,24); bar(P,"鉄",(mid,6.66,h+1.9),(mid-.35,6.66,h+2.4),.05,4); bar(P,"鉄",(mid,6.66,h+1.9),(mid+.75,6.66,h+2.1),.04,4); P.box("屋根_灰",mid-4.5,mid+4.5,6.6,10,3,3.25,bottom=True); [P.box("壁_灰",mid+x-.15,mid+x+.15,9.5,9.8,0,3) for x in(-4,4)]
    [P.box("側溝",mid-3.4-.3*(2-i),mid+3.4+.3*(2-i),D+T,7.4-.32*i,-.05 if i==0 else F0*i/3-.02,F0*(i+1)/3-.004) for i in range(3)]
    # 入口のガラス戸。真ん中の2枚分があいている
    for x0,x1 in((mid-2.6,mid-.95),(mid+.95,mid+2.6)): sash(P,"y",D,x0,x1,F0+.005,F0+2.15,g,2,"サッシ")
    sash(P,"y",D,mid-2.6,mid+2.6,F0+2.2,F0+2.55,g,4,"サッシ")
    if L<3 or not inn: return G,B
    W="板_脱衣"
    for f in range(fl):
        z=F0+FH*f; S=[i for i in range(n) if G[f][i]=="階段"]; ho=lambda i:(B[i]+T,B[i]+SW-T)      # 階段の穴
        yl=YC+.55+.27*10; hy=(YC+.55,yl+1.45)
        for m,k,wh in((W,z,f>0),(I,z+ZC,f<fl-1)):                              # 床と天井
            Y=[-D+T,hy[0],hy[1],D-T]; X=sorted({-a/2+T,a/2-T,*(v for i in S for v in ho(i))})
            for j in range(3):
                for u,v in zip(X,X[1:]):
                    if wh and j==1 and any(ho(i)[0]-.01<(u+v)/2<ho(i)[1]+.01 for i in S): continue
                    q=[(u,Y[j],k),(v,Y[j],k),(v,Y[j+1],k),(u,Y[j+1],k)]; P.poly(m,q if m==W else q[::-1])
        if f:
            for i in S: u,v=ho(i); [P.box("壁_灰",*q,z-FH+ZC,z,bottom=True) for q in((u,v,hy[0]-.02,hy[0]),(u,v,hy[1],hy[1]+.02),(u-.02,u,*hy),(v,v+.02,*hy))]
        # 廊下と部屋の境
        HH=[]
        for i in range(n):
            x0,x1=B[i],B[i+1]; k=G[f][i]
            if k=="昇降口": HH.append((x0+T,x1-T,z,z+2.7)); continue
            if k=="階段": HH+=[(x0+T,x0+SW-T,z,z+2.7),((x0+SW+x1)/2-1.35,(x0+SW+x1)/2-.45,z,z+2.05),((x0+SW+x1)/2+.45,(x0+SW+x1)/2+1.35,z,z+2.05)]; continue
            HH+=[(x0+.5,x0+1.45,z,z+2.05),(x1-1.45,x1-.5,z,z+2.05),(x0+1.8,x1-1.8,z+1.05,z+2.05),(x0+.5,x1-.5,z+2.2,z+2.75)]
        wall(P,"y",YC,-a/2+T,a/2-T,z,z+ZC,HH,I,I,.06); [sash(P,"y",YC,*q,"すりガラス" if q[2]<z+2 else "硝子",3 if q[2]<z+2 else 4,"木") for q in HH if q[2]>z]
        for i in range(1,n): wall(P,"x",B[i],YC,D-T,z,z+ZC,[],I,I,T)
        [P.box("鼻_茶",u,v,YC-.066,YC-.06,z,z+.1) for u,v in[(p[1],q[0]) for p,q in zip([(0,-a/2+T)]+sorted(q for q in HH if q[2]==z),sorted(q for q in HH if q[2]==z)+[(a/2-T,0)])]]; [lamp(P,(B[i]+B[i+1])/2+d,-3.7,z+ZC,1.2,.16) for i in range(n) for d in(-2.2,2.2)]; P.box("看板_緑",-a/2+T,a/2-T,-3.73,-3.70,z+.001,z+.003)
        for i in range(n):
            x0,x1=B[i],B[i+1]; k=G[f][i]; q=random.Random(f"{f}{i}{k}")
            if k=="階段":
                xs=x0+SW; wall(P,"x",xs,YC,D-T,z,z+ZC,[],"浴室タイル",I,.06); kaidan(P,x0,z,f<fl-1,f>0,q); toire(P,xs,x1,z,q); wall(P,"y",hy[1]+.12,x0+T,xs-.06,z,z+(FH if f<fl-1 else ZC),[],I,I,.06); [P.box("看板_青" if s<0 else "看板_赤",(xs+x1)/2+s*.9-.13,(xs+x1)/2+s*.9+.13,YC-.09,YC-.065,z+2.15,z+2.42,bottom=True) for s in(-1,1)]
                if f==fl-1: bar(P,"木",(x0+T,hy[0]-.05,z+.9),(x0+SW/2,hy[0]-.05,z+.9),.03,6); [bar(P,"鉄_灰",(x0+T+.02+(SW/2-T-.04)*j/9,hy[0]-.05,z),(x0+T+.02+(SW/2-T-.04)*j/9,hy[0]-.05,z+.9),.01,4) for j in range(10)]
                share.put(P,"廊下の水道",nagashi,(xs+x1)/2,-D+T+.27,z,0); continue
            if k=="昇降口":
                [share.put(P,"学校の下駄箱",geta,mid+u,v,z,0) for u in(-3.6,-1.75,1.75,3.6) for v in(.35,2.2)]; [lamp(P,mid+u,v,z+ZC) for u in(-2.5,0,2.5) for v in(-.8,2.6)]; P.box("布_紺",mid-.9,mid+.9,3.6,4.7,z,z+.012); continue
            P.box("看板_白",x0+.55,x0+1.0,YC-.09,YC-.065,z+2.09,z+2.19,bottom=True); heya(P,k,x0,x1,z,q)
            [e_(P,"y",YC-.062,x0+2.1+.62*j,z+.72,.5,q,-1) for j in range(int((x1-x0-4.2)/.62)+1) if q.random()<.85]
            if i%3==1: P.box("看板_赤",x0+4.35,x0+5.0,-D+T,-D+T+.2,z+.35,z+1.35,bottom=True); P.front("看板_白",x0+4.45,x0+4.9,z+1.0,z+1.08,-D+T+.202)
            else: P.box("木",x0+4.3,x1-4.3,-D+T,-D+T+.02,z+1.1,z+2.3,bottom=True) if x1-x0>9 else 0
    return G,B
# ---- 体育館
def taiiku(P,L,r,wl):
    """22×32m。+y が入口、-y が舞台"""
    H=7.5; W=11.; Y=16.; I="木"; T_=.12; ho=[(-14.6+3.4*i,-12.6+3.4*i,4.5,6.3) for i in range(9)]; g="硝子" if L>2 else "窓_昼"
    P.box("基礎",-W-.03,W+.03,-Y-.03,Y+.03,-.25,.30); door=(-1.8,1.8,.32,2.6); wall(P,"y",Y,-W,W,0,H,[door,(-9,-4,4.5,6.3),(4,9,4.5,6.3)],wl,"布_白",T_); wall(P,"y",-Y,-W,W,0,H,[],"布_白",wl,T_)
    for x,(A,B) in((-W,("布_白",wl)),(W,(wl,"布_白"))): wall(P,"x",x,-Y,Y,0,H,ho,A,B,T_); [sash(P,"x",x,*q,g,2,"サッシ") for q in ho]
    [sash(P,"y",Y,*q,g,4,"サッシ") for q in((-9,-4,4.5,6.3),(4,9,4.5,6.3))]; n=10
    for i in range(n):
        a,b=math.pi*i/n,math.pi*(i+1)/n; f=lambda t,y,k=0:(-(11.4-k)*math.cos(t),y,7.4+(3.4-k)*math.sin(t)); P.poly("銅板",[f(b,-16.4),f(a,-16.4),f(a,16.4),f(b,16.4)][::-1]); L>2 and P.poly("布_白",[f(b,-15.9,.4),f(a,-15.9,.4),f(a,15.9,.4),f(b,15.9,.4)]); [P.poly(wl,[f(a,y),f(b,y),(0,y,7.4)][::k]) for y in(-16,16) for k in(1,-1)]; L>2 and [P.poly("布_白",[f(a,y),f(b,y),(0,y,7.4)][::k]) for y in(-15.9,15.9) for k in(1,-1)]
    P.box("屋根_灰",-3,3,16,19,3,3.2,bottom=True); [P.box("側溝",-2.6-.3*(1-i),2.6+.3*(1-i),Y+T_,18.6-.35*i,-.05,.15*(i+1)-.002) for i in range(2)]
    for s in(-1,1): P.box("鉄_灰",*sorted((s*1.0,s*1.8)),Y-.02,Y+.02,.32,2.55,bottom=True) ; P.box("車_銀",s*1.12-.02,s*1.12+.02,Y+.02,Y+.07,1.1,1.4,bottom=True)
    if L<3: return
    F=.32; P.poly("板_脱衣",[(-W+T_,-Y+T_,F),(W-T_,-Y+T_,F),(W-T_,Y-T_,F),(-W+T_,Y-T_,F)]); y0,y1=-10.6,13.6; ln=lambda m,x0,x1,a,b: P.poly(m,[(x0,a,F+.003),(x1,a,F+.003),(x1,b,F+.003),(x0,b,F+.003)])
    [ln("看板_白",*q) for q in((-7.5,7.5,y0,y0+.05),(-7.5,7.5,y1-.05,y1),(-7.5,-7.45,y0,y1),(7.45,7.5,y0,y1),(-7.5,7.5,(y0+y1)/2-.025,(y0+y1)/2+.025))]; [ln("看板_赤",*q) for q in((-4.5,4.5,-7,-6.95),(-4.5,4.5,10,10.05),(-4.5,-4.45,-7,10.05),(4.45,4.5,-7,10.05))]
    ring=lambda m,x,y,R,a=0,b=1:[P.poly(m,[(x+R*k*math.cos(t),y+R*k*math.sin(t),F+.004) for t,k in((math.tau*(a+(b-a)*i/32),1),(math.tau*(a+(b-a)*(i+1)/32),1),(math.tau*(a+(b-a)*(i+1)/32),1-.05/R),(math.tau*(a+(b-a)*i/32),1-.05/R))]) for i in range(32)]; ring("看板_白",0,(y0+y1)/2,1.8); ring("看板_白",0,y0+1.5,5.8,0,.5); ring("看板_白",0,y1-1.5,5.8,.5,1)
    for y,o in((y0+1.2,1),(y1-1.2,-1)):                                     # バスケットの輪
        P.box("看板_白",-.9,.9,y-.03,y+.03,3.2,4.25,bottom=True); [P.front("看板_赤",*q,y+o*.032,o) for q in((-.3,.3,3.38,3.42),(-.3,.3,3.80,3.84),(-.3,-.26,3.38,3.84),(.26,.3,3.38,3.84))]; [bar(P,"橙",(.225*math.cos(math.tau*i/14),y+o*(.38+.225*math.sin(math.tau*i/14)),3.37),(.225*math.cos(math.tau*(i+1)/14),y+o*(.38+.225*math.sin(math.tau*(i+1)/14)),3.37),.01,4) for i in range(14)]
        [bar(P,"看板_白",(.22*math.cos(math.tau*i/10),y+o*(.38+.22*math.sin(math.tau*i/10)),3.36),(.13*math.cos(math.tau*(i+.5)/10),y+o*(.38+.13*math.sin(math.tau*(i+.5)/10)),2.95),.004,3) for i in range(10)]; [bar(P,"鉄_灰",(x,y-o*.03,z),(x,y-o*1.6,7.6),.035,5) for x in(-.6,.6) for z in(3.4,4.1)]
    for s in(-1,1): P.box("木",*sorted((s*(W-T_),s*(W-T_-.03))),-11.5,Y-T_,F,F+2.6)                      # 腰の板
    P.box("木",-W+T_,-1.9,Y-T_-.03,Y-T_,F,F+2.6); P.box("木",1.9,W-T_,Y-T_-.03,Y-T_,F,F+2.6)
    # 舞台と幕
    ys=-11.6; P.box("木",-W+T_,W-T_,-Y+T_,ys,F,F+1.0,"板_脱衣"); P.box("鼻_茶",-W+T_,W-T_,ys,ys+.02,F+.92,F+1.0,bottom=True); wall(P,"y",ys,-W+T_,W-T_,F+1.0,H,[(-6.6,6.6,F+1.0,5.6)],"布_白","布_白",.08)
    for s in(-1,1):
        for i in range(10): u,v=s*(6.6-.19*i),s*(6.6-.19*(i+1)); k,m=(.1,0) if i%2 else (0,.1); q=[(u,ys-.35-k,F+1.02),(v,ys-.35-m,F+1.02),(v,ys-.35-m,5.6),(u,ys-.35-k,5.6)]; P.poly("看板_赤",q); P.poly("看板_赤",q[::-1])
        [P.box("木",*sorted((s*(W-T_-1.3),s*(W-T_-.0))),ys+.02+.27*(4-i),ys+.02+.27*(5-i) if i else ys+.02+.27*5,F,F+.2*(i+1) if i<4 else F+.99) for i in range(5)]      # 舞台へ上がる段
    P.box("看板_赤",-6.6,6.6,ys-.3,ys-.2,4.9,5.6,bottom=True); P.box("看板_黄",-6.6,6.6,ys-.31,ys-.19,4.86,4.9,bottom=True); marui(P,"看板_黄",0,ys+.09,6.4,.5); marui(P,"看板_緑",0,ys+.095,6.4,.36); share.put(P,"教卓",kyoutaku,0,-13.0,F+1.0,math.pi); share.put(P,"グランドピアノ",piano,-8.6,-9.0,F,.6)
    from hoiku import tobibako,ball
    [share.put(P,"とび箱",tobibako,9.6,y,F,math.pi/2) for y in(11.2,12.6)]; [P.box(c,8.6,10.4,13.6,15.2,F+.09*i,F+.085+.09*i) for i,c in enumerate(("布_青","布_青","看板_緑","布_青","布_紺"))]; P.box("鉄_灰",-10.4,-9.2,13.9,14.9,F+.1,F+.15); [bar(P,"鉄_灰",(x,y,F),(x,y,F+1.0),.015,4) for x in(-10.4,-9.2) for y in(13.9,14.9)]; [bar(P,"鉄_灰",a,b,.012,4) for z in(F+.55,F+1.0) for a,b in(((-10.4,13.9,z),(-9.2,13.9,z)),((-10.4,14.9,z),(-9.2,14.9,z)),((-10.4,13.9,z),(-10.4,14.9,z)),((-9.2,13.9,z),(-9.2,14.9,z)))]; [ball(P,"橙" if i%3 else "看板_白",-10.2+.25*(i%4),14.05+.25*(i//4%3),F+.15+.23*(i//12),.12) for i in range(20)]
    for s in(-1,1):                                                         # 肋木と、上の細い通路
        for u in range(3): x=s*(W-T_-.12); b=2+2.4*u; [bar(P,"木",(x,b,F),(x,b,F+2.4),.03,4),bar(P,"木",(x,b+1.0,F),(x,b+1.0,F+2.4),.03,4)]; [bar(P,"木",(x,b,F+.25+.24*i),(x,b+1.0,F+.25+.24*i),.016,5) for i in range(9)]
        P.box("鉄_灰",*sorted((s*(W-T_),s*(W-T_-.9))),ys+.1,Y-T_,3.75,3.85,bottom=True); xr=s*(W-T_-.88); [bar(P,"鉄_灰",(xr,ys+.1,z),(xr,Y-T_,z),.018,4) for z in(4.35,4.85)]; [bar(P,"鉄_灰",(xr,y,3.85),(xr,y,4.85),.018,4) for y in[ys+.3+1.9*i for i in range(15)]]
    [drum(P,"鉄_灰",x,y,.42,.14,8.6 if x==0 else 8.0,8.95 if x==0 else 8.35,10) or P.poly("店の灯",[(x+.4*math.cos(math.tau*i/10),y+.4*math.sin(math.tau*i/10),(8.6 if x==0 else 8.0)-.002) for i in range(10)][::-1]) for x in(-5.5,0,5.5) for y in(-8,-2.5,3,8.5,13.5)]
    [bar(P,"鉄",(x0_,y,7.35),(-x0_,y,7.35),.06,4) for x0_ in(-W+T_,) for y in(-7.8,-2.2,3.4,9.0)]
def basho(w,d,s,W):
    """体育館の場所。間口のせまい学校では、校舎と重ならないよう、校庭の側へ下げる"""
    return -s*(w/2-14),-d/2+(19 if w-28>=W else 41)
def place(l):
    """敷地の中での校舎と体育館の場所（shisetsu.school と同じ決め方）。戻す: 校舎の Put、長さ、階、体育館の Put"""
    import kit,shisetsu; from city import R
    x,y,a,w,d=l["r"]; r=R(l["s"]); s=r.choice((-1,1)); P=kit.Put(None,x,y,a,l["z"]); W=min(w-34 if w>90 else w-6,88); wl="壁_クリーム" if r.random()<.6 else "壁_白"; return shisetsu.at(P,s*(w/2-W/2-3),-d/2+10),W,l.get("fl",3),shisetsu.at(P,*basho(w,d,s,W)),wl
def shell(l):
    """散歩アプリへ渡す。(校舎, 体育館)。J: 床の高さ、部屋、入口、階段"""
    import ireru
    H,W,fl,G,wl=place(l); out=[]; g=("硝子","すりガラス")
    if W>=36:
        P=ireru.Rec(None,H.x,H.y,math.atan2(H.s,H.c),l["z"]); plan_,B=kousha(P,W,fl,3,random.Random(f"校舎{l['s']}"),wl); room=[]
        for f in range(fl): z=F0+FH*f; room+=[dict(name="廊下",f=f,x=[-W/2,W/2],y=[-D,YC],z=z)]+[dict(name=plan_[f][i],f=f,x=[B[i],B[i+1]],y=[YC,D],z=z) for i in range(len(B)-1)]
        J=dict(id=f"学校_{round(l['r'][0])}_{round(l['r'][1])}",kind="学校",W=W,D=2*D,floors=[F0+FH*f for f in range(fl)],matrix=[[P.c,-P.s,0,P.x],[P.s,P.c,0,P.y],[0,0,1,l["z"]],[0,0,0,1]],s=l["s"],year=l.get("y"),room=room,stairs=[dict(x=[B[i]+T,B[i]+SW-T],y=[YC+.55,YC+.55+2.7+1.45],f=f) for f in range(fl-1) for i in range(len(B)-1) if plan_[f][i]=="階段"]); out.append(ireru.pack(P,l,J,[f for f in P.F if f[0] not in g],[],[f for f in P.F if f[0] in g]))
    P=ireru.Rec(None,G.x,G.y,math.atan2(G.s,G.c),l["z"]); taiiku(P,3,random.Random(f"体育館{l['s']}"),wl); J=dict(id=f"体育館_{round(l['r'][0])}_{round(l['r'][1])}",kind="体育館",W=22,D=32,floors=[.32,1.32],matrix=[[P.c,-P.s,0,P.x],[P.s,P.c,0,P.y],[0,0,1,l["z"]],[0,0,0,1]],s=l["s"],room=[dict(name="体育館",x=[-11,11],y=[-11.6,16],z=.32),dict(name="舞台",x=[-6.6,6.6],y=[-16,-11.6],z=1.32)]); out.append(ireru.pack(P,l,J,[f for f in P.F if f[0] not in g],[],[f for f in P.F if f[0] in g])); return out
