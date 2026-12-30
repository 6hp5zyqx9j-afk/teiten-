"""梨野神社。台地の先の岬にある、町でいちばん古い社。中世に、谷の出口と川を見はらす所にまつられた。
   村のある北東から、杉の並ぶ石の道を約60m歩いて着く。社は村の方を向く。森は町の人が切らずに残してきた（鎮守の森）
   大きい鳥居、二の鳥居、手を洗う所、拝む所（拝殿）と奥の本殿、おどりの舞台（神楽殿）、社務所、お稲荷さん、神輿の蔵、しめ縄の大杉"""
import math,random
import kit,share,michi,omote,ki,tera
from michi import bar,drum
from tenpo import ball
CX,CY,EX,EY=-433.,-288.,-487.4,-346.67                                         # 社のまん中と、入口（街の座標。敷地のふちの上）
A=math.atan2(-(EX-CX),EY-CY); NAGA=math.hypot(EX-CX,EY-CY); share.MARU.update({"こま犬0":78,"こま犬1":78,"白いきつね0":70,"白いきつね1":70,"石の灯ろう":28})                      # +y が入口の方
def sugi(P,h,r):
    """杉。まっすぐ高い幹と、細くとがった枝ぶり"""
    n=9; ox,oy=r.uniform(-.02,.02)*h,r.uniform(-.02,.02)*h; X=lambda z:(ox*(z/h)**2,oy*(z/h)**2,z); g=lambda z:.0165*h*(1-z/h)**.8+.02; ki.root(P,X(h*.12),g(h*.12),h,r); Z=[h*(.12+.86*i/n) for i in range(n+1)]
    [ki.rod(P,"幹",X(a),X(b),g(a),g(b),14 if i<4 else 8,ki.unit((ox*a,oy*a,h*h)),ki.unit((ox*b,oy*b,h*h))) for i,(a,b) in enumerate(zip(Z,Z[1:]))]
    [bar(P,"幹",X(z),(X(z)[0]+.5*math.cos(a),X(z)[1]+.5*math.sin(a),z-.1),.02,4) for z,a in[(h*r.uniform(.16,.34),r.uniform(0,6.28)) for _ in range(9)]]        # 枯れた下枝
    t=.05+.003*h; k=0
    while (z:=h*(.33+.65*k/74))<h*.985:
        u=(z/h-.33)/.67; R=h*(.145*(1-u)**.75*min(1,.55+u*4)+.012); a=2.4*k+r.uniform(-.3,.3); c=R*r.uniform(.72,1.1); x0,y0,_=X(z); E_=(x0+c*math.cos(a),y0+c*math.sin(a),z-.22*c+.02*h*u); bar(P,"幹",(x0,y0,z),E_,.012+.0012*h*(1-u),4); m=int(150+170*(1-u))
        for _ in range(m):
            f=r.uniform(.25,1.1); w=(.22+.30*(1-f*.6))*c*.62+.10; p=(x0+c*f*math.cos(a)+r.gauss(0,w*.55),y0+c*f*math.sin(a)+r.gauss(0,w*.55),z+(E_[2]-z)*f+r.gauss(0,w*.33)-.05); o=ki.unit((math.cos(a)*.6+r.gauss(0,.4),math.sin(a)*.6+r.gauss(0,.4),.6+r.gauss(0,.35))); q=(p[0]-x0)*math.cos(a)+(p[1]-y0)*math.sin(a); ki.leaf(P,"葉" if q>c*.8 and r.random()<.7 else "葉_暗",p,o,t*r.uniform(.8,1.35),r,.55)
        k+=1
def ki_put(P,x,y,h,r):
    H=max(8,round(h/3)*3); k=r.randrange(3); share.put(P,f"杉{H}_{k}",lambda Q:sugi(Q,H,random.Random(f"杉{H}{k}")),x,y,0,r.uniform(0,6.28),h/H)
def nawa(P,a,b,t,n=16,tare=.18,shide=4):
    """しめ縄と、白い紙。まん中が太い"""
    f=lambda u:tuple(a[i]+(b[i]-a[i])*u-(tare*4*u*(1-u) if i==2 else 0) for i in range(3)); q=lambda u:t*(.45+.55*math.sin(math.pi*u)**.6)
    for s in(0,2.09,4.19): V=[]; [V.append((lambda c,w,e:(c[0],c[1]+w*.55*math.cos(e),c[2]+w*.55*math.sin(e)))(f(i/n/2),q(i/n/2),s+i*.8)) for i in range(2*n+1)]; [bar(P,"草_枯",c,d,q((i+.5)/n/2)*.62,6) for i,(c,d) in enumerate(zip(V,V[1:]))]
    for i in range(shide):
        c=f((i+.5)/shide); y=c[1]+t*.9; x=c[0]; z=c[2]-t*.4
        for j in range(4): dx=.055*(j%2); [P.poly("布_白",[(x+dx-.05,y+.01*g,z-.13*j),(x+dx+.05,y+.01*g,z-.13*j),(x+dx+.05,y+.01*g,z-.13*j-.15),(x+dx-.05,y+.01*g,z-.13*j-.15)][::g]) for g in(1,-1)]
