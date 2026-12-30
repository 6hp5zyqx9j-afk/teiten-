"""ガソリンスタンド。大きい屋根、給油の機械、ガラスばりの事務所、洗車の口、タイヤの棚、値段の看板。
   せまい敷地（間口12m未満）は、屋根1枚に機械2台の、昔ながらの町の店。昼は事務所の戸があいていて入れる"""
import math,random
import kit,omote,share,michi,kuruma
from michi import bar,drum
from seibi import tire,tatetire
F=.10
def kikai(P,m):
    """給油の機械。両面から使う。画面、レバーのついたホース3本、下に色の帯"""
    P.box("看板_白",-.36,.36,-.24,.24,0,1.72,bottom=True); P.box(m,-.37,.37,-.25,.25,1.72,2.02,bottom=True); P.box(m,-.365,.365,-.245,.245,.0,.16)
    for s in(1,-1):
        Q=kit.Put(P.M,P.x,P.y,math.atan2(P.s,P.c)+(0 if s>0 else math.pi),P.z); Q.box("鉄",-.28,.28,.24,.252,1.22,1.60,bottom=True); Q.box("看板_緑",-.24,.24,.252,.256,1.40,1.56,bottom=True); [Q.box("看板_白",-.18,.18,.256,.258,1.43+.045*i,1.45+.045*i,bottom=True) for i in range(3)]; Q.box("車_銀",-.24,-.02,.252,.27,1.24,1.36,bottom=True); Q.box("看板_白",.04,.24,.252,.27,1.25,1.35,bottom=True)
        for i,c in enumerate(("看板_赤","看板_黄","看板_緑")):
            x=-.22+.22*i; Q.box(c,x-.085,x+.085,.24,.256,.62,1.12,bottom=True); Q.box("鉄",x-.045,x+.045,.25,.34,.92,1.06,bottom=True); bar(Q,"鉄",(x,.33,1.0),(x,.30,.80),.018,6); q=[(x,.30,.80),(x+.02,.42,.50),(x+.05,.46,.30),(x+.09,.42,.34),(x+.10,.32,.62),(x+.10,.27,1.14)]; [bar(Q,"タイヤ",a,b,.016,6) for a,b in zip(q,q[1:])]
def shima(P,m,L):
    """機械の立つ、細長い台。はしに色の柱と、灰色のごみ箱、水の入ったばけつ"""
    P.box("歩道",-.62,.62,-2.3,2.3,0,.17); [P.box("看板_黄",-.63,.63,*sorted((s*2.05,s*2.31)),.02,.172,bottom=True) for s in(-1,1)]; [(bar(P,"看板_黄",(-.45,s*2.12,.17),(-.45,s*2.12,.85),.05,8),bar(P,"看板_黄",(.45,s*2.12,.17),(.45,s*2.12,.85),.05,8),bar(P,"看板_黄",(-.45,s*2.12,.85),(.45,s*2.12,.85),.05,8)) for s in(-1,1)]
    if L>=3: Q=kit.Put(P.M,*P.p(0,0,0)[:2],math.atan2(P.s,P.c)+math.pi/2,P.z+.17); share.put(Q,"給油の機械"+m,lambda R:kikai(R,m),-.0,0,0,0); share.put(P,"ごみ箱と窓ふき",kago,.0,1.35,.17,0); share.put(P,"消火器の箱",shouka,.0,-1.4,.17,0)
    else: P.box("看板_白",-.24,.24,-.36,.36,.17,2.1)
def kago(P):
    P.box("鉄_灰",-.2,.2,-.2,.2,0,.72); P.box("鉄",-.15,.15,.2,.205,.5,.62,bottom=True); drum(P,"看板_青",0,-.42,.13,.15,0,.26,12,False); bar(P,"木",(0,-.4,.1),(.12,-.44,.72),.012,5); P.box("鉄",.05,.20,-.46,-.42,.70,.75,bottom=True)
def shouka(P): P.box("看板_赤",-.16,.16,-.14,.14,0,.72); P.box("看板_白",-.10,.10,.14,.145,.3,.55,bottom=True)
def kuukiire(P):
    """空気入れ。丸いタンクと、目もり"""
    drum(P,"看板_赤",0,0,.17,.17,.08,.62,14); drum(P,"看板_赤",0,0,.17,.05,.62,.70,14); [bar(P,"鉄",(.14*math.cos(a),.14*math.sin(a),0),(.14*math.cos(a),.14*math.sin(a),.1),.02,5) for a in(0,2.1,4.2)]; drum(P,"看板_白",0,.14,.06,.06,.70,.74,12); q=[(.1,.0,.6),(.3,.1,.3),(.34,.2,.04),(.1,.34,.02),(-.2,.28,.02),(-.26,.05,.05),(-.17,0,.35)]; [bar(P,"タイヤ",a,b,.013,5) for a,b in zip(q,q[1:])]
