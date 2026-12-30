"""警察署「ナシノ警察署」。昭和46年、梨野が市になった時に、産業道路ぞいの田を埋めて建った4階建て。それまでは、となりの大きい町の警察署の受け持ちだった
   1階の表がわは中まで歩ける: 受付の長い台、待つ長いす、落とし物の棚、交通安全のはり紙。奥の戸は閉まったまま。横に車庫、屋上に無線の塔"""
import math,random
import kit,omote,share,michi,kuruma
from michi import bar,drum
from yakuba import outer,shikiri,sofa,hari,uekibachi,F,T,I,tokei
from gakko import jimu,lamp
FH=3.6; N=4; C=2.9
G={"警":(((.02,.93),(.46,.93)),((.14,1.),(.14,.87)),((.33,1.),(.33,.87)),((.12,.86),(.02,.70)),((.08,.80),(.44,.80),(.40,.55)),((.13,.71),(.29,.71),(.29,.60),(.13,.60),(.13,.71)),((.62,1.),(.52,.80)),((.58,.90),(.98,.90)),((.86,.90),(.74,.68),(.50,.55)),((.60,.80),(.78,.62),(1.,.54)),((.5,.53),(.5,.47)),((.04,.45),(.96,.45)),((.2,.36),(.8,.36)),((.2,.27),(.8,.27)),((.22,.18),(.78,.18),(.78,.01),(.22,.01),(.22,.18))),
   "察":(((.5,1.),(.5,.90)),((.05,.74),(.05,.89),(.95,.89),(.95,.74)),((.26,.82),(.06,.54)),((.20,.72),(.44,.72),(.30,.50),(.04,.36)),((.20,.62),(.29,.55)),((.54,.76),(.86,.76),(.62,.48)),((.56,.70),(.72,.56),(.98,.42)),((.32,.44),(.68,.44)),((.08,.31),(.92,.31)),((.5,.31),(.5,.02),(.40,.06)),((.28,.21),(.14,.06)),((.72,.21),(.88,.06))),
   "署":(((.1,.97),(.9,.97),(.9,.78),(.1,.78),(.1,.97)),((.37,.97),(.37,.78)),((.63,.97),(.63,.78)),((.20,.64),(.76,.64)),((.46,.74),(.46,.50)),((.02,.50),(.98,.50)),((.88,.70),(.56,.46),(.04,.20)),((.32,.35),(.82,.35),(.82,.01),(.32,.01),(.32,.35)),((.32,.18),(.82,.18)))}
omote.K.update({k:v for k,v in G.items() if k not in omote.K}); omote.K.setdefault("セ",(((.04,.58),(.92,.72),(.70,.42)),((.34,.94),(.34,.18),(.44,.07),(.90,.08)))); omote.K.setdefault("ゼ",omote.K["セ"]+omote.T); omote.K.setdefault("ジ",omote.K["シ"]+omote.T)
def hoshi(P,x,z,s,y):
    """金色の印。日の光の形（実在の印の写しではない、丸と光だけ）"""
    n=32; V=[(s*(1 if i%2==0 else .80)*math.sin(math.tau*i/n),s*(1 if i%2==0 else .80)*math.cos(math.tau*i/n)) for i in range(n)]; [P.poly("看板_黄",[(x,y+.10*s,z),(x+a,y,z+b),(x+c,y,z+e)][::-1]) for (a,b),(c,e) in zip(V,V[1:]+V[:1])]
class Futairo:
    """車の胴の、腰から下だけを黒くぬる"""
    def __init__(s,P): s.P=P
    def __getattr__(s,k): return getattr(s.P,k)
    def poly(s,m,Q): s.P.poly("車_黒" if m=="車_白" and sum(q[2] for q in Q)/len(Q)<.70 else m,Q)
def patoka(P,x,y,a,k=0):
    """白と黒の車。屋根に赤い灯り。セダンの形の、腰から下が黒い"""
    share.MARU["パトカー"]=36; share.put(P,"パトカー",lambda Q:kuruma.make(Futairo(Q),"セダン","車_白"),x,y,0,a); share.put(P,"パトカーの灯り",nuri,x,y,0,a); kuruma.fuda(P,"セダン",x,y,a,random.Random(k))
def nuri(P):
    t=kuruma.T["セダン"]; W=t["W"]/2+.012; L=t["L"]/2; P.box("車_樹脂",-.42,.10,-.52,.52,t["H"]-.005,t["H"]+.045,bottom=True); [P.box("看板灯_赤",*sorted((-.36,.04)),*sorted((s*.10,s*.50)),t["H"]+.045,t["H"]+.17,bottom=True) for s in(-1,1)]; P.box("車_銀",-.34,.02,-.10,.10,t["H"]+.045,t["H"]+.15,bottom=True)