def torii(P,y,k,m="墓石",naw=True):
    """石の大きい鳥居。柱が少し内へかたむく"""
    [drum(P,m,s*1.95*k,y,.34*k,.32*k,-.1,.30*k,16) for s in(-1,1)]; [ki.rod(P,m,(s*1.95*k,y,.25*k),(s*1.72*k,y,4.0*k),.205*k,.175*k,16) for s in(-1,1)]; [drum(P,m,s*1.73*k,y,.23*k,.25*k,3.92*k,4.06*k,16) for s in(-1,1)]
    P.box(m,-2.25*k,2.25*k,y-.11*k,y+.11*k,3.05*k,3.32*k,bottom=True); P.box(m,-.17*k,.17*k,y-.09*k,y+.13*k,3.32*k,4.06*k); n=10; f=lambda i:(-2.75*k+5.5*k*i/n,.22*k*abs(2*i/n-1)**2.4)
    for i in range(n):
        (a,u),(b,v)=f(i),f(i+1)
        for mm,w,z0,z1 in((m,.17,4.05,4.29),(m,.23,4.29,4.55)): p,q,z0,z1=y-w*k,y+w*k,z0*k,z1*k; P.poly(mm,[(a,q,z0+u),(b,q,z0+v),(b,q,z1+v),(a,q,z1+u)][::-1]); P.poly(mm,[(a,p,z0+u),(b,p,z0+v),(b,p,z1+v),(a,p,z1+u)]); P.poly(mm,[(a,p,z1+u),(b,p,z1+v),(b,q,z1+v),(a,q,z1+u)]); P.poly(mm,[(a,p,z0+u),(b,p,z0+v),(b,q,z0+v),(a,q,z0+u)][::-1]); [P.poly(mm,[(x,p,z0+u if s<0 else z0+v),(x,q,z0+u if s<0 else z0+v),(x,q,z1+u if s<0 else z1+v),(x,p,z1+u if s<0 else z1+v)][::s]) for x,s,on in((a,-1,i==0),(b,1,i==n-1)) if on]
    if naw: nawa(P,(-1.62*k,y+.26*k,3.02*k),(1.62*k,y+.26*k,3.02*k),.10*k)
def akatorii(P):
    """お稲荷さんの、小さい赤い鳥居"""
    [drum(P,"朱",x,0,.055,.05,.16,1.95,10) for x in(-.55,.55)]; [drum(P,"鉄",x,0,.065,.065,0,.17,10) for x in(-.55,.55)]; P.box("朱",-.72,.72,-.03,.03,1.55,1.64,bottom=True); P.box("朱",-.82,.82,-.045,.045,1.93,2.0,bottom=True); P.box("鉄",-.88,.88,-.06,.06,2.0,2.05,bottom=True); P.box("朱",-.04,.04,-.025,.025,1.64,1.93)
def koma(P,s):
    """こま犬。s=1 は口をあけ、-1 は閉じる。台の上にすわる。+y を見る"""
    m="墓石"; [P.box("側溝",-a,a,-b,b,z0,z1) for a,b,z0,z1 in((.52,.72,0,.22),(.42,.60,.22,.95),(.48,.66,.95,1.08))]; z=1.08; P.box(m,-.27,.27,-.48,.48,z,z+.08)
    ball(P,m,0,-.24,z+.30,.25,.95,12); [ball(P,m,x,-.16,z+.20,.15,.8,10) for x in(-.17,.17)]; ki.rod(P,m,(0,-.20,z+.35),(0,.14,z+.62),.235,.20,12); [bar(P,m,(x,.20,z+.60),(x,.30,z+.08),.062,8) for x in(-.13,.13)]; [ball(P,m,x,.34,z+.11,.085,.7,8) for x in(-.13,.13)]; [ball(P,m,x,.10,z+.11,.085,.7,8) for x in(-.25,.25)]
    hx=-s*.05; ball(P,m,hx,.20,z+.88,.20,.95,12); P.box(m,hx-.115,hx+.115,.30,.46,z+.84,z+.94,bottom=True); P.box(m,hx-.10,hx+.10,.28,.42 if s>0 else .44,z+(.70 if s>0 else .765),z+(.755 if s>0 else .835),bottom=True); P.box("朱" if s>0 else m,hx-.08,hx+.08,.30,.40,z+.76,z+.82) ; [ball(P,"鉄",hx+x,.375,z+.985,.022,1,6) for x in(-.075,.075)]; ball(P,m,hx,.46,z+.93,.04,.8,7)
    [ball(P,m,hx+.205*math.cos(a),.17-.05*abs(math.cos(a)),z+.86+.20*math.sin(a),.065,1,7) for a in[-.6+4.35*i/9 for i in range(10)]]; [ball(P,m,.19*math.cos(a),.05-.09*j,z+.66-.08*j,.06,1,6) for j in range(3) for a in(-.2,.5,1.3,1.85,2.6,3.3)]; [ball(P,m,.0+.09*math.cos(a)*q,-.46+.02*q,z+.40+.17*q+.05*math.sin(a),.075,1.3,7) for q in(0,1,1.7) for a in(0,2.1,4.2)]
