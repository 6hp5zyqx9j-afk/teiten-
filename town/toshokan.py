"""市の図書館「ナシノ図書館」。昭和55年。人口が10万に近づき、市が街道ぞいの田を1枚買って、1.5mほど土を盛って建てた。水が来た時のために、古い本と郷土の本は2階にある
   1階は中まで歩ける: 受付、本の棚の並び、こどもの本、新聞と雑誌、窓ぎわの机。階段の上は、閉まった戸（学習室と郷土の本）。裏は車と自転車"""
import math,random
import kit,omote,share,michi
from michi import bar,drum
from yakuba import outer,shikiri,sofa,uekibachi,isu,tokei,F,T,I
from gakko import jimu,hondana,lamp
C=3.1; H=8.4; IRO=("布_青","看板_緑","壁_茶","布_桃","布_黄","布_白","布_紺","壁_薄緑","看板_白","鼻_茶","箱_赤","葉_暗")
G={"図":(((.06,.95),(.94,.95),(.94,.03),(.06,.03),(.06,.95)),((.28,.80),(.36,.66)),((.48,.84),(.54,.70)),((.76,.82),(.62,.48),(.24,.16)),((.32,.52),(.78,.18))),
   "書":(((.5,1.),(.5,.42)),((.18,.90),(.80,.90),(.80,.63)),((.02,.77),(.98,.77)),((.18,.64),(.80,.64)),((.10,.53),(.90,.53)),((.02,.42),(.98,.42)),((.20,.33),(.80,.33),(.80,.01),(.20,.01),(.20,.33)),((.20,.17),(.80,.17))),
   "館":(((.23,1.),(.0,.68)),((.23,1.),(.45,.74)),((.12,.74),(.35,.74)),((.09,.60),(.38,.60),(.38,.34),(.09,.34)),((.09,.60),(.09,.03),(.30,.12)),((.09,.47),(.38,.47)),((.22,.30),(.44,.04)),((.73,1.),(.73,.87)),((.50,.73),(.50,.87),(.97,.87),(.97,.73)),((.58,.69),(.89,.69),(.89,.47),(.58,.47)),((.58,.69),(.58,.02)),((.58,.33),(.92,.33),(.92,.03),(.58,.03)))}
omote.K.update({k:v for k,v in G.items() if k not in omote.K})
def tana(P,k):
    """高い本棚。長さ1.8m、両側から使う。上に、分け方の札"""
    r=random.Random(k); W=.9; h=2.05; P.box("鉄_灰",-W,W,-.27,.27,0,.08); P.box("鉄_灰",-W,W,-.27,.27,h,h+.03,bottom=True); P.box("鉄_灰",-W,W,-.012,.012,.08,h); [P.box("木",x-.015,x+.015,-.28,.28,0,h+.05) for x in(-W,W)]; P.box("鉄_灰",-.01,.01,-.26,.26,.08,h)
    for j in range(6):
        z=.08+.325*j; j and P.box("鉄_灰",-W,W,-.27,.27,z-.012,z,bottom=True)
        for s in(-1,1):
            x=-W+.03
            while x<W-.06:
                if abs(x)<.03: x=.03
                if r.random()<.05: x+=r.uniform(.05,.22); continue
                n=r.choice((1,1,2,3,6)); m=r.choice(IRO); b=r.uniform(.018,.045); t=r.uniform(.19,.275)
                for _ in range(n):
                    if x+b>W-.03 or x<0<x+b: break
                    q=.235+r.uniform(-.015,.01); a,c=sorted((s*.03,s*q)); P.poly(m,[(x,s*q,z),(x+b,s*q,z),(x+b,s*q,z+t),(x,s*q,z+t)][::-s]); P.poly("看板_白",[(x,a,z+t),(x+b,a,z+t),(x+b,c,z+t),(x,c,z+t)]); P.poly("看板_白",[(x+.003,s*(q+.001),z+.03),(x+b-.003,s*(q+.001),z+.03),(x+b-.003,s*(q+.001),z+.06),(x+.003,s*(q+.001),z+.06)][::-s]) if b>.024 else None
                    r.random()<.3 and P.side(m,a,c,z,z+t,x+b,1); r.random()<.3 and P.side(m,a,c,z,z+t,x,-1); x+=b+.001
                else: continue
                x+=b
