"""町かどの物。ごみ置き場、町内の掲示板、消火器の箱、消火栓の標識、郵便ポスト、地蔵の祠、腰かけ。
   道に面した細長いすき間に、敷地の番号で決まった組み合わせで置く。どれも原点に立ち、+Y が道の側"""
import math,random
import michi,omote,share
def disc(P,m,R,x,y,z,o=1,n=20): P.poly(m,[(x+R*math.cos(math.tau*i/n),y,z+R*math.sin(math.tau*i/n)) for i in range(n)][::-o])
def gomi(P):
    """ごみ置き場。ブロックの囲いと、鉄のかご。ふたは上へ開く"""
    P.box("側溝",-1.25,1.25,-.5,.5,-.12,.05); P.box("塀_ブロック",-1.25,1.25,-.5,-.38,.05,1.05); P.box("塀_ブロック",-1.25,-1.13,-.38,.38,.05,.85); P.box("側溝",-1.27,1.27,-.52,-.36,1.05,1.09)
    x0,x1,y0,y1,z0,z1=-1.0,.75,-.32,.34,.1,.92; m="鉄_灰"
    for x in(x0,x1): [michi.bar(P,m,(x,y,z0-.05),(x,y,z1-(.06 if y>0 else 0)),.018,5) for y in(y0,y1)]
    for z,k in((z0+.03,0),(z1,1)): f=.06*k; [michi.bar(P,m,a,b,.014,4) for a,b in(((x0,y0,z),(x1,y0,z)),((x0,y1,z-f),(x1,y1,z-f)),((x0,y0,z),(x0,y1,z-f)),((x1,y0,z),(x1,y1,z-f)))]
    n=16; [michi.bar(P,m,(x0+(x1-x0)*i/n,y1,z0+.03),(x0+(x1-x0)*i/n,y1,z1-.06),.005,3) for i in range(1,n)]; [michi.bar(P,m,(x0+(x1-x0)*i/n,y0,z1),(x0+(x1-x0)*i/n,y1,z1-.06),.005,3) for i in range(1,n)]
    [michi.bar(P,m,(x,y0+(y1-y0)*i/6,z0+.03),(x,y0+(y1-y0)*i/6,z1-.03),.005,3) for x in(x0,x1) for i in range(1,6)]; P.box("鉄",-.22,-.02,y1,y1+.03,z1-.13,z1-.09,bottom=True)
    michi.bar(P,"木",(1.0,-.3,.05),(1.02,-.36,1.35),.013,5); P.box("箱_黄",.93,1.07,-.36,-.28,.05,.24)                          # 立てかけた箒
    P.box("看板_白",-.55,.55,-.40,-.375,1.18,1.88,bottom=True); [P.box("鉄_灰",x-.02,x+.02,-.44,-.40,.9,1.88) for x in(-.4,.4)]; omote.text(P,"看板_青","ゴミ",omote.width("ゴミ",.24)/2,1.84,.24,-.372,bold=.14)
    for i,c in enumerate(("看板_赤","看板_緑","看板_青")): P.front(c,-.46,-.30,1.45-.09*i,1.51-.09*i,-.372); P.front("鉄",-.24,.12+.1*(i%2),1.47-.09*i,1.49-.09*i,-.372)
def board(P,r):
    [P.box("鉄_灰",x-.03,x+.03,-.03,.03,-.1,1.95) for x in(-.75,.75)]; P.box("壁_薄緑",-.8,.8,-.04,.03,.95,1.9,bottom=True); P.box("屋根_灰",-.9,.9,-.16,.2,1.95,2.0,bottom=True)
    for i in range(5): u=-.68+.28*i; h=r.uniform(.28,.42); P.front(r.choice(("看板_白","看板_白","布_黄","布_桃","布_青")),u,u+.24,1.75-h,1.78,.034); [P.front("鉄",u+.03,u+.03+r.uniform(.08,.17),1.70-.05*k,1.713-.05*k,.036) for k in range(4)]