def toro(P):
    """石の灯ろう。高さ2m"""
    m="墓石"; drum(P,m,0,0,.40,.38,0,.16,6); drum(P,m,0,0,.30,.22,.16,.28,12); drum(P,m,0,0,.135,.125,.28,1.14,12); drum(P,m,0,0,.15,.15,.68,.74,12); drum(P,m,0,0,.20,.33,1.14,1.26,6); [P.box(m,x-.04,x+.04,y-.04,y+.04,1.26,1.58) for x in(-.16,.16) for y in(-.16,.16)]; P.box("すりガラス",-.12,.12,-.12,.12,1.27,1.56); V=((.46,1.58),(.40,1.66),(.22,1.76),(.10,1.84)); drum(P,m,0,0,.44,.46,1.55,1.58,6); [drum(P,m,0,0,p,q,u,v,6) for (p,u),(q,v) in zip(V,V[1:])]; drum(P,m,0,0,.05,.09,1.84,1.92,8); drum(P,m,0,0,.09,.0,1.92,2.05,8)
def oke(P,f,*a,**k):
    """銅の屋根で、寺の屋根の作り方を使う"""
    o=tera.K; tera.K="銅板"
    try: return f(P,*a,**k)
    finally: tera.K=o
def haiden(P,L):
    """拝殿。床が高く、表の戸があいている。中に大きい太鼓と鏡"""
    a,b=4.6,3.2; F=.95; Z=3.55; U=[-a,-a+3.2,a-3.2,a]; V=[-b,0,b]
    P.box("石垣",-a-1.2,a+1.2,-b-1.2,b+3.1,-.02,.12,"側溝"); P.box("木",-a-.95,a+.95,-b-.95,b+1.1,F-.12,F,bottom=True); [drum(P,"木",u,v,.05+.06,.11,.12,F-.1,8) for u in(-a-.8,-1.4,1.4,a+.8) for v in(-b-.8,b+.95)]
    [drum(P,"木",u,v,.14,.14,.12,Z+.1,12) for u in U for v in V if abs(u)==a or v!=0]; [drum(P,"木",u,b+2.35,.13,.13,.12,Z-.15,12) for u in(-1.45,1.45)]; P.box("木",-1.75,1.75,b+2.25,b+2.45,Z-.45,Z-.18,bottom=True); [P.box("木",u-.07,u+.07,b,b+2.4,Z-.2,Z,bottom=True) for u in(-1.45,1.45)]
    if L<3: P.box("板壁",-a,a,-b,b,F,Z); oke(P,tera.yane,a+2.1,b+2.0,Z+.12,3.5,.5,a-.7,L); return
    [P.box("木",*q,Z-.1,Z+.12,bottom=True) for q in((-a-.2,a+.2,b-.1,b+.1),(-a-.2,a+.2,-b-.1,-b+.1),(-a-.1,-a+.1,-b,b),(a-.1,a+.1,-b,b))]; [P.box("木",*q,2.75,2.9,bottom=True) for q in((-a,a,b-.07,b+.07),(-a,-a+.14,-b,b),(a-.14,a,-b,b))]
    P.front("板壁",-a,a,F,2.8,-b-.03,-1); P.front("板_脱衣",-a,a,F,2.8,-b+.03); P.front("壁_白",-a,a,2.8,Z,-b-.03,-1); P.front("内_白",-a,a,2.8,Z,-b+.03)
    for x,o in((-a,-1),(a,1)): P.side("板壁",-b,0,F,2.8,x+o*.03,o); P.side("板_脱衣",-b,0,F,2.8,x-o*.03,-o); tera.shoji(P,x-o*.0,.14,b-.14,F,2.75,"x",-o); P.side("木",.14,b-.14,F,2.75,x+o*.01,o); P.side("壁_白",-b,b,2.8,Z,x+o*.03,o); P.side("内_白",-b,b,2.8,Z,x-o*.03,-o)
    P.front("壁_白",-a,a,2.9,Z,b+.02); P.front("内_白",-a,a,2.9,Z,b-.02,-1); [tera.tobira(P,p,q,F,2.75,b) for p,q in((-a+.14,-a+1.6),(-a+1.6,-a+3.06),(a-3.06,a-1.6),(a-1.6,a-.14))]
    P.poly("板_脱衣",[(-a,-b,F+.004),(a,-b,F+.004),(a,b,F+.004),(-a,b,F+.004)]); P.poly("木",[(-a,b,Z-.02),(a,b,Z-.02),(a,-b,Z-.02),(-a,-b,Z-.02)]); [P.box("鼻_茶",-a,a,v-.03,v+.03,Z-.09,Z-.02,bottom=True) for v in(-2.4,-1.6,-.8,0,.8,1.6,2.4)]; [P.box("鼻_茶",u-.03,u+.03,-b,b,Z-.085,Z-.02,bottom=True) for u in[-4+.8*i for i in range(11)]]
    for i in range(4): P.box("木",-1.7,1.7,b+1.1+.28*i-.02,b+1.38+.28*i,.12,F-.18*(i+1),bottom=True)
    for s in(-1,1): bar(P,"木",(s*1.78,b+1.05,F+.72),(s*1.78,b+2.15,.86),.045,6); [drum(P,"木",s*1.78,v,.06,.06,z,z+h,8) for v,z,h in((b+1.02,F,.85),(b+2.2,.12,.82))]; [drum(P,"金箔",s*1.78,v,.065,.02,z,z+.12,8) for v,z in((b+1.02,F+.85),(b+2.2,.94))]; [bar(P,"木",(s*1.8,b+1.0,F+z),(s*(a+.85),b+1.0,F+z),.03,6) for z in(.35,.7)]; [bar(P,"木",(s*(a+.85),b+1.0,F+z),(s*(a+.85),-b-.85,F+z),.03,6) for z in(.35,.7)]; [P.box("木",s*u-.04,s*u+.04,v-.04,v+.04,F,F+.72) for u,v in((3.3,b+1.0),(a+.85,b+1.0),(a+.85,1.2),(a+.85,-1.),(a+.85,-b-.85))]
    P.box("木",-.70,.70,b+.35,b+.92,F,F+.58); [P.box("木",-.66+.12*i,-.60+.12*i,b+.38,b+.89,F+.58,F+.60) for i in range(12)]; omote.text(kit.Put(P.M,*P.p(0,b+.92,0)[:2],math.atan2(P.s,P.c),P.z),"金箔","ホウノウ",.48,F+.42,.24,.004)       # さいせん箱
    nawa(P,(-1.4,b+2.62,Z-.42),(1.4,b+2.62,Z-.42),.17,tare=.10); y=b+1.25; [ball(P,"金箔",x,y,2.98,.11,1,12) for x in(-.0,)]; q=[(.025*math.sin(i*1.3),y+.025*math.cos(i*1.3),2.88-.13*i) for i in range(13)]; [bar(P,("看板_赤","布_白","布_紺","布_白")[i%4],c,d,.034,6) for i,(c,d) in enumerate(zip(q,q[1:]))]
    for s in(-1,1): X=s*2.3; drum(P,"看板_白",X,b+.75,.17,.17,2.10,2.62,14); [drum(P,"鉄",X,b+.75,.12,.12,z,z+.04,12) for z in(2.07,2.62)]; bar(P,"鉄",(X,b+.75,2.66),(X,b+.75,2.95),.008,4); omote.text(kit.Put(P.M,*P.p(X,b+.75,0)[:2],math.atan2(P.s,P.c),P.z),"看板_赤","ナシノ",.055,2.54,.13,.172,down=True); michi.DENKYU.append((*P.p(X,b+1.05,2.35),.6))
    # 中: 段と鏡、まく、太鼓
    P.box("木",-1.5,1.5,-b+.1,-b+1.1,F,F+.55); P.box("木",-1.1,1.1,-b+.1,-b+.75,F+.55,F+.95); drum(P,"木",0,-b+.45,.16,.10,F+.95,F+1.06,12); import shoubou; q=[(.24*math.cos(math.tau*i/24),-b+.46,F+1.32+.24*math.sin(math.tau*i/24)) for i in range(24)]; P.poly("鏡",q[::-1]); [bar(P,"金箔",c,d,.018,5) for c,d in zip(q,q[1:]+q[:1])]
    for s in(-1,1): P.poly("布_紺",[(s*1.6,-b+.12,Z-.15),(s*.4,-b+.12,Z-.15),(s*1.35,-b+.12,F+1.4),(s*1.6,-b+.12,F+1.0)][::-s]); drum(P,"看板_白",s*.85,-b+.5,.05,.05,F+.95,F+1.12,10); [bar(P,"葉_暗",(s*.85,-b+.5,F+1.1),(s*.85+.13*math.cos(k),-b+.5+.09*math.sin(k),F+1.42+.05*(k%2)),.012,4) for k in range(6)]; P.box("木",s*1.3-.13,s*1.3+.13,-b+.75,-b+1.0,F+.55,F+.62)
    shoubou.drum2(P,"木",a-1.55,-.6,F+1.05,.50,1.0,1,20); [shoubou.drum2(P,"布_白",a-1.55+dx,-.6,F+1.05,.46,.02,1,20) for dx in(-.012,.992)]; [P.box("木",a-1.35+.6*i,a-1.27+.6*i,-1.1,-.1,F,F+.62) for i in(0,1)]; [P.box("布_紺",-a+.5+.62*i,-a+1.0+.62*i,.7+.7*j,1.2+.7*j,F+.01,F+.07) for i in range(4) for j in range(3)]
    from gakko import lamp; lamp(P,0,-b+1.7,Z-.1,1.2); lamp(P,-2.6,.6,Z-.1,1.2)
    oke(P,tera.yane,a+2.1,b+2.0,Z+.42,3.4,.5,a-.7,3,g=.62)
    [P.poly("木",[(s*2.15,b+1.0,Z+1.45),(s*2.15,b+2.6,Z+.62),(s*2.15,b+2.6,Z+.35),(s*2.15,b+.2,Z+.35)][::g_]) for s in(1,-1) for g_ in(1,-1)]; n=6; W=2.15; z0=lambda t:Z+.30-.02*t; f=lambda u,t:(u*W,b+1.2+2.2*t,Z+1.35-1.12*t+.10*abs(u)**3)                                                      # 前へ張り出す屋根（向拝）
    for i in range(n):
        for j in range(3): u,v,t,w=-1+2*i/n,-1+2*(i+1)/n,j/3,(j+1)/3; q=[f(u,t),f(v,t),f(v,w),f(u,w)]; P.poly("銅板",q[::-1]); P.poly("木",[(x,y,z-.14) for x,y,z in q]); j==2 and P.poly("鼻_茶",[(f(u,1)[0],f(u,1)[1],f(u,1)[2]-.15),(f(v,1)[0],f(v,1)[1],f(v,1)[2]-.15),f(v,1),f(u,1)][::-1])
    [P.poly("鼻_茶",[(s*W,f(1,t)[1],f(1,t)[2]-(.15 if k else 0)) for t,k in((0,0),(1,0),(1,1),(0,1))][::s]) for s in(1,-1)]
