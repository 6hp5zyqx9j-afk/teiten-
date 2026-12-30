"""小さい公の建物と医院。1階は中まで歩ける。`KIND` に1行足すと、種類がふえる
   外の形は、平らな屋根（平）と、かわらや鉄板の寄棟（寄）。入口の広間に受付と長いす、しきりの奥に、種類ごとの部屋"""
import math,random
import kit,omote,share,michi,hashira
from michi import bar,drum
from yakuba import F,T,ZC,outer,nakami,shikiri,sofa,tokei,uekibachi
# 名: (看板の字, 屋根, 壁, 階の数, 看板の地, 字の色, 左の部屋, 右の部屋)
KIND={"学童保育":("ガクドウ","寄","壁_クリーム",1,"看板_黄","看板_青","遊","本"),"図書館分室":("トショシツ","平","タイル_茶",1,"看板_白","看板_緑","本","本"),"動物病院":("ドウブツビョウイン","平","壁_薄緑",2,"看板_緑","看板_白","獣","檻"),"保健センター":("ホケンセンター","平","壁_白",2,"看板_白","布_青","計","診"),
"作業所":("パンコウボウ","寄","壁_クリーム",1,"看板_白","看板_赤","工","食"),"産婦人科":("サンフジンカ","平","壁_ベージュ",3,"布_桃","看板_白","診","寝"),"眼科":("ガンカ","平","壁_白",2,"看板_白","布_青","視","診"),"耳鼻科":("ジビカ","平","タイル_茶",2,"看板_白","看板_緑","診","寝"),"皮膚科":("ヒフカ","平","壁_クリーム",2,"看板_白","看板_赤","診","寝"),"小児科":("ショウニカ","寄","壁_白",2,"看板_黄","看板_青","診","遊")}
def dai(P): P.box("看板_白",-.95,.95,-.33,.33,.42,.62,bottom=True); P.box("布_青",-.95,.95,-.33,.33,.62,.68,bottom=True); P.box("看板_白",.62,.92,-.25,.25,.68,.76); [bar(P,"車_銀",(a*.85,b*.26,0),(a*.85,b*.26,.42),.02,5) for a in(-1,1) for b in(-1,1)]
def maru(P,m="布_紺"): drum(P,m,0,0,.18,.18,.44,.5,14); drum(P,"車_銀",0,0,.02,.02,.05,.44,6); drum(P,"車_銀",0,0,.2,.16,0,.05,10)
def ori(P):
    """動物の檻。3段"""
    P.box("車_銀",-.6,.6,-.35,-.33,0,1.9); [P.box("車_銀",-.6,.6,-.35,.35,z,z+.03,bottom=True) for z in(.1,.7,1.3,1.9)]; [P.box("車_銀",x-.012,x+.012,-.35,.35,0,1.9) for x in(-.59,0,.59)]; [bar(P,"車_銀",(-.57+.06*i,.34,.12),(-.57+.06*i,.34,1.9),.005,3) for i in range(20)]