def nedan(P,x,y,m,name):
    """道ばたの、値段の看板。高さ6m"""
    [P.box("鉄_灰",x+s*.75-.08,x+s*.75+.08,y-.08,y+.08,0,6.2) for s in(-1,1)]; P.box("歩道",x-1.1,x+1.1,y-.35,y+.35,0,.3); P.box(m,x-1.05,x+1.05,y-.16,y+.16,4.6,6.3,bottom=True)
    for o in(1,-1):
        Q=kit.Put(P.M,*P.p(x,y,0)[:2],math.atan2(P.s,P.c)+(0 if o>0 else math.pi),P.z); h=min(.62,1.85/omote.width(name,1)); omote.text(Q,"看板_白",name,omote.width(name,h)/2,5.45+h/2,h,.163,bold=.16)
        for i,(t,c,v) in enumerate((("レギュラー","看板_赤","148"),("ハイオク","看板_黄","159"),("ケイユ","看板_緑","128"))): z=4.05-.62*i; Q.box("鉄",-1.0,1.0,.02,.10,z-.26,z+.28,bottom=True); Q.box(c,-1.0,-.05,.10,.104,z-.24,z+.26,bottom=True); k=min(.2,.86/omote.width(t,1)); omote.text(Q,"看板_白" if c!="看板_黄" else "鉄",t,.525+omote.width(t,k)/2,z+k/2,k,.103 if False else .1025,bold=.14); suuji(Q,v,-.52,z,.36,.106)
    [P.box("鉄",x-1.0,x+1.0,y-.02,y+.02,4.05-.62*i-.26,4.05-.62*i+.28,bottom=True) for i in range(0)]
SEG={"0":"abcdef","1":"bc","2":"abged","3":"abgcd","4":"fgbc","5":"afgcd","6":"afgedc","7":"abc","8":"abcdefg","9":"abcdfg"}
def suuji(Q,t,x,z,h,y):
    """光る数字。表から見て左から読む"""
    w=h*.52; b=h*.11
    for i,c in enumerate(t):
        u=x+(len(t)/2-i-.5)*w*1.45; R={"a":(-w/2,w/2,h/2-b,h/2),"g":(-w/2,w/2,-b/2,b/2),"d":(-w/2,w/2,-h/2,-h/2+b),"f":(w/2-b,w/2,0,h/2),"e":(w/2-b,w/2,-h/2,0),"b":(-w/2,-w/2+b,0,h/2),"c":(-w/2,-w/2+b,-h/2,0)}; [Q.box("看板灯_黄",u+p,u+q,y,y+.004,z+s,z+v,bottom=True) for k in SEG[c] for p,q,s,v in(R[k],)]
