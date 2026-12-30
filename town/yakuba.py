"""小さな公の建物。交番、郵便局、医院、公民館。どれも1階を中まで歩ける。2階のある物は、階段の先が閉まった戸
   敷地の座標（+y が道の側）でそのまま建てる。床 F、天井 F+ZC。部屋の出入口はあいたまま"""
import math,random
import kit,ie,omote,share
from michi import bar,drum
from yuya import wall,sash
from hoiku import IRO,marui,tokei
from gakko import jimu,bed,lamp,hondana
F=.18; ZC=2.75; T=.08; I="布_白"
def outer(P,L,x0,x1,y0,y1,h,O,door,front,back,left=(),right=(),z=0,obi=None):
    """外の壁4枚と硝子。door は (x0,x1) で、真ん中があいた引き戸"""
    g="硝子" if L>2 else "窓_昼"; a,b=door; hd=(a,b,F-.02,F+2.15); P.box("基礎",x0-.03,x1+.03,y0-.03,y1+.03,-.25,F-.02)
    wall(P,"y",y1,x0,x1,0,h,[hd]+[(u,v,F+s,F+t) for u,v,s,t in front],O,I,T,"サッシ"); wall(P,"y",y0,x0,x1,0,h,[(u,v,F+s,F+t) for u,v,s,t in back],I,O,T,"サッシ")
    wall(P,"x",x0,y0,y1,0,h,[(u,v,F+s,F+t) for u,v,s,t in left],I,O,T,"サッシ"); wall(P,"x",x1,y0,y1,0,h,[(u,v,F+s,F+t) for u,v,s,t in right],O,I,T,"サッシ")
    [P.box(O,*sorted((x,x+o*T)),*sorted((y,y+k*T)),0,h) for x,o in((x0,-1),(x1,1)) for y,k in((y0,-1),(y1,1))]      # 角
    for u,v,s,t in front: sash(P,"y",y1,u,v,F+s,F+t,g if s<3 else "窓_昼",max(1,round((v-u)/1.2)),"サッシ")
    for u,v,s,t in back: sash(P,"y",y0,u,v,F+s,F+t,g if s<3 else "窓_昼",2,"サッシ")
    for x,W in((x0,left),(x1,right)): [sash(P,"x",x,u,v,F+s,F+t,g,2,"サッシ") for u,v,s,t in W]
    k=(b-a)/4; sash(P,"y",y1+.03,a,a+k*1.1,F+.005,F+2.15,g,1,"サッシ"); sash(P,"y",y1+.03,b-k*1.1,b,F+.005,F+2.15,g,1,"サッシ")          # 左右に引いた戸。真ん中があいている
    P.box("側溝",a-.3,b+.3,y1+T,y1+.75,-.05,F-.03); P.box("側溝",a-.5,b+.5,y1+T,y1+1.05,-.05,.07)
def nakami(P,x0,x1,y0,y1,floor="店の床"): P.poly(floor,[(x0+T,y0+T,F),(x1-T,y0+T,F),(x1-T,y1-T,F),(x0+T,y1-T,F)]); P.poly(I,[(x0+T,y1-T,F+ZC),(x1-T,y1-T,F+ZC),(x1-T,y0+T,F+ZC),(x0+T,y0+T,F+ZC)]); P.box("鼻_茶",x0+T,x1-T,y0+T,y0+T+.012,F,F+.08)
def shikiri(P,ax,at,a,b,holes=(),m=I): wall(P,ax,at,a,b,F,F+ZC,[(u,v,F-.02,F+2.05) for u,v in holes],m,m,.05)
def sofa(m="布_青",w=1.7): return lambda P:(P.box("鉄",-w/2,w/2,-.28,.28,.08,.16),P.box(m,-w/2,w/2,-.3,.3,.16,.42),P.box(m,-w/2,w/2,-.34,-.24,.42,.8))
def hari(P,x0,x1,z0,z1,y,o,r,n):
    """壁の貼り紙。横に n 枚"""
    s=(x1-x0)/n
    for i in range(n): m=r.choice(("看板_白","看板_白","布_黄","布_桃","布_青")); u=x0+s*i+.03; v=u+s-.06; P.front(m,u,v,z0,z1,y,o); [P.front("鉄",u+.03,v-.03-r.random()*.08,z1-.10-.06*k,z1-.085-.06*k,y+o*.002,o) for k in range(4)]; P.front(r.choice(IRO),u+.03,v-.03,z0+.04,z0+(z1-z0)*.4,y+o*.002,o)