def shoukaki(P):
    P.box("側溝",-.2,.2,-.2,.2,-.1,.04); [P.box("鉄_灰",x-.018,x+.018,-.02,.02,.04,.55) for x in(-.1,.1)]; P.box("看板_赤",-.15,.15,-.12,.12,.5,1.18,bottom=True); P.box("看板_赤",-.165,.165,-.135,.14,1.18,1.205,bottom=True)
    omote.text(P,"看板_白","消火器",omote.width("消火器",.075)/2,1.10,.075,.123,bold=.12); P.front("硝子",-.08,.08,.62,.92,.123); P.box("鉄",.10,.125,.12,.135,.78,.88,bottom=True)
def shoukasen(P):
    michi.drum(P,"鉄_灰",0,0,.032,.032,-.2,2.95,8)
    disc(P,"鉄_灰",.29,0,.036,2.62,-1); disc(P,"看板_白",.29,0,.040,2.62); disc(P,"看板_赤",.265,0,.044,2.62); omote.text(P,"看板_白","消火栓",omote.width("消火栓",.135)/2,2.6875,.135,.047,bold=.13)
    P.box("看板_赤",-.2,.2,.034,.054,1.35,2.25,bottom=True); P.front("看板_白",-.16,.16,1.9,2.2,.057); [P.front("看板_赤",-.1,.1-.05*i,2.10-.08*i,2.13-.08*i,.060) for i in range(3)]
def post(P):
    """角ばった郵便ポスト"""
    P.box("側溝",-.24,.24,-.2,.2,-.1,.05); P.box("鉄_灰",-.09,.09,-.07,.07,.05,.62); P.box("看板_赤",-.23,.23,-.19,.19,.6,1.36,bottom=True); P.box("看板_赤",-.215,.215,-.175,.175,1.36,1.39); P.box("看板_赤",-.25,.25,.0,.23,1.26,1.30,bottom=True)
    P.box("看板_赤",-.18,.18,.19,.215,1.13,1.27,bottom=True); P.front("鉄",-.15,.15,1.17,1.20,.217); P.front("看板_白",-.15,.15,.86,1.05,.193); [P.front("鉄",-.12,.12-.05*(i%2),1.00-.045*i,1.012-.045*i,.195) for i in range(3)]; P.box("鉄",.10,.13,.19,.20,.72,.80,bottom=True)
def hokora(P):
    """地蔵の祠。石の台と、小さな切妻の屋根、赤いよだれかけ"""
    P.box("側溝",-.75,.75,-.5,.5,-.12,.16); P.box("基礎",-.55,.55,-.42,.36,.16,.42); P.box("木",-.5,.5,-.4,-.36,.42,1.55); [P.box("木",*sorted((x,x+.04*o)),-.4,.22,.42,1.55) for x,o in((-.5,1),(.5,-1))]; [P.box("木",x-.03,x+.03,.18,.24,.42,1.55) for x in(-.47,.47)]; P.box("木",-.5,.5,.18,.24,1.42,1.55,bottom=True)
    for o in(1,-1):                                                         # 屋根
        A=[(0,1.95),(.72*o,1.50)]; T=[(0,-.55,1.95),(.72*o,-.55,1.50),(.72*o,.45,1.50),(0,.45,1.95)]; P.poly("屋根_黒",T[::o]); P.poly("木",[(x,y,z-.05) for x,y,z in T][::-o]); P.poly("木",[(0,.45,1.95),(.72*o,.45,1.50),(.72*o,.45,1.45),(0,.45,1.90)][::-o]); P.poly("木",[(0,-.55,1.95),(.72*o,-.55,1.50),(.72*o,-.55,1.45),(0,-.55,1.90)][::o]); P.poly("木",[(.72*o,-.55,1.50),(.72*o,-.55,1.45),(.72*o,.45,1.45),(.72*o,.45,1.50)][::o])
    for y,o in((.23,1),(-.4,-1)): P.poly("木",[(-.5,y,1.55),(.5,y,1.55),(0,y,1.88)][::-o])
    P.box("屋根_黒",-.06,.06,-.57,.47,1.93,2.0,bottom=True)
    for x,k in((0,1),(-.27,.72),(.27,.72)):                                    # 地蔵が3体
        michi.drum(P,"側溝",x,-.12,.13*k,.09*k,.42,.42+.42*k,12); [michi.drum(P,"側溝",x,-.12,.082*k*math.sin(math.pi*(i+.5)/6),.082*k*math.sin(math.pi*(i+1.5)/6) if i<5 else .01,.42+k*(.50-.09*math.cos(math.pi*(i+.5)/6)),.42+k*(.50-.09*math.cos(math.pi*min(1,(i+1.5)/6))),12) for i in range(6)]
        michi.drum(P,"看板_赤",x,-.12,.128*k,.098*k,.42+.27*k,.42+.40*k,12,False)
    for x in(-.36,.36): michi.drum(P,"車_銀",x,.12,.025,.03,.42,.56,8); [michi.leafy and P.poly(m,[(x+u-.03,.12,.60+v),(x+u+.03,.12,.60+v),(x+u,.12,.70+v)]) for u,v,m in((-.03,0,"葉"),(.03,.02,"布_黄"),(0,.05,"布_桃"),(0,-.04,"葉_明"))]
