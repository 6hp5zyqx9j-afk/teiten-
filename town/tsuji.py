"""「ここにありそう」と思う所の、小さな物。古い道の辻の道しるべと庚申塔、ふたをした水路の道（ふたの継ぎ目、車止め、橋の親柱）、
   飛び出し注意の板、電柱のわきのごみの網、駅の自転車置き場。どれも、そこにある理由から場所を決める"""
import math,functools,city,kit
from city import R
OLD=("江戸","中世","明治")
@functools.lru_cache(None)
def old():
    """古い道どうしの辻と、そこへいちばん近い、道に面した「すき間」の敷地"""
    r=city.roads(); S=[l for l in city.chizu()["敷地"] if l["use"]=="すき間" and "r" in l and l["r"][3]>=2.5]; out={}
    for n in city.chizu()["交差点"]:
        k={r[e].name for e,_ in n["e"] if r[e].era in OLD and r[e].name}
        if len(k)>1: l=min(S,key=lambda l:math.dist(l["r"][:2],n["c"])); math.dist(l["r"][:2],n["c"])<62 and out.setdefault(l["s"],n)
    return out
def michishirube(P,l,w,d,L):
    """道しるべの石と、庚申塔。前に花と湯のみ"""
    from michi import drum
    r=R("辻",l["s"]); x=-w/2+min(1.4,w/2); y=d/2-.75; m="墓石"; P.box("側溝",x-.8,x+.8,y-.42,y+.42,0,.16); h=r.uniform(.85,1.1); a=.2
    P.box(m,x-.55-a*.55,x-.55+a*.55,y-.11,y+.11,.16,.16+h); P.poly(m,[(x-.55-a*.55,y-.11,.16+h),(x-.55+a*.55,y-.11,.16+h),(x-.55,y,.25+h)]); P.poly(m,[(x-.55+a*.55,y+.11,.16+h),(x-.55-a*.55,y+.11,.16+h),(x-.55,y,.25+h)]); [P.poly(m,[(x-.55+s*a*.55,y-.11,.16+h),(x-.55+s*a*.55,y+.11,.16+h),(x-.55,y,.25+h)][::s]) for s in(1,-1)]
    if L<3: return
    [P.box("鉄",x-.55-.035,x-.55+.035,y+.112,y+.113,.16+h*q,.16+h*q+.09) for q in(.25,.42,.59,.76)]                                       # 彫った字のかげ
    H=1.05; b=.29; Q=[(-b,0),(b,0),(b*1.05,H*.72),(b*.62,H*.95),(0,H),(-b*.62,H*.95),(-b*1.05,H*.72)]; P.poly(m,[(x+.28+u,y+.13,.16+v) for u,v in Q][::-1]); P.poly(m,[(x+.28+u,y-.12,.16+v) for u,v in Q]); [P.poly(m,[(x+.28+p[0],y-.12,.16+p[1]),(x+.28+p[0],y+.13,.16+p[1]),(x+.28+q[0],y+.13,.16+q[1]),(x+.28+q[0],y-.12,.16+q[1])][::-1]) for p,q in zip(Q,Q[1:]+Q[:1])]
    P.box("石垣",x+.17,x+.39,y+.13,y+.16,.40,.86); drum(P,"石垣",x+.28,y+.155,.075,.07,.86,.99,8); [P.box("石垣",x+.28+s*.13-.03,x+.28+s*.13+.03,y+.13,y+.15,.55,.80) for s in(-1,1)]       # 浮き彫り
    [drum(P,"壁_白",x+.28+s*.33,y+.3,.04,.045,.16,.30,8) for s in(-1,1)]; drum(P,"壁_白",x+.28,y+.32,.035,.04,.16,.23,8); import kusa
    for s in(-1,1): kusa.put(P,"葉物",x+.28+s*.33,y+.3,r,.24,.42)