def uekibachi(P): drum(P,"看板_白",0,0,.13,.17,0,.32,12); [P.poly("葉",q[::k]) for a in[.785*i for i in range(8)] for q in([(0,0,.3),(.16*math.cos(a-.25),.16*math.sin(a-.25),.7),(.3*math.cos(a),.3*math.sin(a),.85+.05*math.sin(a*3)),(.16*math.cos(a+.25),.16*math.sin(a+.25),.7)],) for k in(1,-1)]
def isu(P): P.box("布_紺",-.21,.21,-.2,.2,.4,.45,bottom=True); P.box("布_紺",-.21,.21,-.23,-.2,.55,.85,bottom=True); [bar(P,"車_銀",(a*.18,b*.17,0),(a*.18,b*.17-(.05 if b<0 else 0),.4 if b>0 else .84),.012,4) for a in(-1,1) for b in(-1,1)]
# ---- 交番
def koban(P,w,d,L,r):
    import shisetsu,michi
    W=min(w-1,6.5); x0,x1,y1=-W/2,W/2,d/2-1.6; y0=y1-min(6.5,d-2.6); h=6.2; shisetsu.ground(P,"側溝",-w/2+.2,w/2-.2,-d/2+.2,d/2,.012); O="壁_クリーム"
    outer(P,L,x0,x1,y0,y1,h,O,(-1.0,1.0),[(x0+.35,-1.25,.75,2.1),(1.25,x1-.35,.75,2.1),(x0+.7,x0+2.3,3.6,4.8),(x1-2.3,x1-.7,3.6,4.8)],[(x0+.6,x0+1.6,1.4,2.0),(x1-2.2,x1-.7,3.6,4.8)],[(y0+3.2,y0+4.6,1.1,2.1)],[(y0+3.2,y0+4.6,1.1,2.1)])
    P.poly("屋上",[(x0,y0,h),(x1,y0,h),(x1,y1,h),(x0,y1,h)]); [P.box(O,*q,h,h+.5,"側溝") for q in((x0-T,x1+T,y1-.1,y1+T),(x0-T,x1+T,y0-T,y0+.1),(x0-T,x0+.1,y0+.1,y1-.1),(x1-.1,x1+T,y0+.1,y1-.1))]; P.box("看板_青",x0-.05,x1+.05,y1+T,y1+.85,2.62,2.92,bottom=True); [omote.text(P,"看板_白","コウバン",omote.width("コウバン",.24)/2,2.89,.24,y1+.855,bold=.13)]; drum(P,"信号_赤",0,y1+.45,.14,.14,2.92,3.22,14); marui(P,"看板_黄",0,y1+T+.012,4.2+F,.30,1,5); marui(P,"看板_黄",0,y1+T+.014,4.2+F,.16,1,14)
    michi.bike(P,W/2+.35 if w>8 else x1-.4,y1+.9,1.57,r)
    if L<3: return
    nakami(P,x0,x1,y0,y1,"タイル_灰"); ym=y0+2.3; shikiri(P,"y",ym,x0+T,x1-T,[(x1-1.3,x1-.45)]); q=ym+.05
    P.box("木",x0+.45,x1-1.55,ym+1.35,ym+1.95,F+.98,F+1.03,bottom=True); P.box("壁_灰",x0+.5,x1-1.6,ym+1.45,ym+1.9,F,F+.98); P.box("看板_白",-1.0,-.7,ym+1.5,ym+1.8,F+1.03,F+1.045); P.box("鉄",.2,.42,ym+1.55,ym+1.8,F+1.03,F+1.12)          # 受付の台
    share.put(P,"先生の机",jimu,x0+1.15,ym+.55,F,math.pi); [share.put(P,"公のいす",isu,x0+.4+.55*i,y1-.42,F,math.pi) for i in range(2)]; share.put(P,"公のいす",isu,x0+1.3,ym+2.5,F,math.pi)
    P.box("木",x0+.6,x0+2.6,q,q+.02,F+1.2,F+2.2,bottom=True); P.front("看板_白",x0+.64,x0+2.56,F+1.24,F+2.16,q+.021); [P.front(m,x0+a,x0+b,F+s,F+t,q+.023) for m,a,b,s,t in(("布_青",.7,2.5,1.62,1.68),("布_黄",1.4,1.46,1.28,2.12),("布_黄",.7,2.5,1.9,1.94),("葉_明",1.8,2.3,1.35,1.55),("布_桃",.8,1.2,1.75,1.85),("看板_赤",1.5,1.56,1.72,1.78))]      # 町の地図
    hari(P,x1-3.0,x1-1.5,F+1.3,F+1.75,q+.004,1,r,3); tokei(P,x1-.85,q,F+2.4,1); P.side("看板_赤",ym+.3,ym+1.0,F+1.4,F+1.8,x1-T-.004,-1); P.box("鉄_灰",x1-.5,x1-T,ym+1.2,ym+1.7,F,F+1.7); lamp(P,-1.2,ym+1.6,F+ZC); lamp(P,1.4,ym+1.6,F+ZC); lamp(P,0,y0+1.2,F+ZC)
    P.box("布_紺",x0+.3,x0+2.2,y0+.25,y0+1.05,F+.25,F+.45,bottom=True); P.box("木",x0+.32,x0+2.18,y0+.27,y0+1.03,F,F+.25); P.box("看板_白",x0+.3,x0+.75,y0+.3,y0+1.0,F+.45,F+.55); P.box("鉄_灰",x0+2.5,x0+3.4,y0+T,y0+.5,F,F+1.8); P.box("車_銀",x1-1.2,x1-T,y0+T,y0+.6,F,F+.82); bar(P,"車_銀",(x1-.7,y0+.12,F+.82),(x1-.7,y0+.12,F+1.1),.015,5); bar(P,"車_銀",(x1-.7,y0+.12,F+1.1),(x1-.7,y0+.35,F+1.08),.015,5)
