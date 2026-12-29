"""駅の西の地下道。大正の歩道の踏切が、列車がふえて開かなくなり、昭和38年に閉じられた。線路の北の家と台の住宅から、駅前へ来る人のために掘られた。
   入口は線路の南と北（chizu の施設「駅の地下道・南」「…・北」）。階段18cm×28cm、まん中に踊り場、横に自転車を押すための細い坂。通路は幅2.4m、高さ2.15m"""
import math,functools,city,kit
from city import R
W,CEIL,TOP,LAND=1.2,2.15,28.6,1.2                                            # 通路の半分のはば、天井の高さ、階段の上の端（線路のまん中から）、踊り場
@functools.lru_cache(None)
def axis():
    """線路のまん中の点と、南から北への向き"""
    a,b=city.place("駅の地下道・南"),city.place("駅の地下道・北"); l=math.dist(a,b); return ((a[0]+b[0])/2,(a[1]+b[1])/2),((b[0]-a[0])/l,(b[1]-a[1])/l)
@functools.lru_cache(None)
def floor():
    """通路の床の標高。レールの下に、砕石と床版で95cm"""
    c,_=axis(); r=city.rail(); return round(r.h(r.near(*c)[0])-.95-CEIL,3)
def side(l): return -1 if l["name"].endswith("南") else 1
def put(M,l):
    """入口の座標: 原点は線路のまん中、+y が道の側（外）、z は通路の床から"""
    c,u=axis(); s=side(l); return kit.Put(M,*c,math.atan2(-u[0]*s,u[1]*s),floor())