def honden(P,L):
    """奥の本殿。小さいが、いちばん古い。前へ長く流れる屋根に、千木とかつお木"""
    a,b=1.7,1.5; F=1.5; Z=3.7; P.box("石垣",-a-1.0,a+1.0,-b-1.0,b+1.6,0,.35,"側溝"); [drum(P,"木",x,y,.12,.12,.35,Z,10) for x in(-a,a) for y in(-b,b)]; [drum(P,"木",x,b+1.25,.10,.10,.35,Z-.4,10) for x in(-a,a)]; P.box("木",-a-.7,a+.7,-b-.3,b+.7,F-.1,F,bottom=True); P.box("板壁",-a,a,-b,b,F,Z); P.front("木",-a*.7,a*.7,F+.05,Z-.5,b+.03); [P.box("金箔",x-.03,x+.03,b+.03,b+.05,F+.5,F+.62,bottom=True) for x in(-.06,.06)]; [P.box("木",-.8,.8,b+.7+.2*i,b+.9+.2*i,.35,F-.23*(i+1)) for i in range(4)]; P.box("木",-a-.1,a+.1,b+1.17,b+1.33,Z-.55,Z-.35,bottom=True)
    X=a+.85; top=5.7; g=lambda t:(-.05+(b+2.05)*t,top-2.05*t**.72-.35*t); k_=lambda t:(-(b+.95)*t-.0,top-1.75*t**.8); n=8                          # 流れ造り。前が長い
    for q,s in((g,1),(k_,-1)):
        for i in range(n):
            (y0,z0),(y1,z1)=q(i/n),q((i+1)/n); Q=[(-X,y0,z0),(X,y0,z0),(X,y1,z1),(-X,y1,z1)]; P.poly("銅板",Q[::-1] if s>0 else Q); P.poly("木",[(x,y,z-.16) for x,y,z in(Q if s>0 else Q[::-1])]); [P.poly("木",[(x,y0,z0-.17),(x,y1,z1-.17),(x,y1,z1),(x,y0,z0)][::o*s]) for x,o in((X,1),(-X,-1))]
        (y,z)=q(1); P.poly("木",[(-X,y,z-.17),(X,y,z-.17),(X,y,z),(-X,y,z)][::-s])
    for x,o in((-a,-1),(a,1)): P.poly("壁_白",[(x+o*.01,b,Z),(x+o*.01,b*.5,top-1.05),(x+o*.01,0,top-.2),(x+o*.01,-b*.5,top-.95),(x+o*.01,-b,Z)][::o])
    P.box("銅板",-X-.1,X+.1,-.16,.16,top-.08,top+.18); [drum_x(P,x) for x in(-1.4,-.7,0,.7,1.4)]
    for x in(-X+.12,X-.12): [bar(P,"木",(x,s*.12,top+.05),(x,s*-.62,top+1.0),.055,4) for s in(-1,1)]