def jimusho(P,x0,x1,y0,y1,m,L,r):
    """ガラスばりの事務所。待つ人のいす、棚のオイル、レジ、自販機、時計"""
    H=3.0; P.box("側溝",x0-.05,x1+.05,y0-.05,y1+.05,0,F); P.poly("タイル_灰",[(x0,y0,F+.004),(x1,y0,F+.004),(x1,y1,F+.004),(x0,y1,F+.004)]); P.front("壁_白",x0,x1,0,H,y0,-1); P.front("内_白",x0,x1,F,H,y0+.08); P.side("壁_白",y0,y1,0,H,x0,-1); P.side("内_白",y0,y1,F,H,x0+.08,1); P.side("壁_白",y0,y1,0,H,x1,1); P.side("内_白",y0,y1,F,H,x1-.08,-1); P.box("壁_白",x0-.1,x1+.1,y0-.1,y1+.15,H,H+.55,"屋上",bottom=True); P.box(m,x0-.12,x1+.12,y1+.15,y1+.17,H+.12,H+.42,bottom=True)
    if L<3: P.front("店の窓",x0+.1,x1-.1,F,H-.1,y1); return
    n=max(3,round((x1-x0)/1.15)); U=[x0+(x1-x0)*i/n for i in range(n+1)]; e=n//2
    for i,(a,b) in enumerate(zip(U,U[1:])):
        if i==e: P.front("硝子",a,b,2.3,H,y1); P.box("サッシ",a,b,y1-.04,y1+.04,2.26,2.32,bottom=True); continue
        P.front("硝子",a,b,F+.35,H,y1); P.box("壁_白",a,b,y1-.06,y1+.02,0,F+.35); P.box("サッシ",a,b,y1-.05,y1+.03,F+.35,F+.40,bottom=True)
    [P.box("サッシ",u-.03,u+.03,y1-.05,y1+.04,F,H) for u in U]; P.box("サッシ",x0,x1,y1-.05,y1+.04,H-.06,H,bottom=True); from gakko import lamp; [lamp(P,u,(y0+y1)/2,H-.02,1.2) for u in(x0+(x1-x0)*.28,x0+(x1-x0)*.72)]
    P.box("木",x0+.5,x0+1.8,y0+1.1,y0+1.6,F,F+.95); P.box("看板_白",x0+.45,x0+1.85,y0+1.05,y0+1.65,F+.95,F+1.0,bottom=True); P.box("鉄_灰",x0+.7,x0+1.1,y0+1.2,y0+1.5,F+1.0,F+1.25); P.box("鉄",x0+1.3,x0+1.65,y0+1.3,y0+1.34,F+1.0,F+1.3)
    [P.box("木",x1-.5,x1-.1,y0+.4,y1-.8,z,z+.03,bottom=True) for z in(F+.3,F+.75,F+1.2,F+1.65)]; [(P.box(r.choice(("看板_赤","看板_青","看板_黄","看板_緑","車_銀","鉄")),x1-.42,x1-.24,v,v+.13,z,z+.27)) for z in(F+.33,F+.78,F+1.23,F+1.68) for v in[y0+.5+.17*i for i in range(int((y1-y0-1.5)/.17))] if r.random()<.86]
    X=(x0+x1)/2+.4; [P.box("看板_青",X-.8+.55*i,X-.32+.55*i,y0+.35,y0+.8,F+.38,F+.45,bottom=True) for i in range(3)]; [P.box("看板_青",X-.8+.55*i,X-.32+.55*i,y0+.3,y0+.35,F+.45,F+.85,bottom=True) for i in range(3)]; [bar(P,"車_銀",(X-.75+1.55*k,y0+q,F),(X-.75+1.55*k,y0+q,F+.38),.02,5) for k in(0,1) for q in(.4,.75)]
    import shouten; shouten.tokei_(kit.Put(P.M,*P.p(X,y0+.09,0)[:2],math.atan2(P.s,P.c),P.z),0,F+2.3,.17) if hasattr(shouten,"tokei_") else 0; [P.box(c,X-1.0+.75*i,X-.45+.75*i,y0+.085,y0+.09,F+1.15,F+1.9,bottom=True) for i,c in enumerate(("看板_黄","看板_赤","看板_白"))]