def futa(M,w,L):
    """ふたをした水路の道。まん中にコンクリートのふたが並び、両はしに車止め。広い道に出る所に、低い橋の親柱"""
    from michi import band,drum,Way
    h=min(.8,w.w/2-.35); band(M,"歩道",w,0,w.L,-h,h,.013); r=R("ふた",w.no); q=r.uniform(.1,.5)
    if L>=3:
        while q<w.L: band(M,"鉄",w,q,q+.028,-h,h,.0146); q+=.6
    for i in(0,1):
        if w.ends[i] is None: continue
        n=city.chizu()["交差点"][w.ends[i]]; O=[city.roads()[e] for e,_ in n["e"] if e!=w.no]; big=max((o.w for o in O if not o.name.endswith("ふた道")),default=0)
        if not big: continue
        t=.9 if i==0 else w.L-.9; d=1 if i==0 else -1
        for o in(-w.w*.25,w.w*.25): P=Way(M,w,t,o,d); drum(P,"看板_白",0,0,.057,.057,0,.78,10); L>=3 and [drum(P,"看板_赤",0,0,.0585,.0585,z,z+.09,10,False) for z in(.42,.62)]
        if big>=4:
            for o in(-1,1): P=Way(M,w,t-d*.75,o*(w.w/2+.02),d); P.box("石垣",-.14,.14,-.14,.14,-.1,.62); P.box("石垣",-.17,.17,-.17,.17,.62,.70,bottom=True); P.box("石垣",.14,1.35,-.08,.08,-.1,.44)
def hikikomi(M,w,L):
    """引き込み線のあとの道。舗装に埋まったままのレールと、両わきの砕石と草、線路の柵だった古い枕木"""
    from michi import band,Way; import kusa
    for o in(-.53,.53): band(M,"レール",w,0,w.L,o-.032,o+.032,.014); band(M,"鉄",w,0,w.L,o+.035*(1 if o<0 else -1),o+.085*(1 if o<0 else -1),.0135)
    for s in(-1,1): band(M,"砕石",w,0,w.L,s*(w.w/2-.45),s*w.w/2,.011)
    if L<3: return
    r=R("引き込み線",w.no); q=1.
    while q<w.L-1:
        for s in(-1,1): r.random()<.55 and kusa.tuft(Way(M,w,q,s*(w.w/2-r.uniform(.05,.4))),0,0,r,r.choice((.7,1,1.4)))
        q+=r.uniform(.5,1.1)
    for q in range(3,int(w.L)-2,4): P=Way(M,w,q,w.w/2-.14); h=r.uniform(.55,.8); P.box("枕木",-.1,.1,-.08,.08,-.1,h)
def tobidashi(P,r):
    """飛び出し注意の、手作りの板。町内会が立てた、走る子の形"""
    from michi import bar
    y=.0; c=r.choice(("看板_赤","看板_黄","看板_青")); f=lambda m,Q,k:(P.poly(m,[(u,y+k,v) for u,v in Q]),P.poly(m,[(u,y-k,v) for u,v in Q][::-1])); C=lambda x,z,a,n=10:[(x+a*math.cos(-6.2832*i/n),z+a*math.sin(-6.2832*i/n)) for i in range(n)]
    P.box("側溝",-.22,.22,-.15,.15,0,.1); bar(P,"木",(0,0,.05),(0,0,.62),.02,4); f("足場板" if False else "布_紺",[(.02,.46),(.16,.20),(.24,.24),(.12,.50)],.012); f("布_紺",[(-.12,.50),(-.27,.31),(-.22,.25),(-.02,.46)],.013); f(c,[(-.13,.44),(-.11,.74),(.12,.76),(.14,.46)],.014); f("段ボール",[(.10,.74),(.28,.62),(.31,.67),(.13,.79)],.015); f("段ボール",[(-.10,.72),(-.27,.80),(-.29,.75),(-.12,.66)],.015); f("段ボール",C(.03,.90,.135),.016); f(c,[(-.10,.93),(-.07,1.03),(.06,1.05),(.15,.96),(.24,.94)],.018)