def drum_x(P,x):
    n=12; C=[(.11*math.cos(math.tau*i/n),5.98+.11*math.sin(math.tau*i/n)) for i in range(n)]; [P.poly("木",[(x-.09+.18*k,0,0) for k in()]) if False else 0]; bar(P,"木",(x,-.48,5.98),(x,.48,5.98),.10,12); [bar(P,"金箔",(x,s*.48,5.98),(x,s*.50,5.98),.104,12) for s in(-1,1)]
def kagura(P,L):
    """神楽殿。祭りの日に、おどりを見せる舞台。3方があいている"""
    a,b=2.9,2.7; P.box("石垣",-a-.3,a+.3,-b-.3,b+.3,0,.15,"側溝"); P.box("板壁",-a,a,-b,b,.15,.95); P.box("板_脱衣",-a-.12,a+.12,-b-.12,b+.12,.95,1.05,bottom=True); [P.box("木",x-.1,x+.1,y-.1,y+.1,1.05,3.7) for x in(-a+.1,a-.1) for y in(-b+.1,b-.1)]; P.front("板_脱衣",-a+.1,a-.1,1.05,3.5,-b+.1); P.front("板壁",-a+.1,a-.1,1.05,3.5,-b+.06,-1); [P.box("木",*q,3.45,3.7,bottom=True) for q in((-a,a,b-.18,b-.02),(-a,a,-b+.02,-b+.18),(-a+.02,-a+.18,-b,b),(a-.18,a-.02,-b,b))]
    [bar(P,"木",(x,-b+.2,1.6),(x,b-.2,1.6),.03,6) for x in(-a+.1,a-.1)]; P.poly("木",[(-a,b,3.66),(a,b,3.66),(a,-b,3.66),(-a,-b,3.66)]); (oke(P,tera.koyane,"切妻","銅板",-a,a,-b,b,3.72,1.9,None,.9) if L>=3 else kit.gable(P,"銅板","木",-a,a,-b,b,3.72,1.9,.9)); [P.box("木",a-.05+.3*i,a+.27+.3*i,-b+.3,-b+1.2,0,.78-.26*i) for i in range(3)]; P.box("看板_緑",-1.3,1.3,-b+.105,-b+.11,1.7,3.0,bottom=True); ball(P,"葉_暗",0,-b+.115,2.4,.0001,1,6)
    for i in range(7): P.poly("葉",[(-1.1+.36*i,-b+.118,2.2+.2*(i%3)),(-.7+.36*i,-b+.118,2.2+.2*(i%3)),(-.9+.36*i,-b+.118,2.6+.2*(i%3))][::-1])
    P.poly("幹",[(-.12,-b+.12,1.72),(.10,-b+.12,1.72),(.03,-b+.12,2.5),(-.05,-b+.12,2.5)][::-1])
