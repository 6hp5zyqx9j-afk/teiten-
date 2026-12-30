"""止まっている車。形は7種類、色は12色。長さ、高さ、窓の並び、丸みを表にして、同じ作り方で作る。近くで見る用（L3）。遠くは kit.car の箱のまま
   前は +y。put(P,種類,色,x,y,向き) で置く。番号札だけは1台ずつ変える（fuda）。dotsくんの軽が届いていれば、軽の半分はそちら（kit.car）"""
import math,share,michi
COL={"車_白":(.68,.69,.68),"車_真珠":(.60,.58,.53),"車_銀":(.38,.39,.41),"車_灰":(.13,.135,.14),"車_黒":(.018,.018,.021),"車_青":(.05,.12,.28),"車_紺":(.02,.032,.075),"車_赤":(.33,.03,.03),"車_えんじ":(.13,.02,.028),"車_ベージュ":(.42,.36,.26),"車_水色":(.24,.38,.44),"車_緑":(.06,.12,.085)}
EXTRA={"車_窓":(.012,.015,.016),"車_樹脂":(.028,.028,.03),"前照灯":(.62,.64,.66),"尾灯":(.30,.012,.014),"札_黄":(.66,.47,.03),"札_白":(.70,.71,.69),"札_緑字":(.02,.13,.06),"札_黒字":(.02,.02,.02)}
GL={**{k:.24 for k in COL},"車_窓":.045,"車_樹脂":.55,"前照灯":.08,"尾灯":.14,"札_黄":.45,"札_白":.45,"札_緑字":.5,"札_黒字":.5}
# L 長さ W 幅 H 高さ wb 前後の車輪の間 fo 前輪から先 r 車輪 z0 裾 belt 窓の下 hb 窓の付け根 zf 鼻先 zr 尻の高さ a=(前の窓の下,上)前から c=(後ろの窓の下,上)後ろから wr 屋根の細さ m 窓の並び（後ろから、0〜1） d 扉の線（後ろから）k 角の丸み
T={"軽":dict(L=3.395,W=1.475,H=1.50,wb=2.40,fo=.55,r=.275,z0=.19,belt=.92,hb=.95,zf=.78,zr=.92,a=(.88,1.52),c=(.05,.34),wr=.80,m=((.05,.18),(.21,.52),(.55,.93)),d=(.92,1.62,2.52),k=0,kei=1),
   "軽ハイト":dict(L=3.395,W=1.475,H=1.79,wb=2.46,fo=.50,r=.275,z0=.19,belt=1.00,hb=1.03,zf=.90,zr=1.00,a=(.62,1.08),c=(.03,.13),wr=.87,m=((.04,.20),(.23,.54),(.57,.93)),d=(.80,1.62,2.62),k=1,kei=1),
   "小型":dict(L=3.95,W=1.695,H=1.50,wb=2.53,fo=.78,r=.30,z0=.19,belt=.95,hb=.97,zf=.74,zr=.96,a=(1.10,1.86),c=(.06,.50),wr=.77,m=((.06,.18),(.21,.53),(.56,.93)),d=(1.00,1.90,2.92),k=0),
   "セダン":dict(L=4.55,W=1.72,H=1.44,wb=2.65,fo=.88,r=.31,z0=.18,belt=.90,hb=.92,zf=.70,zr=.96,a=(1.38,2.12),c=(.72,1.46),wr=.74,m=((.07,.20),(.225,.55),(.575,.93)),d=(1.32,2.20,3.22),k=0),
   "ミニバン":dict(L=4.695,W=1.73,H=1.85,wb=2.85,fo=.90,r=.315,z0=.18,belt=1.02,hb=1.04,zf=.86,zr=1.02,a=(.98,1.78),c=(.03,.24),wr=.85,m=((.04,.28),(.305,.61),(.635,.94)),d=(1.40,2.45,3.50),k=1),
   "箱バン":dict(L=4.69,W=1.69,H=1.98,wb=2.57,fo=.90,r=.31,z0=.20,belt=1.10,hb=1.10,zf=.98,zr=1.08,a=(.42,.98),c=(.03,.14),wr=.88,m=((.04,.33),(.355,.68),(.71,.95)),d=(1.45,2.72,3.72),k=1,cap=1),
   "SUV":dict(L=4.40,W=1.80,H=1.66,wb=2.62,fo=.88,r=.35,z0=.25,belt=1.05,hb=1.07,zf=.88,zr=1.06,a=(1.20,1.96),c=(.08,.58),wr=.77,m=((.06,.19),(.22,.54),(.57,.93)),d=(1.12,2.02,3.10),k=0,skirt=1)}