def tsukue(P): P.box("木",-.9,.9,-.4,.4,.55,.59,bottom=True); [P.box("木",a*.82-.025,a*.82+.025,b*.33-.025,b*.33+.025,0,.55) for a in(-1,1) for b in(-1,1)]
def heya(P,k,a,b,c,d,r):
    """a..b × c..d の部屋の物。d が表の窓"""
    from gakko import hondana,jimu; from hoiku import IRO; x,y=(a+b)/2,(c+d)/2; w,h=b-a,d-c
    if k=="本": [share.put(P,"本棚",hondana,x,c+.7+1.5*i,F) for i in range(int((h-1.4)/1.5)) if w>2.2]; share.put(P,"公の低い机",tsukue,x,d-1.0,F)
    elif k=="遊":
        P.poly("布_黄",[(a+.4,c+.4,F+.004),(b-.4,c+.4,F+.004),(b-.4,d-.7,F+.004),(a+.4,d-.7,F+.004)]); share.put(P,"公の低い机",tsukue,x,y+.3,F); P.box("木",a+.05,b-.05,c+.02,c+.36,F,.95); [P.box(r.choice(IRO),a+.12+.3*i,a+.36+.3*i,c+.04,c+.34,.95,1.0+r.uniform(.05,.25)) for i in range(int((w-.3)/.3))]; [P.front(r.choice(IRO+("看板_白",)),a+.2+.42*i,a+.5+.42*i,1.5,1.9,c+.006) for i in range(int((w-.4)/.42))]; [P.box(r.choice(IRO),x+u,x+u+.11,y+v,y+v+.11,F,F+.11) for u,v in[(r.uniform(-w*.35,w*.3),r.uniform(-1.6,-.6)) for _ in range(8)]]
    elif k in("診","獣","視"):
        share.put(P,"先生の机",jimu,a+1.0,c+.7,F); share.put(P,"医院の丸いす",maru,a+1.0,c+1.6,F); P.box("看板灯_白",a+.5,a+1.2,c+.01,c+.06,1.45,1.95,bottom=True); share.put(P,"診察の台",dai,b-1.15,c+.6,F)
        if k=="獣": P.box("車_銀",x-.6,x+.6,y+.1,y+.7,.85,.9,bottom=True); P.box("車_銀",x-.08,x+.08,y+.32,y+.48,F,.85)
        if k=="視": P.box("看板灯_白",b-.75,b-.2,c+.01,c+.05,1.2,2.2,bottom=True); [P.front("鉄",b-.65+.13*j,b-.65+.13*j+.05-.006*i,2.08-.15*i,2.12-.15*i+.02,c+.055) for i in range(6) for j in range(4)]; P.box("車_黒",x-.2,x+.2,y,y+.4,1.05,1.4); P.box("車_銀",x-.4,x+.4,y-.2,y+.5,.72,.76,bottom=True); bar(P,"鉄_灰",(x,y+.15,F),(x,y+.15,.72),.05,8)
        [bar(P,"車_銀",(a+.3,d-1.4,2.3),(b-.3,d-1.4,2.3),.012,4)]; [P.box("カーテン_白",a+.3+.11*i,a+.41+.11*i,d-1.42+.04*(i%2),d-1.40+.04*(i%2),.5,2.28,bottom=True) for i in range(int((w-.6)/.11*.45))]
    elif k=="寝": [share.put(P,"診察の台",dai,a+1.15,c+.6+1.3*i,F) for i in range(max(1,int((h-.8)/1.3)))]; bar(P,"車_銀",(b-.5,c+.5,F),(b-.5,c+.5,1.9),.012,5); P.box("硝子",b-.56,b-.44,c+.46,c+.54,1.6,1.85)
    elif k=="檻": [share.put(P,"動物の檻",ori,a+.7+1.25*i,c+.4,F) for i in range(max(1,int((w-.2)/1.25)))]; P.box("段ボール",b-.6,b-.1,d-.8,d-.3,F,.45); P.box("布_黄",b-.55,b-.15,d-.78,d-.32,.45,.7)
    elif k=="計": P.box("看板_白",a+.3,a+.8,c+.3,c+.8,F,.15); P.box("看板_白",a+.5,a+.6,c+.3,c+.36,.15,1.95); P.box("看板_白",a+.42,a+.68,c+.36,c+.6,1.3,1.34,bottom=True); share.put(P,"公の低い机",tsukue,x+.4,y+.4,F); [P.box("布_桃" if i%2 else "布_青",x+.4-.6+.6*i,x+.4-.2+.6*i,y+.15,y+.65,.59,.66) for i in range(3)]; [share.put(P,"医院の丸いす",maru,x-.4+.8*i,y-.5,F) for i in range(2)]
    else:                                                                    # 工（パンを作る所）と、食（食べる所）
        if k=="工": P.box("車_銀",a+.2,a+1.3,c+.05,c+.95,F,1.75); [P.front("鉄",a+.3,a+1.2,.35+.45*i,.65+.45*i,c+.955) for i in range(3)]; P.box("木",x-.2,b-.3,y-.35,y+.35,.82,.87,bottom=True); [P.box("車_銀",u-.03,u+.03,y-.03,y+.03,F,.82) for u in(x,b-.5)]; import tenpo; [tenpo.ball(P,"素焼き",x+.1+.2*i,y,.92,.07,.7,7) for i in range(int((b-x-.6)/.2))]
        else: share.put(P,"公の低い机",tsukue,x,y+.2,F); [share.put(P,"医院の丸いす",maru,x+u,y+v,F) for u in(-.5,.5) for v in(-.55,.95)]