# ---- 郵便局
def yubin(P,w,d,L,r,fl):
    import shisetsu,michi
    W=min(w-1.6,14); D=min(d-2.6,9); x0,x1,y1=-W/2,W/2,d/2-1.7; y0=y1-D; h=3.7+(3.0 if fl>1 else 0); O=r.choice(("壁_白","壁_クリーム","壁_ベージュ")); shisetsu.ground(P,"歩道",-w/2+.1,w/2-.1,-d/2+.1,d/2,.012); dx=x0+W*.32; up=[(x0+1.0+2.6*i,x0+2.6+2.6*i,3.9,5.1) for i in range(int((W-1.6)/2.6))] if fl>1 else []
    outer(P,L,x0,x1,y0,y1,h,O,(dx-1.1,dx+1.1),[(x0+.5,dx-1.4,.7,2.2),(dx+1.4,x1-.6,.7,2.2)]+up,[(x0+1.0,x0+2.6,1.2,2.1),(x1-3.0,x1-1.2,1.2,2.1)]+up,[(y0+1,y0+2.4,1.2,2.1)],[(y1-2.6,y1-1.0,1.2,2.1)])
    P.poly("屋上",[(x0,y0,h),(x1,y0,h),(x1,y1,h),(x0,y1,h)]); [P.box(O,*q,h,h+.6,"側溝") for q in((x0-T,x1+T,y1-.1,y1+T),(x0-T,x1+T,y0-T,y0+.1),(x0-T,x0+.1,y0+.1,y1-.1),(x1-.1,x1+T,y0+.1,y1-.1))]; P.box("看板_赤",x0-.05,x1+.05,y1+T,y1+.16,2.72,3.36,bottom=True); omote.text(P,"看板_白","ユウビン",x0+W*.5+omote.width("ユウビン",.44)/2,3.27,.44,y1+.163,bold=.13); P.box("屋根_灰",dx-1.7,dx+1.7,y1+.16,y1+1.2,2.62,2.72,bottom=True)
    c=x0+W*.5+omote.width("ユウビン",.44)/2+.55; [P.front("看板_白",c-u,c+u,2.72+s,2.72+t,y1+.165) for u,s,t in((.2,.46,.53),(.2,.33,.40),(.035,.1,.40))]      # 赤い看板の印
    X=min(w/2-.5,dx+2.3); drum(P,"看板_赤",X,y1+.9,.2,.2,0,1.25,14); drum(P,"看板_赤",X,y1+.9,.25,.12,1.25,1.42,14); P.front("電線",X-.13,X+.13,1.05,1.1,y1+1.105)
    if L<3: return
    nakami(P,x0,x1,y0,y1); yc=y1-(3.5 if D>7.5 else 3.0)                                     # 台の手前がお客の側
    P.box("木",x0+1.6,x1-T,yc-.35,yc+.25,F+.96,F+1.01,bottom=True); P.box("壁_クリーム",x0+1.65,x1-T,yc-.25,yc+.15,F,F+.96); n=max(2,round((x1-x0-2)/2.4))
    for i in range(n): u=x0+2.6+(x1-x0-3.4)*i/(n-1 if n>1 else 1); P.box("看板_赤",u-.35,u+.35,yc+.02,yc+.06,F+2.05,F+2.3,bottom=True); [bar(P,"車_銀",(u+s*.3,yc+.04,F+2.3),(u+s*.3,yc+.04,F+ZC),.008,4) for s in(-1,1)]; P.box("鉄",u-.2,u+.12,yc-.28,yc-.05,F+1.01,F+1.12); P.box("看板_白",u+.18,u+.34,yc-.05,yc+.17,F+1.01,F+1.02); share.put(P,"公のいす",isu,u,yc-.95,F); i<n-1 and P.box("硝子",u+(x1-x0-3.4)/(n-1)/2-.01,u+(x1-x0-3.4)/(n-1)/2+.01,yc-.3,yc+.2,F+1.01,F+1.5)
    P.box("壁_白",x1-T-.75,x1-T,y1-2.0,y1-1.15,F,F+1.0); P.box("壁_白",x1-T-.4,x1-T,y1-2.0,y1-1.15,F+1.0,F+1.55); P.side("布_青",y1-1.9,y1-1.3,F+1.08,F+1.42,x1-T-.404,-1); P.box("看板_緑",x1-T-.42,x1-T,y1-2.0,y1-1.15,F+1.55,F+1.75,bottom=True)      # お金の機械
    [share.put(P,"公の長いす布_青",sofa(),dx+1.9+1.95*i,y1-1.55,F,math.pi) for i in range(2) if dx+2.9+1.95*i<x1-1.3]; P.box("木",x0+.2,x0+.75,y1-2.6,y1-.9,F+.95,F+.99,bottom=True); [bar(P,"車_銀",(x0+a,y1-b,F),(x0+a,y1-b,F+.95),.02,5) for a in(.25,.7) for b in(2.5,1.0)]; [P.box("看板_白",x0+.28,x0+.5,y1-2.5+.3*i,y1-2.3+.3*i,F+.99,F+1.03) for i in range(5)]; share.put(P,"公の鉢",uekibachi,x0+.45,y1-.45,F)
    # 台の奥: 仕分けの棚と机
    P.box("木",x0+T+1.6,x1-2.0,y0+T,y0+T+.4,F,F+1.9); P.front("鼻_茶",x0+T+1.65,x1-2.05,F+.05,F+1.85,y0+T+.402); m=int((x1-x0-3.8)/.3)
    for i in range(m):
        u=x0+T+1.65+.3*i; P.box("木",u-.008,u+.008,y0+T+.4,y0+T+.42,F+.05,F+1.88,bottom=True)
        for j in range(7): z=F+.06+.26*j; P.box("木",u,u+.3,y0+T+.4,y0+T+.42,z-.01,z+.005,bottom=True) if i<m-1 else 0; r.random()<.7 and i<m-1 and P.box(r.choice(("看板_白","看板_白","段ボール","布_黄")),u+.03,u+.27,y0+T+.4,y0+T+.41,z+.006,z+r.uniform(.06,.2))
    [share.put(P,"先生の机",jimu,x0+3.2+2.2*i,yc-2.6,F,0) for i in range(max(1,int((x1-x0-5)/2.2))) if yc-y0>5]; [P.box("段ボール",x1-1.0,x1-.5+.1*(i%2),y0+.3+.5*i,y0+.7+.5*i,F,F+.35+.12*(i%2)) for i in range(3)]; [lamp(P,u,v,F+ZC) for u in[x0+1.8+2.9*i for i in range(int((W-1.2)/2.9)+1)] for v in(y1-1.6,yc-1.7)]; tokei(P,x1-1.0,y0+T,F+2.3,1)