def steps(l):
    """[(外の端, 内の端, 高さ)] 上から下へ"""
    H=l["z"]-floor(); n=math.ceil(H/.18); k=H/n; y=TOP; out=[]
    for i in range(1,n): d=.28+(LAND if i==n//2 else 0); out.append((y,y-d,H-k*i)); y-=d
    return out,k,H,y
def hole(l):
    """敷地の地面にあける穴（街の座標の四角）"""
    y=steps(l)[3]; P=put(None,l); return [P.p(a,b,0)[:2] for a,b in((-W-.02,y-1.),(W+.02,y-1.),(W+.02,TOP),(-W-.02,TOP))]
def make(P0,l,w,d,r,L):
    import michi,omote; P=put(P0.M,l); S,k,H,e=steps(l); s=side(l); z0=0; m="壁_灰"; bar=michi.bar
    for a,b,z in S: P.poly("段石",[(-W,b,z),(W,b,z),(W,a+.02,z),(-W,a+.02,z)]); P.poly("蹴上",[(W,a,z),(-W,a,z),(-W,a,z+k),(W,a,z+k)]); P.poly("黄",[(-W+.45,a-.05,z+k+.003),(W-.05,a-.05,z+k+.003),(W-.05,a,z+k+.003),(-W+.45,a,z+k+.003)]) if L>=3 and a<TOP else 0
    P.poly("蹴上",[(W,e,0),(-W,e,0),(-W,e,k),(W,e,k)])
    Y=[(TOP,H)]+[(b,z) for a,b,z in S]; mid=[(a,b,z) for a,b,z in S if a-b>1]; A,B,zm=mid[0]                     # 自転車を押す坂
    for (y0,q0),(y1,q1) in(((TOP,H),(A-.28,zm)),((B,zm),(e-.28,0))): P.poly("歩道",[(-W+.02,y1,q1+.05),(-W+.38,y1,q1+.05),(-W+.38,y0,q0+.05),(-W+.02,y0,q0+.05)]); P.poly("歩道",[(-W+.38,y1,q1-.2),(-W+.38,y0,q0-.2),(-W+.38,y0,q0+.05),(-W+.38,y1,q1+.05)])
    hood=e-1.                                                               # ここから奥は天井
    for x,o in((-W,1),(W,-1)): P.side(m,hood,TOP,0,H+.02,x,o); P.side(m,0,hood,0,CEIL,x,o); P.side("青緑" if 0 else "看板_白",0,TOP-7,.95,1.0,x+.004*o,o); P.side("塀_白",0,hood,1.0,CEIL,x+.003*o,o)
    P.front(m,-W,W,CEIL,H+.02,hood,1); P.poly("壁_灰",[(-W,0,CEIL),(-W,hood,CEIL),(W,hood,CEIL),(W,0,CEIL)]); P.poly("歩道",[(-W,0,0),(W,0,0),(W,e,0),(-W,e,0)])
    [P.poly("側溝",[(x-.12,0,.004),(x+.12,0,.004),(x+.12,e,.004),(x-.12,e,.004)]) for x in(-W+.14,W-.14)]
    if L>=3:
        y=1.5
        while y<hood: P.box("灯具",-.09,.09,y-.62,y+.62,CEIL-.09,CEIL,bottom=True); P.poly("店の灯_夜通し",[(-.05,y+.58,CEIL-.095),(.05,y+.58,CEIL-.095),(.05,y-.58,CEIL-.095),(-.05,y-.58,CEIL-.095)]); y+=5.2
        for i in range(int(hood/3)): S_=R("地下道のしみ",s,i); x=S_.choice((-1,1)); q=S_.uniform(.5,hood-1); P.side("苔",q,q+S_.uniform(.03,.09),.05,S_.uniform(.8,2.1),x*(W-.006),-x)                                                # 水のしみた跡
    for x in(-W,W):                                                         # 地上の囲い。腰の高さの壁と、手すり
        P.box("塀_白",*sorted((x,x+.16*(1 if x>0 else -1))),hood-.16,TOP,H-.25,H+1.02); P.box("側溝",*sorted((x-.02*(1 if x>0 else -1),x+.19*(1 if x>0 else -1))),hood-.19,TOP+.02,H+1.02,H+1.08,bottom=True)
        t=.05*(1 if x<0 else -1)+x; bar(P,"手すり",(t,TOP,H+.85),(t,A-.28,zm+.85),.02,6); bar(P,"手すり",(t,A-.28,zm+.85),(t,B,zm+.85),.02,6); bar(P,"手すり",(t,B,zm+.85),(t,e,.85),.02,6)
    P.box("塀_白",-W,W,hood-.16,hood,H-.25,H+1.02); P.box("側溝",-W,W,hood-.19,hood+.02,H+1.02,H+1.08,bottom=True)
    zr=H+2.55; X=W+.08                                                      # 屋根。鉄の柱と、波の板
    for y in(hood+.05,(hood+TOP)/2,TOP-.1):
        for x in(-X,X): P.box("鉄_灰",x-.04,x+.04,y-.04,y+.04,H+1.05,zr)
        bar(P,"鉄_灰",(-X-.25,y,zr),(0,y,zr+.42),.03,4); bar(P,"鉄_灰",(X+.25,y,zr),(0,y,zr+.42),.03,4)
    for x in(-1,1): Q=[(x*(X+.35),hood-.3,zr),(x*(X+.35),TOP+.45,zr),(0,TOP+.45,zr+.46),(0,hood-.3,zr+.46)]; P.poly("鉄板_緑",Q); P.poly("鉄板_緑",Q[::-1])
    P.box("看板_青",-.95,.95,TOP+.38,TOP+.44,zr-.52,zr+.02,bottom=True)
    if L>=3: omote.text(P,"看板_白","地下道",omote.width("地下道",.27)/2,zr-.17,.27,TOP+.447); P.box("街灯",-.5,.5,TOP+.1,TOP+.2,zr-.02,zr+.05,bottom=True)
    for x in(-.62,.62): michi.drum(P,"黄",x,TOP+.9,.045,.045,H-.1,H+.85,8); P.box("看板_白",x-.047,x+.047,TOP+.853,TOP+.947,H+.62,H+.70)      # 車止め
    if L>=3:                                                                # 入口のわきに止めた自転車
        S_=R("地下道の自転車",s); [S_.random()<.8 and michi.bike(kit.Put(P0.M,*P.p(-X-1.5,hood+.8+i*.62,0)[:2],math.atan2(P.s,P.c),l["z"]),0,0,S_.uniform(-.08,.08),S_) for i in range(11)]