def make(P,l,w,d,r,L):
    import shisetsu; from gakko import lamp; k=l.get("name") if l.get("name") in KIND else "眼科"; ji,yane,O,fl,bg,ink,hl,hr=KIND[k]; r=random.Random("公"+k+str(l.get("s"))); W=min(w-(3.6 if w>13.5 else 1.2),15.); D=min(d-(6.2 if d>14 else 2.6),10.5); x0=-w/2+.6 if w>13.5 else -W/2; x1=x0+W; y0=-d/2+.8; y1=y0+D; fh=3.25; H=fh*fl+.15; dx=(x0+x1)/2+r.choice((-.6,0,.6)); n=max(1,int((W/2-1.7)/2.2))
    shisetsu.ground(P,"歩道",-w/2+.1,w/2-.1,-d/2+.1,d/2,.012); X=[]
    for a,b in((x0+.4,dx-1.3),(dx+1.3,x1-.4)): m=max(1,round((b-a)/2.3)); X+=[(a+(b-a)*i/m+.18,a+(b-a)*(i+1)/m-.18) for i in range(m) if b-a>1.2]
    outer(P,L,x0,x1,y0,y1,fh+.1,O,(dx-1.0,dx+1.0),[(a,b,.75,2.3) for a,b in X],[(a,b,1.3,2.2) for a,b in X],[(y0+1,y0+2.2,1.2,2.2)],[(y0+1,y0+2.2,1.2,2.2)])
    if fl>1:
        P.box(O,x0-T,x1+T,y0-T,y1+T,fh+.1,H,"屋上")
        for f in range(1,fl):
            z=fh*f+.1
            for a,b in X+[(dx-.9,dx+.9)]: P.box("サッシ",a,b,y1+T,y1+T+.035,z+.95,z+2.35,bottom=True); m=(a+b)/2; P.front("窓",a+.05,m-.02,z+1.0,z+2.3,y1+T+.037); P.front(r.choice(("窓","カーテン_白")),m+.02,b-.05,z+1.0,z+2.3,y1+T+.037); P.front("窓",a+.1,b-.1,z+1.1,z+2.2,y0-T-.01,-1)
    if yane=="平": P.box("側溝",x0-T-.06,x1+T+.06,y0-T-.06,y1+T+.06,H,H+.35,"屋上",bottom=True); P.box(bg,dx-2.4,dx+2.4,y1+T,y1+T+.14,2.62,3.2,bottom=True); z=2.91
    else:
        import ie; h0=H; ie.roof(P,"寄棟","屋根_茶",x0-T,x1+T,y0-T,y1+T,h0,1.7,random.Random(3),.55) if L>2 else 0; kit.hip(P,"屋根_茶",x0-T,x1+T,y0-T,y1+T,h0-(.03 if L>2 else 0),1.7,.5); P.box(bg,dx-2.4,dx+2.4,y1+T+.02,y1+T+.14,2.62,3.2,bottom=True); z=2.91
    h=min(.42,4.4/(len(ji)*.95)); omote.text(P,ink,ji,dx+omote.width(ji,h)/2,z+h/2,h,y1+T+.144,bold=.14); P.box("側溝",dx-1.5,dx+1.5,y1+T+.14,y1+1.5,2.42,2.56,bottom=True); [bar(P,"鉄_灰",(dx+u,y1+1.4,0),(dx+u,y1+1.4,2.42),.035,8) for u in(-1.35,1.35)]
    if fl>1: u=x0+.1; P.box("看板灯_白",u-.1,u+.1,y1+T+.1,y1+T+.7,3.6,min(H-.1,6.1),bottom=True); zz=min(H-.1,6.1); [omote.text(kit.Put(P.M,*P.p(u,y1+T+.4,0)[:2],math.atan2(P.s,P.c)-o*math.pi/2,P.z),"布_青",ji[:7],.18,zz-.08,min(.4,(zz-3.75)/(min(7,len(ji))*1.12)),.104,down=True,bold=.13) for o in(1,-1)]
    if L<2: return
    if x1<w/2-2.4: [kit.car(P,(x1+w/2)/2+.2,d/2-2.7-5.2*i,r) for i in range(2) if d/2-2.7-5.2*i>-d/2+2.6]
    if d/2-y1>4.8: [kit.car(P,x0+1.4+2.6*i,d/2-2.6,r) for i in range(max(0,int((dx-1.6-x0)/2.6)))]
    michi.pots(P,dx+1.6,min(dx+3.,x1-.2),y1+.6,r); michi.bike(P,x1-.8,y1+.95,1.5,r)
    if k=="学童保育": [bar(P,"看板_青",(x1-3+u,y1+2.6,0),(x1-3+u,y1+2.6,1.1+.35*i),.03,6) for i,u in enumerate((0,1.2,2.4))]; [bar(P,"看板_青",(x1-3+u,y1+2.6,1.1+.35*i),(x1-1.8+u,y1+2.6,1.1+.35*i),.02,5) for i,u in enumerate((0,1.2))]
    if L<3: return
    nakami(P,x0,x1,y0,y1); s1=max(x0+2.4,dx-2.1) if dx-x0>4.4 else None; s2=min(x1-2.4,dx+2.1) if x1-dx>4.4 else None; yb=y0+D*.42
    for s,q,o in((s1,hl,-1),(s2,hr,1)):
        if s is None: continue
        shikiri(P,"x",s,y0+T,y1-T,[(yb-.5,yb+.5)]); a,b=sorted((s,x0+T if o<0 else x1-T)); heya(P,q,a+.06,b-.06,y0+T+.01,y1-T,r); lamp(P,(a+b)/2,(y0+y1)/2,F+ZC,1.1)
    a=s1 if s1 is not None else x0+T; b=s2 if s2 is not None else x1-T; P.box("木",a+.3,b-1.3,yb-.3,yb+.25,F,1.0); P.box("看板_白",a+.25,b-1.25,yb-.35,yb+.32,1.0,1.04,bottom=True); [lamp(P,(a+b)/2,y,F+ZC,1.1) for y in(yb-1.4,y1-1.6)]; share.put(P,"公の長いす",sofa("布_桃",min(1.8,b-a-1.6)),a+.55,(yb+y1)/2+.2,F,-math.pi/2); share.put(P,"植木鉢",uekibachi,b-.4,y1-.6,F); P.box("木",a+.4,b-1.4,y0+T+.02,y0+T+.4,F,2.0); [P.box(r.choice(omote.GOODS),a+.45+.12*i,a+.55+.12*i,y0+T+.4,y0+T+.41,.3+.45*j,.6+.45*j,bottom=True) for i in range(int((b-a-2)/.12)) for j in range(3)]