# ---- 医院
def iin(P,w,d,L,r,fl):
    import shisetsu
    W=min(w-1.8,12); D=min(d-2.6,9); x0,x1,y1=-W/2,W/2,d/2-1.8; y0=y1-D; h=3.4+(3.0 if fl>1 else 0); O=r.choice(("壁_白","壁_クリーム")); shisetsu.ground(P,"側溝",-w/2+.1,w/2-.1,-d/2+.1,d/2,.012); dx=x0+2.0; up=[(x0+1.2+3.1*i,x0+2.9+3.1*i,3.7,4.9) for i in range(int((W-1.4)/3.1))] if fl>1 else []; xm=x0+W*.56; yc=y0+D*.46
    outer(P,L,x0,x1,y0,y1,h,O,(dx-1.0,dx+1.0),[(dx+1.6,xm-.3,.8,2.2),(xm+.5,x1-.6,1.2,2.2)]+up,[(x0+.8,x0+1.6,1.5,2.1),(xm+.4,x1-.8,1.2,2.1)]+up,[(y1-3.0,y1-1.6,1.2,2.2)],[(y1-2.8,y1-1.4,1.2,2.2),(y0+.8,y0+2.0,1.2,2.2)])
    kit.hip(P,"屋根_茶",x0-T,x1+T,y0-T,y1+T,h,1.5,.5); ie.roof(P,"寄棟","屋根_茶",x0-T,x1+T,y0-T,y1+T,h,1.5,random.Random(7),.5) if L>2 else 0; P.box("屋根_茶",dx-1.6,dx+1.6,y1+T,y1+1.3,2.5,2.62,bottom=True); [P.box("木",dx+s*1.5-.05,dx+s*1.5+.05,y1+1.1,y1+1.2,0,2.5) for s in(-1,1)]
    P.box("看板_白",dx+1.7,xm+1.6,y1+T,y1+.14,2.58,3.1,bottom=True); s="ナシノイイン"; c=(dx+1.7+xm+1.6)/2; k=min(.34,(xm-dx-.6)/(len(s)*.98)); omote.text(P,"看板_緑",s,c+omote.width(s,k)/2-.12,2.84+k/2,k,y1+.143); shisetsu.cross_sign(P,min(xm+1.35,x1-.4),y1+.145,2.84,"看板_赤",.34)
    if L<3: return
    nakami(P,x0,x1,y0,y1,"板_脱衣"); lo=x0+T; hi=x1-T; ye=yc+1.15                                     # yc から ye が廊下
    shikiri(P,"y",ye,x0+3.1,hi,[(xm+1.0,xm+1.9)]); shikiri(P,"y",yc,lo,hi,[(x0+1.0,x0+1.8),(x0+W*.36+.4,x0+W*.36+1.25),(xm+1.0,xm+1.9)]); shikiri(P,"x",xm,ye,y1-T); shikiri(P,"x",xm,y0+T,yc); shikiri(P,"x",x0+W*.27,y0+T,yc)
    # 玄関と待合
    P.poly("タイル_灰",[(dx-1.15,y1-1.3,F+.003),(dx+1.15,y1-1.3,F+.003),(dx+1.15,y1-T,F+.003),(dx-1.15,y1-T,F+.003)]); P.box("木",dx+1.2,dx+1.55,y1-1.4,y1-T-.02,F,F+1.0); [P.box(r.choice(("布_青","看板_緑","壁_茶")),dx+1.19,dx+1.2,y1-1.35+.2*i,y1-1.2+.2*i,F+.08+.3*j,F+.16+.3*j) for i in range(6) for j in range(3)]
    n=2 if xm-dx>4.4 else 1; [share.put(P,"公の長いす布_青",sofa(),dx+2.75+1.9*i,y1-.75,F,math.pi) for i in range(n) if dx+3.6+1.9*i<xm]; P.box("木",dx+2.3,dx+3.3,y1-2.05,y1-1.6,F+.36,F+.4,bottom=True); [bar(P,"木",(dx+a,y1-b,F),(dx+a,y1-b,F+.36),.02,4) for a in(2.35,3.25) for b in(2.0,1.65)]; [P.box(r.choice(IRO),dx+2.35+.3*i,dx+2.6+.3*i,y1-2.0,y1-1.7,F+.4,F+.42) for i in range(3)]; share.put(P,"公の鉢",uekibachi,xm-.4,y1-.4,F); hari(P,x0+3.4,xm-.4,F+1.25,F+1.75,ye+.054,1,r,4); tokei(P,(x0+3.4+xm)/2,ye+.05,F+2.3,1)
    # 受付（右の表の部屋を、窓口のある仕切りで）
    P.side("看板_緑",y1-2.6,y1-1.0,F+1.0,F+1.75,xm-.054,-1); P.side("布_白",y1-2.55,y1-1.05,F+1.04,F+1.71,xm-.056,-1); P.box("木",xm-.32,xm-.05,y1-2.7,y1-.9,F+.95,F+.99,bottom=True); share.put(P,"先生の机",jimu,xm+1.7,y1-1.0,F,math.pi) ; P.box("木",hi-.42,hi,ye+.2,y1-.4,F,F+1.9); [P.side(r.choice(IRO+("看板_白","布_白","壁_クリーム")),ye+.25+.06*i,ye+.30+.06*i,F+.2+.42*j,F+.5+.42*j,hi-.424,-1) for i in range(int((y1-ye-.8)/.06)) for j in range(4) if r.random()<.9]
    # 診察室
    share.put(P,"学校の寝台",bed,hi-.65,y0+T+1.15 if yc-y0>2.8 else y0+1.1,F,0); share.put(P,"先生の机",jimu,xm+.55,y0+1.0,F,math.pi/2); drum(P,"布_紺",xm+1.7,y0+1.9,.17,.17,F+.42,F+.48,14); bar(P,"車_銀",(xm+1.7,y0+1.9,F+.03),(xm+1.7,y0+1.9,F+.42),.025,6); [bar(P,"車_銀",(xm+1.7,y0+1.9,F+.05),(xm+1.7+.2*math.cos(a),y0+1.9+.2*math.sin(a),F+.02),.014,4) for a in[1.257*i for i in range(5)]]; P.box("看板_白",xm+.05,xm+.12,y0+1.7,y0+2.6 if yc-y0>2.9 else yc-.1,F+1.3,F+1.9,bottom=True); P.side("灯",y0+1.75,y0+2.5 if yc-y0>2.9 else yc-.15,F+1.35,F+1.85,xm+.123,1); [P.side("鉄_灰",y0+1.8+.36*i,y0+2.1+.36*i,F+1.4,F+1.8,xm+.125,1) for i in range(2) if y0+2.1+.36*i<yc-.15]
    # 処置室と手洗い
    a=x0+W*.27+.05; P.box("車_銀",a+.1,a+.9,y0+T+.05,y0+T+.5,F+.8,F+.82,bottom=True); [bar(P,"車_銀",(a+u,y0+T+v,F),(a+u,y0+T+v,F+.8),.014,4) for u in(.14,.86) for v in(.09,.46)]; [drum(P,m,a+.2+.14*i,y0+T+.25,.045,.045,F+.82,F+.95,8) for i,m in enumerate(("壁_茶","看板_白","布_青","看板_緑","看板_白"))]; P.box("看板_白",xm-1.15,xm-.05,y0+T,y0+T+.4,F,F+1.8); P.front("布_青",xm-1.1,xm-.1,F+.9,F+1.75,y0+T+.402); bar(P,"車_銀",(a+1.5,y0+.7,F),(a+1.5,y0+.7,F+1.8),.014,5); P.box("布_青",a+1.42,a+1.58,y0+.66,y0+.70,F+1.45,F+1.75,bottom=True); drum(P,"看板_白",x0+.55,y0+.75,.15,.18,F,F+.4,12); P.box("看板_白",x0+.35,x0+.75,y0+T,y0+.4,F+.3,F+.8); P.box("看板_白",x0+T,x0+.5,yc-1.1,yc-.6,F+.7,F+.82,bottom=True); P.side("鏡",yc-1.1,yc-.6,F+1.1,F+1.6,x0+T+.01,1)
    [lamp(P,u,v,F+ZC) for u,v in((dx,y1-1.6),(dx+3,y1-1.6),(xm+2,y1-1.4),(xm+2,(y0+yc)/2),((a+xm)/2,(y0+yc)/2),(x0+1.4,(y0+yc)/2),(0,(yc+ye)/2),(x1-1.6,(yc+ye)/2))]; P.box("布_紺",dx-.6,dx+.6,y1-2.0,y1-1.4,F,F+.012)