def tou(P,x,y,z,h):
    """無線の塔。細い三角の柱に、横のうで"""
    V=[(.45*math.cos(a),.45*math.sin(a)) for a in(.5,2.6,4.7)]; n=int(h/1.1)
    for (a,b),(c,e) in zip(V,V[1:]+V[:1]):
        bar(P,"看板_赤",(x+a,y+b,z),(x+a,y+b,z+h),.045,5); [(bar(P,("看板_赤","看板_白")[i//2%2],(x+a,y+b,z+1.1*i),(x+c,y+e,z+1.1*(i+1)),.022,4),bar(P,"看板_白",(x+a,y+b,z+1.1*i),(x+c,y+e,z+1.1*i),.022,4)) for i in range(n)]
    for i,q in enumerate((h-.4,h-2.4,h-4.4)): t=.9*i; bar(P,"鉄_灰",(x,y,z+q),(x+1.5*math.cos(t),y+1.5*math.sin(t),z+q),.03,5); [bar(P,"看板_白",(x+1.5*s*math.cos(t),y+1.5*s*math.sin(t),z+q-.9),(x+1.5*s*math.cos(t),y+1.5*s*math.sin(t),z+q+1.3),.022,5) for s in(1,)]
    bar(P,"鉄_灰",(x,y,z+h),(x,y,z+h+3.),.03,5)
def make(P,l,w,d,r,L):
    import shisetsu
    r=random.Random("警察署"); W=min(w-20,27); D=min(d-13,15); x1=w/2-3; x0=x1-W; y1=d/2-9.5; y0=y1-D; H=FH*N+.5; O="タイル_灰"; c=(x0+x1)/2
    shisetsu.ground(P,"道_古い",-w/2+.1,w/2-.1,-d/2+.1,d/2-.02,.010); m=8; g=(W-1.2)/m; ax=lambda i:x0+.6+g*i; col=[i for i in range(m) if i not in(3,4)]; fr=[(ax(i)+.3,ax(i+1)-.3,.9,2.5) for i in col]; up=[(ax(i)+.3,ax(i+1)-.3,FH*f+1.0,FH*f+2.75) for f in range(1,N) for i in range(m)]; k=4; gs=(D-1)/k; si=[(y0+.5+gs*i+.6,y0+.5+gs*(i+1)-.6,FH*f+1.0,FH*f+2.6) for f in range(N) for i in range(k)]
    outer(P,L,x0,x1,y0,y1,H,O,(c-1.5,c+1.5),fr+up,[(ax(i)+.4,ax(i+1)-.4,FH*f+1.2,FH*f+2.5) for f in range(N) for i in range(m)],si,si)
    P.poly("屋上",[(x0,y0,H),(x1,y0,H),(x1,y1,H),(x0,y1,H)]); [P.box(O,*q,H,H+1.0,"側溝") for q in((x0-T,x1+T,y1-.15,y1+T),(x0-T,x1+T,y0-T,y0+.15),(x0-T,x0+.15,y0+.15,y1-.15),(x1-.15,x1+T,y0+.15,y1-.15))]
    [P.box("側溝",x0-.1,x1+.1,y1+T,y1+.5,F+FH*f+.55,F+FH*f+.85,bottom=True) for f in range(1,N)]; [P.box(O,ax(i)-.14,ax(i)+.14,y1+T,y1+.34,F+FH-.1,H+1.0,bottom=True) for i in range(m+1)]
    # 玄関の屋根、赤い灯り、金の印と名前
    P.box("側溝",c-4.2,c+4.2,y1+T,y1+4.6,3.15,3.75,bottom=True); [P.box("タイル_灰",u-.28,u+.28,y1+3.8,y1+4.36,0,3.15) for u in(c-3.7,c+3.7)]; [P.box("側溝",c-3.4-.4*i,c+3.4+.4*i,y1+T,y1+4.6+.36*i,0,.14-.07*i) for i in(1,0)]
    s="ナシノ警察署"; h=.47; omote.text(P,"看板_白",s,c+(len(s)*1.1-.24)*h/2,3.67,h,y1+4.605,gap=.24,bold=.13); P.box(O,c-1.7,c+1.7,y1-.15,y1+.36,H+1.0,H+1.9,"側溝"); P.box(O,c-1.7,c+1.7,y1+T,y1+.36,H+.1,H+1.0); hoshi(P,c,H+.98,.72,y1+.365); [tama(P,u,y1+4.75,2.9) for u in(c-3.7,c+3.7)]
    if L<2: return
    P.box("変圧器",x0+2,x0+5.5,y0+2,y0+5,H,H+1.9); P.box(O,x1-5.2,x1-.8,y0+1,y0+6,H,H+3.0,"屋上"); tou(P,x1-3,y0+3.5,H+3.0,11); [bar(P,"雨どい",(u,y0-T-.07,.05),(u,y0-T-.07,H),.05,6) for u in(x0+.4,c,x1-.4)]
    # 車庫。黒と白の車、バイク
    gx1=x0-2.2; gx0=max(-w/2+1,gx1-13.5); gy=y0+7.5; P.side("鉄板_灰",y0,gy,0,3.3,gx0,-1); P.side("鉄板_灰",y0,gy,0,3.3,gx0+.03,1); P.side("鉄板_灰",y0,gy,0,3.3,gx1,1); P.side("鉄板_灰",y0,gy,0,3.3,gx1-.03,-1); P.front("鉄板_灰",gx0,gx1,0,3.3,y0,-1); P.front("鉄板_灰",gx0,gx1,0,3.3,y0+.03); q=[(gx0-.3,y0-.3,3.3),(gx1+.3,y0-.3,3.3),(gx1+.3,gy+.5,3.75),(gx0-.3,gy+.5,3.75)]; P.poly("鉄板_灰",q); P.poly("鉄_灰",[(x,y,z-.06) for x,y,z in q][::-1]); [bar(P,"鉄_灰",(gx0+(gx1-gx0)*i/4,gy,0),(gx0+(gx1-gx0)*i/4,gy,3.7),.07,6) for i in range(5)]
    if L>=3:
        s=(gx1-gx0)/4; [patoka(P,gx0+s*(i+.5),y0+4.0,0,i) for i in(0,1,3)]; patoka(P,c-7.4,y1+5.0,-math.pi/2,7); [michi.scooter(P,x1-1.0-1.0*i,y1+1.2,math.pi/2,f"白バイ{i}",.014) for i in range(2)]
        for i in range(6): kit.car(P,gx0+1.6+2.7*i,d/2-3.6,random.Random(f"警の車{i}")) if i in(1,2,4) else None
        [P.box("線",gx0+.25+2.7*i-.05,gx0+.25+2.7*i+.05,d/2-6.0,d/2-1.2,.011,.016) for i in range(7)]
    # 旗の柱、門の札、立ち番の台、掲示板
    [drum(P,"車_銀",c+6.6+1.3*i,y1+4.6,.06,.035,0,9.5-.8*(i%2),10) for i in range(3)]; P.box("側溝",c+5.9,c+9.9,y1+4.1,y1+5.1,0,.35)
    [[P.poly("看板_白",q[::e]) for e in(1,-1)] for q in([(c+7.95+.32*i,y1+4.6+.05*math.sin(i*1.3),8.6-.05*i),(c+7.95+.32*(i+1),y1+4.6+.05*math.sin((i+1)*1.3),8.6-.05*(i+1)),(c+7.95+.32*(i+1),y1+4.6+.05*math.sin((i+1)*1.3),7.6-.08*(i+1)),(c+7.95+.32*i,y1+4.6+.05*math.sin(i*1.3),7.6-.08*i)] for i in range(5))]; P.poly("看板_赤",[(c+8.7+.28*math.cos(a),y1+4.6+.07,8.0+.28*math.sin(a)) for a in[math.tau*i/16 for i in range(16)]][::-1]); P.poly("看板_赤",[(c+8.7+.28*math.cos(a),y1+4.6-.07,8.0+.28*math.sin(a)) for a in[math.tau*i/16 for i in range(16)]])
    X=x1-1.6; P.box("タイル_灰",X-1.7,X+1.7,d/2-1.3,d/2-.8,0,1.5,"側溝"); s="ナシノ警察署"; h=.36; omote.text(P,"看板_白",s,X+(len(s)*1.08-.22)*h/2,1.18,h,d/2-.795,gap=.22,bold=.13)
    x=gx0+.8; [bar(P,"鉄_灰",(x+u,d/2-1,0),(x+u,d/2-1,2.2),.035,5) for u in(-1.2,1.2)]; P.box("看板_白",x-1.3,x+1.3,d/2-1.05,d/2-.98,.8,2.1,bottom=True); [(P.front(m,x+u,x+u+.55,.95,1.7,d/2-.975),P.front("看板_白",x+u+.06,x+u+.49,1.42,1.62,d/2-.973)) for u,m in((-1.2,"看板_赤"),(-.6,"看板_青"),(.02,"看板_黄"),(.62,"看板_緑"))]; s="ジコゼロ"; omote.text(P,"看板_赤",s,x+omote.width(s,.22)/2,2.02,.22,d/2-.975)
    shisetsu.trees(P,L,[(x1-6,d/2-1.6),(-w/2+1.3,-d/2+2.2),(w/2-1.4,-d/2+3)],r,(5,7)); L>=3 and [michi.bush(P,x1-5+.7*i,d/2-2.2,.5,.38,r,14) for i in range(7)]
    if L<3: return
    # 1階の表がわ
    yb=y1-7.2; lo,hi=x0+T,x1-T; b,t=yb,y1-T; P.poly("店の床",[(lo,b,F),(hi,b,F),(hi,t,F),(lo,t,F)]); P.poly(I,[(lo,t,F+C),(hi,t,F+C),(hi,b,F+C),(lo,b,F+C)]); shikiri(P,"y",yb,lo,hi); [P.box("壁_クリーム",u-.24,u+.24,yb+3.0,yb+3.48,F,F+C) for u in(c-4.3,c+4.3)]; P.box("布_紺",c-1.4,c+1.4,t-2.2,t-.3,F,F+.012)
    for u in(c-9.5,c-2.4,c+2.4,c+9.5): P.box("鉄_灰",u-.48,u+.48,yb+.05,yb+.09,F,F+2.08,bottom=True); P.box("看板_白",u-.25,u+.25,yb+.09,yb+.095,F+1.6,F+1.78,bottom=True); P.box("車_銀",u+.32,u+.37,yb+.09,yb+.14,F+.95,F+1.1,bottom=True)
    for a,e,s,m in((c+3.6,hi-.8,"コウツウ","看板_青"),(lo+.8,c-3.6,"ウケツケ","看板_緑")):      # 長い台
        P.box("木",a,e,yb+2.75,yb+3.4,F+.98,F+1.03,bottom=True); P.box("壁_クリーム",a+.05,e-.05,yb+2.85,yb+3.3,F,F+.98); u=(a+e)/2; P.box(m,u-1.1,u+1.1,yb+3.1,yb+3.15,F+2.3,F+2.66,bottom=True); omote.text(P,"看板_白",s,u+omote.width(s,.25)/2,F+2.61,.25,yb+3.154); [bar(P,"車_銀",(u+q,yb+3.12,F+2.66),(u+q,yb+3.12,F+C),.008,4) for q in(-.9,.9)]
        n=max(1,int((e-a)/2.2)); [share.put(P,"先生の机",jimu,a+1.1+2.2*i,yb+1.4,F,math.pi) for i in range(n)]; [P.box("看板_白",a+.6+1.9*i,a+.9+1.9*i,yb+3.0,yb+3.2,F+1.03,F+1.045) for i in range(n)]
        [share.put(P,"公の長いす布_紺",sofa("布_紺"),u+q,t-1.2,F,math.pi) for q in(-1.9,.2,2.3) if a<u+q-.9 and u+q+.9<e]
    P.box("鉄_灰",lo,lo+.4,yb+3.8,t-1.0,F,F+1.9); [P.side("鼻_茶",yb+3.86+.62*i,yb+4.4+.62*i,F+.06+.46*j,F+.46+.46*j,lo+.402,1) for i in range(int((t-1.0-yb-3.9)/.62)) for j in range(4)]; [P.box(r.choice(("布_青","箱_赤","布_黄","鉄","葉_暗","段ボール")),lo+.36,lo+.44,yb+3.92+.62*i+q,yb+4.1+.62*i+q,F+.08+.46*j,F+.08+.46*j+r.uniform(.12,.3)) for i in range(int((t-1.0-yb-3.9)/.62)) for j in range(4) for q in(0,.24) if r.random()<.6]      # 落とし物の棚（かさ、ぼうし、かばん）
    hari(P,c+2.95,c+8.8,F+1.35,F+1.95,yb+.054,1,r,8); hari(P,c-8.8,c-2.95,F+1.35,F+1.95,yb+.054,1,r,8); tokei(P,c,yb+.05,F+2.4,1); P.box("看板_青",c-1.5,c+1.5,yb+.05,yb+.07,F+1.3,F+2.0,bottom=True); s="アンゼン"; omote.text(P,"看板_白",s,c+omote.width(s,.4)/2,F+1.86,.4,yb+.073)
    [share.put(P,"公の鉢",uekibachi,u,t-.4,F) for u in(c-1.95,c+1.95)]; [lamp(P,x0+1.9+3.3*i,v,F+C,1.3) for i in range(int((W-2)/3.3)+1) for v in(yb+1.4,yb+4.4,yb+6.3)]
def tama(P,x,y,z):
    """赤い丸い灯り"""
    import tenpo; bar(P,"鉄",(x,y-.35,z+.25),(x,y,z+.25),.02,5); drum(P,"鉄",x,y,.09,.12,z+.14,z+.22,12); tenpo.ball(P,"看板灯_赤",x,y,z,.16,1.05,14)
