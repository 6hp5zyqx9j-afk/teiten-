"""映画館「ナシノ座」の客席。段階2 = 客席と舞台と幕と、うしろの映写室の窓。後で: 映写室の中、便所、2階の事務所。
   席は144。昭和29年の建物に、昭和48年に入れ替えた赤いいす。いたんだ席には布をかけてある。週のなかばは閉まっていて、館主が掃除と支度に来る日は、入口の扉が1枚と、客席の扉が片方あいている
   座標は映画館の敷地（+y が道）。客席は x0+.25〜x1-.25、y は Y0（幕の側）から Y1（扉の側）"""
import math,random
import omote,share
from michi import bar,drum
F0,F1=.05,.13; TEN=5.75; SW,SH=7.6,4.1                                       # 前と後ろの床の高さ、天井、スクリーンの幅と高さ
def isu(P,nuno=False):
    """1席。鉄の足、はね上がった座、赤い布の背"""
    for s in(-1,1): P.box("鉄",s*.27-.02,s*.27+.02,-.10,.30,0,.60); P.box("木",s*.27-.028,s*.27+.028,-.06,.33,.60,.635,bottom=True)
    Q=[(-.24,.02),(.24,.02),(.24,-.10),(-.24,-.10)]; z0,z1=.36,.90; t=.13                 # 背は少し後ろへ倒れる。座は +y の側…前（スクリーン）は -y なので、背が +y
    b=lambda y:[(-.245,y,z0),(.245,y,z0),(.245,y+t,z1),(-.245,y+t,z1)]; A,B=b(.20),b(.29); P.poly("箱_赤",A[::1]); P.poly("鼻_茶",B[::-1]); [P.poly("鼻_茶",[A[i],B[i],B[(i+1)%4],A[(i+1)%4]][::-1]) for i in range(4)]
    P.poly("箱_赤",[(-.235,.18,.42),(.235,.18,.42),(.235,.09,.83),(-.235,.09,.83)]); P.poly("鼻_茶",[(-.235,.20,.42),(.235,.20,.42),(.235,.19,.83),(-.235,.19,.83)][::-1]); P.poly("箱_赤",[(-.235,.09,.83),(.235,.09,.83),(.235,.19,.83),(-.235,.19,.83)])
    if nuno: S=[(-.27,.0,.45),(-.27,.15,.93),(-.27,.33,.95),(-.27,.40,.35)]; [P.poly("布_白",[(-.27,*a[1:]),(.27,*a[1:]),(.27,*b_[1:]),(-.27,*b_[1:])][::g]) for a,b_ in zip(S,S[1:]) for g in(1,-1)]
def maku(P,x0,x1,y,z0,z1,m="看板_赤",n=None,o=1):
    """ひだのある幕。o は向き（+1 で +y）"""
    n=n or max(3,int((x1-x0)/.09)); f=lambda i:(x0+(x1-x0)*i/n,y+o*.05*(1+math.cos(math.pi*i))+.012*math.sin(i*1.7))
    for i in range(n): (a,p),(b,q)=f(i),f(i+1); P.poly(m,[(a,p,z0),(b,q,z0),(b,q,z1),(a,p,z1)][::-1 if o>0 else 1]); P.poly(m,[(a,p,z0),(b,q,z0),(b,q,z1),(a,p,z1)][::1 if o>0 else -1])