def make(P,l,w,d,r,L):
    import shisetsu; from shisetsu import ground; r=random.Random("給油"+l["s"]); m=r.choice(("看板_青","看板_緑","看板_赤")); name={"看板_青":"ナシオイル","看板_緑":"ミドリセキユ","看板_赤":"ヒノデ"}[m]; ground(P,"側溝",-w/2+.1,w/2-.1,-d/2+.1,d/2,.012); Q=random.Random(1)
    big=w>=18; W=min(26,w-4) if big else min(w-1.6,9.5); D=min(10.,d-6.5) if d<17 or not big else 10.; y1=d/2-1.6; y0=y1-D; z=4.9 if big else 4.3; nx=2 if W>15 else 1; X=[-W*.27,W*.27] if nx==2 else [0.]
    yoko=big and w>34 and d<20                                                      # 横に長い敷地は、事務所を屋根のとなりに置く
    O=P; P=kit.Put(O.M,*O.p(-8. if yoko else 0,0,0)[:2],math.atan2(O.s,O.c),O.z); P.d=d; P.era=getattr(O,'era',1990)
    # 屋根。裏に四角い灯
    P.box("看板_白",-W/2,W/2,y0,y1,z,z+.85,"屋上",bottom=True); P.box(m,-W/2-.02,W/2+.02,y0-.02,y1+.02,z+.18,z+.62,bottom=True); [P.box("看板_白",x-.19,x+.19,y-.19,y+.19,0,z) for x in X for y in((y0+2.,y1-2.) if D>7 else ((y0+y1)/2-1.9,(y0+y1)/2+1.9))]
    h=min(.42,(W*.7)/omote.width(name,1)); omote.text(P,"看板_白",name,omote.width(name,h)/2,z+.40+h/2,h,y1+.024,bold=.16)
    if L>=2:
        for x in X:
            for v in((y0+2.6+.2,y1-2.6-.2) if D>9.5 else ((y0+y1)/2,)):
                R=kit.Put(P.M,*P.p(x,v,0)[:2],math.atan2(P.s,P.c),P.z); shima(R,m,L)
        [P.poly("店の灯",[(x-.45,v+.45,z-.01),(x+.45,v+.45,z-.01),(x+.45,v-.45,z-.01),(x-.45,v-.45,z-.01)]) for x in[-W/2+W*(i+.5)/(4 if big else 2) for i in range(4 if big else 2)] for v in(y0+D*.25,y0+D*.75)] if L>=3 else 0; michi.LAMPS.append((*P.p(0,(y0+y1)/2,z-.2),1))
    # 事務所と、車を洗ったり直したりする口
    jy1=d/2-4.6 if yoko else y0-(1.8 if big else .6); jd=min(5.5,jy1+d/2-.5); jy0=jy1-jd; jw=min(8.,w*.42) if big else min(w-1.2,5.2); jx0=W/2+1.6 if yoko else -w/2+(2.5 if big else .6)
    if jd>2.2: jimusho(P,jx0,jx0+jw,jy0,jy1,m,L,r)
    a,b=jx0+jw+.05,min(jx0+jw+(9. if big else 4.2),w/2-.6)
    if b-a>3.4 and jd>2.2:
        H=4.0; P.box("壁_白",a,b,jy0,jy0+.1,0,H); [P.box("壁_白",u-.1,u+.1,jy0,jy1,0,H) for u in(a+.1,b-.1)]; P.box("壁_白",a,b,jy0,jy1+.1,3.3,H,"屋上",bottom=True); P.box(m,a,b,jy1+.1,jy1+.12,3.45,3.8,bottom=True); P.poly("歩道",[(a,jy0,.03),(b,jy0,.03),(b,jy1,.03),(a,jy1,.03)]); n=2 if b-a>7 else 1; [P.box("壁_白",a+(b-a)/2-.12,a+(b-a)/2+.12,jy0,jy1,0,3.3) for _ in(1,) if n==2]; [P.box("シャッター",a+(b-a)*i/n+.2,a+(b-a)*(i+1)/n-.2,jy1-.12,jy1-.06,2.9,3.3,bottom=True) for i in range(n)]
        if L>=3:
            from gakko import lamp; [lamp(P,a+(b-a)*(i+.5)/n,(jy0+jy1)/2,3.28,1.3) for i in range(n)]; [P.box("鉄_灰",a+.3,b-.3 if n==1 else (a+b)/2-.2,jy0+.12,jy0+.6,q-.03,q,bottom=True) for q in(.9,1.7)]; [share.put(P,"立てたタイヤ",tatetire,a+.55+.34*i,jy0+.38,q,0) for q in(.9,1.7) for i in range(int(((b if n==1 else (a+b)/2)-a-.9)/.34))]
            omote.text(P,"看板_白","センシャ" if n==1 else "シャケン センシャ".replace(" ",""),(a+b)/2+omote.width("センシャ" if n==1 else "シャケンセンシャ",.24)/2,3.75,.24,jy1+.124,bold=.14); n==2 and kuruma.put(P,"セダン","車_紺",b-(b-a)/4,(jy0+jy1)/2+.4,0,r)
    if L>=3:
        tire(P,jx0+.35,jy1+.45,.015,4); share.put(P,"空気入れ",kuukiire,jx0+jw-.4,jy1+.5,.015,0); [drum(P,c,jx0-.35 if big else jx0+1.3+.62*i,jy1+(.4-.62*i if big else .45),.28,.28,.01,.88,14) for i,c in enumerate(("看板_青","看板_赤"))]; import tenpo; [tenpo.nobori(P,x,d/2-.7,"看板_赤" if i%2 else "看板_黄",("オイル","タイヤ")[i%2],r) for i,x in enumerate([-w/2+1.2+2.2*k for k in range(3 if big else 1)])]
        r.random()<.8 and kuruma.put(P,"軽ハイト","車_白",X[0]+1.9,(y0+y1)/2-.4,math.pi/2*0,r); big and kuruma.put(P,"軽トラ" if "軽トラ" in kuruma.T else "セダン","車_銀",X[-1]-1.9,(y0+y1)/2+.6,math.pi,r)
    nx_=-W/2-2.2 if yoko else w/2-1.5; nedan(P,nx_,d/2-1.0,m,name) if L>=2 else P.box(m,nx_-1,nx_+1,d/2-1.2,d/2-.9,2.5,6.2); P=O
    P.box("塀_ブロック",-w/2+.1,w/2-.1,-d/2+.1,-d/2+.28,0,2.2); [P.box("塀_ブロック",*sorted((s*(w/2-.1),s*(w/2-.28))),-d/2+.1,min(jy1,-d/2+9),0,2.2) for s in(-1,1)] if big and w<40 else 0
