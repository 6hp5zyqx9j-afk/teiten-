"""町の中のスーパー「ナシノストア」。外から硝子ごしに見え、自動ドアが開いていて、中を一周できる
   入口から、野菜と果物 → 壁ぞいに魚と肉 → 牛乳と飲み物 → まん中の棚 → レジ → 袋づめの台。本物の店と同じ回り方
   棚と冷蔵ケースは konbini.py の90cmの形を使い回す"""
import math,random
import kit,omote,share,michi,tenpo,konbini
from michi import bar,drum
from ichiba import at,fuda
from ohmise import hako,yuka,pole,T
F=.06; ZC=3.5
YASAI=("トマト","ミカン","リンゴ","キャベツ","キュウリ","ニンジン","ダイコン","ジャガイモ","ナシ","ナス","ネギ","バナナ")
def tama(P,k,x,y,z,r):
    """野菜1つ"""
    B={"トマト":("看板_赤",.035,.85),"ミカン":("橙",.034,.85),"リンゴ":("箱_赤",.042,.95),"キャベツ":("葉_明",.085,.85),"ジャガイモ":("段ボール",.033,.8),"ナシ":("看板_黄",.045,.92)}
    if k in B: m,s,q=B[k]; tenpo.ball(P,m,x,y,z+s*q,s*r.uniform(.93,1.07),q,8); k in("リンゴ","ナシ") and bar(P,"幹",(x,y,z+s*1.8),(x+.006,y,z+s*2.25),.003,3)
    elif k=="ダイコン": bar(P,"看板_白",(x,y-.13,z+.035),(x,y+.10,z+.035),.034,9); michi.bush(P,x,y+.13,z+.0,.07,r,9,"葉")
    elif k=="ニンジン": bar(P,"橙",(x,y-.08,z+.02),(x,y+.08,z+.02),.02,7)
    elif k=="キュウリ": bar(P,"葉_暗",(x,y-.10,z+.016),(x,y+.10,z+.018),.016,7)
    elif k=="ナス": bar(P,"布_紺",(x,y-.07,z+.026),(x,y+.05,z+.026),.026,8); bar(P,"葉_暗",(x,y+.05,z+.026),(x,y+.08,z+.026),.016,6)
    elif k=="ネギ": bar(P,"看板_白",(x,y-.26,z+.012),(x,y+.0,z+.012),.011,6); bar(P,"葉_明",(x,y,z+.012),(x,y+.26,z+.014),.012,5)
    else: [bar(P,"看板_黄",(x+.028*i,y-.075,z+.03),(x+.028*i,y+.075,z+.05),.016,6) for i in(-1,0,1)]
DAN={"トマト":(.085,.085),"ミカン":(.08,.08),"リンゴ":(.1,.1),"キャベツ":(.19,.19),"キュウリ":(.045,.24),"ニンジン":(.055,.2),"ダイコン":(.09,.32),"ジャガイモ":(.08,.08),"ナシ":(.105,.105),"ナス":(.07,.19),"ネギ":(.04,.55),"バナナ":(.12,.2)}
def dai(v):
    """野菜の台。前へ下がる2段。幅1.8m、奥行0.95m"""
    def f(P):
        r=random.Random(f"野菜{v}"); P.box("葉_暗",-.9,.9,0,.95,0,.5); P.box("木",-.92,.92,.93,.96,.46,.62); P.box("木",-.92,.92,.0,.03,.5,1.0); K=r.sample(YASAI,6)
        for j,(y0,z) in enumerate(((.05,.78),(.5,.54))):
            P.box("葉_暗",-.9,.9,y0,y0+.44,.5,z-.01) if j==0 else 0
            for i in range(3):
                a=-.88+.59*i; k=K[3*j+i]; P.box("箱_青" if (i+j)%2 else "段ボール",a,a+.57,y0,y0+.42,z-.01,z+.004); [P.box("箱_青" if (i+j)%2 else "段ボール",*q,z,z+.07) for q in((a,a+.57,y0,y0+.015),(a,a+.57,y0+.405,y0+.42),(a,a+.015,y0,y0+.42),(a+.555,a+.57,y0,y0+.42))]
                sx,sy=DAN[k]; nx=max(1,int(.52/sx)); ny=max(1,int(.40/sy))
                for h in range(2):
                    for p in range(nx-h):
                        for q in range(ny-h): r.random()<(.97 if h==0 else .7) and tama(P,k,a+.285+(p-(nx-h-1)/2)*.53/nx,y0+.21+(q-(ny-h-1)/2)*.40/ny,z+.006+h*{"キャベツ":.1,"ダイコン":.055,"リンゴ":.062,"ナシ":.066,"トマト":.05,"ミカン":.05,"ジャガイモ":.045}.get(k,.025),r)
                fuda(P,a+.29,y0+.43,z+.05,r)
    return f