def kura(P,L):
    """神輿の蔵。白い壁に、鉄の戸"""
    P.box("石垣",-1.9,1.9,-1.6,1.6,0,.35,"側溝"); P.box("壁_白",-1.8,1.8,-1.5,1.5,.35,3.1); P.front("鉄_灰",-1.1,1.1,.4,2.55,1.52); P.box("鉄",-.02,.02,1.52,1.54,.4,2.55,bottom=True); P.box("鉄",-.12,.12,1.54,1.60,1.35,1.5,bottom=True); (tera.koyane(P,"切妻","屋根_灰",-1.8,1.8,-1.5,1.5,3.1,1.1,None,.45) if L>=3 else kit.gable(P,"屋根_灰","壁_白",-1.8,1.8,-1.5,1.5,3.1,1.1,.45)); P.box("木",1.25,1.5,1.51,1.55,1.2,2.2,bottom=True); omote.text(P,"看板_白","ミコシ",1.375+.09,2.1,.2,1.553,down=True)
def ema(P):
    """絵馬の棚と、おみくじを結ぶ縄"""
    r=random.Random(6); [P.box("木",x-.05,x+.05,-.05,.05,0,2.0) for x in(-1.2,1.2)]; tera.koyane(P,"切妻","銅板",-1.25,1.25,-.12,.12,2.0,.2,None,.3)
    for z in(.95,1.32,1.69): P.box("木",-1.2,1.2,-.02,.02,z,z+.04,bottom=True); [(P.box("木",x-.075,x+.075,.03+.012*(i%3),.04+.012*(i%3),z-.13,z-.02,bottom=True),P.front(r.choice(("看板_赤","布_青","葉_明","布_黄","鼻_茶")),x-.045,x+.045,z-.11,z-.045,.0415+.012*(i%3))) for i,x in enumerate([-1.08+.135*i for i in range(17)]) if r.random()<.72]
    [P.box("木",x-.04,x+.04,-.04,.04,0,1.5) for x in(1.75,3.35)]
    for z in(.7,1.05,1.4): bar(P,"草_枯",(1.75,0,z),(3.35,0,z),.008,4); [P.box("布_白",x-.012,x+.012,-.02,.02,z-.05-.03*(i%3),z+.03,bottom=True) for i,x in enumerate([1.85+.035*i for i in range(42)]) if r.random()<.8]
def kitsune(P,s):
    """白いきつね。赤い前かけ"""
    m="看板_白"; P.box("側溝",-.2,.2,-.28,.28,0,.55); z=.55; ki.rod(P,m,(0,-.12,z+.02),(0,.02,z+.42),.13,.08,10); [bar(P,m,(x,.08,z+.34),(x,.12,z),.032,6) for x in(-.05,.05)]; ball(P,m,0,.06,z+.52,.085,1,10); ki.rod(P,m,(0,.10,z+.51),(0,.24,z+.48),.055,.018,8); [P.poly(m,[(x-.03,.04,z+.58),(x+.03,.04,z+.58),(x*1.2,.03,z+.72)][::g]) for x in(-.05,.05) for g in(1,-1)]; V=[(0,-.14,z+.1),(s*.02,-.27,z+.3),(0,-.24,z+.55),(0,-.16,z+.70)]; [ki.rod(P,m,c,d,p,q,8) for c,d,p,q in zip(V,V[1:],(.04,.08,.07),(.08,.07,.01))]; drum(P,"看板_赤",0,.05,.10,.14,z+.42,z+.24,10,False)