def naka(P,x0,x1,y0,back,c,L):
    """客席。back はロビーの奥の壁"""
    X0,X1,Y0,Y1=x0+.25,x1-.25,y0+.25,back-.22; zf=lambda y:F0+(F1-F0)*max(0,min(1,(y-Y0-2.6)/(Y1-Y0-2.6))); ue="内_茶"; r=random.Random("客席")
    n=8; K=[Y0+(Y1-Y0)*i/n for i in range(n+1)]; [P.poly("店の床",[(X0,u,zf(u)),(X1,u,zf(u)),(X1,v,zf(v)),(X0,v,zf(v))]) for u,v in zip(K,K[1:])]
    for u,v in((c-3.34,c-2.24),(c+2.24,c+3.34),(X0+.1,X0+1.0),(X1-1.0,X1-.1)): [P.poly("布_紺",[(u,p,zf(p)+.006),(v,p,zf(p)+.006),(v,q,zf(q)+.006),(u,q,zf(q)+.006)]) for p,q in zip(K[2:],K[3:])]      # 通路のじゅうたん
    P.poly("内_灰",[(X0,Y0,TEN),(X1,Y0,TEN),(X1,Y1,TEN),(X0,Y1,TEN)][::-1])
    for x,o in((X0,1),(X1,-1)):
        gate=(Y0+2.95,Y0+4.65) if o<0 else None                              # 右の壁には、外へ出る非常口
        for a,b in(((Y0,gate[0]),(gate[1],Y1)) if gate else ((Y0,Y1),)): P.side("板壁",a,b,0,1.25,x+.02*o,o)
        P.side(ue,Y0,Y1,1.25 if not gate else 2.2,TEN,x,o)
        if gate: P.side(ue,Y0,gate[0],1.25,2.2,x,o); P.side(ue,gate[1],Y1,1.25,2.2,x,o); P.box("鉄_灰",x-.05,x,*gate,.05,2.2); P.box("看板灯_緑",x-.10,x,gate[0]+.6,gate[0]+1.1,2.32,2.52,bottom=True); P.box("車_銀",x-.09,x-.05,gate[0]+.84,gate[0]+.88,.95,1.15,bottom=True)
        P.side("木",Y0,Y1,1.25,1.33,x+.035*o,o)
        for i in range(5):                                                   # 柱と、上へ光る壁の灯
            y=Y0+3.6+(Y1-Y0-4.2)*i/4
            if gate and gate[0]-.3<y<gate[1]+.3: y=gate[1]+.45
            P.box("鼻_茶",*sorted((x,x+.14*o)),y-.17,y+.17,.0,TEN,bottom=True)
            if L>=3: P.box("木",*sorted((x+.14*o,x+.30*o)),y-.13,y+.13,2.55,2.62,bottom=True); P.box("鼻_茶",*sorted((x+.15*o,x+.28*o)),y-.11,y+.11,2.62,2.66); P.poly("店の灯",[(x+.16*o,y-.09,2.67),(x+.27*o,y-.09,2.67),(x+.27*o,y+.09,2.67),(x+.16*o,y+.09,2.67)][::o]); P.box("鼻_茶",*sorted((x+.285*o,x+.30*o)),y-.13,y+.13,2.62,2.86,bottom=True)
    for i in range(4): u=Y0+3.4+(Y1-Y0-4.2)*i/3; P.box("鼻_茶",X0,X1,u-.09,u+.09,TEN-.16,TEN,bottom=True)
    [(drum(P,"木",c+s*3.9,Y0+4.9+3.6*i,.36,.36,TEN-.10,TEN,16),P.poly("店の灯",[(c+s*3.9+.30*math.cos(math.tau*k/14),Y0+4.9+3.6*i+.30*math.sin(math.tau*k/14),TEN-.102) for k in range(14)][::-1])) for s in(-1,0,1) for i in range(3)]
    # うしろの壁と、映写室の窓。扉は2つ、向かって左があいている
    H=[(c-.75-.62,c-.75+.62),(c+.75-.62,c+.75+.62)]; u=X0
    for a,b in H+[(X1,X1)]: P.front("板壁",u,a,0,1.25,Y1+.0,-1); P.front(ue,u,a,1.25,2.3,Y1+.0,-1); u=b
    P.front(ue,X0,X1,2.3,TEN,Y1,-1); [P.box("鼻_茶",q-.05,q+.05,Y1-.04,Y1+.22,.05,2.35,bottom=True) for h in H for q in h]; [P.box("鼻_茶",a-.05,b+.05,Y1-.04,Y1+.22,2.27,2.37,bottom=True) for a,b in H]
    for q,s in((c-1.1,.42),(c+1.0,.30),(c+2.1,.30)): P.box("鉄_灰",q-s/2-.05,q+s/2+.05,Y1-.04,Y1,3.75,4.18,bottom=True); P.front("煤",q-s/2,q+s/2,3.80,4.13,Y1-.045,-1); P.front("硝子",q-s/2,q+s/2,3.80,4.13,Y1-.05,-1)
    P.box("鼻_茶",c-1.4,c-.1,Y1-.10,Y1-.02,2.62,3.05,bottom=True); T=type("T",(),dict(poly=staticmethod(lambda m,A:P.poly(m,[(-x,Y1-.102-y,z) for x,y,z in A])))); s="ナシノ座"; h=.26; omote.text(T,"看板_黄",s,-(c-.75)+omote.width(s,h)/2,2.97,h,.0)
    # 舞台、スクリーン、幕
    S=Y0+2.1; P.box("木",X0,X1,Y0,S,0,.86); P.box("板壁",X0,X1,S,S+.03,.0,.84); P.box("鼻_茶",X0,X1,S-.05,S+.07,.84,.90,bottom=True); zs=1.25; a,b=c-SW/2,c+SW/2
    P.front("煤",X0,X1,.86,TEN,Y0+.02); P.box("鉄",a-.12,b+.12,Y0+.62,Y0+.66,zs-.12,zs+SH+.12,bottom=True); P.front("スクリーン",a,b,zs,zs+SH,Y0+.67)
    if L>=2:
        maku(P,X0,a-.05,Y0+1.05,.88,TEN); maku(P,b+.05,X1,Y0+1.05,.88,TEN); n=14                                             # 左右の幕と、上の飾り幕
        for i in range(n): u,v=X0+(X1-X0)*i/n,X0+(X1-X0)*(i+1)/n; q=[(u+(v-u)*k/6,Y0+1.3+.03*math.cos(k*math.pi),TEN-.42-.16*math.sin(math.pi*k/6)) for k in range(7)]; [P.poly("看板_赤",[p,g,(g[0],g[1],TEN),(p[0],p[1],TEN)][::o]) for p,g in zip(q,q[1:]) for o in(1,-1)]
        P.box("看板_黄",X0,X1,Y0+1.335,Y0+1.345,TEN-.47,TEN-.44,bottom=True)
    # 席。まん中8、左右4。9列
    for j in range(9):
        y=S+2.0+.94*j
        if y>Y1-1.3: break
        for x in [c+.54*(k-3.5) for k in range(8)]+[c+s*(3.34+.27+.54*k) for s in(-1,1) for k in range(4)]:
            q=r.random(); nuno=q<.05; share.put(P,"映画館のいす"+("｜布" if nuno else ""),(lambda Q:isu(Q,True)) if nuno else isu,x,y,zf(y))
        if L>=3: [P.box("看板_白",c+s*2.30-.05,c+s*2.30+.05,y+.10,y+.115,.40,.47,bottom=True) for s in(-1,1)]
    if L<3: return
    # 掃除の道具と、忘れ物
    y=Y1-.75; bar(P,"木",(c+2.75,y+.3,.12),(c+2.75,Y1-.05,1.45),.013,5); [bar(P,"稲",(c+2.75+.03*k,y+.28,.14),(c+2.75+.01*k,y+.36,.5),.006,3) for k in range(-4,5)]; drum(P,"布_青",c+3.1,y+.25,.13,.16,.13,.42,14,False); P.box("看板_黄",X0+.35,X0+.75,Y1-.5,Y1-.2,zf(Y1),zf(Y1)+.55)
def tobira(P,back,c,Z):
    """ロビーの奥の壁。客席の扉は、向かって右（x の小さい方）が片方だけあいている"""
    for i,u in enumerate((c-.75,c+.75)):
        P.box("鼻_茶",u-.62,u-.55,back-.2,back+.04,.13,2.3); P.box("鼻_茶",u+.55,u+.62,back-.2,back+.04,.13,2.3); P.box("鼻_茶",u-.62,u+.62,back-.2,back+.04,2.22,2.3,bottom=True)
        for s in(-1,1):
            if i==0 and s<0: P.box("鉄",u-.56,u-.52,back-.75,back-.2,.15,2.2,bottom=True); P.box("車_銀",u-.52,u-.49,back-.70,back-.67,.95,1.3,bottom=True)      # あいた扉
            else: P.box("鉄",*sorted((u+s*.02,u+s*.55)),back-.06,back-.01,.15,2.2,bottom=True); P.box("車_銀",*sorted((u+s*.07,u+s*.10)),back-.01,back+.03,.95,1.3,bottom=True)
        P.box("看板灯_緑",u-.2,u+.2,back,back+.08,2.42,2.6,bottom=True)