FR=(0,.14,.42,.66,.88,1); LV=(0,.07,.5,.85,.94,1)
def lerp(a,b,t): return a+(b-a)*t
def tab(K,x):
    for (a,u),(b,v) in zip(K,K[1:]):
        if x<=b: return lerp(u,v,(x-a)/(b-a)) if x>a else u
    return K[-1][1]
class Kata:
    def __init__(s,n):
        t=T[n]; s.__dict__.update(t); s.t=t; s.h=s.W/2; s.yf=s.L-s.fo; s.yr=s.yf-s.wb; s.R=s.r+.055; s.van=s.k
        s.E=((0,.88),(.03,.925),(.10,.962),(.25,.985),(.6,1)) if s.k else ((0,.80),(.03,.865),(.10,.925),(.25,.97),(.6,1))
    def low(s,y):
        for c in(s.yf,s.yr):
            if abs(y-c)<s.R-1e-6: return max(s.z0,s.r+math.sqrt(s.R**2-(y-c)**2))
        return s.z0
    def top(s,y):
        f=s.L-y
        return tab(((0,s.zf),(.12,s.zf+.045),(s.a[0]*.55,lerp(s.zf,s.hb,.72)),(s.a[0],s.hb),(s.a[0]+.6,s.belt)),f) if f<s.a[0]+.6 else tab(((0,s.zr),(max(.3,s.c[0]),s.zr),(max(.3,s.c[0])+.9,s.belt)),y)
    def wide(s,y): return s.h*tab(s.E,min(y,s.L-y))
    def px(s,z,t): return 1-.045*((.56-z)/.36)**2 if z<.56 else 1-.03*((z-.56)/max(.1,t-.56))**2
    def shift(s,y,z,t):
        """前と後ろの面の、横から見た丸み"""
        e=min(y,s.L-y); g=(.045 if s.k else .10)*max(0,(z-.5)/max(.1,t-.5))**1.6+.05*max(0,(.42-z)/.2)**1.5; g*=max(0,1-e/.5); return y+g if y<s.L/2 else y-g
    def pt(s,y,z,o=0):
        t=s.top(y); return (s.wide(y)*s.px(z,t)+o,s.shift(y,z,t)-s.L/2,z)
    def ring(s,y,lo=None):
        lo=s.low(y) if lo is None else lo; t=s.top(y); P=[s.pt(y,lerp(lo,t-.012,f)) for f in FR]; w=s.wide(y); return P+[(w*.945,s.shift(y,t,t)-s.L/2,t),(w*.55,s.shift(y,t,t)-s.L/2,t+.022),(0,s.shift(y,t,t)-s.L/2,t+.032)]