def inari(P,L):
    """お稲荷さん。赤い小さい鳥居が並ぶ先に、赤い祠"""
    [share.put(P,"赤い小さい鳥居",akatorii,0,1.6+.95*i,0,0) for i in range(9)]; P.box("側溝",-1.0,1.0,-1.3,.7,0,.4); Q=kit.Put(P.M,*P.p(0,-.45,0)[:2],math.atan2(P.s,P.c),P.z+.4); [Q.box("朱",x-.05,x+.05,y-.05,y+.05,0,1.45) for x in(-.55,.55) for y in(-.45,.45)]; Q.box("壁_白",-.5,.5,-.42,.35,.35,1.4,bottom=True); Q.box("朱",-.65,.65,-.55,.6,.28,.35,bottom=True); Q.front("木",-.35,.35,.4,1.25,.36); (oke(Q,tera.koyane,"切妻","銅板",-.6,.6,-.5,.5,1.45,.5,None,.35) if L>=3 else kit.gable(Q,"銅板","朱",-.6,.6,-.5,.5,1.45,.5,.35))
    [share.put(P,f"白いきつね{k}",lambda Q,s=s:kitsune(Q,s),s*.75,1.05,0,0) for k,s in((0,-1),(1,1))]; P.box("木",-.3,.3,.35,.6,.4,.7)
