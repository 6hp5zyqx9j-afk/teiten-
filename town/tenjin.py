"""根岸の崖下の小さい社「根岸天神」。江戸の初め、崖の下の村ができた時に、崖がくずれないようにとまつった。道から細長い土地に、鳥居、石の道、社。
   大きな神社は東町にまとめられたが、ここは村の人が草をとり、いまも残した。となりの家の塀にはさまれている"""
import math,random
import kit,michi,omote,share
from michi import bar,drum
def tetsu(P,x,y,a=0):
    """手を洗う石の水ばち。竹のひしゃく"""
    P.box("側溝",x-.42,x+.42,y-.3,y+.3,0,.12); [P.box("側溝",*b,.12,.62) for b in((x-.36,x+.36,y+.14,y+.24),(x-.36,x+.36,y-.24,y-.14),(x-.36,x-.26,y-.14,y+.14),(x+.26,x+.36,y-.14,y+.14))]; P.poly("池",[(x-.26,y-.14,.55),(x+.26,y-.14,.55),(x+.26,y+.14,.55),(x-.26,y+.14,.55)]); [bar(P,"草_枯",(x-.4,y+k,.65),(x+.4,y+k,.65),.012,5) for k in(-.07,.07)]; bar(P,"木",(x-.1,y+.2,.68),(x+.14,y-.25,.68),.008,4); drum(P,"草_枯",x+.15,y-.27,.03,.03,.65,.71,8,False)
def hata(P,x,y,t,r):
    """赤い、細長いのぼり"""
    bar(P,"草_枯",(x,y,0),(x,y,2.5),.014,5); bar(P,"草_枯",(x,y,2.42),(x+.36,y,2.42),.008,4); f=lambda u,z:(x+u,y+.045*math.sin(u*8+z*2),z)
    [P.poly("看板_赤",q[::e]) for i in range(3) for j in range(4) for q in([f(.02+.11*i,.85+.39*j),f(.13+.11*i,.85+.39*j),f(.13+.11*i,1.24+.39*j),f(.02+.11*i,1.24+.39*j)],) for e in(1,-1)]
    h=.2
    for g in(1,-1): Q=kit.Put(P.M,*P.p(x+.185,y+g*.055,0)[:2],math.atan2(P.s,P.c)+(0 if g>0 else math.pi),P.z); omote.text(Q,"看板_白",t,h*.43,2.3,h,0,down=True)
def make(P,l,w,d,r,L):
    import shisetsu; r=random.Random("根岸天神"); P.M.quad("土",[(q[0],q[1],l["z"]+.004) for q in l["p"]]); yb=-d/2+2.9; k=.6; y0=yb+2.3*k+1.5
    # 石を積んだ高い所に社。段が3つ
    P.box("側溝",-2.3,2.3,-d/2+.5,y0,0,.42); [P.box("側溝",-.9,.9,y0+.3*i-.02,y0+.3*(i+1),0,.42-.14*(i+1)+.0) for i in range(2)]
    Q=kit.Put(P.M,*P.p(0,0,0)[:2],math.atan2(P.s,P.c),P.z+.42); shisetsu.yashiro(Q,0,yb,k,"銅板" if L>=2 else "屋根_黒")
    P.box("歩道",-.55,.55,y0+.6,d/2,0,.045); shisetsu.torii(P,d/2-1.5,.72)
    if L<2: return
    if L>=3:
        f=yb+2.3*k; P.box("木",-.42,.42,f+.32,f+.66,.42+.35,1.12); [P.box("木",-.38+.13*i,-.33+.13*i,f+.35,f+.63,1.12,1.14,bottom=True) for i in range(6)]      # さいせん箱
        z=.42+3.0*k-.02; drum(P,"看板_黄",0,f+.5,.08,.10,z,z+.12,10); n=9; [bar(P,("看板_赤","看板_白","看板_青")[i%3],(.02*math.sin(i*1.1),f+.5+.02*math.cos(i*1.1),z-.12*(i+1)+.0),(.02*math.sin((i-1)*1.1),f+.5+.02*math.cos((i-1)*1.1),z-.12*i),.028,6) for i in range(int((z-1.35)/.12))]      # 鈴と綱
        q=.42+2.62*k+.1; bar(P,"草_枯",(-1.1,f+.62,q+.0),(1.1,f+.62,q),.03,7); [[P.poly("布_白",g[::e]) for e in(1,-1)] for x in(-.8,-.3,.3,.8) for g in([(x,f+.64,q),(x+.09,f+.64,q),(x+.09,f+.64,q-.16),(x,f+.64,q-.16)],[(x+.07,f+.65,q-.14),(x+.16,f+.65,q-.14),(x+.16,f+.65,q-.30),(x+.07,f+.65,q-.30)])]      # しめなわと紙
        tetsu(P,-w/2+1.25,y0+2.6); [hata(P,s*1.15+(-.36 if s<0 else 0),y0+1.5+1.7*i,"テンジン",r) for s in(-1,1) for i in range(int((d/2-3.0-y0-1.5)/1.7)+1)]
        X=w/2-1.0; P.box("側溝",X-.28,X+.28,y0+2.2,y0+2.6,0,.2); P.box("墓石",X-.13,X+.13,y0+2.28,y0+2.5,.2,1.25); omote.text(kit.Put(P.M,*P.p(X,y0+2.5,0)[:2],math.atan2(P.s,P.c),P.z),"鉄","ネギシ",.045,1.15,.12,.003,down=True)
        # 絵馬をかける所
        X=-w/2+1.25; y=y0+4.3; [bar(P,"木",(X+s*.55,y,0),(X+s*.55,y,1.5),.035,6) for s in(-1,1)]; [bar(P,"木",(X-.6,y,z),(X+.6,y,z),.02,5) for z in(1.05,1.4)]; [(P.box("木",X-.5+.2*i,X-.34+.2*i,y+.03,y+.04,z-.17,z-.05,bottom=True),P.front(r.choice(("看板_赤","布_青","葉_明","布_黄")),X-.46+.2*i,X-.40+.2*i,z-.14,z-.08,y+.0415)) for z in(1.05,1.4) for i in range(5) if r.random()<.75]
    shisetsu.toro(P,1.25,d/2-2.6) if w>6.4 else None; shisetsu.toro(P,-1.25,d/2-2.6) if w>6.4 else None
    shisetsu.trees(P,L,[(-w/2+1.0,-d/2+1.0)],random.Random(3),(11,12),1); shisetsu.trees(P,L,[(w/2-.9,-d/2+1.6),(w/2-.8,y0+4.6)],random.Random(5),(5,7))
    if L>=3: import kusa; [kusa.put(P,r.choice(("細い草","根生え","枯れ草")),s*r.uniform(1.2,w/2-.3),r.uniform(y0,d/2-.4),r,0,r.uniform(.4,.8)) for s in(-1,1) for _ in range(12)]