def gomiami(P,r):
    """電柱のわきに畳んだ、からすよけの網と、曜日の板"""
    import share
    def make(Q):
        S=R("網"); n=9; Z=[[.05+.13*math.sin(i*1.1)*math.sin(j*1.3)+.10*S.random()*(0<i<n-1 and 0<j<4) for j in range(5)] for i in range(n)]; f=lambda i,j:(-.55+1.1*i/(n-1)+.05*math.sin(j*2),-.22+.44*j/4+.05*math.sin(i*1.7),max(.01,Z[i][j]))
        for i in range(n-1):
            for j in range(4): Q.poly("看板_青" if (i+j)%5 else "看板_緑",[f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1)])
    share.put(P,"ごみの網",make,0,0,0,r.choice((0,3.14)))
def churin(M,L):
    """駅の自転車置き場。地下道の南の入口の横、線路と店の裏にはさまれた、使い道の無かった土地"""
    import chikado,michi; l=next((l for l in city.chizu()["敷地"] if l.get("name")=="駅の地下道・南"),None)
    if not l: return
    P0=chikado.put(M,l); x0,x1,y0,y1=13.5,29.5,17.,27.; z=l["z"]; P=kit.Put(M,*P0.p(0,0,0)[:2],math.atan2(P0.s,P0.c),z); r=R("自転車置き場"); P.box("道_古い",x0-1.5,x1+1,y0-.6,y1+.6,-.5,.02); bar=michi.bar
    for y in(y0+1.9,y1-1.9):
        for s in(-1,1):
            n=5
            for i in range(n): x=x0+(x1-x0)*i/(n-1); bar(P,"鉄_灰",(x,y,0),(x,y,2.35),.04,6); bar(P,"鉄_灰",(x,y,2.35),(x,y+s*1.75,2.62),.03,4)
        for s in(-1,1): Q=[(x0-.3,y,2.38),(x1+.3,y,2.38),(x1+.3,y+s*1.9,2.66),(x0-.3,y+s*1.9,2.66)]; P.poly("鉄板_灰",Q); P.poly("鉄板_灰",Q[::-1])
        bar(P,"鉄_灰",(x0,y,.35),(x1,y,.35),.02,4)
        if L>=3:
            for s in(-1,1):
                u=x0+.4
                while u<x1-.3: r.random()<.68 and michi.bike(P,u,y+s*.95,1.57+r.uniform(-.09,.09)+(0 if s>0 else 3.14),r); u+=.55
    if L>=3: import omote; P.box("看板_青",x0-1.2,x0-1.14,y1-1.6,y1-.2,1.3,2.0); [bar(P,"鉄_灰",(x0-1.17,q,0),(x0-1.17,q,2.),.025,5) for q in(y1-1.55,y1-.25)]
def build(M,tx,ty,L):
    if L<2: return
    from michi import Way
    for w in city.items(tx,ty,"道"):
        if w.name.endswith("ふた道"): futa(M,w,L)
        if w.name=="引き込み線の道": hikikomi(M,w,L)
        if L<3 or w.kind!="道" or w.walk or not 4<=w.w<=6.5 or w.L<18: continue
        r=R("飛び出し",w.no)
        for i in(0,1):
            if w.ends[i] is not None and r.random()<.045: s=r.choice((-1,1)); tobidashi(Way(M,w,2.6 if i==0 else w.L-2.6,s*(w.w/2-.16),1 if i==0 else -1),r) if False else tobidashi(kit.Put(M,*w.at(2.6 if i==0 else w.L-2.6,s*(w.w/2-.2)),w.ang(0 if i==0 else w.L)+(-1.571 if i==0 else 1.571),w.h(2.6 if i==0 else w.L-2.6)),r)
    if L>=3:
        for p,_,_ in city.items(tx,ty,"電柱"):
            r=R("ごみの網",p[0],p[1])
            if p[5]<6.6 and r.random()<.12: s=1 if p[4]>0 else -1; gomiami(kit.Put(M,*kit.Put(None,p[0],p[1],p[3],0).p(.95,s*.02,0)[:2],p[3],p[2]+.01),r)
    c=city.place("駅の地下道・南"); city.key(*c)==(tx,ty) and churin(M,L)
