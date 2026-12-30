"""児童館。団地と台に1つずつ、市が昭和50年代に建てた平屋。遊戯室と本の部屋。中まで歩ける。庭に小さいすべり台と砂場
   名は l["name"]。遊戯室の床は木、壁に子どもの絵、いすと積み木、卓球の台、ボールのかご"""
import math,random
import kit,omote,share,michi,hashira
from michi import bar,drum
from yakuba import F,T
from yuya import wall,sash
def takkyu(P): P.box("布_青",-1.37,1.37,-.76,.76,.74,.76,bottom=True); [P.box("看板_白",*b,.76,.762) for b in((-1.37,1.37,-.76,-.74),(-1.37,1.37,.74,.76),(-1.37,-1.35,-.76,.76),(1.35,1.37,-.76,.76),(-1.37,1.37,-.004,.004))]; P.box("鉄_灰",-.01,.01,-.85,.85,.76,.91,bottom=True); [bar(P,"鉄_灰",(a*x,b*.6,0),(a*x,b*.6,.74),.02,5) for a in(-1,1) for b in(-1,1) for x in(.25,1.1)]
def isu(P): P.box("看板_黄",-.15,.15,-.14,.14,.26,.29,bottom=True); P.box("看板_黄",-.15,.15,-.16,-.14,.4,.52,bottom=True); [bar(P,"車_銀",(a*.13,b*.12,0),(a*.13,b*.12-(.03 if b<0 else 0),.26 if b>0 else .5),.01,4) for a in(-1,1) for b in(-1,1)]
def make(P,l,w,d,r,L):
    import shisetsu; from hoiku import e_,IRO; from gakko import hondana,lamp; r=random.Random(l.get("name") or "児童館"); W=min(w-1.2,13); D=min(d-5.,8.4); x0,x1=-W/2,W/2; y0=-d/2+.8; y1=y0+D; h=3.3; O="壁_クリーム"; dx=x0+W*.42; g="硝子" if L>2 else "窓_昼"
    shisetsu.ground(P,"土",-w/2+.1,w/2-.1,-d/2+.1,d/2,.010); hd=(dx-.95,dx+.95,F,2.35); A=(x0+.5,dx-1.5,.75,2.45); B=(dx+1.5,x1-.5,.75,2.45)
    wall(P,"y",y1,x0,x1,0,h,[hd,A,B],O,"内_白",T,"サッシ"); wall(P,"y",y0,x0,x1,0,h,[(x0+1,x0+3,1.2,2.3),(x1-3.5,x1-1,1.2,2.3)],"内_白",O,T,"サッシ"); [wall(P,"x",x,y0,y1,0,h,[],*(("内_白",O) if o<0 else (O,"内_白")),T) for x,o in((x0,-1),(x1,1))]; [P.box(O,*sorted((x,x+o*T)),*sorted((y,y+k*T)),0,h) for x,o in((x0,-1),(x1,1)) for y,k in((y0,-1),(y1,1))]
    [sash(P,"y",y1,*q,g,3,"サッシ") for q in(A,B)]; [sash(P,"y",y0,*q,"すりガラス",2,"サッシ") for q in((x0+1,x0+3,1.2,2.3),(x1-3.5,x1-1,1.2,2.3))]; sash(P,"y",y1+.02,dx,dx+.95,F,2.35,g,1,"サッシ")
    P.box("側溝",x0-T-.35,x1+T+.35,y0-T-.2,y1+T+.7,h,h+.22,"屋上",bottom=True); [P.box(("看板_赤","看板_黄","看板_青","看板_緑")[i],x0-T-.35+(W+2*T+.7)*i/4,x0-T-.35+(W+2*T+.7)*(i+1)/4,y1+T+.7,y1+T+.73,h+.02,h+.2,bottom=True) for i in range(4)]
    n=(l.get("name") or "ジドウカン"); H=len(n)*.21*1.12+.12; P.box("木",dx-1.32,dx-1.06,y1+T,y1+T+.03,2.4-H,2.4,bottom=True); omote.text(P,"看板_白",n,dx-1.19+.21*.43,2.34,.21,y1+T+.032,down=True,bold=.13)
    if L<2: return
    # 庭: すべり台、砂場、旗の柱
    X=x1-2.6; Y=(y1+d/2)/2+.3; P.box("側溝",X-1.3,X+1.3,Y-1.,Y+.9,0,.16); P.poly("土",[(X-1.18,Y-.88,.165),(X+1.18,Y-.88,.165),(X+1.18,Y+.78,.165),(X-1.18,Y+.78,.165)]); X=x0+2.4; [bar(P,"看板_青",(X+u,Y+v,0),(X+u,Y+v,2.0),.025,6) for u in(-.3,.3) for v in(-.3,.3)]; P.box("鉄_灰",X-.32,X+.32,Y-.32,Y+.32,1.22,1.27,bottom=True); [bar(P,"看板_青",(X-.9,Y+v*.25,0),(X-.32,Y+v*.25,1.27),.02,5) for v in(-1,1)]; [bar(P,"鉄_灰",(X-.9+.58*i/5,Y-.25,1.27*i/5),(X-.9+.58*i/5,Y+.25,1.27*i/5),.015,5) for i in range(1,5)]
    q=[(X+.32,Y-.24,1.25),(X+2.1,Y-.24,.2),(X+2.1,Y+.24,.2),(X+.32,Y+.24,1.25)]; P.poly("車_銀",q); P.poly("看板_赤",[(a,b,c-.03) for a,b,c in q][::-1]); [bar(P,"看板_赤",(X+.32,Y+v*.25,1.35),(X+2.1,Y+v*.25,.3),.03,5) for v in(-1,1)]
    michi.bike(P,dx+2.2,y1+1.2,1.5,r); michi.bike(P,dx+2.8,y1+1.2,1.55,r)
    if L<3: return
    lo,hi,b_,t_=x0+.005,x1-.005,y0+.005,y1-.005; q=[(lo,b_),(hi,b_),(hi,t_),(lo,t_)]; P.poly("板_脱衣",[(*p,F) for p in q]); P.poly("内_白",[(*p,h-.02) for p in q][::-1]); xc=dx-1.2; P.box("内_白",xc-.05,xc+.05,b_,y1-2.6,F,h)      # 左（見て右）が本の部屋、右が遊戯室
    [lamp(P,x,v,h-.02,1.1) for x in((lo+xc)/2,dx+.6,(dx+hi)/2+.8) for v in(b_+2.,t_-2.2)]; share.put(P,"本棚",hondana,(lo+xc)/2,b_+1.6,F); share.put(P,"本棚",hondana,(lo+xc)/2,b_+3.6,F); P.box("木",(lo+xc)/2-.7,(lo+xc)/2+.7,t_-1.9,t_-.9,F+.38,F+.43,bottom=True); [P.box("木",(lo+xc)/2+a*.6-.03,(lo+xc)/2+a*.6+.03,t_-1.4+b*.4-.03,t_-1.4+b*.4+.03,F,F+.38) for a in(-1,1) for b in(-1,1)]; [share.put(P,"児童館のいす",isu,(lo+xc)/2+u,t_-1.4+v,F,a) for u,v,a in((-.35,.72,math.pi),(.35,.72,math.pi),(0,-.72,0))]
    share.put(P,"卓球の台",takkyu,(dx+hi)/2+.7,b_+3.2,F,0); u=xc+.4
    while u<hi-.5: P.front(r.choice(IRO+("カーテン_白","カーテン_白")),u,u+.36,1.45,1.95,b_+.004); P.front(r.choice(IRO),u+.08,u+.26,1.55,1.80,b_+.007); u+=.46
    c=hi-.7; [bar(P,"鉄_灰",(c+a*.35,b_+.5+b*.3,F),(c+a*.35,b_+.5+b*.3,.9),.012,4) for a in(-1,1) for b in(-1,1)]; import tenpo; [tenpo.ball(P,m,c+a,b_+.5+b,z,.12,1.,10) for m,a,b,z in(("看板_赤",-.18,.0,.6),("橙",.14,.1,.62),("布_青",.0,-.12,.78),("看板_黄",-.1,.15,.8))]; r2=random.Random(3); [P.box(r2.choice(("看板_赤","看板_黄","看板_青","看板_緑")),a,a+.12,b,b+.12,F,F+.12) for a,b in[(dx+1.6+r2.uniform(0,1.4),t_-1.6+r2.uniform(0,.8)) for _ in range(9)]]; P.box("戸袋",xc+.05,xc+.35,b_+.6,y1-2.8,F,1.0)