def make(P,n,c):
    s=Kata(n); L2=s.L/2
    def two(m,Q): P.poly(m,Q); P.poly(m,[(-x,y,z) for x,y,z in Q[::-1]])
    # ---- 胴
    Y=[(y,None) for y in(0,.03,.10,.25,.45,s.L-.45,s.L-.25,s.L-.10,s.L-.03,s.L)]+[(y,None) for y in(s.L-s.a[0],s.L-s.a[0]*.55,s.c[0]+.02) if y>.5]
    for q in(s.yf,s.yr): Y+=[(q-s.R-1e-4,None),(q-s.R,s.r),(q+s.R,s.r),(q+s.R+1e-4,None)]+[(q-s.R*math.cos(math.pi*i/12),None) for i in range(1,12)]
    y=s.yr+s.R+.25
    while y<s.yf-s.R-.1: Y.append((y,None)); y+=.3
    Y.sort(key=lambda q:q[0]); K=[Y[0]]
    for q in Y[1:]:
        if q[0]-K[-1][0]>5e-5 : K.append(q)
    G=[s.ring(*q) for q in K]
    for i,(A,B) in enumerate(zip(G,G[1:])):
        ym=(K[i][0]+K[i+1][0])/2; e=min(ym,s.L-ym); fr=ym>L2
        for j in range(len(A)-1):
            m=c
            if j==3 and e<(.25 if fr else .10): m="前照灯" if fr else "尾灯"
            if j==0 and (e>.45 or s.t.get("skirt")): m="車_樹脂"
            if s.t.get("skirt") and j==1 and any(abs(ym-q)<s.R for q in(s.yf,s.yr)): m="車_樹脂"
            if K[i+1][0]-K[i][0]<2e-4 and j==0 and not s.t.get("skirt"): m=c
            two(m,[A[j],B[j],B[j+1],A[j+1]])
    for fr,A in((0,G[0]),(1,G[-1])):
        X=(1,.60,.28,0); Z=lambda q,u:(q[0]*u,q[1]+(.035 if fr else -.02)*(1-u*u),q[2])
        for j in range(6):
            for u,v in zip(X,X[1:]):
                m=c
                if j==3: m=("前照灯" if fr else "尾灯") if u==1 else("車_樹脂" if fr and not s.t.get("cap") else c)
                if j==1 and fr and u<1: m="車_樹脂"
                if j==0: m="車_樹脂"
                Q=[Z(A[j],u),Z(A[j],v),Z(A[j+1],v),Z(A[j+1],u)]; Q=Q if fr else Q[::-1]; two(m,Q)
        q=A[6]; r=A[7]; w=A[8]                                                # 天ばとのすき間をふさぐ
        two(c,[Z(q,1),Z(q,.6),(r[0],r[1],r[2])] if fr else [Z(q,.6),Z(q,1),(r[0],r[1],r[2])]); two(c,[Z(q,.6),Z(q,0),w,r] if fr else [Z(q,0),Z(q,.6),r,w])
    # ---- 車輪のおさまる所と、床下
    for q in(s.yf,s.yr):
        O=[(q-s.R,s.z0)]+[(q-s.R*math.cos(math.pi*i/12),s.r+s.R*math.sin(math.pi*i/12)) for i in range(13)]+[(q+s.R,s.z0)]; xi=s.h-.24
        for (a,za),(b,zb) in zip(O,O[1:]): u,v=s.pt(a,za,-.004),s.pt(b,zb,-.004); two("車_樹脂",[u,(xi,a-L2,za),(xi,b-L2,zb),v][::-1])
        two("車_樹脂",[(xi,a-L2,z) for a,z in O][::-1]); wheel(two,s,q-L2)
    P.box("車_樹脂",-s.h+.22,s.h-.22,-L2+.12,L2-.14,s.z0-.03,s.z0+.12,bottom=True)
    # ---- 窓と屋根
    zb=min(s.belt,s.zr,s.hb)-.05; m_=[v for ab in s.m for v in ab]; cut=[0]+m_+[1]; RG=[]
    rc=.10 if s.k else .13
    for l in LV:
        z=lerp(zb,s.H-.022,l); g=lerp(s.h*.935,s.h*s.wr,l**1.25)-(.012 if l==.94 else .055 if l==1 else 0); f=lerp(s.L-s.a[0],s.L-s.a[1],l**1.06)-(.01 if l==.94 else .06 if l==1 else 0)-L2; b=lerp(s.c[0]+.02,s.c[1],l**1.2)+(.01 if l==.94 else .05 if l==1 else 0)-L2
        bow=lambda u:.075*(1-u*u); H=[(g*u,b-bow(u)*.6,z) for u in(0,.45,.86)]; H+=[(g*.975,b+rc*.35,z)]; a0,a1=b+rc,f-rc; H+=[(g,lerp(a0,a1,v),z) for v in cut]+[(g*.975,f-rc*.35,z)]+[(g*u,f+bow(u),z) for u in(.86,.45,0)]; RG.append(H)
    N=len(RG[0]); kind=[1,1,0,0]+[1 if i%2 else 0 for i in range(len(cut)-1)]+[0,0,1,1]
    for k,(A,B) in enumerate(zip(RG,RG[1:])):
        for i in range(N-1):
            gl=1<=k<=2; m="車_窓" if gl and kind[i] else c
            if gl and 4<i<4+len(cut)-2 and not kind[i]: m="車_樹脂"            # 窓の間の細い柱
            two(m,[A[i],A[i+1],B[i+1],B[i]])
    A=RG[-1]; top=[(x*.45,lerp(y,(A[0][1]+A[-1][1])/2,.12),s.H-.004) for x,y,z in A]
    for i in range(N-1):
        two(c,[A[i],A[i+1],top[i+1],top[i]]); two(c,[top[i],top[i+1],(0,top[i+1][1],s.H),(0,top[i][1],s.H)])
    # ---- 扉の線、取っ手、鏡、ワイパー
    for y in s.d:
        lo=max(s.low(y),s.low(y-.004),s.low(y+.004))+.05; Z=[lerp(lo,s.top(y)-.012,i/5) for i in range(6)]
        for a,b in zip(Z,Z[1:]): two("車_樹脂",[s.pt(y-.004,a,.0015),s.pt(y+.004,a,.0015),s.pt(y+.004,b,.0015),s.pt(y-.004,b,.0015)])
    for y in s.d[:-1]:
        x,v,z=s.pt(y+.13,s.belt-.13)
        for q in(1,-1): P.box(c,*sorted((q*(x-.01),q*(x+.022))),v-.09,v+.09,z-.013,z+.013,bottom=True)
    v=s.L-s.a[0]-.20-L2; x=s.h*.94; z=s.hb+.02
    for q in(1,-1):
        P.box("車_樹脂",*sorted((q*(x-.05),q*(x+.08))),v-.03,v+.03,z,z+.05,bottom=True); O=[(x+.05,.05),(x+.09,.075),(x+.20,.07),(x+.235,.03),(x+.235,-.02),(x+.05,-.05)]
        for (a,g),(b,h) in zip(O,O[1:]+O[:1]): Q=[(q*a,v+g,z+.03),(q*b,v+h,z+.03),(q*b,v+h,z+.17),(q*a,v+g,z+.17)]; P.poly(c if g>-.02 or h>-.02 else "鏡",Q if q<0 else Q[::-1])
        for zz,w in((z+.17,1),(z+.03,-1)): Q=[(q*a,v+g,zz) for a,g in O]; P.poly(c,Q if (q*w)<0 else Q[::-1])
    # ---- 顔と尻の細かい物。面にぴったり沿わせる
    def men(fr,m,x0,x1,z0,z1,o=.002,n=4):
        y=s.L if fr else 0; q=1 if fr else -1; f=lambda x,z:(x,s.shift(y,z,s.top(y))-L2+(.035 if fr else .02)*q*(1-(x/(s.wide(y)*s.px(z,s.top(y))))**2)+q*o,z)
        for i in range(n): a,b=lerp(x0,x1,i/n),lerp(x0,x1,(i+1)/n); Q=[f(a,z0),f(b,z0),f(b,z1),f(a,z1)]; P.poly(m,Q[::-1] if fr else Q)
    zf=lambda f:lerp(s.z0,s.top(s.L)-.012,f); zr=lambda f:lerp(s.z0,s.top(0)-.012,f); w=s.wide(0); cap=s.t.get("cap")
    if not cap: [men(1,"車_銀" if n in("ミニバン","セダン","軽ハイト") else "車_樹脂",-w*.56,w*.56,zf(.66+.22*k)-.004,zf(.66+.22*k)+.004,.007,8) for k in(.2,.5,.8)]
    men(1,"車_銀",-.045,.045,zf(.77)-.028,zf(.77)+.028,.011,2); men(0,"車_銀",-.035,.035,zr(.80)-.02,zr(.80)+.02,.005,2)
    for q in(-1,1):
        X=sorted((q*w*.62,q*w*.95)); a,b=zf(.67),zf(.87); men(1,"車_樹脂",X[0],X[1],b-.012,b,.002,3); c0=(q*w*.80,(a+b)/2); R_=min(.052,(b-a)*.42)
        for rr,m,o in((R_,"車_樹脂",.003),(R_*.86,"鏡",.004),(R_*.35,"前照灯",.005)):
            f=[(c0[0]+rr*math.cos(math.pi*i/6),c0[1]+rr*math.sin(math.pi*i/6)) for i in range(12)]; Y=s.shift(s.L,c0[1],s.top(s.L))-L2+.035*(1-.8**2)+o+.004; P.poly(m,[(x,Y,z) for x,z in f][::-1])
        X=sorted((q*w*.62,q*w*.97)); men(0,"橙",X[0],X[1],zr(.66)+.012,zr(.66)+.052,.002,3); men(0,"前照灯",X[0],X[0]+(X[1]-X[0])*.999,zr(.66)+.058,zr(.66)+.082,.002,3)
        [men(0,"車_樹脂",q*w*.585-.004,q*w*.585+.004,zr(.40+.059*i),zr(.459+.059*i),.003,1) for i in range(10)]; men(0,"尾灯",*sorted((q*w*.70,q*w*.90)),zr(.17),zr(.17)+.035,.003,3)
        men(1,"車_銀" if not cap else "車_樹脂",q*w*.80-.035,q*w*.80+.035,zf(.26)-.03,zf(.26)+.03,.003,2)
    men(0,"車_樹脂",-w*.585,w*.585,zr(.40)-.004,zr(.40)+.004,.002,6); men(1,"車_樹脂",-w*.96,w*.96,zf(.93)-.004,zf(.93)+.003,.003,10)
    A,B=RG[1],RG[2]
    for u0,u1 in((-.75,-.05),(-.05,.62)):                                    # ワイパー
        w=A[-3][0]/.86; y=A[-1][1]; f=lambda u,k:(w*u,y-.075*u*u+.012-k*.05,A[0][2]+.02+k*.09); michi.bar(P,"車_樹脂",f(u0,0),f(u1,.6),.008,4)
