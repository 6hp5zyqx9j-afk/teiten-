"""【作りかけ。まだどこからも呼んでいない】残り: (1) 端から4m以内に別の道がある27か所を外す（今のままだと、大通りへ出る所をふさぐ） (2) 全体の点検。入れる時は michi.road の roji.okimono の次に ikidomari.oku(M,way)
   行き止まりの道。街に約600か所。先が線路、崖、林なら、白いガードパイプと赤い反射の板。先が家なら、子どもの遊び場
   （ろう石の輪、置いたままの自転車、鉢）。入口には「この先行き止まり」の青い札（赤い横棒の T の印。字は無い）"""
import math,random,functools,collections
import kit,city,share,roji
from michi import bar,drum,Way
R=lambda *a: random.Random("/".join(map(str,a)))
@functools.lru_cache(None)
def deg(): return collections.Counter(e for r in city.roads() for e in r.ends if e is not None)
def hashi(way):
    """行き止まりの端の番号 [0,1]"""
    return [i for i,e in enumerate(way.ends) if e is None or deg()[e]==1]
def saki(way,i):
    """端から先の敷地と、その使い道"""
    from doboku import inside
    q=way.L if i else 0; d=1 if i else -1; a=way.ang(q)
    for t in(.6,1.4,2.4):
        x,y=way.at(q); x+=math.cos(a)*d*t; y+=math.sin(a)*d*t
        for u in(-1,0,1):
            for v in(-1,0,1):
                for l in city.lots(int(x//250)+u,int(y//250)+v):
                    p=l["p"]
                    if len(p)>2 and min(c[0] for c in p)<=x<=max(c[0] for c in p) and min(c[1] for c in p)<=y<=max(c[1] for c in p) and inside(p,x,y): return l
    return None
def pipe(w):
    """白いガードパイプ。幅 w。道の側は -x"""
    def f(P):
        n=max(1,round(w/1.9)); Y=[-w/2+.12+(w-.24)*k/n for k in range(n+1)]
        for y in Y: drum(P,"看板_白",0,y,.03,.03,-.1,.86,8); drum(P,"側溝",0,y,.09,.09,-.02,.03,8)
        for z in(.36,.80): bar(P,"看板_白",(0,Y[0]-.1,z),(0,Y[-1]+.1,z),.024,8)
    return f
def hansha(P):
    """赤と白のしまの板。柱つき"""
    drum(P,"鉄_灰",.03,0,.022,.022,0,1.35,8); P.box("看板_白",-.012,.0,-.30,.30,.62,1.22,bottom=True)
    for k in range(4): z=.65+.145*k; P.poly("看板_赤",[(-.014,.28,z),(-.014,-.28,z+.0),(-.014,-.28,z+.075),(-.014,.28,z+.075)])
def fuda(P):
    """この先行き止まり。青い四角に、白い縦棒と、上に赤い横棒。-x から見る"""
    drum(P,"鉄_灰",.035,0,.028,.028,0,2.45,8); P.box("看板_白",-.010,.004,-.235,.235,1.86,2.40,bottom=True); P.box("看板_青",-.013,-.010,-.215,.215,1.88,2.38,bottom=True); P.box("看板_白",-.016,-.013,-.045,.045,1.94,2.20,bottom=True); P.box("看板_赤",-.016,-.013,-.135,.135,2.20,2.29,bottom=True)
def rouseki(k):
    """ろう石で描いた輪（けんけん）と、線路や花の落書き"""
    def f(P):
        r=random.Random(k); z=.0135; T=.013
        def sen(A,m="ろう石"):
            for (a,b),(c,d) in zip(A,A[1:]):
                n=math.hypot(c-a,d-b) or 1; u,v=(d-b)/n*T,-(c-a)/n*T; P.poly(m,[(a+u,b+v,z),(c+u,d+v,z),(c-u,d-v,z),(a-u,b-v,z)])
        def wa(x,y,q): t0=r.random()*6; sen([(x+q*(1+.05*math.sin(3*t+k))*math.cos(t),y+q*(1+.05*math.cos(2*t))*math.sin(t)) for t in[t0+math.tau*1.03*i/20 for i in range(21)]])
        x=0.
        for n in(1,1,2,1,2,1,1)[:r.randint(5,7)]:
            [wa(x+r.gauss(0,.02),y+r.gauss(0,.02),.18) for y in((0,) if n==1 else(-.21,.21))]; x+=.42
        if k%2: [sen([(.2+.18*i,.72),(.2+.18*i,.92)]) for i in range(9)]; sen([(.1,.76),(1.75,.75)]); sen([(.1,.88),(1.75,.89)])
        else: [wa(1.5+.13*math.cos(t),.85+.13*math.sin(t),.07) for t in[math.tau*i/5 for i in range(5)]]; wa(1.5,.85,.06); sen([(1.5,.66),(1.52,.45)])
    return f
def oku(M,way):
    if way.kind not in("道","奥") or way.walk>0 or way.L<9 or way.w>6.2: return
    H=hashi(way)
    for i in H:
        r=R("行き止まり",way.id,i); d=1 if i else -1; q=lambda t:(way.L-t if i else t); w=way.w; l=saki(way,i); ie_=l and l["use"] in("家","アパート","農家","マンション","店","ビル")
        E=lambda t,o:Way(M,way,q(t),o*d,d)                                   # x は先へ、y は左
        if not ie_: share.put(E(.22,0),f"ガードパイプ{round(w-.7,1)}",pipe(round(w-.7,1)),0,0); r.random()<.75 and share.put(E(.42,0),"反射の板",hansha,0,0)
        elif way.L>16:
            for s in(-1,1):                                                    # 奥のすみの物
                if r.random()<.55: k=r.choice(("路地の鉢","路地のプランター","路地の箱","路地のポリバケツ","路地の猫よけ","自転車")); (__import__("michi").bike(E(1.2,s*(w/2-.36)),0,0,0,r) if k=="自転車" else (lambda n:share.put(E(.8,s*(w/2-.2)),n,roji.MONO[n][0],0,0,.012,0 if s>0 else math.pi))(r.choice([m for m in roji.MONO if m.startswith(k)])))
            if w>=3.4 and r.random()<.34: k=r.randrange(4); share.put(E(6.5,r.uniform(-.4,.2)),f"ろう石{k}",rouseki(k),0,0,0,0)
        if len(H)==1 and way.L>26 and r.random()<.5:                           # 入口の札。入る人から見て左
            share.put(Way(M,way,way.L-q(0)+(2.2 if i else -2.2),d*(w/2-.10),d),"行き止まりの札",fuda,0,0)