def tsukue(P):
    """本を読む机。いす4つ"""
    P.box("木",-.9,.9,-.45,.45,.68,.72,bottom=True); [bar(P,"木",(a*.82,b*.38,0),(a*.82,b*.38,.68),.03,5) for a in(-1,1) for b in(-1,1)]
def isu4(P,x,y,r):
    for a in(-.45,.45):
        for s in(-1,1): share.put(P,"読むいす",yomu,x+a+r.uniform(-.05,.05),y+s*(.72+r.uniform(-.1,.12)),F,(math.pi if s>0 else 0)+r.uniform(-.12,.12))
def yomu(P): P.box("布_黄",-.2,.2,-.2,.2,.41,.46,bottom=True); P.box("木",-.2,.2,-.21,-.18,.60,.82,bottom=True); [bar(P,"木",(a*.18,-.19,0),(a*.18,-.2,.82),.017,5) for a in(-1,1)]; [bar(P,"木",(a*.18,.18,0),(a*.18,.18,.41),.017,5) for a in(-1,1)]
def kami(P):
    """新聞をかけた台"""
    [bar(P,"木",(a*.4,b*.25,0),(a*.4,0,1.15),.018,5) for a in(-1,1) for b in(-1,1)]
    for i in range(5): z=1.1-.17*i; [(bar(P,"木",(-.42,s*(.03+.045*i),z),(.42,s*(.03+.045*i),z),.010,4),P.poly("看板_白",[(-.33,s*(.04+.045*i),z),(.33,s*(.04+.045*i),z),(.33,s*(.07+.045*i),z-.42),(-.33,s*(.07+.045*i),z-.42)][::-s]),[P.poly("鉄_灰",[(-.3+.16*k,s*(.043+.045*i+.001*q),z-.03-.05*q),(-.18+.16*k,s*(.043+.045*i+.001*q),z-.03-.05*q),(-.18+.16*k,s*(.046+.045*i+.001*q),z-.05-.05*q),(-.3+.16*k,s*(.046+.045*i+.001*q),z-.05-.05*q)][::-s]) for k in range(4) for q in range(3) if i==0]) for s in(-1,1)]
