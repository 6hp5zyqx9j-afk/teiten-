"""線路わきの信号と標識、ホームの小物。単線で、駅だけ2本に分かれてすれ違うので、駅の両がわに、入る前の場内信号と、出る所の出発信号が要る。
   左がわ通行: +x へ行く電車は左（y=+）の線。信号は進む向きの左に立ち、来る電車のほうを向く。
   勾配標（坂の強さが変わる所の低い柱）、汽笛を鳴らす印（踏切とトンネルの手前）。座標は senro.On と同じ"""
import math,random,functools
import city,kit,michi,omote,senro,share,kasen
from michi import bar,drum
from senro import On,Flip
from ekimae import _hiru
omote.K.setdefault("ジ",omote.K["シ"]+omote.T); omote.K.setdefault("L",(((.2,.97),(.2,.04),(.82,.04)),))
R=lambda *a: random.Random("/".join(map(str,a)))
class Mae:
    """線路に立つ物の、来る電車に見せる面。d は電車の進む向き。x は見る人の左、y は手前"""
    def __init__(s,P,d,y=0.,z=0.): s.P,s.d,s.y,s.z=P,d,y,z
    def poly(s,m,A): s.P.poly(m,[(-s.d*y,s.y+s.d*x,s.z+z) for x,y,z in A])
    def front(s,m,x0,x1,z0,z1,y): s.poly(m,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)][::-1])
def en(T,m,r,y,z=0.,x=0.,n=18): T.poly(m,[(x+r*math.cos(math.tau*i/n),y,z+r*math.sin(math.tau*i/n)) for i in range(n)][::-1])
def shingo(M,q,y,d,ao,L,h=4.6,n=2):
    """色の灯の信号。黒い長丸の板に、上から青、赤。ao は青がついているか"""
    P=On(M,q,y); drum(P,"鉄_灰",0,0,.075,.06,-1.0,h+.75,8); P.box("側溝",-.25,.25,-.25,.25,-1.0,.15); T=Mae(P,d,0,h); w,k=.29,.36
    A=[(w*math.cos(math.pi*i/10),k+w*math.sin(math.pi*i/10)) for i in range(11)]+[(-w*math.cos(math.pi*i/10),-k-w*math.sin(math.pi*i/10)) for i in range(11)]
    T.poly("鉄",[(x,.10,z) for x,z in A][::-1]); T.poly("鉄",[(x,.085,z) for x,z in A])
    for z,m,on in((.2,"信号_青",ao),(-.2,"信号_赤",not ao)):
        en(T,m if on else "車_窓",.105,.115,z); C=[(.13*math.cos(math.pi*i/8),.13*math.sin(math.pi*i/8)) for i in range(9)]; [(T.poly("鉄",[(a,.10,z+b),(c,.10,z+e),(c,.36,z+e),(a,.36,z+b)]),T.poly("鉄",[(a,.10,z+b),(c,.10,z+e),(c,.36,z+e),(a,.36,z+b)][::-1])) for (a,b),(c,e) in zip(C,C[1:])]
    P.box("変圧器",*sorted((d*.06,d*.34)),-.2,.2,h-.55,h+.55,bottom=True)
    if L>=3:
        for z in[.4+.3*i for i in range(int((h-1)/.3))]: bar(P,"鉄_灰",(d*.12,-.16,z),(d*.12,.16,z),.012,4)
        [bar(P,"鉄_灰",(d*.12,o,.3),(d*.12,o,h-.7),.014,4) for o in(-.17,.17)]; P.box("変圧器",*sorted((d*.3,d*.75)),-.22,.22,-.2,.95)
def koubai(M,q,L):
    """勾配標。柱の両がわに腕木。数字は、千分のいくつ（‰）"""
    W=city.rail(); g=lambda a,b:(W.h(b)-W.h(a))/(b-a)*1000; P=On(M,q,3.05); P.box("看板_白",-.05,.05,-.05,.05,-.3,1.15)
    for d in(1,-1):                                                          # 進む先の坂
        v=g(q,min(W.L,q+60)) if d>0 else -g(max(0,q-60),q); t=.13 if v>.4 else -.13 if v<-.4 else 0; T=Mae(P,d); T.poly("看板_白",[(.05,.056,1.0),(.05,.056,.84),(-.42,.056,.84+t),(-.42,.056,1.0+t)]); T.poly("看板_白",[(.05,.05,1.0),(.05,.05,.84),(-.42,.05,.84+t),(-.42,.05,1.0+t)][::-1]); k="%d"%round(abs(v)) if t else "L"; omote.text(T,"鉄",k,-.17,1.0+t*.55-.025,.115,.06,w=.62,gap=.2,bold=.13)