# ---- 公民館
def kouminkan(P,w,d,L,r):
    import shisetsu
    W=min(w-2.4,15); D=min(d*.6,9.5); x0,x1=-W/2,W/2; y0=-d/2+1.2; y1=y0+D; h=3.5; O="壁_クリーム"; shisetsu.ground(P,"土",-w/2+.3,w/2-.3,-d/2+.3,d/2,.01); dx=x0+2.0; xh=x0+4.0
    outer(P,L,x0,x1,y0,y1,h,O,(dx-1.0,dx+1.0),[(xh+.5,x1-.5,.3,2.2)],[(xh+.8,x1-.8,.9,2.1),(x0+.7,x0+1.5,1.5,2.1),(x0+2.2,x0+3.6,1.2,2.0)],[(y0+D*.5,y0+D*.5+1.4,1.2,2.1)],[(y0+1.0,y0+2.6,.9,2.1),(y1-2.6,y1-1.0,.9,2.1)])
    kit.hip(P,"屋根_灰",x0-T,x1+T,y0-T,y1+T,h,2.2,.8); ie.roof(P,"寄棟","屋根_灰",x0-T,x1+T,y0-T,y1+T,h,2.2,random.Random(3),.8) if L>2 else 0; kit.gable(P,"屋根_灰",O,dx-1.7,dx+1.7,y1-2.3,y1+1.6,2.9,.9,.3); [P.box("木",dx+s*1.55-.07,dx+s*1.55+.07,y1+1.35,y1+1.49,0,2.9) for s in(-1,1)]; P.box("木",dx-1.7,dx+1.7,y1+1.5,y1+1.6,2.55,2.9,bottom=True); omote.text(P,"看板_白","コウミンカン",dx+omote.width("コウミンカン",.26)/2,2.86,.26,y1+1.603,bold=.13)
    P.box("木",w/2-3.6,w/2-1.2,d/2-1.2,d/2-1.1,.8,2,bottom=True); [P.box("鉄_灰",w/2-3.5+2.2*i-.03,w/2-3.5+2.2*i+.03,d/2-1.18,d/2-1.12,0,.8) for i in range(2)]; P.front("看板_白",w/2-3.5,w/2-1.3,.9,1.9,d/2-1.09); hari(P,w/2-3.45,w/2-1.35,1.0,1.8,d/2-1.085,1,r,5) if L>2 else 0; shisetsu.trees(P,L,[(-w/2+1.5,d/2-1.7)]+([(w/2-1.7,-d/2+2)] if w-W>5.5 else []),r,(4,7))
    if L<3: return
    nakami(P,x0,x1,y0,y1,"板_脱衣"); lo=x0+T; hi=x1-T; yk=y0+D*.42; shikiri(P,"x",xh,y0+T,y1-T,[(y1-2.6,y1-1.2),(yk-1.2,yk-.4)]); shikiri(P,"y",yk,lo,xh-.05,[(x0+1.0,x0+1.8),(x0+2.5,x0+3.3)]); shikiri(P,"x",x0+1.95,y0+T,yk)
    P.poly("タイル_灰",[(dx-1.15,y1-1.2,F+.003),(dx+1.15,y1-1.2,F+.003),(dx+1.15,y1-T,F+.003),(dx-1.15,y1-T,F+.003)]); P.box("木",lo,lo+.36,y1-2.6,y1-.4,F,F+1.1); [P.box(r.choice(("布_青","看板_緑","壁_茶","看板_白")),lo+.36,lo+.37,y1-2.5+.3*i,y1-2.3+.3*i,F+.1+.33*j,F+.17+.33*j) for i in range(7) for j in range(3) if r.random()<.8]
    # 大広間: 畳、床の間がわりの舞台、座卓、座布団、重ねたいす
    n=round((hi-xh-2.2)/.91); m=round((y1-y0-2*T)/1.82); sx=(hi-xh-2.2)/n; sy=(y1-y0-2*T)/m
    for i in range(n):
        for j in range(m): u=xh+.1+sx*i; v=y0+T+sy*j; P.poly("畳",[(u,v,F+.012),(u+sx,v,F+.012),(u+sx,v+sy,F+.012),(u,v+sy,F+.012)]); P.poly("葉_暗",[(u,v,F+.0135),(u+.03,v,F+.0135),(u+.03,v+sy,F+.0135),(u,v+sy,F+.0135)])
    P.box("木",hi-1.9,hi,y0+T+.5,y1-T-.5,F,F+.25); P.box("看板_赤",hi-.05,hi-.02,y0+1.4,y1-1.4,F+1.9,F+2.4,bottom=True); share.put(P,"公の鉢",uekibachi,hi-.4,y0+.9,F+.25)
    for i in range(max(1,int((hi-xh-3.6)/2.3))):
        for v in(y0+D*.32,y0+D*.68):
            u=xh+1.5+2.3*i; P.box("鼻_茶",u-.75,u+.75,v-.3,v+.3,F+.30,F+.34,bottom=True); [bar(P,"鼻_茶",(u+a*.65,v+b*.22,F),(u+a*.65,v+b*.22,F+.3),.025,4) for a in(-1,1) for b in(-1,1)]; [P.box(r.choice(("布_紺","布_紺","看板_赤")),u+a*.38-.24,u+a*.38+.24,v+b*.62-.24,v+b*.62+.24,F+.013,F+.07) for a in(-1,1) for b in(-1,1)]; r.random()<.6 and [drum(P,"素焼き",u+.2*k,v,.035,.04,F+.34,F+.41,8) for k in(-1,0,1)]
    [share.put(P,"公のいす",isu,xh+.5,y0+.5,F+.10*i,0) for i in range(5)]
    # 台所と手洗い
    P.box("車_銀",x0+2.05,xh-.1,y0+T,y0+T+.55,F+.8,F+.84,bottom=True); P.box("壁_クリーム",x0+2.05,xh-.1,y0+T,y0+T+.5,F,F+.8); bar(P,"車_銀",(x0+3,y0+.12,F+.84),(x0+3,y0+.12,F+1.12),.015,5); bar(P,"車_銀",(x0+3,y0+.12,F+1.12),(x0+3,y0+.36,F+1.1),.015,5); drum(P,"車_銀",x0+3.5,y0+.38,.12,.13,F+.85,F+1.02,12); drum(P,"看板_白",x0+.6,y0+.8,.15,.18,F,F+.4,12); P.box("看板_白",x0+.4,x0+.8,y0+T,y0+.42,F+.3,F+.8)
    [lamp(P,u,v,F+ZC) for u in[xh+1.4+2.6*i for i in range(int((hi-xh-1)/2.6)+1) if xh+1.4+2.6*i<hi-.7] for v in(y0+D*.28,y0+D*.72)]; lamp(P,dx,y1-1.8,F+ZC); lamp(P,x0+1.0,y0+1.4,F+ZC,.6); lamp(P,x0+3.0,y0+1.4,F+ZC,.6); tokei(P,(xh+hi)/2,y0+T,F+2.4,1)
