"""河原の小さいグラウンド。高水敷を市が川の役所から借りて、昭和50年代に作った。はばが25mしか無いので、野球の試合はできない。子どものサッカーと、朝のゲートボールに使う。
   大水の時に流れをじゃましないように、置く物はどれも低いか、たおせるか、車輪で動かせる物だけ。座標は梨野川の On と同じ（x は流れ、y は川の中心から。町の側が +）"""
import math,random
import omote,michi
from michi import bar,drum
Q0,Q1,Y0,Y1=1842.,1896.,21.6,42.4                                           # 土の所
def _kizami(a,b,k): n=round(abs(b-a)/k); return [a+(b-a)*i/n for i in range(n)]
def naka(q,s,y,m=2.5): return s>0 and Q0-m<q<Q1+m and Y0-m<y<Y1+m
def goal(P,x,n):
    """子どもの大きさのゴール（はば5m、高さ2.15m）。n は網の側"""
    a,b=-2.5,2.5; g=lambda u,y,z:(x+n*u,(Y0+Y1)/2+y,P.zz((Y0+Y1)/2+y)+z); W="看板_白"
    [bar(P,W,g(0,y,0),g(0,y,2.15),.045,8) for y in(a,b)]; bar(P,W,g(0,a,2.15),g(0,b,2.15),.045,8); [bar(P,W,g(0,y,2.15),g(.75,y,2.1),.025,5) for y in(a,b)]; [bar(P,W,g(.75,y,2.1),g(1.7,y,.03),.025,5) for y in(a,b)]; [bar(P,W,g(0,y,.03),g(1.7,y,.03),.03,5) for y in(a,b)]; bar(P,W,g(1.7,a,.03),g(1.7,b,.03),.03,5)
    t=.006; N="布_白"
    for i in range(26): y=a+5*i/25; bar(P,N,g(.75,y,2.1),g(1.7,y,.05),t,3); bar(P,N,g(0,y,2.15),g(.75,y,2.1),t,3)
    for i in range(11): k=i/10; bar(P,N,g(.75+.95*k,a,2.1-2.05*k),g(.75+.95*k,b,2.1-2.05*k),t,3)
    for y in(a,b): [bar(P,N,g(0,y,.2*i),g(min(1.7,.75+.95*(2.1-.2*i)/2.05),y,.2*i),t,3) for i in range(1,11)]; [bar(P,N,g(.2*i,y,.03),g(.2*i,y,2.1 if .2*i<=.75 else 2.1-(.2*i-.75)/.95*2.05),t,3) for i in range(1,9)]
    for y in(a+.4,b-.4): P.box("布_青",*sorted((x+n*1.55,x+n*1.85)),(Y0+Y1)/2+y-.25,(Y0+Y1)/2+y+.25,P.zz((Y0+Y1)/2+y),P.zz((Y0+Y1)/2+y)+.16)      # 重しの土のう