def fue(M,q,d):
    """汽笛を鳴らす印。白い角の板に、黒いばつ"""
    P=On(M,q,d*3.0); drum(P,"看板_白",0,0,.03,.03,-.3,2.1,6); T=Mae(P,d,0,1.85); T.front("看板_白",-.24,.24,-.24,.24,.04); T.poly("変圧器",[(-.24,.032,-.24),(.24,.032,-.24),(.24,.032,.24),(-.24,.032,.24)]); [T.poly("鉄",[(-.19*s-.03,.042,-.19),(-.19*s+.03,.042,-.19),(.19*s+.03,.042,.19),(.19*s-.03,.042,.19)][::-1]) for s in(1,-1)]
@functools.lru_cache(None)
def okiba():
    """置く物の表: (道のり, 種類, 横, 向き)"""
    W=city.rail(); s=senro.eki(); b=senro.LOOP[1]; S=[q for q,_ in kasen.ten()]; T=senro.tunnel(); K=[(q-w-2.5,q+w+2.5) for q,t,r,w,k in senro.kiri()]+senro.spans()+[(T[0]-4,T[1]+4)]+[(q-1.5,q+1.5) for q in S]
    def aki(q):
        for o in(0,2,-2,4,-4,7,-7,11,-11,16,-16):
            if 5<q+o<W.L-5 and not any(a<q+o<c for a,c in K): return q+o
    O=[(s+61,"出発",1,1),(s-61,"出発",-1,-1)]
    for q,d in((s-b-44,1),(s+b+44,-1)): p=aki(q); p and O.append((p,"場内",1 if d>0 else -1,d))
    for q,t,r,w,k in senro.kiri():
        if t=="踏切": [O.append((p,"笛",0,d)) for d in(1,-1) for p in[aki(q-d*95)] if p and abs(p-s)>150]
    for i,d in((0,1),(1,-1)): p=aki(T[i]-d*90); p and O.append((p,"笛",0,d))
    g=lambda q:(W.h(q+60)-W.h(q))/60*1000; last=None; q=70.
    while q<W.L-140:
        v=round((W.h(q+60)-W.h(q))/60*1000/2.5)*2.5
        if last is not None and abs(v-last)>=2.5 and abs(q-s)>140: p=aki(q); p and O.append((p,"勾配",0,1)); last=v; q+=120; continue
        last=v if last is None else last; q+=20
    return sorted(O)
def gomi(Q):
    """ホームのごみ箱。3つならび"""
    for i,m in enumerate(("看板_青","看板_緑","看板_赤")):
        x=.52-.52*i; Q.box("車_銀",x-.23,x+.23,-.2,.2,.08,.86); Q.box("変圧器",x-.245,x+.245,-.215,.215,.86,.90,bottom=True); Q.front(m,x-.2,x+.2,.70,.80,.203); Q.poly("車_窓",[(x+.085*math.cos(math.tau*k/14),.204,.56+.085*math.sin(math.tau*k/14)) for k in range(14)][::-1]) if i<2 else Q.front("車_窓",x-.14,x+.14,.53,.60,.204)
def kippu(Q):
    """時刻表と路線図の板"""
    [Q.box("鉄_灰",s*.98-.03,s*.98+.03,-.03,.03,0,2.0) for s in(-1,1)]; Q.box("鉄_灰",-1.0,1.0,-.035,.035,.85,1.95,bottom=True); Q.front("看板_白",-.95,.95,.90,1.90,.037); Q.front("バス_緑",-.95,.95,1.78,1.90,.039); t="ジコクヒョウ"; omote.text(Q,"看板_白",t,omote.width(t,.08)/2,1.88,.08,.041,bold=.13); r=R("時刻表")
    for i in range(12): z=1.70-.045*i; Q.front("鉄",.84,.90,z,z+.022,.04); [Q.front("鉄",.76-.075*j,.80-.075*j,z,z+.02,.04) for j in range(r.choice((2,3,3,4)) if 1<i<11 else 1)]; [Q.front("鉄",.30-.075*j,.34-.075*j,z,z+.02,.04) for j in range(r.choice((2,3,3,4)) if 1<i<11 else 1)]
    Q.front("バス_緑",-.88,-.08,1.40,1.42,.04)
    for i in range(16): x=-.10-.052*i; Q.poly("看板_赤" if i==7 else "鉄",[(x+(.016 if i==7 else .010)*math.cos(math.tau*k/10),.042,1.41+(.016 if i==7 else .010)*math.sin(math.tau*k/10)) for k in range(10)][::-1]); [Q.front("鉄",x-.008,x+.008,1.36-.03*j,1.38-.03*j,.04) for j in range(3+i%2)]
    Q.front("看板_黄",-.88,-.48,.96,1.22,.04); Q.front("布_青",-.42,-.1,.96,1.22,.04)