def ok(l):
    """この作りがおさまる広さか"""
    w,d=l["r"][3:]; return dict(交番=w>=6 and d>=8,郵便局=w>=12 and d>=8.9,診療所=w>=11 and d>=9.6,公民館=w>=13 and d>=11).get(l["use"],False)
def make(P,l,w,d,L):
    """敷地の使い道で選ぶ"""
    r=random.Random("公"+l["s"]); u=l["use"]; fl=l.get("fl",2)
    if u=="交番": koban(P,w,d,L,r)
    elif u=="郵便局": yubin(P,w,d,L,r,fl)
    elif u=="診療所": iin(P,w,d,L,r,fl)
    else: kouminkan(P,w,d,L,r)
def shell(l):
    """散歩アプリへ渡す。敷地の座標のまま。J: 床の高さと行列"""
    import ireru
    x,y,a,w,d=l["r"]; P=ireru.Rec(None,x,y,a,l["z"]); P.era=l.get("y",1990); P.d=d; make(P,l,w,d,3); g=("硝子","すりガラス")
    return ireru.pack(P,l,dict(id=f"{l['use']}_{round(x)}_{round(y)}",kind=l["use"],floors=[F],matrix=[[P.c,-P.s,0,P.x],[P.s,P.c,0,P.y],[0,0,1,l["z"]],[0,0,0,1]],s=l["s"],year=l.get("y")),[f for f in P.F if f[0] not in g],[],[f for f in P.F if f[0] in g])