def make(P0,l,w,d,r,L):
    import shisetsu,doboku; M=P0.M; z=l["z"]; r=random.Random("梨野神社"); M.quad("土",[(q[0],q[1],z+.004) for q in l["p"]]); P=kit.Put(M,CX,CY,A,z); P.era=1700; at=lambda x,y,a=0,h=0:kit.Put(M,*P.p(x,y,0)[:2],A+a,z+h); N=NAGA
    # 石を積んだ一段高い所に、拝殿と本殿
    H=1.0; P.box("石垣",-9,9,-17,8.6,-.05,H,"砕石"); P.box("側溝",-9.12,9.12,8.35,8.72,H-.16,H+.02,bottom=True); [P.box("側溝",*sorted((s*8.75,s*9.12)),-17.1,8.35,H-.16,H+.02,bottom=True) for s in(-1,1)]; [P.box("墓石",-2.6,2.6,8.70+.34*i,9.04+.34*i,0,H-.2*(i+1)) for i in range(4)]; [P.box("墓石",*sorted((s*2.6,s*2.95)),8.6,10.1,0,.5) for s in(-1,1)]
    haiden(at(0,0,0,H),L); honden(at(0,-10.4,0,H),L); P.box("歩道",-1.4,1.4,6.35,8.4,H-.02,H+.03)
    if L>=2: P.box("木",-.9,.9,-7.6,-4.0,H+.7,H+.85,bottom=True); [P.box("木",x-.07,x+.07,y-.07,y+.07,H,H+2.6) for x in(-.95,.95) for y in(-7.4,-5.6,-4.2)]; Q=at(0,-5.8,0,H); (oke(Q,tera.koyane,"切妻","銅板",-1.0,1.0,-1.7,1.7,2.6,.7,None,.45) if L>=3 else kit.gable(Q,"銅板","木",-1,1,-1.7,1.7,2.6,.7,.45))
    if L>=3:                                                                        # 本殿を囲む、板のさく
        E=[(-4,-14.6),(4,-14.6),(4,-6.9),(1.4,-6.9)],[(-4,-14.6),(-4,-6.9),(-1.4,-6.9)]
        for V in E:
            for (x0,y0),(x1,y1) in zip(V,V[1:]):
                n=max(1,round(math.hypot(x1-x0,y1-y0)/.16)); [P.box("木",x0+(x1-x0)*i/n-.03,x0+(x1-x0)*i/n+.03,y0+(y1-y0)*i/n-.03,y0+(y1-y0)*i/n+.03,H,H+1.5+(.2 if i%10==0 else 0)) for i in range(n+1)]; [bar(P,"木",(x0,y0,H+q),(x1,y1,H+q),.035,4) for q in(.35,1.25)]
    # 石の道、鳥居、灯ろう、こま犬
    y=10.1
    while y<N-3.4:
        h=min(r.uniform(.8,1.3),N-3.4-y); n=r.choice((2,3)); U=[-1.5]+sorted(3.*k/n-1.5+r.uniform(-.35,.35) for k in range(1,n))+[1.5]; [P.box("歩道" if (int(y*7)+k*3)%4 else "側溝",a+.008,b-.008,y,y+h-.014,0,.045+.004*((int(y*5)+k)%3)) for k,(a,b) in enumerate(zip(U,U[1:]))] if L>=2 else P.box("歩道",-1.5,1.5,y,y+h,0,.05); y+=h
    u,v=6.3*P.c+2.59*P.s,-6.3*P.s+2.59*P.c; e=lambda x:N+x*v/u; X=[-1.5,-.5,.5,1.5]; [P.poly("歩道" if i%2 else "側溝",[(a+.008,N-3.39,.047),(b-.008,N-3.39,.047),(b-.008,e(b),.047),(a+.008,e(a),.047)]) for i,(a,b) in enumerate(zip(X,X[1:]))]; n=(-v/math.hypot(u,v)*.75,u/math.hypot(u,v)*.75); n=n if n[1]>0 else (-n[0],-n[1])      # 敷地のふちはななめ。道との25cmの段は、坂の石ですりつける
    P.poly("側溝",[(-1.9,e(-1.9),.05),(1.9,e(1.9),.05),(1.9+n[0],e(1.9)+n[1],-.25),(-1.9+n[0],e(-1.9)+n[1],-.25)]); torii(P,N-4.9,1.45,"墓石",L>=2); torii(P,31.,1.05,"墓石",L>=2)
    if L>=2:
        T=[16.5+6.2*i for i in range(int((N-24)/6.2)+1)]; [share.put(P,"石の灯ろう",toro,s*2.75,y,0,0) for y in T for s in(-1,1) if abs(y-31)>2.2]; [michi.DENKYU.append((*P.p(s*2.75,y,1.42),.35)) for y in T[::2] for s in(-1,1)]; [share.put(P,f"こま犬{k}",lambda Q,s=s:koma(Q,s),-s*3.7,12.2,0,s*.25) for k,s in((0,1),(1,-1))]
    if L>=3:
        import kusa
        share.put(P,"手を洗う所",tera.chozu,-6.4,23.5,0,-math.pi/2); share.put(P,"絵馬の棚",ema,8.2,17.5,0,math.pi/2)
        x,y=3.6,N-1.6; P.box("墓石",x-.55,x+.55,y-.4,y+.4,0,.35); P.box("墓石",x-.26,x+.26,y-.2,y+.2,.35,2.75); Q=at(x,y+.2); omote.text(Q,"鉄","ナシノジンジャ",.13,2.6,.27,.004,down=True)
        for s in(-1,1): [bar(P,"車_銀",(s*3.7,N-6.6,0),(s*3.7,N-6.6,7.2),.045,8)]; [drum(P,"側溝",s*3.7,N-6.6,.2,.2,0,.4,10) for s in(-1,1)]
        [kusa.put(P,r.choice(("細い草","根生え","枯れ草")),s*r.uniform(1.8,6.),r.uniform(11,N-1),r,0,r.uniform(.4,.9)) for s in(-1,1) for _ in range(70)]
    kagura(at(-13.6,15.5,-math.pi/2),L); kura(at(-14.5,5.5,-math.pi/2+.0),L); inari(at(15.5,4.5,.0),L); Q=at(14.2,27.5,math.pi/2); tera.kuri(Q,10.5,7.,L,r)
    if L>=3: Q=at(10.55,30.4,math.pi/2); Q.box("木",-1.3,1.3,-.1,.45,.9,.96,bottom=True); [Q.box(m,-1.1+.3*i,-.9+.3*i,.05,.3,.96,1.0) for i,m in enumerate(("看板_赤","布_紺","看板_白","布_黄","布_桃","看板_緑","看板_赤"))]; Q.box("看板_白",-.9,.9,.0,.03,2.1,2.4,bottom=True); omote.text(Q,"看板_赤","オマモリ",.42,2.36,.22,.034)
    # しめ縄の大杉と、並ぶ杉。ほかは森
    G=(-7.6,13.4); ki_put(P,*G,27,random.Random(1))
    if L>=3: k=.53; n=20; q=[(G[0]+k*math.cos(math.tau*i/n),G[1]+k*math.sin(math.tau*i/n),1.55-.05*math.cos(math.tau*i/n)) for i in range(n+1)]; [bar(P,"草_枯",a,b,.075,7) for a,b in zip(q,q[1:])]; Q=kit.Put(M,*P.p(*G,0)[:2],A,z); [[Q.poly("布_白",[(-.05+u,k+.09+.01*g,1.5-.13*j),(.05+u,k+.09+.01*g,1.5-.13*j),(.05+u,k+.09+.01*g,1.35-.13*j),(-.05+u,k+.09+.01*g,1.35-.13*j)][::-g]) for g in(1,-1)] for u in(-.3,0,.3) for j in range(3)]; [P.box("木",G[0]+1.35*math.cos(e)-.04,G[0]+1.35*math.cos(e)+.04,G[1]+1.35*math.sin(e)-.04,G[1]+1.35*math.sin(e)+.04,0,.7) for e in[math.tau*i/8 for i in range(8)]]
    S=[]
    for s in(-1,1):
        y=19.5
        while y<N-9: x=s*r.uniform(4.9,6.6); y+=r.uniform(4.6,6.6); (abs(y-23.5)>3.4 or s>0) and (y>33 or s<0) and S.append((x,y))
    p=[tuple(q[:2]) for q in l["p"]]; keep=lambda x,y:(abs(x)<4.6 and y>8 or abs(x)<10.5 and -18.5<y<14 or -19<x<-8 and 0<y<21 or 8<x<21 and -2<y<36 or -9<x<0 and 18<y<27)
    for u,v in doboku.scatter(p,300,r):
        x,y=(u-CX)*P.c+(v-CY)*P.s,-(u-CX)*P.s+(v-CY)*P.c
        if doboku.rim(p,u,v)<1.8 or keep(x,y) or any(math.hypot(x-a,y-b)<3. for a,b in S): continue
        S.append((x,y))
    for i,(x,y) in enumerate(S): e=doboku.rim(p,*P.p(x,y,0)[:2]); (ki_put(P,x,y,r.uniform(16,23),r) if L>=3 and e>5 and r.random()<.6 or i<12 and L>=3 else shisetsu.trees(P,L,[(x,y)],r,(7,13) if e>4 else (5,8)))