def tokei(Q):
    """屋根からつった、両面の丸い時計"""
    [Q.box("鉄_灰",-.015,.015,u-.015,u+.015,.25,.62) for u in(-.12,.12)]
    drum_=[(.25*math.cos(math.tau*i/24),.25*math.sin(math.tau*i/24)) for i in range(24)]
    for (a,b),(c,d) in zip(drum_,drum_[1:]+drum_[:1]): Q.poly("鉄_灰",[(-.07,a,b),(.07,a,b),(.07,c,d),(-.07,c,d)][::-1])
    for d in(1,-1):
        T=Mae(Q,d); en(T,"看板_白",.24,.071,n=24); [T.poly("鉄",[(math.sin(g)*r-math.cos(g)*w,.073,math.cos(g)*r+math.sin(g)*w) for r,w in((.19,-.007),(.19,.007),(.22,.007),(.22,-.007))][::-1]) for g in[math.tau*i/12 for i in range(12)]]
        for g,l,w in((math.tau*(10+8/60)/12,.12,.012),(math.tau*8/60,.19,.008)): u,v=-math.sin(g),math.cos(g); T.poly("鉄",[(-u*.03+v*w,.075,-v*.03-u*w),(-u*.03-v*w,.075,-v*.03+u*w),(u*l-v*w*.6,.075,v*l+u*w*.6),(u*l+v*w*.6,.075,v*l-u*w*.6)][::-1])
def homu(M,q,L):
    """ホームの小物。s は両がわ"""
    if L<3: return
    a,b,h,l=senro.HOME; P=On(M,q)
    for s in(-1,1):
        U=lambda x,y:Flip(On(M,q+x,s*y,z=h),-s)
        for i in range(2): share.put(U(-26.4+1.1*i*1,b-.55),f"自販機{i}",lambda Q,i=i:michi.vending(Q,0,0,random.Random(i+3)),0,0,0)
        share.put(U(-28.4,b-.45),"ホームのごみ箱",gomi,0,0,0); share.put(U(9.6,b-.32),"時刻表の板",kippu,0,0,0); share.put(On(M,q+(-8.),s*5.05,z=3.55),"ホームの時計",tokei,0,0,0)
        for x in range(-22,24,4): P.box("街灯",x-.62,x+.62,*sorted((s*4.35,s*4.47)),4.20,4.26,bottom=True); P.box("鉄_灰",x-.65,x+.65,*sorted((s*4.31,s*4.51)),4.26,4.30,bottom=True); (x%8==2) and michi.LAMPS.append((*P.p(x,s*4.41,4.15),0))
        for x in(-16,8): P.box("看板_赤",x-.09,x+.09,*sorted((s*4.93,s*4.85)),h+1.15,h+1.45,bottom=True); P.box("看板_黄",x-.11,x+.11,*sorted((s*4.935,s*4.925)),h+1.5,h+1.62,bottom=True)      # 非常ボタン
        for x in(-24,0,16): P.box("変圧器",x-.1,x+.1,*sorted((s*4.9,s*4.72)),3.75,3.95,bottom=True)                               # スピーカー
        for k,x in enumerate((-13.2,-6.6,6.6,13.2)):                          # 乗る場所の印
            y=s*(a+1.42); P.poly("看板_緑",[(x-.42,y-.16,h+.004),(x+.42,y-.16,h+.004),(x+.42,y+.16,h+.004),(x-.42,y+.16,h+.004)]); w=y-s*.02; Z=[(x-.12,w+s*.09,h+.0055),(x+.12,w+s*.09,h+.0055),(x,w-s*.10,h+.0055)]; P.poly("看板_白",Z if s<0 else Z[::-1])
def side(M,x,L):
    if L<2: return
    I=city.rail().inside(*x); on=lambda q:any(a<=q<b for a,b in I); s=senro.eki(); on(s) and homu(M,s,L)
    for q,k,g,d in okiba():
        if not on(q): continue
        if k=="出発": shingo(M,q,g*(kasen._off(q)+2.35),d,d>0,L)
        elif k=="場内": shingo(M,q,g*3.15 if g>0 else -3.0,d,True,L)
        elif L>=3 and k=="笛": fue(M,q,d)
        elif L>=3: koubai(M,q,L)