def seat(P):
    [P.box("側溝",x-.06,x+.06,-.2,.2,-.05,.4) for x in(-.65,.65)]; [P.box("木",-.85,.85,y-.065,y+.065,.4,.445,bottom=True) for y in(-.15,0,.15)]
THING=(("ごみ置き場",gomi,2.7,3.0),("消火器の箱",shoukaki,.6,1.6),("消火栓の標識",shoukasen,.6,1.4),("地蔵の祠",hokora,1.7,1.0),("腰かけ",seat,1.9,1.0),("掲示板",None,1.9,.6))
def hana(c):
    """花の株。葉のかたまりから、短い茎の先に花がのぞく"""
    def f(P):
        r=random.Random("花/"+c); michi.bush(P,0,0,-.05,.125,r,30)
        for i in range(13):
            a=i*2.4; k=.15*((i+.5)/13)**.5; x,y,z=k*math.cos(a),k*math.sin(a),.225-k*.3+r.uniform(-.01,.03); t=r.uniform(.034,.046); n=5; e=r.uniform(-.4,.4)
            for g in range(n): b=e+math.tau*g/n; q=lambda u,v,h: (x+u*math.cos(b+v),y+u*math.sin(b+v),z+h); P.poly(c,[q(.004,0,0),q(t*.8,-.55,.012),q(t*1.1,0,.008),q(t*.8,.55,.012)])
            P.poly("看板_黄",[(x+.011*math.cos(math.tau*g/6),y+.011*math.sin(math.tau*g/6),z+.009) for g in range(6)])
    return f
HANA=("布_桃","布_黄","看板_白","看板_赤","布_青")
def kadan(P,w,d,r):
    """ブロックで囲った花だん。色ごとに列で植える"""
    P.box("畑土",-w/2+.1,w/2-.1,-d/2+.1,d/2-.1,0,.13); n=max(2,round(w/.4)); m=max(2,round(d/.4)); C=r.sample(HANA,min(len(HANA),m))
    for s in(-1,1): [P.box("塀_ブロック",-w/2+w*i/n+.006,-w/2+w*(i+1)/n-.006,s*d/2-.05,s*d/2+.05,0,.19) for i in range(n)]; [P.box("塀_ブロック",s*(w/2-.05)-.05,s*(w/2-.05)+.05,-d/2+.05+(d-.1)*i/m+.006,-d/2+.05+(d-.1)*(i+1)/m-.006,0,.19) for i in range(m)]
    k=int((w-.35)/.27); q=int((d-.3)/.3)
    for j in range(q):
        for i in range(k):
            if r.random()<.93: c=C[j%len(C)]; share.put(P,"花/"+c,hana(c),-w/2+.2+(w-.4)*(i+.5)/k+r.gauss(0,.015),-d/2+.2+(d-.4)*(j+.5)/q+r.gauss(0,.015),.13,r.uniform(0,6.28),r.uniform(.8,1.1))
def tana(P):
    """鉢だな。木の三段に、近所の人の鉢が並ぶ"""
    r=random.Random("鉢だな")
    for j,(y,z) in enumerate(((.24,.28),(0,.52),(-.24,.76))): [P.box("木",-.9,.9,y+o-.05,y+o+.05,z-.025,z,bottom=True) for o in(-.06,.06)]; [P.box("木",x-.025,x+.025,y-.09,y+.09,0,z-.025) for x in(-.8,0,.8)]; michi.pots(shift(P,0,0,z),-.78,.8,y,r)