def make(P,l,w,d,r,L):
    import shisetsu
    r=random.Random("図書館"); W=min(w-5,30); D=min(d-14,19); x0,x1=-W/2,W/2; y1=d/2-6.8; y0=y1-D; O="タイル_茶"; dx=x1-6.0
    shisetsu.ground(P,"歩道",-w/2+.2,w/2-.2,y1,d/2,.012); shisetsu.ground(P,"道_古い",-w/2+.2,w/2-.2,-d/2+.3,y0-1.2,.010); shisetsu.ground(P,"砕石",-w/2+.2,w/2-.2,y0-1.2,y1,.008)
    n=int((dx-1.9-x0-.6)/2.7); gx=(dx-1.9-x0-.6)/n; fr=[(x0+.6+gx*i+.35,x0+.6+gx*(i+1)-.35,.55,2.85) for i in range(n)]+[(dx+2.3,x1-.7,.55,2.85)]
    up=[(a,b,4.7,6.9) for a,b,_,_ in fr[:-1]]+[(dx-1.55,dx-.2,4.7,6.9),(dx+.2,dx+1.55,4.7,6.9),(dx+2.3,x1-.7,4.7,6.9)]; k=int((D-2)/3); si=[(y0+1+(D-2)*i/k+.6,y0+1+(D-2)*(i+1)/k-.6,.9,2.7) for i in range(k)]
    outer(P,L,x0,x1,y0,y1,H,O,(dx-1.5,dx+1.5),fr+up,[(a,b,1.5,2.7) for a,b,_,_ in up[1:-4]]+up,si+[(a,b,4.7,6.9) for a,b,_,_ in si],si[2:]+[(a,b,4.7,6.9) for a,b,_,_ in si])
    P.poly("屋上",[(x0,y0,H),(x1,y0,H),(x1,y1,H),(x0,y1,H)]); [P.box("側溝",*q,H-.35,H+.75,bottom=True) for q in((x0-.35,x1+.35,y1-.1,y1+.5),(x0-.35,x1+.35,y0-.35,y0+.1),(x0-.35,x0+.1,y0+.1,y1-.1),(x1-.1,x1+.35,y0+.1,y1-.1))]
    P.box("側溝",x0-.15,x1+.15,y1+T,y1+.42,3.55,4.15,bottom=True); [P.box("側溝",u-.16,u+.16,y1+T,y1+.34,0,H-.35) for u in[x0+.1]+[x0+.6+gx*i for i in range(n+1)]+[x1-.1]]      # 横と縦のコンクリートの線
    P.box("側溝",dx-2.9,dx+2.9,y1+.42,y1+3.6,3.0,3.32,bottom=True); [P.box("側溝",u-.2,u+.2,y1+3.0,y1+3.4,0,3.0) for u in(dx-2.5,dx+2.5)]; [P.box("側溝",dx-2.9-.4*i,dx+2.9+.4*i,y1+T,y1+3.7+.4*i,0,.14-.07*i) for i in(1,0)]
    s="ナシノ図書館"; h=.78; c=x0+W*.36; omote.text(P,"看板_白",s,c+(len(s)*1.06-.2)*h/2,H+.02+.60,h,y1+.505,gap=.2,bold=.13)
    if L<2: return
    P.box("変圧器",x0+4,x0+7,y0+3,y0+5.5,H,H+1.7); P.box("変圧器",x1-9,x1-6.5,y0+3,y0+5,H,H+1.4); P.box(O,x1-4.6,x1-.6,y0+.8,y0+5.2,H,H+2.7,"屋上"); [bar(P,"雨どい",(u,y0-T-.07,.05),(u,y0-T-.07,H-.4),.05,6) for u in(x0+.4,0,x1-.4)]
    # まわり: 本を返す箱、時計の柱、いす、植えこみ、自転車、裏の車
    P.box("車_銀",dx+2.0,dx+2.75,y1+.55,y1+1.05,.14,1.25); P.box("看板_緑",dx+2.02,dx+2.73,y1+1.05,y1+1.055,.95,1.2); P.box("鉄",dx+2.12,dx+2.63,y1+1.05,y1+1.06,.78,.86); omote.text(P,"看板_白","ホン",dx+2.375+omote.width("ホン",.17)/2,1.16,.16,y1+1.058)
    X=x0+5; bar(P,"鉄_灰",(X,d/2-2.4,0),(X,d/2-2.4,3.6),.06,8); [Qc(P,X,d/2-2.4,3.95,g) for g in(1,-1)]
    [P.box("タイル_茶",u,u+3.4,y1+1.5,y1+2.5,0,.42,"土") for u in(x0+1,x0+6,x0+11)]; [michi.bush(P,u+.4+.65*i,y1+2.0,.55,.42,r,14) for u in(x0+1,x0+6,x0+11) for i in range(5)] if L>=3 else 0
    [michi.bike(P,x1-.6-.62*i,y1+4.4,1.5,r) for i in range(5)] if L>=3 else 0; shisetsu.trees(P,L,[(x0+2.5,d/2-1.8),(x0+13,d/2-1.8),(-w/2+1.2,y0+4),(-w/2+1.2,y0+12)],r,(5,7))
    [kit.car(P,-w/2+3.2+2.7*i,y0-7.2,random.Random(f"図書館の車{i}")) for i in range(int((w-6)/2.7)) if random.Random(f"図{i}").random()<.45] if L>=3 else 0; [P.box("線",-w/2+1.85+2.7*i-.05,-w/2+1.85+2.7*i+.05,y0-9.6,y0-4.8,.011,.016) for i in range(int((w-3)/2.7)+1)]
    if L<3: return
    lo,hi=x0+T,x1-T; b,t=y0+T,y1-T
    P.poly("店の床",[(lo,b,F),(hi,b,F),(hi,t,F),(lo,t,F)]); P.poly(I,[(lo,t,F+C),(hi,t,F+C),(hi,b,F+C),(lo,b,F+C)]); P.box("布_紺",dx-1.3,dx+1.3,t-2.2,t-.3,F,F+.012); [P.box("壁_白",u-.25,u+.25,v-.25,v+.25,F,F+C) for u in(x0+W*.31,x0+W*.62) for v in(y0+6.3,y0+12.8)]
    [lamp(P,lo+1.6+3.1*i,b+1.4+2.6*j,F+C,1.3) for i in range(int((W-2)/3.1)+1) for j in range(int((D-1.6)/2.6)+1)]
    # 受付と、うしろの部屋
    a=x1-9.6; yb=y0+7.4; shikiri(P,"y",yb,a,x1-5.0,[(a+1.4,a+2.3)]); shikiri(P,"x",a,b,yb); shikiri(P,"x",x1-5.0,b,yb)
    P.box("木",a-.2,a+4.2,yb+2.3,yb+3.05,F+.98,F+1.03,bottom=True); P.box("壁_クリーム",a-.1,a+4.1,yb+2.4,yb+2.95,F,F+.98); P.box("木",a-.1,a+4.1,yb+2.95,yb+2.96,F+.1,F+.2); [P.box("鉄",a+u,a+u+.42,yb+2.55,yb+2.6,F+1.12,F+1.4,bottom=True) or P.box("鉄",a+u+.18,a+u+.24,yb+2.55,yb+2.6,F+1.03,F+1.12) for u in(.6,2.6)]; [P.box(IRO[i],a+1.5+.02*(i%2),a+1.8,yb+2.5,yb+2.72,F+1.03+.035*i,F+1.06+.035*i) for i in range(6)]
    share.put(P,"先生の机",jimu,a+1.2,yb+.9,F,math.pi); share.put(P,"先生の机",jimu,a+3.0,yb+.9,F,math.pi); P.box("看板_緑",a+.6,a+3.4,yb+2.6,yb+2.66,F+2.45,F+2.8,bottom=True); s="カシダシ"; omote.text(P,"看板_白",s,a+2.0+omote.width(s,.24)/2,F+2.745,.24,yb+2.664); [bar(P,"車_銀",(a+u,yb+2.63,F+2.8),(a+u,yb+2.63,F+C),.008,4) for u in(.8,3.2)]; tokei(P,a+3.3,yb+.05,F+2.5,1)
    # 階段。上の戸は閉まっている
    n=14; sx0,sx1=x1-4.6,x1-2.6; [P.box("タイル_灰",sx0,sx1,yb-.29*i-.29,yb-.29*i,F,F+(i+1)*.17 if F+(i+1)*.17<C else C) for i in range(n)]; [bar(P,"木",(u,yb,F+.95),(u,yb-.29*n,F+.95+.17*n),.03,7) for u in(sx0+.06,sx1-.06)]; [bar(P,"車_銀",(u,yb-.29*i-.14,F+.17*(i+1)),(u,yb-.29*i-.14,F+.17*(i+1)+.86),.012,5) for u in(sx0+.06,sx1-.06) for i in range(0,n,2)]
    q=yb-.29*n; P.box("木",sx0+.3,sx1-.3,q-.06,q,F+.17*n,F+C,bottom=True); [bar(P,"看板_黄",(sx0+.06+(sx1-sx0-.12)*i/8,yb+.12,F+.8-.16*math.sin(math.pi*i/8)),(sx0+.06+(sx1-sx0-.12)*(i+1)/8,yb+.12,F+.8-.16*math.sin(math.pi*(i+1)/8)),.012,5) for i in range(8)]; [bar(P,"車_銀",(u,yb+.12,F),(u,yb+.12,F+.85),.02,6) for u in(sx0+.06,sx1-.06)]; P.box("看板_白",sx0+.75,sx1-.75,yb+.10,yb+.11,F+.38,F+.62,bottom=True)
    # 本の棚の並び（奥）
    k=0; Y=[b+1.35+1.75*j for j in range(int((D-9.2)/1.75)+1)]
    for y in Y:
        for i in range(int((a-1.7-lo-1.1)/1.84)):
            if i==4: continue                                                # まん中の通り道
            x=lo+1.1+.92+1.84*i; share.put(P,f"高い本棚{k%5}",lambda Q,k=k:tana(Q,k%5),x,y,F,(k%2)*math.pi); k+=1
        x=lo+1.1+1.84*4+.92; P.box("看板_白",x-.5,x+.5,y-.02,y+.02,F+2.45,F+2.75,bottom=True); P.front(IRO[Y.index(y)%5],x-.46,x-.2,F+2.49,F+2.71,y+.022); [P.front("鉄",x-.1,x+.4-.12*(q%2),F+2.51+.075*q,F+2.54+.075*q,y+.022) for q in range(3)]; [bar(P,"車_銀",(x+u,y,F+2.75),(x+u,y,F+C),.006,4) for u in(-.4,.4)]
    yf=Y[-1]+1.7                                                             # 表の側: 窓ぎわの机、こどもの本、新聞
    for i in range(3): x=lo+1.7+2.9*i; share.put(P,"読む机",tsukue,x,t-1.55,F); isu4(P,x,t-1.55,r)
    X=lo+10.6; P.poly("布_桃",[(X,yf+.4,F+.008),(X+6.4,yf+.4,F+.008),(X+6.4,t-.35,F+.008),(X,t-.35,F+.008)]); [share.put(P,"本棚",hondana,X+1.2+2.0*i,yf+.9,F) for i in range(3) if X+2.1+2*i<X+6.4]; share.put(P,"本棚",hondana,X+.45,yf+2.9,F,math.pi/2) if t-yf>4.4 else None
    for u,v in((X+2.6,t-1.7),(X+4.8,t-1.5)): drum(P,"木",u,v,.5,.5,F+.42,F+.46,20); drum(P,"木",u,v,.06,.06,F,F+.42,8); [drum(P,m,u+.75*math.cos(q),v+.75*math.sin(q),.16,.16,F,F+.28,12) for q,m in((.4,"布_青"),(2.3,"布_黄"),(4.2,"看板_緑"))]; P.box("箱_赤",u-.15,u+.05,v-.1,v+.12,F+.46,F+.475)
    [share.put(P,"新聞の台",kami,x1-3.6+1.3*i,yb+3.2,F,math.pi/2) for i in range(2)]; share.put(P,"公の長いす布_青",sofa(),x1-1.0,t-2.4,F,math.pi/2); share.put(P,"公の長いす布_青",sofa(),x1-1.0,yb+5.2,F,math.pi/2); share.put(P,"公の鉢",uekibachi,x1-.45,t-.45,F); share.put(P,"公の鉢",uekibachi,dx-2.1,t-.45,F)
    P.box("木",hi-.03,hi,yb+1.0,yb+2.6,F+1.0,F+2.0,bottom=True); [P.side(r.choice(("看板_白","布_黄","布_桃","布_青")),yb+1.08+.36*i,yb+1.38+.36*i,F+1.5-.45*j+.02,F+1.92-.45*j,hi-.032,-1) for i in range(4) for j in range(2)]
def Qc(P,x,y,z,g):
    """柱の上の時計"""
    n=24; V=[(math.cos(math.tau*i/n),math.sin(math.tau*i/n)) for i in range(n)]; k=y+g*.09; P.poly("看板_白",[(x+.40*a,k,z+.40*b) for a,b in V][::-g]); [P.poly("鉄_灰",[(x+.45*a,y-.09,z+.45*b),(x+.45*c,y-.09,z+.45*e),(x+.45*c,y+.09,z+.45*e),(x+.45*a,y+.09,z+.45*b)]) for (a,b),(c,e) in zip(V,V[1:]+V[:1])] if g>0 else None
    [P.poly("鉄",[(x+.36*a-.012*b,k+g*.002,z+.36*b+.012*a),(x+.36*a+.012*b,k+g*.002,z+.36*b-.012*a),(x+.31*a+.012*b,k+g*.002,z+.31*b-.012*a),(x+.31*a-.012*b,k+g*.002,z+.31*b+.012*a)][::e]) for a,b in V[::2] for e in(1,-1)]; [bar(P,"鉄",(x,k+g*.006,z),(x-g*q*math.cos(t),k+g*.006,z+q*math.sin(t)),.010,4) for q,t in((.20,2.5),(.31,.9))]