def niku(v):
    """肉と魚の、ふたの無い冷たい台。幅1.8m"""
    def f(P):
        r=random.Random(f"肉{v}"); P.box("布_白",-.9,.9,0,1.0,0,.62); P.box("車_銀",-.9,.9,.98,1.04,.5,.86); P.box("布_白",-.9,.9,0,.06,.62,1.9); P.box("布_白",-.9,.9,0,.5,1.9,2.15,bottom=True); P.poly("店の灯",[(-.86,.06,1.897),(.86,.06,1.897),(.86,.46,1.897),(-.86,.46,1.897)][::-1]); P.box("車_銀",-.9,.9,.06,.98,.62,.70); P.front("看板_赤" if v%2 else "看板_青",-.9,.9,1.92,2.13,.502)
        C=("看板_赤","布_桃","箱_赤","橙") if v%2 else ("布_青","車_銀","橙","布_桃")
        for i in range(8):
            for j in range(5):
                if r.random()<.07: continue
                x=-.8+.228*i; y=.16+.175*j; z=.70+.018*(j%2); P.box("看板_白" if (i//2+v)%3 else "鉄",x-.1,x+.1,y-.075,y+.075,z,z+.022); m=C[(i//2)%4]; [P.box(m,x-.085+.043*k,x-.05+.043*k,y-.055,y+.055,z+.018,z+.03+.006*(k%2)) for k in range(4)]; P.poly("看板_白",[(x+.03,y+.02,z+.040),(x+.09,y+.02,z+.040),(x+.09,y+.06,z+.040),(x+.03,y+.06,z+.040)])
    return f
def regi(P):
    """レジの列1つ。ベルトの台、機械、店の人の立つ所。お客は +x の側を +y へ抜ける"""
    P.box("壁_白",-.28,.28,-1.15,1.15,0,.82); P.box("車_銀",-.3,.3,-1.17,1.17,.82,.86,bottom=True); P.box("鉄",-.24,.24,-1.1,.1,.86,.868);
    P.box("鉄_灰",-.2,.12,.3,.62,.86,.95); P.box("鉄",-.18,-.14,.40,.52,.95,1.2); P.box("鉄",-.2,-.12,.3,.62,1.14,1.40,bottom=True); P.box("看板_青",-.119,-.115,.32,.60,1.16,1.38,bottom=True); bar(P,"車_銀",(.2,.9,.86),(.2,.9,2.25),.018,8); P.box("看板灯_白",.06,.34,.86,.94,2.0,2.28,bottom=True); [P.box("看板_赤",-.24,-.02,-.98,-.86,.868,.96)]
    P.box("鉄_灰",-1.0,-.95,-.3,1.15,0,.9)
def kago(P):
    """買い物の手押し車が、かさなって4台"""
    for i in range(4):
        y=-.24*i; [bar(P,"車_銀",(o*.24,y-.35,.12),(o*.24,y+.35,.12),.011,6) for o in(-1,1)]; [bar(P,"車_銀",(o*.24,y-.33,.12),(o*.24,y-.38,.98),.011,6) for o in(-1,1)]; bar(P,"看板_赤",(-.24,y-.38,.98),(.24,y-.38,.98),.015,7); [bar(P,"車_銀",(o*.24,y-.36,z),(o*.21,y+.30,z+.03),.008,5) for o in(-1,1) for z in(.45,.82)]; bar(P,"車_銀",(-.21,y+.3,.48),(.21,y+.3,.48),.008,5); bar(P,"車_銀",(-.21,y+.3,.85),(.21,y+.3,.85),.008,5); [bar(P,"車_銀",(-.21+.07*k,y+.3,.48),(-.21+.07*k,y+.3,.85),.004,4) for k in range(7)]; [drum(P,"タイヤ",o*.24,y+q,.045,.045,.01,.09,8) for o in(-1,1) for q in(-.33,.33)]
def fukuro(P):
    """袋づめの台"""
    P.box("壁_白",-.9,.9,-.3,.3,.74,.8,bottom=True); [P.box("鉄_灰",x-.02,x+.02,y-.02,y+.02,0,.74) for x in(-.85,.85) for y in(-.25,.25)]; drum(P,"看板_白",-.6,.15,.05,.05,.8,.92,12); P.box("段ボール",.2,.6,-.2,.1,.04,.34); P.box("看板_青",.55,.75,.08,.2,.8,.93)
def make(P,l,w,d,r,L):
    import shisetsu; shisetsu.ground(P,"道_古い",-w/2+.1,w/2-.1,-d/2+.1,d/2,.010); W=min(w-1.4,56 if w>40 else 30); D=max(9.5,min(d-6.2,max(13,d*.56),34)); x0,x1=-W/2,W/2; y0=-d/2+.9; y1=y0+D; H=4.8; O=r.choice(("壁_クリーム","壁_白")); bg="看板_緑"; dx=x0+min(3.4,W*.24); X=x1-.6; G=[(dx+1.7,X,.45,2.6)] if W<34 else [(dx+1.7,dx+1.7+12,.45,2.6),(dx+15.5,min(X,dx+27.5),.45,2.6)]
    hako(P,x0,x1,y0,y1,F,H,O,(dx-1.15,dx+1.15),G,L); P.poly("屋上",[(x0-T,y0-T,H),(x1+T,y0-T,H),(x1+T,y1+T,H),(x0-T,y1+T,H)]); [P.box(O,*q,H,H+.5) for q in((x0-T,x1+T,y0-T,y0),(x0-T,x0,y0,y1),(x1,x1+T,y0,y1))]; P.box(bg,x0-T,x1+T,y1+T-.02,y1+T+.22,3.05,H+.75,bottom=True); s="ナシノストア"; h=min(1.05,(W-3)/(len(s)*.98+3)); c=(x0+x1)/2; omote.text(P,"看板_白",s,c+omote.width(s,h)/2,(3.05+H+.75)/2+h/2,h,y1+T+.224,bold=.16); W>16 and [omote.text(P,"看板_黄",t,u+omote.width(t,.42)/2,4.4,.42,y1+T+.224,bold=.14) for t,u in(("ナマモノ",x1-2.2),("ニチヨウヒン",x0+2.6)) if all(k in omote.K for k in t)]
    P.box("看板_白",x0-T,x1+T,y1+T,y1+2.4,2.86,2.98,bottom=True); [bar(P,"鉄_灰",(x,y1+2.25,0),(x,y1+2.25,2.86),.045,8) for x in[x0+.2+(W-.4)*i/max(2,round(W/6)) for i in range(max(2,round(W/6))+1)]]; [P.box("室外機",x,x+1.8,y0+1.2,y0+2.6,H,H+1.5) for x in(x0+1.2,x0+4)]
    if d/2-y1>8.5: shisetsu.cars(P,-w/2+1.2,-w/2+1.2+2.5*int((w-5)/2.5),d/2-6.2,d/2-1,r,L,.4); pole(P,w/2-1.6,d/2-1.2,7.5,"ナシノ",bg,"看板_白",2.2)
    if L<2: return
    # 店先: 特売の野菜、自転車、手押し車、段ボール、のぼり
    U=dx+2.3
    for v in range(3 if W>17 else 2): share.put(P,f"野菜の台{v}",dai(v),U+1.95*v,y1+T+.12,.012)
    e=U+1.95*(3 if W>17 else 2); [michi.bike(P,e+.1+.55*i,y1+1.25,1.57+r.uniform(-.06,.06),r) for i in range(max(0,min(7,int((x1-.3-e)/.55))))]; share.put(P,"手押し車の列",kago,dx-1.75,y1+1.4,.012,math.pi); tenpo.nobori(P,x0+.2,y1+2.6,"看板_赤","トクバイ" if all(k in omote.K for k in "トクバイ") else "ナシ",r); michi.vending(P,x1-.7,y1+T+.5,random.Random(3)) if W>17 else 0
    if L<3: return
    from gakko import lamp; yuka(P,x0,x1,y0,y1,F,ZC); a,b=x0+.1,x1-.1; S=lambda n,f,x,y,q=0: share.put(P,n,f,x,y,F,q)
    nx=max(3,round(W/3.2)); ny=max(3,round(D/3.4)); [lamp(P,x0+W*(i+.5)/nx,y0+D*(j+.5)/ny,ZC,1.3) for i in range(nx) for j in range(ny)]
    # 右の壁（入口の側 x0）: 野菜。奥: 魚と肉、惣菜。左の壁（x1）: 冷蔵ケース
    y=y1-1.5; v=0
    while y-1.8>y0+2.4: S(f"野菜の台{v%6}",dai(v%6),x0+.05,y-.9,-math.pi/2); y-=1.86; v+=1
    x=x0+1.2; v=0
    while x+1.8<x1-1.2:
        if v<max(2,int((W-3)/1.86*.62)): S(f"肉と魚{v%4}",niku(v%4),x+.9,y0+.05); x+=1.86
        else: S(f"コンビニ/弁当{v%3}",konbini.hira(v%3),x+.45,y0+.05); x+=.92
        v+=1
    y=y1-2.; v=0
    while y-.75>y0+1.4: S(f"コンビニ/冷蔵{v%5}",konbini.reizo(v%5),x1-.05,y-.38,math.pi/2); y-=.76; v+=1
    # まん中の棚。奥行きに沿って並ぶ
    ya,yb=y0+2.7,y1-4.9; n=int((yb-ya)/.9); xs=[]; x=x0+3.35
    while x<x1-2.6: xs.append(x); x+=2.35
    K=("菓子","麺","パン","日用品","菓子","日用品"); N=("オカシ","メン カンヅメ","パン","ニチヨウヒン","オチャ","センザイ")
    if n>=2:
        for j,x in enumerate(xs):
            for s_ in(1,-1):
                k=K[(j*2+(s_<0))%6]; [S(f"コンビニ/{k}{(i+j)%4}",konbini.tana(k,(i+j)%4),x,ya+.9*(i+.5),-math.pi/2 if s_>0 else math.pi/2) for i in range(n)]
            [P.box("布_白",x-.42,x+.42,*sorted((q,q+.03*o)),F,1.5+F) for q,o in((ya,-1),(ya+n*.9,1))]; t=N[j%6].split()[0]; P.box("看板_緑",x-.6,x+.6,ya+n*.9+.2,ya+n*.9+.24,2.35,2.75,bottom=True); [bar(P,"鉄_灰",(x+o*.5,ya+n*.9+.22,2.75),(x+o*.5,ya+n*.9+.22,ZC),.006,4) for o in(-1,1)]; h=min(.26,1.1/omote.width(t,1)); all(k in omote.K for k in t) and omote.text(P,"看板_白",t,x+omote.width(t,h)/2,2.55+h/2,h,ya+n*.9+.245,bold=.15)
            S("特売の山",yama(j%3),x,ya+n*.9+.42) if n>3 and j%2==0 else 0
    m=max(2,min(6,int((W-6.5)/2.2))); [S("レジの列",regi,x1-1.9-2.1*i,y1-3.0) for i in range(m)]; [S("袋づめの台",fukuro,x1-1.6-2.1*i,y1-.5) for i in range(m)]; share.put(P,"コンビニ/かご",konbini.kago,dx+1.5,y1-.5,F); share.put(P,"コンビニ/かご",konbini.kago,dx-1.6,y1-.5,F)
def yama(v):
    """通路のはしの、特売の箱の山"""
    def f(P):
        r=random.Random(f"山{v}")
        for j,n in enumerate((3,3,2)):
            for i in range(n): x=-.36+.36*i+(.18 if n==2 else 0); m=r.choice(("看板_赤","看板_黄","箱_青","看板_緑")); P.box("段ボール",x-.17,x+.17,0,.3,.26*j,.26*j+.25); P.front(m,x-.14,x+.14,.26*j+.04,.26*j+.2,.302)
        fuda(P,.0,.31,.8,r)
    return f