def shift(P,x,y,z): return __import__("types").SimpleNamespace(poly=lambda m,q,*k:P.poly(m,[(a+x,b+y,c+z) for a,b,c in q],*k),box=lambda m,a,b,c,d,e,f,*k,**kw:P.box(m,a+x,b+x,c+y,d+y,e+z,f+z,*k,**kw))
def dougu(P):
    """庭仕事の道具。雨水をためるドラム缶、じょうろ、積んだ鉢、支柱の束"""
    michi.drum(P,"看板_青",0,0,.285,.285,0,.86,16); [michi.drum(P,"看板_青",0,0,.292,.292,z,z+.02,16,False) for z in(.28,.57)]; michi.drum(P,"池",0,0,.27,.27,.8,.84,16)
    michi.drum(P,"看板_緑",.55,.1,.09,.08,0,.2,12); michi.bar(P,"看板_緑",(.62,.1,.05),(.86,.1,.26),.012,6); michi.drum(P,"看板_緑",.87,.1,.02,.045,.25,.275,8); [michi.bar(P,"看板_緑",a,b,.008,5) for a,b in zip(((.48,.1,.19),(.44,.1,.29),(.56,.1,.31)),((.44,.1,.29),(.56,.1,.31),(.62,.1,.2)))]
    [michi.drum(P,"素焼き",.52,-.24,.075,.105,.035*k,.035*k+.15,12) for k in range(4)]; [michi.bar(P,"看板_緑",(-.42+.03*k,-.12,.02),(-.40+.035*k,-.30,1.5+.03*k),.008,5) for k in range(6)]
def oku(P,l,w,d,r):
    """すき間の、町かどの物より奥。花だん、小さな菜園、鉢だな"""
    a,b,c,e=-w/2+.45,w/2-.45,-d/2+.45,d/2-(1.5 if w>=6 else .5); W,D=min(b-a,9),min(e-c,6)
    if W<1.8 or D<1.1: return False
    k=r.choice(("花","花","菜") if D>=2.6 or W>=4 else ("花",)); x=(a+b)/2+r.uniform(-.5,.5)*(b-a-W); y=e-D/2
    if k=="花": q=min(W-1.0 if W>3.6 else W,5.5); kadan(shisetsu_at(P,x-W/2+q/2,y),q,min(D,2.2 if W<3.6 else 1.5),r); W>3.6 and share.put(P,"庭の道具",dougu,x+W/2-.45,y)
    else:
        import kusa; Q=shisetsu_at(P,x,y,0 if D>W else math.pi/2); u,v=min(W,D),max(W,D); n=max(1,min(3,int(u/1.0))); P.box("畑土",x-W/2,x+W/2,y-D/2,y+D/2,-.02,.022)
        for i in range(n): g=-u/2+u*(i+.5)/n; kusa.ridge(Q,g,-v/2+.15,v/2-1.1,r); kusa.row(Q,g,-v/2+.15,v/2-1.1,r,r.choice((0,1,2,3)))
        z=Q.p(0,v/2-.5,0); share.put(Q,"庭の道具",dougu,0,v/2-.5)
    return True
def shisetsu_at(P,x,y,a=0): import shisetsu; return shisetsu.at(P,x,y,a)
def kado(P,l,w,d,L):
    """道に面したすき間へ、2つ3つ"""
    if L>=3 and min(w,d)>=2.4 and w*d>=16 and l["s"]!="-660.183": oku(P,l,w,d,random.Random("すき間の奥/"+l["s"]))
    import tsuji
    if l["s"] in tsuji.old(): tsuji.michishirube(P,l,w,d,L); return
    if L<3 or w<6 or d<2.2: return
    r=random.Random("町かど/"+l["s"]); n=1 if w<9 else 2 if w<18 else 3; bag=list(THING); x=-w/2+.6; room=(w-1.2)/n
    for i in range(n):
        T=[t for t in bag if t[2]<=room]; t=r.choices(T,[q[3] for q in T])[0]; bag.remove(t); u=x+room*i+t[2]/2+r.random()*max(0,room-t[2]); y=d/2-(.62 if t[0] in("ごみ置き場","地蔵の祠") else .45)
        if t[1]: share.put(P,t[0],t[1],u,y)
        else: import shisetsu; board(shisetsu.at(P,u,y),r)