def wheel(two,s,y,N=20):
    o=s.h-.022; r=s.r; ry=[(r*math.cos(2*math.pi*i/N),r*math.sin(2*math.pi*i/N)) for i in range(N)]
    P=[(.0,-.018),(.17,-.016),(.24,-.03),(.60,-.02),(.655,-.004),(.68,0),(.75,.007),(.93,.004),(1,-.022),(1,-.19)]; M=["車_銀","車_銀",0,"車_銀","車_銀","タイヤ","タイヤ","タイヤ","タイヤ"]
    for (a,u),(b,v),m in zip(P,P[1:],M):
        for i in range(N):
            p,q=ry[i],ry[(i+1)%N]; k=m or("車_銀" if s.t.get("cap") or i%4<2 else "車_樹脂"); d=0 if m or s.t.get("cap") or i%4<2 else -.02
            Q=[(o+u+d,y+p[0]*a,r+p[1]*a),(o+v+d,y+p[0]*b,r+p[1]*b),(o+v+d,y+q[0]*b,r+q[1]*b),(o+u+d,y+q[0]*a,r+q[1]*a)]; two(k,Q if a else Q[1:])
SEG={"0":"abcdef","1":"bc","2":"abged","3":"abgcd","4":"fgbc","5":"afgcd","6":"afgedc","7":"abc","8":"abcdefg","9":"abcdfg"}
def fuda(P,n,x,y,a,r):
    """番号札。1台ずつ番号がちがう。軽は黄色に黒、ほかは白に緑"""
    s=Kata(n); g,t=("札_黄","札_黒字") if s.t.get("kei") else("札_白","札_緑字"); D="%d%d%d%d"%tuple(r.randint(1,9) for _ in range(4)); c,q=math.cos(a),math.sin(a)
    for f in(1,-1):
        zc=lerp(s.z0,s.zf,.40) if f>0 else lerp(s.z0,s.zr,.52); yy=s.L/2+.045 if f>0 else s.L/2+.028; o=lambda u,z,e=0:(x+(-u*f)*c-(f*(yy+e))*q,y+(-u*f)*q+(f*(yy+e))*c,zc+z)
        W=lambda m,u0,u1,z0,z1,e:P.poly(m,[o(u0,z0,e),o(u1,z0,e),o(u1,z1,e),o(u0,z1,e)])
        W(g,-.165,.165,-.0825,.0825,0); P.poly("車_樹脂",[o(.165,-.0825),o(-.165,-.0825),o(-.165,.0825,-.03),o(.165,.0825,-.03)])
        [W(t,u,u+.032,.036,.064,.002) for u in(-.085,-.045,.012,.052)]; W(t,-.148,-.122,-.045,-.012,.002)
        for i,k in enumerate(D):
            u=(-.105,-.045,.035,.095)[i]; h,w,b=.078,.042,.010; z=-.062
            for e in SEG[k]: W(t,*dict(a=(u,u+w,z+h-b,z+h),b=(u+w-b,u+w,z+h/2,z+h),c=(u+w-b,u+w,z,z+h/2),d=(u,u+w,z,z+b),e=(u,u+b,z,z+h/2),f=(u,u+b,z+h/2,z+h),g=(u,u+w,z+h/2-b/2,z+h/2+b/2))[e],.002)
        W(t,.008,.024,-.028,-.018,.002)
def put(P,n,c,x,y,a,r): N=f"車{n}{c}"; share.MARU[N]=36; share.put(P,N,lambda Q:make(Q,n,c),x,y,0,a); fuda(P,n,x,y,a,r)
KURA=(("軽",16),("軽ハイト",24),("小型",20),("ミニバン",16),("セダン",9),("SUV",10),("箱バン",5)); IRO={"車_白":("車_白","車_白","車_真珠"),"車_銀":("車_銀","車_銀","車_灰"),"車_黒":("車_黒","車_黒","車_紺"),"車_青":("車_青","車_水色","車_紺","車_緑"),"車_赤":("車_赤","車_えんじ","車_ベージュ")}
def erabu(r,m):
    n=r.choices([k for k,_ in KURA],[w for _,w in KURA])[0]; c=r.choice(IRO[m]); return n,("車_白" if n=="箱バン" and r.random()<.7 else c)