def bench(P,x,y): z=P.zz(y); [P.box("木",x-.9,x+.9,y+k,y+k+.11,z+.38,z+.42,bottom=True) for k in(-.19,-.06,.07)]; [P.box("鉄_灰",x+u-.03,x+u+.03,y-.18,y+.17,z,z+.38) for u in(-.7,.7)]
def tateru(M,L):
    import oogawa,suimon
    P=oogawa.On(M,0); P.zz=lambda y:oogawa.height(0,y)+.022; r=random.Random("河原"); zz=P.zz
    n=9; K=[Q0+(Q1-Q0)*i/n for i in range(n+1)]
    for i,(u,v) in enumerate(zip(K,K[1:])): P.poly("土",[(u,Y0,zz(Y0)),(v,Y0,zz(Y0)),(v,Y1,zz(Y1)),(u,Y1,zz(Y1))])
    e=[.45]                                                                  # 土のふちは、草に食われてゆらぐ。1周ぶん
    k=.6; F=[(x,Y0,0,-1) for x in _kizami(Q0,Q1,k)]+[(Q1,y,1,0) for y in _kizami(Y0,Y1,k)]+[(x,Y1,0,1) for x in _kizami(Q1,Q0,k)]+[(Q0,y,-1,0) for y in _kizami(Y1,Y0,k)]
    while len(e)<len(F): e.append(max(.08,min(1.2,e[-1]*.72+.14+r.uniform(-.22,.26))))
    G=[(x+u*t,y+v*t) for (x,y,u,v),t in zip(F,e)]
    for (p,q),(g,h) in zip(zip(F,F[1:]+F[:1]),zip(G,G[1:]+G[:1])): P.poly("土",[(*p[:2],zz(p[1])),(*g,zz(g[1])-.006),(*h,zz(h[1])-.006),(*q[:2],zz(q[1]))])
    if L<2: return
    def sen(x0,y0,x1,y1,w=.08):
        """消えかけた白い粉の線"""
        l=math.hypot(x1-x0,y1-y0); a,b=(x1-x0)/l,(y1-y0)/l; q=0.
        while q<l:
            k=min(l-q,r.uniform(.6,2.6))
            if r.random()<.74: A=[(x0+a*t-b*o,y0+b*t+a*o) for t,o in((q,-w/2),(q+k,-w/2),(q+k,w/2),(q,w/2))]; P.poly("線",[(x,y,zz(y)+.004) for x,y in A])
            q+=k+r.uniform(.0,.25)
    a,b,c,d=Q0+2.4,Q1-2.4,Y0+1.4,Y1-1.4; m=(a+b)/2; h=(c+d)/2
    [sen(*t) for t in((a,c,b,c),(a,d,b,d),(a,c,a,d),(b,c,b,d),(m,c,m,d),(a,h-5,a+6,h-5),(a,h+5,a+6,h+5),(a+6,h-5,a+6,h+5),(b,h-5,b-6,h-5),(b,h+5,b-6,h+5),(b-6,h-5,b-6,h+5))]; O=[(m+4*math.cos(math.tau*i/20),h+4*math.sin(math.tau*i/20)) for i in range(20)]; [sen(*p,*q) for p,q in zip(O,O[1:]+O[:1])]
    if L<3: return
    goal(P,a,-1); goal(P,b,1); [bench(P,m+u,Y1+1.3) for u in(-7.5,-4.8,4.8,7.5)]
    # 市の札。土手から下りて来た人に向ける
    x=Q1+4.2; y=Y1+1.0; z=zz(min(y,oogawa.H1)); [drum(P,"鉄_灰",x+u,y,.03,.03,z-.3,z+1.9,8) for u in(-.75,.75)]; P.box("看板_白",x-.95,x+.95,y+.03,y+.06,z+.75,z+1.85,bottom=True); T=suimon.Men(P,1,y+.062); T.ita("看板_緑",x-.95,x+.95,z+1.52,z+1.85); omote.text(T,"看板_白","カワラノグラウンド",x+omote.width("カワラノグラウンド",.17)/2,z+1.77,.17,.003)
    for i,(k,w) in enumerate(((1.6,1.5),(1.3,1.3),(1.45,1.5),(.9,1.1))): T.ita("鉄",x+.85-k,x+.85,z+1.33-.14*i,z+1.36-.14*i,.002); T.ita("鉄",x+.85-k*.7,x+.85,z+1.28-.14*i,z+1.295-.14*i,.002)
    T.ita("看板_赤",x-.85,x+.85,z+.78,z+.8,.002)
    # 車輪の付いた便所（大水の前に、引いて上がる）
    x=Q1+7.5; y=Y1-.6; z=zz(y); P.box("鉄_灰",x-.7,x+.7,y-1.4,y+1.2,z+.33,z+.43,bottom=True); [bar(P,"車_樹脂",(x+s*.62,y+k,z+.24),(x+s*.78,y+k,z+.24),.24,12) for s in(-1,1) for k in(-.7,.5)]; bar(P,"鉄_灰",(x,y-1.4,z+.38),(x,y-2.3,z+.3),.04,6)
    P.box("布_青",x-.55,x+.55,y-.9,y+.75,z+.43,z+2.6,"壁_白"); P.box("看板_白",x-.42,x+.42,y+.75,y+.78,z+.55,z+2.35,bottom=True); P.box("鉄",x+.3,x+.34,y+.78,y+.81,z+1.35,z+1.5,bottom=True); P.box("鉄_灰",x-.4,x+.4,y+.78,y+1.35,z+.12,z+.2); drum(P,"雨どい",x-.4,y-.98,.05,.05,z+1.2,z+3.0,8)
    # ならす道具（とんぼ）2本と、置き忘れた球
    for i in range(2): u=Q1+2.2+.5*i; y=Y1-1.5; bar(P,"木",(u,y,zz(y)+.05),(u+.35,y+1.9,zz(y+1.9)+.05),.016,6); P.box("木",u-.5,u+.5,y-.05,y+.03,zz(y),zz(y)+.1)
    import senro
    for _ in range(60): x=r.uniform(Q0-1.4,Q1+1.4); y=r.choice((Y0,Y1))+r.uniform(-1.1,.6); senro.tuft(oogawa.On(M,x,y,zz(y)-.03),0,0,r,1)
