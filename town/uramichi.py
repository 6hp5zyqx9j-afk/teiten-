"""裏路地。ビルや店の裏どうしが向き合う、幅1〜3mの通り。駅前と本町で、背中合わせの区画から自動で見つける（okiba）
   壁には室外機と配管の束、排気の管、量水器と電気のメーター、裏口と小さい灯。足もとにはビールの箱、一斗缶、ボンベ、流し
   敷地の境から KEEP の幅は、人の歩く所として必ず空ける。頭より上（2.15m から）は、物が張り出してよい"""
import math,random
import omote,share,michi,ura,ie
from michi import bar,drum
KEEP=.50; _O={}
def okiba():
    """裏路地に面する敷地の番号。裏に、店やビルが半分以上続いている所"""
    if not _O:
        import city; from shapely.geometry import Point,Polygon
        U=("店","ビル","商店","横丁","銀行"); S=[l for l in city.chizu()["敷地"] if l.get("r") and l["use"] in U+("アパート","マンション")]; G={}
        for l in S: G.setdefault((int(l["r"][0]//40),int(l["r"][1]//40)),[]).append((l,Polygon([p[:2] for p in l["p"]])))
        _O[None]=0
        for l in S:
            if l["use"] not in("店","ビル") or l.get("name"): continue
            x,y,a,w,d=l["r"][:5]; bx,by=x+math.sin(a)*(d/2+1),y-math.cos(a)*(d/2+1); n=0; hira=1
            for i in range(7):
                u=-w/2+.6+(w-1.2)*i/6; p=Point(bx+math.cos(a)*u,by+math.sin(a)*u); q=(int(p.x//40),int(p.y//40)); m=next((m for i_ in(-1,0,1) for j_ in(-1,0,1) for m,g in G.get((q[0]+i_,q[1]+j_),()) if m is not l and abs(m["z"]-l["z"])<.6 and g.contains(p)),None); n+=m is not None; hira&=m is not None and m["z"]-l["z"]>-.02
            if n>=4: _O[l["s"]]=(n,hira)                                 # hira は、向かいの敷地が同じか高い所（低い方の地面を、間まで延ばす）
    return _O
def on(P): l=getattr(P,"ura",None); return bool(l) and l["s"] in okiba()
# ---- 1つずつの物。壁は y=0、外が -y。x は 0 から
def shitsugai(P):
    """室外機1台（幅0.78、奥行0.29、高さ0.55）。羽根の丸い網は外がわ"""
    P.box("室外機",0,.78,-.33,-.04,0,.55); c=(.31,.28); [bar(P,"鉄_灰",(c[0]+q*math.cos(math.tau*i/20),-.336,c[1]+q*math.sin(math.tau*i/20)),(c[0]+q*math.cos(math.tau*(i+1)/20),-.336,c[1]+q*math.sin(math.tau*(i+1)/20)),.0035,3) for q in(.07,.13,.19,.235) for i in range(20)]; P.poly("車_樹脂",[(c[0]+.235*math.cos(-math.tau*i/20),-.3315,c[1]+.235*math.sin(-math.tau*i/20)) for i in range(20)][::-1]); [bar(P,"鉄_灰",(c[0],-.337,c[1]),(c[0]+.235*math.cos(math.tau*i/8),-.337,c[1]+.235*math.sin(math.tau*i/8)),.003,3) for i in range(8)]; [P.box("鉄_灰",.60,.75,-.333,-.3305,.08+.05*i,.095+.05*i,bottom=True) for i in range(9)]; P.box("室外機",.78,.83,-.24,-.12,.08,.26,bottom=True)
def ude(P):
    """室外機を受ける、三角の腕2本"""
    for x in(.1,.66): P.box("車_銀",x-.018,x+.018,-.40,0,-.04,0,bottom=True); bar(P,"車_銀",(x,-.36,-.03),(x,-.01,-.34),.014,4); P.box("車_銀",x-.03,x+.03,-.012,0,-.42,.02,bottom=True)
def kan(P,x,z0,z1,m="カーテン_白",t=.034):
    """冷やす管の束。白い帯を巻いて、壁をはう"""
    bar(P,m,(x,-.05,z0),(x,-.05,z1),t,8); z=z0+.5
    while z<z1-.2: P.box("車_銀",x-t-.03,x+t+.03,-.012,-.0,z,z+.03,bottom=True); P.box("車_銀",x-t-.004,x+t+.004,-.05-t-.004,-.01,z,z+.025,bottom=True); z+=1.15
def meters(P,n):
    """電気のメーターの並びと、上へ行く管"""
    P.box("壁_灰",-.06,.26*n+.0,-.02,0,1.35,1.86)
    for i in range(n): x=.1+.26*i; P.box("看板_白",x-.085,x+.085,-.10,-.02,1.48,1.74,bottom=True); drum_y(P,"硝子",x,1.655,.062,-.10,-.135); P.front("鉄",x-.045,x+.045,1.645,1.675,-.101,-1); P.box("変圧器",x-.06,x+.06,-.075,-.02,1.38,1.46,bottom=True); bar(P,"変圧器",(x,-.04,1.86),(x,-.04,2.5),.012,5)
    bar(P,"変圧器",(.0,-.04,2.5),(.26*n-.1,-.04,2.5),.02,6)
def drum_y(P,m,x,z,q,y0,y1,n=14):
    C=[(x+q*math.cos(math.tau*i/n),z+q*math.sin(math.tau*i/n)) for i in range(n)]; [P.poly(m,[(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])]) for a,b in zip(C,C[1:]+C[:1])]; P.poly(m,[(a,y1,b) for a,b in C])
def uraguchi(P,r):
    """裏口。戸、ひさし、灯、呼びりん、踏み石、かさ立て"""
    m=r.choice(("鉄","玄関戸","壁_灰","壁_薄緑","鉄板_青","壁_茶")); P.box("サッシ",.0,1.02,-.05,0,0,2.14); P.box(m,.05,.97,-.062,-.04,.03,2.08); P.box("鉄_灰",.05,.97,-.066,-.06,.03,.22,bottom=True); P.box("車_銀",.80,.90,-.10,-.062,.98,1.10,bottom=True); P.box("車_銀",.78,.92,-.115,-.10,1.02,1.045,bottom=True); r.random()<.5 and P.front("すりガラス",.30,.70,1.25,1.80,-.0635,-1); P.poly("鉄板_灰",[(-.12,-.62,2.22),(1.14,-.62,2.22),(1.14,0,2.36),(-.12,0,2.36)]); P.poly("鉄_灰",[(-.12,-.62,2.20),(-.12,0,2.34),(1.14,0,2.34),(1.14,-.62,2.20)]); P.box("鉄_灰",-.12,1.14,-.625,-.61,2.17,2.23,bottom=True)
    P.box("側溝",-.05,1.07,-.36,0,0,.11); P.box("看板_白",1.13,1.20,-.025,0,1.25,1.36,bottom=True); P.box("鉄_灰",1.10,1.22,-.09,0,1.92,2.10,bottom=True); P.box("灯具",1.115,1.205,-.13,-.02,1.94,2.08,bottom=True)
def koshi(P,r,w=.95):
    """すりガラスの小窓と、鉄の格子。下に水あか"""
    P.box("サッシ",0,w,-.035,0,1.02,1.86,bottom=True); P.front("すりガラス",.045,w-.045,1.065,1.815,-.037,-1); P.box("サッシ",w/2-.02,w/2+.02,-.045,-.03,1.06,1.82,bottom=True); [bar(P,"車_銀",(.06+(w-.12)*i/8,-.12,1.0),(.06+(w-.12)*i/8,-.12,1.88),.0075,5) for i in range(9)]; [P.box("車_銀",.02,w-.02,-.13,-.112,z,z+.022,bottom=True) for z in(1.06,1.80)]; [bar(P,"車_銀",(x,-.12,z+.01),(x,0,z+.01),.007,4) for x in(.05,w-.05) for z in(1.06,1.80)]
def kanki(P,r):
    """台所の換気の口と、下へたれた油"""
    P.box("車_銀",0,.44,-.16,0,2.05,2.47,bottom=True); [P.poly("鉄_灰",[(.02,-.165,2.08+.095*i),(.42,-.165,2.08+.095*i),(.42,-.20,2.055+.095*i),(.02,-.20,2.055+.095*i)][::e]) for i in range(4) for e in(1,-1)]; [P.poly("油じみ",[(x+w,-.006,2.05),(x,-.006,2.05),(x+w*.5,-.006,2.05-h)]) for x,w,h in[(r.uniform(0,.36),r.uniform(.04,.09),r.uniform(.3,1.4)) for _ in range(6)]]
def nagashi(P):
    """外の流し。モップと、逆さのバケツ"""
    P.box("塀_ブロック",0,.08,-.36,0,0,.62); P.box("塀_ブロック",.52,.60,-.36,0,0,.62); P.box("車_銀",-.02,.62,-.38,0,.62,.66,bottom=True); [P.box("車_銀",*q,.66,.80) for q in((-.02,.62,-.38,-.365),(-.02,.62,-.015,0),(-.02,-.005,-.38,0),(.605,.62,-.38,0))]; bar(P,"車_銀",(.3,0,1.05),(.3,-.14,1.05),.012,7); bar(P,"車_銀",(.3,-.14,1.05),(.3,-.15,.97),.011,7); bar(P,"車_銀",(.3,-.02,1.05),(.3,-.02,.1),.012,6); drum(P,"箱_青",.30,-.2,.13,.10,.10,.34,14); bar(P,"木",(.72,-.10,.25),(.70,-.01,1.45),.012,6); [bar(P,"カーテン_白",(.72,-.10,.27),(.72+.09*math.cos(i),-.12+.05*math.sin(i*2.1),.02),.012,4) for i in range(14)]
def koori(P,r):
    """外に出した古い冷凍庫。上に箱"""
    P.box("看板_白",0,.92,-.54,-.03,.08,.88); P.box("車_銀",-.01,.93,-.55,-.02,.88,.93,bottom=True); P.box("鉄",.05,.87,-.5,-.07,0,.08); P.front("車_銀",.40,.52,.80,.84,-.542,-1); [P.box("段ボール",.05+.42*i,.42+.42*i,-.42,-.08,.93,.93+h) for i,h in((0,.3),(1,.22))]
def isu(P,r):
    """重ねた丸いす"""
    for i in range(r.randint(2,5)): z=.09*i; drum(P,r.choice(("箱_赤","布_青","箱_赤")),.18,-.19,.155,.155,z+.42,z+.46,14); [bar(P,"車_銀",(.18+.12*math.cos(a),-.19+.12*math.sin(a),z+.42),(.18+.155*math.cos(a),-.19+.155*math.sin(a),z),.009,5) for a in(.8,2.37,3.94,5.5)]
def itto(P,r): [P.box("車_銀",.02+.26*(i%2),.26+.26*(i%2),-.28,-.04,.355*(i//2),.355*(i//2)+.35) for i in range(r.randint(2,4))]
class To(object):
    """P の壁 y0 の上の x に立つ、外が -y の置き場"""
    def __init__(s,P,x,y,z=0): s.P,s.o=P,(x,y,z)
    def _t(s,L): x,y,z=s.o; return [(a+x,b+y,c+z) for a,b,c in L]
    def poly(s,m,L): return s.P.poly(m,s._t(L))
    def box(s,m,x0,x1,y0,y1,z0,z1,*a,**k): x,y,z=s.o; return s.P.box(m,x0+x,x1+x,y0+y,y1+y,z0+z,z1+z,*a,**k)
    def front(s,m,x0,x1,z0,z1,y,o=1): X,Y,Z=s.o; return s.P.front(m,x0+X,x1+X,z0+Z,z1+Z,y+Y,o)
def put(P,n,f,x,y,z=0): share.put(P,n,f,x,y,z)
def ushiro(P,x0,x1,y0,w,d,nb,floors,H,bal,r):
    """1軒の裏の壁ぜんぶ。y0 が壁、-d/2 が敷地の境"""
    g=y0+d/2; dep=g-KEEP; A=y0-.004; e=-d/2; R0,R1=-w/2,w/2
    # 地面。コンクリートの打ち継ぎ、境の溝と、鉄のふた
    no=getattr(P,"nokori",0); no>.02 and P.poly("側溝",[(R0,e-no,.0225),(R1,e-no,.0225),(R1,e,.0225),(R0,e,.0225)])
    if okiba()[P.ura["s"]][1]: k=random.Random(P.ura["s"]).randrange(9)*.0011+.010; P.poly("側溝",[(R0,e-no-.7,k),(R1,e-no-.7,k),(R1,e-no,k),(R0,e-no,k)])      # 敷地と敷地の間の、すき間の地面も同じコンクリート。両がわで重なるので、高さを少し変える
    P.poly("側溝",[(R0,e,.027),(R1,e,.027),(R1,y0,.032),(R0,y0,.032)]); P.poly("鉄_灰",[(R0,e,.0285),(R1,e,.0285),(R1,e+.13,.0285),(R0,e+.13,.0285)]); [P.box("鉄",u,u+.012,e,e+.125,.0286,.031) for u in[R0+.05+.06*i for i in range(int((R1-R0-.1)/.06))]]; [P.poly("道_継ぎ",[(u,e+.14,.0335),(u+v,e+.14,.0335),(u+v*.9,y0-.02,.036),(u+.1,y0-.02,.036)]) for u,v in[(r.uniform(R0+.3,R1-1.4),r.uniform(.45,1.0)) for _ in range(r.randint(0,1+int(w/14)))]]
    for _ in range(int((x1-x0)*1.6)): u=r.uniform(x0,x1); v=r.uniform(.08,.35); P.poly("苔",[(u+v,A-.001,.03),(u,A-.001,.03),(u+v*.3,A-.001,.03+r.uniform(.04,.22)),(u+v*.75,A-.001,.03+r.uniform(.03,.16))])      # 日の当たらない壁の根もと
    s=(x1-x0)/nb; low=2.95 if bal else 99
    # 2階から上: 階ごとの室外機と、下りてくる管。窓は x0+s*i+.4 〜 +1.25
    for i in range(nb):
        a=x0+s*i+1.42
        if a+.95>x0+s*(i+1): continue
        k=a+.90
        if not bal:
            top=0
            for f in range(1,floors):
                if r.random()<.72 and g>.5: z=.2+3.05*f+.42; put(P,"裏の室外機",shitsugai,a,A,z); put(P,"裏の室外機の腕",ude,a,A,z); top=max(top,z)
            top and kan(To(P,0,A),k+.0,r.choice((.35,2.5)),min(H-.3,top+.3))
        if r.random()<.55 and floors<12: kan(To(P,0,A),k+.13,.05,H-.05,"雨どい",.045)
    # 1階: 端から順に、裏口、窓、物
    x=x0+.18; n=0; ku=r.random()<.5; done=set()
    while x<x1-.5:
        L=x1-.12-x; q=r.random(); T=To(P,x,A)
        if bal: x_=x+.8; n=1                                                         # 外の廊下のある建物は、戸も窓も biru.corridor が作る
        elif (n==0 or n>=3) and L>1.35:
            uraguchi(T,r); r.random()<.5 and michi.DENKYU.append((*P.p(x+1.16,A-.25,1.95),14)); x+=1.42; n=1; continue
        n+=1
        if bal: pass
        elif q<.34 and L>1.05: koshi(T,r); x_=x+1.05
        elif q<.50 and L>1.2 and "m" not in done: c=min(4,int((L-.1)/.26)); meters(T,c); x_=x+.26*c+.12; done.add("m")
        elif q<.72 and L>.95: z=2.18; put(P,"裏の室外機",shitsugai,x,A,z); put(P,"裏の室外機の腕",ude,x,A,z); kan(To(P,0,A),x+.90,.3,z+.3); x_=x+1.02
        elif q<.86 and L>.6: kanki(T,r); x_=x+.6
        elif L>.75 and "d" not in done and floors<8 and g>.45: ura.duct(P,x,y0,min(g,.95),H,r); x_=x+.62; done.add("d")
        else: x_=x+.45
        # その下の足もと。奥行きに入る物だけ
        v=x+.02
        while v<x_-.28 and dep>.24:
            c=r.random(); W=x_-v
            if bal and (.15<(v-x0)%s<1.45 or (v+.5-x0)%s<1.45): v+=.15; continue           # 廊下の戸の前はあける
            if c<.30 and W>.46 and dep>.36: ura.crates(P,v,A-.39,r,5); v+=.48
            elif c<.42 and W>.55 and dep>.30: itto(To(P,v,A),r); v+=.56
            elif c<.54 and W>.5 and dep>.5: ura.bucket(P,v+.26,A-.29,r); v+=.56
            elif c<.64 and W>.9 and dep>.46 and "g" not in done: ura.gas(P,v+.24,A-.47,2); v+=.92; done.add("g")
            elif c<.72 and W>.78 and dep>.40 and "n" not in done: nagashi(To(P,v,A)); v+=.86; done.add("n")
            elif c<.79 and W>.95 and dep>.56 and "k" not in done: koori(To(P,v,A),r); v+=1.0; done.add("k")
            elif c<.88 and W>.36 and dep>.36: isu(To(P,v,A),r); v+=.4
            elif c<.95 and W>.7 and dep>.24: ura.boxes(P,v,A,r); v+=.8
            else: v+=.3
        x=x_
    # 壁をはう電線の束と、向かいの建物へ渡る線
    for z in() if bal else(2.62,2.68): bar(P,"電線",(x0+.05,A-.03,z),(x1-.05,A-.03,z),.011,4)
    for _ in range(max(1,int((x1-x0)/4))):
        u=r.uniform(x0+.5,x1-.5); z=r.uniform(3.4,min(max(3.6,H-.6),8.5)); q=[(u+r.uniform(-.4,.4)*t,y0-(g+2.4)*t,z-.35*4*t*(1-t)*.6) for t in[i/6 for i in range(7)]]; [bar(P,"電線",a,b,.009,4) for a,b in zip(q,q[1:])]; P.box("変圧器",u-.07,u+.07,A-.09,A,z-.09,z+.09,bottom=True)
