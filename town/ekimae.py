"""駅前広場。左がわ通行なので、車は島のまわりを時計回りに回り、左（駅の側）に寄せて止まる。駅の段を下りて左がバス、右がタクシー、東のふちが送り迎えの車。
   人は、まわりの歩道だけを通って駅前通りまで行ける。広場の座標は敷地の r（+x が西、+y が駅前通りの側、-y が駅）。バスの形も、ここ"""
import math,random
import kit,michi,omote,parts,share
from michi import bar,drum
omote.K.setdefault("ョ",tuple(tuple((.14+.72*x,.72*y) for x,y in S) for S in(((.08,.92),(.90,.92),(.90,.03)),((.12,.50),(.90,.50)),((.06,.08),(.90,.08)))))
H=.14                                                                       # 歩道の高さ
R=lambda *a: random.Random("/".join(map(str,a)))
def fillet(P,r,n=6):
    """角を丸めた輪。r は角ごとの半径"""
    O=[]
    for i,p in enumerate(P):
        k=r[i] if isinstance(r,(list,tuple)) else r
        if k<=0: O.append(p); continue
        a,b=P[i-1],P[(i+1)%len(P)]; u=lambda q:((q[0]-p[0])/math.dist(p,q),(q[1]-p[1])/math.dist(p,q)); (ax,ay),(bx,by)=u(a),u(b); t=math.acos(max(-1,min(1,ax*bx+ay*by))); d=min(k/math.tan(t/2),math.dist(p,a)*.48,math.dist(p,b)*.48)
        s,e=(p[0]+ax*d,p[1]+ay*d),(p[0]+bx*d,p[1]+by*d); O+=[((1-v)**2*s[0]+2*v*(1-v)*p[0]+v*v*e[0],(1-v)**2*s[1]+2*v*(1-v)*p[1]+v*v*e[1]) for v in[j/n for j in range(n+1)]]
    return O
def offset(L,d,close):
    """折れ線 L を、進む向きの左へ d だけずらす"""
    O=[]; n=len(L)
    for i,p in enumerate(L):
        a=L[i-1] if i or close else None; b=L[(i+1)%n] if i<n-1 or close else None; N=[]
        for q,w in((a,p),(p,b)):
            if q and w and math.dist(q,w)>1e-6: l=math.dist(q,w); N.append((-(w[1]-q[1])/l,(w[0]-q[0])/l))
        x,y=sum(v[0] for v in N)/len(N),sum(v[1] for v in N)/len(N); k=max(.5,x*x+y*y); O.append((p[0]+x/k*d,p[1]+y/k*d))
    return O
def fuchi(P,L,z,close,w=.15):
    """歩道のふちの石。L は、車道を右に見て進む向き"""
    I=offset(L,w,close); n=len(L)
    for i in range(n if close else n-1):
        a,b,c,d=L[i],L[(i+1)%n],I[(i+1)%n],I[i]
        if math.dist(a,b)<1e-6: continue
        P.poly("側溝",[(*b,-.05),(*a,-.05),(*a,z),(*b,z)]); P.poly("側溝",[(*a,z+.001),(*b,z+.001),(*c,z+.001),(*d,z+.001)][::-1 if _sign(a,b,c)<0 else 1])
def _sign(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def men(P,m,A,z):
    """へこみのある形の面を、三角に分けて張る"""
    from mathutils import Vector; from mathutils.geometry import tessellate_polygon
    for t in tessellate_polygon([[Vector((x,y,0)) for x,y in A]]):
        q=[A[i] for i in t]; P.poly(m,[(x,y,z) for x,y in(q if _sign(*q)>0 else q[::-1])])
class Yuka:
    """道に書く字。o は書き始め、f は読む人の進む向き"""
    def __init__(s,P,o,f): s.P,s.o,s.f,s.l=P,o,f,(-f[1],f[0])
    def poly(s,m,A): s.P.poly(m,[(s.o[0]+s.l[0]*x+s.f[0]*z,s.o[1]+s.l[1]*x+s.f[1]*z,.0125+y) for x,y,z in A])
def sen(P,a,b,w=.12,m="線",z=.0122):
    l=math.dist(a,b) or 1; x,y=-(b[1]-a[1])/l*w/2,(b[0]-a[0])/l*w/2; P.poly(m,[(a[0]-x,a[1]-y,z),(b[0]-x,b[1]-y,z),(b[0]+x,b[1]+y,z),(a[0]+x,a[1]+y,z)])
def ya(P,x,y,f):
    T=Yuka(P,(x,y),f); T.poly("線",[(.075,0,0),(-.075,0,0),(-.075,0,2.2),(.075,0,2.2)]); T.poly("線",[(.34,0,2.2),(-.34,0,2.2),(0,0,3.4)])
# ---- バス。前は +y、乗り降りは左（-x）
BUS=(("オカノマチ","バス_緑"),("ダンチ","バス_緑"),("ビョウイン","バス_緑"))
def bus(P,x,y,a=0.,yuki=0): t=yuki%len(BUS); share.MARU[f"路線バス{t}"]=32; share.put(P,f"路線バス{t}",lambda Q:_bus(Q,*BUS[t]),x,y,0,a)
def _bus(Q,name,c):
    W,E,G=1.2,4.6,"バス_白"; K=((.40,G),(.92,c),(1.16,G),(2.52,G),(2.74,G),(2.88,G),(2.93,None)); f=(0,0,0,0,.05,.22,.55); D=((-E,.10,.05),(-E+.10,.03,.01),(-E+.28,0,0),(E-.30,0,0),(E-.10,.035,.01),(E,.12,.05))
    ring=lambda y,e,h:[(W-e-(k if i<6 else .55),y,z-(h if i>3 else 0)) for i,((z,_),k) in enumerate(zip(K,f))]; S=[ring(*d) for d in D]
    two=lambda m,A:(Q.poly(m,A),Q.poly(m,[(-u,v,w) for u,v,w in A[::-1]]))
    for A,B in zip(S,S[1:]):
        for i in range(6): two(K[i][1],[A[i],B[i],B[i+1],A[i+1]])
        Q.poly(G,[A[6],B[6],(-B[6][0],*B[6][1:]),(-A[6][0],*A[6][1:])])
    for q,o in((S[0],-1),(S[-1],1)):
        for i in range(6): a,b=q[i],q[i+1]; A=[(-a[0],*a[1:]),a,b,(-b[0],*b[1:])]; Q.poly(K[i][1],A if o<0 else A[::-1])
    Q.box("車_樹脂",-1.08,1.08,-E+.1,E-.1,.26,.42)
    X=W+.003; B="車_樹脂"                                                      # 横の窓。黒い帯の中に硝子
    door={-1:((3.02,3.98),(-.75,.55)),1:()}
    for s in(-1,1):
        def pn(m,a,b,z0,z1,e): Q.side(m,a,b,z0,z1,s*(X+e),s)
        pn(B,-4.05,4.22,1.30,2.36,0); U=[-4.0+1.33*i for i in range(6)]+[4.17]
        for a,b in zip(U,U[1:]):
            if any(a<v-.05 and b>u+.05 for u,v in door[s]): 
                for u,v in door[s]: 
                    if u-a>.35 and u<b: pn("車_窓",a+.03,u-.09,1.35,2.31,.003)
                    if b-v>.35 and v>a: pn("車_窓",v+.09,b-.03,1.35,2.31,.003)
                continue
            pn("車_窓",a+.03,b-.03,1.35,2.31,.003); pn("車_銀",a+.03,b-.03,1.975,1.995,.006); pn("車_銀",(a+b)/2-.012,(a+b)/2+.012,1.35,1.975,.006)
        for u,v in door[s]:                                                   # 折り戸
            pn(B,u-.05,v+.05,.40,2.42,.005); n=2; [pn("車_窓",u+(v-u)*i/n+.045,u+(v-u)*(i+1)/n-.045,.52,2.30,.008) for i in range(n)]; [pn("車_銀",u+(v-u)*(i+.5)/n-.01,u+(v-u)*(i+.5)/n+.01,1.0,1.5,.012) for i in range(n)]
        if s<0: pn("看板_白",.95,2.0,1.02+.38,1.40+.38,.009); pn("鉄",1.0,1.95,1.70,1.74,.011); [pn("鉄",1.0,1.6+.1*i,1.62-.09*i,1.65-.09*i,.011) for i in range(3)]      # 横の行き先
        for y in(-2.55,2.42):                                                 # 車輪
            A=[(y+.60*math.cos(math.pi*i/14),.47+.60*math.sin(math.pi*i/14)) for i in range(15)]; Q.poly(B,[(s*(X+.004),u,max(.40,v)) for u,v in[(y+.60,.40)]+A+[(y-.60,.40)]][::s]); n=20; C=lambda r,k:[(s*k,y+r*math.cos(math.tau*i/n),.47+r*math.sin(math.tau*i/n)) for i in range(n)][::s]
            Q.poly("タイヤ",C(.47,W+.02)); Q.poly("車_銀",C(.285,W+.026)); Q.poly("車_樹脂",C(.262,W+.029)); Q.poly("鉄_灰",C(.235,W+.032)); Q.poly("車_銀",C(.09,W+.05)); [Q.poly("車_銀",[(s*(W+.036),y+.155*math.cos(g)+.022*math.cos(h),.47+.155*math.sin(g)+.022*math.sin(h)) for h in[math.tau*j/6 for j in range(6)]][::s]) for g in[math.tau*i/8 for i in range(8)]]
        Q.box("橙",*sorted((s*W,s*(W+.03))),3.05 if s>0 else 2.86,3.17 if s>0 else 2.98,1.02,1.08,bottom=True)
        bar(Q,"車_樹脂",(s*1.02,E-.02,2.45),(s*1.24,E+.22,2.40),.016,5); bar(Q,"車_樹脂",(s*1.24,E+.22,2.40),(s*1.24,E+.22,2.28),.016,5); Q.box("車_樹脂",s*1.24-.09,s*1.24+.09,E+.17,E+.25,1.92,2.28,bottom=True); Q.front("鏡",s*1.24-.075,s*1.24+.075,1.94,2.26,E+.168,-1)
    y=E+.003                                                                 # 前
    Q.front(B,-1.04,1.04,1.18,2.66,y); Q.front("車_窓",-1.0,-.015,1.24,2.30,y+.003); Q.front("車_窓",.015,1.0,1.24,2.30,y+.003); Q.front("車_黒",-.82,.82,2.37,2.62,y+.003); h=min(.17,1.45/len(name)); omote.text(Q,"黄",name,omote.width(name,h)/2,2.495+h/2,h,y+.006,bold=.12)
    [Q.poly("車_樹脂",[(u,y+.02,1.20),(u+.03,y+.02,1.20),(u+.36,y+.02,1.86),(u+.335,y+.02,1.86)][::-1]) for u in(-.75,.18)]
    for s in(-1,1):
        n=14; [Q.poly(m,[(s*.78+r*math.cos(math.tau*i/n),y+e,.76+r*math.sin(math.tau*i/n)) for i in range(n)][::-1]) for m,r,e in(("車_樹脂",.135,.002),("前照灯",.11,.005))]; Q.front("橙",*sorted((s*.92,s*1.04)),.70,.82,y+.003)
    Q.box("車_樹脂",-1.1,1.1,E-.05,E+.05,.34,.56,bottom=True); Q.front("札_白",-.165,.165,.60,.765,y+.004); [Q.front("札_緑字",u,u+.036,.625,.70,y+.007) for u in(-.11,-.05,.03,.09)]; Q.front("札_緑字",-.08,.08,.72,.745,y+.007)
    y=-E-.003                                                                # 後ろ
    Q.front(B,-.98,.98,1.42,2.36,y,-1); Q.front("車_窓",-.94,.94,1.46,2.32,y-.003,-1); Q.box("車_樹脂",-1.1,1.1,-E-.05,-E+.05,.34,.56,bottom=True); Q.front("鉄_灰",-.55,.55,.60,.90,y,-1); [Q.front("車_樹脂",-.52,.52,.63+.055*i,.65+.055*i,y-.003,-1) for i in range(5)]
    for s in(-1,1): Q.front("尾灯",*sorted((s*.80,s*.96)),.98,1.32,y,-1); Q.front("橙",*sorted((s*.80,s*.96)),.84,.96,y,-1); Q.front("前照灯",*sorted((s*.80,s*.96)),.72,.82,y,-1)
    Q.box("車_銀",-.55,.55,-2.6,-.9,2.92,3.06,G)                                 # 屋根の冷房
def taxi(P,x,y,a,r):
    import kuruma; c=r.choice(("車_黒","車_白","車_えんじ")); kuruma.put(P,"セダン",c,x,y,a,r)
    def ando(Q): Q.box("看板灯_黄",-.17,.17,-.07,.07,1.465,1.60,bottom=True); Q.box("車_樹脂",-.19,.19,-.09,.09,1.44,1.468); [omote.text(_hiru(Q,g),"看板_赤","ナシ",omote.width("ナシ",.09)/2,1.58,.09,.074,bold=.14) for g in(1,-1)]
    share.put(P,"タクシーの行灯",ando,x,y,0,a)
class _hiru:
    """裏返さずに半回転した面"""
    def __init__(s,Q,g): s.Q,s.g=Q,g
    def poly(s,m,A): s.Q.poly(m,[(x*s.g,y*s.g,z) for x,y,z in A])
# ---- 屋根つきの乗り場。まん中が原点で、+y が車道
def noriba(l,d,c,text):
    def make(Q):
        n=max(2,round(l/3.4)); z=2.62
        for i in range(n+1): x=-l/2+.35+(l-.7)*i/n; Q.box("鉄_灰",x-.05,x+.05,-d/2+.12,-d/2+.22,0,z); bar(Q,"鉄_灰",(x,-d/2+.17,z-.02),(x,d/2-.12,z+.16),.045,6); bar(Q,"鉄_灰",(x,-d/2+.17,z-.75),(x,d/2-.9,z+.08),.025,5)
        for i in range(n): a,b=-l/2+.05+(l-.1)*i/n,-l/2+.05+(l-.1)*(i+1)/n; Q.box("鉄板_灰",a,b-.03,-d/2,d/2,z+.19,z+.215,bottom=True)
        Q.box("鉄_灰",-l/2,l/2,d/2-.03,d/2+.03,z+.02,z+.26,bottom=True); Q.front(c,-l/2+.05,l/2-.05,z+.03,z+.25,d/2+.032); h=.15; omote.text(Q,"看板_白",text,omote.width(text,h)/2,z+.215,h,d/2+.035,bold=.13); Q.box("鉄_灰",-l/2,l/2,-d/2-.03,-d/2+.03,z+.0,z+.2,bottom=True); drum(Q,"鉄_灰",-l/2+.35,-d/2+.08,.035,.035,0,z,6)
        for i in range(n):                                                    # うしろの硝子の衝立と、時刻表
            a=-l/2+.35+(l-.7)*i/n; b=-l/2+.35+(l-.7)*(i+1)/n
            if i%2==0: Q.box("鉄_灰",a+.05,b-.05,-d/2+.15,-d/2+.19,.32,.37,bottom=True); Q.box("鉄_灰",a+.05,b-.05,-d/2+.15,-d/2+.19,2.0,2.05,bottom=True); Q.front("硝子",a+.05,b-.05,.37,2.0,-d/2+.17)
        [share_bench(Q,-l/2+.35+(l-.7)*(i+.5)/n,-d/2+.62) for i in range(0,n,2)]
    return make
def share_bench(Q,x,y): [Q.box("鉄_灰",x+u-.03,x+u+.03,y-.18,y+.18,0,.40) for u in(-.7,.7)]; [Q.box("布_青",x-.92+.47*i,x-.50+.47*i,y-.2,y+.2,.40,.44,bottom=True) for i in range(4)]; [Q.box("布_青",x-.92+.47*i,x-.50+.47*i,y-.24,y-.2,.44,.74,bottom=True) for i in range(4)]
def hyou(Q):
    """乗り場の丸い札と時刻表"""
    drum(Q,"側溝",0,0,.24,.22,0,.1,12); drum(Q,"鉄_灰",0,0,.03,.03,.1,2.55,8)
    for g in(1,-1):
        T=_hiru(Q,g); C=[(.29*math.cos(math.tau*i/24),.29*math.sin(math.tau*i/24)) for i in range(24)]; T.poly("バス_緑",[(x,.022,2.3+z) for x,z in C][::-1]); T.poly("看板_白",[(-.27,.024,2.19),(.27,.024,2.19),(.27,.024,2.41),(-.27,.024,2.41)][::-1]); omote.text(T,"バス_緑","バス",omote.width("バス",.17)/2,2.385,.17,.026,bold=.14)
        T.poly("看板_白",[(-.3,.03,1.05),(.3,.03,1.05),(.3,.03,1.95),(-.3,.03,1.95)][::-1]); T.poly("バス_緑",[(-.28,.032,1.82),(.28,.032,1.82),(.28,.032,1.93),(-.28,.032,1.93)][::-1]); r=R("時刻",g)
        for i in range(14): z=1.76-.048*i; T.poly("鉄",[(.20,.033,z),(.26,.033,z),(.26,.033,z+.022),(.20,.033,z+.022)][::-1]); [T.poly("鉄",[(.13-.065*j,.033,z+.003),(.165-.065*j,.033,z+.003),(.165-.065*j,.033,z+.019),(.13-.065*j,.033,z+.019)][::-1]) for j in range(r.randint(1,5) if i<13 else 0)]
    Q.box("鉄_灰",-.32,.32,-.028,.028,1.03,1.97,bottom=True)
def annai(Q):
    """案内図。この街の大まかな形: 北の丘、駅、線路、川"""
    [Q.box("木",s*1.0-.05,s*1.0+.05,-.05,.05,0,2.1) for s in(-1,1)]; Q.box("木",-1.15,1.15,-.12,.12,2.1,2.18,bottom=True); Q.box("鉄_灰",-.95,.95,-.03,.03,.72,2.02,bottom=True); q=lambda m,A,e:Q.poly(m,[(x,.031+e,z) for x,z in A][::-1])
    q("看板_白",[(-.91,.76),(.91,.76),(.91,1.98),(-.91,1.98)],0); q("看板_緑",[(-.91,1.86),(.91,1.86),(.91,1.98),(-.91,1.98)],.001); omote.text(Q,"看板_白","ナシノ",omote.width("ナシノ",.085)/2,1.962,.085,.0335,bold=.13)
    q("畳",[(-.88,.80),(.88,.80),(.88,1.82),(-.88,1.82)],.001); q("葉_明",[(-.88,1.34),(-.4,1.40),(.05,1.30),(.05,1.82),(-.88,1.82)],.002); q("葉_明",[(.45,1.44),(.88,1.36),(.88,1.82),(.38,1.82)],.002)
    for A,w,m in((((-.88,.93),(-.3,.90),(.2,.96),(.88,.88)),.05,"看板_青"),(((-.88,1.26),(-.2,1.20),(.3,1.21),(.88,1.12)),.012,"鉄"),(((.08,1.20),(.05,1.02),(.02,.82)),.028,"看板_白"),(((-.88,1.08),(0,1.06),(.88,1.0)),.028,"看板_白"),(((.10,1.22),(.16,1.5),(.02,1.80)),.022,"看板_白"),(((-.88,1.52),(-.2,1.56),(.5,1.5),(.88,1.6)),.02,"看板_白"),(((-.55,1.27),(-.6,1.8)),.018,"看板_白"),(((.6,1.17),(.62,1.78)),.018,"看板_白")):
        for (a,b),(c,d) in zip(A,A[1:]): l=math.dist((a,b),(c,d)); u,v=-(d-b)/l*w/2,(c-a)/l*w/2; q(m,[(a+u,b+v),(a-u,b-v),(c-u,d-v),(c+u,d+v)][::1 if _sign((a+u,b+v),(a-u,b-v),(c-u,d-v))>0 else -1],.0035)
    q("看板_赤",[(.02,1.185),(.16,1.185),(.16,1.235),(.02,1.235)],.005); [q(("看板_青","橙","看板_赤")[i%3],[(x-.022,z-.022),(x+.022,z-.022),(x+.022,z+.022),(x-.022,z+.022)],.005) for i,(x,z) in enumerate(((-.5,1.12),(.35,1.02),(-.2,1.62),(.7,1.5),(-.7,.98),(.3,1.6)))]
def nashi(Q):
    """石の梨。この街の名前の、丸い和梨。みかげ石の台の上"""
    Q.box("側溝",-1.3,1.3,-1.3,1.3,0,.16); Q.box("段石",-.62,.62,-.62,.62,.16,1.0); Q.box("側溝",-.70,.70,-.70,.70,1.0,1.08,bottom=True); Q.front("看板_白",-.34,.34,.45,.72,.625); omote.text(Q,"鉄","ナシノ",omote.width("ナシノ",.15)/2,.665,.15,.628,bold=.11)
    n=24; V=[(.0,1.12),(.20,1.09),(.42,1.14),(.60,1.30),(.70,1.52),(.71,1.72),(.63,1.88),(.46,2.10),(.27,2.17),(.13,2.15),(.0,2.09)]
    for (a,b),(c,d) in zip(V,V[1:]):
        for i in range(n):
            u,v=math.tau*i/n,math.tau*(i+1)/n; A=[(a*math.cos(u),a*math.sin(u),b),(a*math.cos(v),a*math.sin(v),b),(c*math.cos(v),c*math.sin(v),d),(c*math.cos(u),c*math.sin(u),d)]; A=[p for j,p in enumerate(A) if j==0 or math.dist(p,A[j-1])>1e-6]; Q.poly("歩道",A[:-1] if math.dist(A[0],A[-1])<1e-6 else A)
    [bar(Q,"鉄",p,q,.035,7) for p,q in(((0,0,2.08),(.02,.02,2.27)),((.02,.02,2.27),(.09,.03,2.44)))]
def tokei(Q):
    """時計の柱。4つの面。針は10時8分"""
    drum(Q,"側溝",0,0,.35,.33,0,.25,12); drum(Q,"鉄_灰",0,0,.095,.075,.25,3.7,12); Q.box("鉄_灰",-.42,.42,-.42,.42,3.7,4.54,bottom=True); Q.box("鉄_灰",-.48,.48,-.48,.48,4.54,4.6,bottom=True)
    for k in range(4):
        a=math.pi/2*k; c,s=math.cos(a),math.sin(a); F=lambda m,A,e:Q.poly(m,[(x*c-(.421+e)*s,x*s+(.421+e)*c,4.12+z) for x,z in A][::-1]); F("看板_白",[(.36*math.cos(math.tau*i/28),.36*math.sin(math.tau*i/28)) for i in range(28)],0)
        for i in range(12): g=math.tau*i/12; u,v=math.sin(g),math.cos(g); F("鉄",[(u*r+v*w,v*r-u*w) for r,w in((.29,-.012),(.29,.012),(.34,.012),(.34,-.012))][::-1],.002)
        for g,l,w in((math.tau*(10+8/60)/12,.18,.018),(math.tau*8/60,.29,.012)): u,v=-math.sin(g),math.cos(g); F("鉄",[(-u*.04+v*w,-v*.04-u*w),(-u*.04-v*w,-v*.04+u*w),(u*l-v*w*.6,v*l+u*w*.6),(u*l+v*w*.6,v*l-u*w*.6)][::-1],.004)
def tsutsuji(Q,k):
    """丸く刈り込んだツツジ。中の暗いかたまりに、小さい葉を出す"""
    import ki; r=R("ツツジ",k); f=lambda a,b,e=1.:(.50*e*math.cos(a)*math.cos(b)**.8*(1+.05*math.sin(3*a+k)),.50*e*math.sin(a)*math.cos(b)**.8*(1+.05*math.cos(2*a+k)),.10+.46*e*math.sin(b)); n=14
    for j in range(4):
        for i in range(n): a,b=math.tau*i/n,math.tau*(i+1)/n; u,v=math.pi/2*j/4,math.pi/2*(j+1)/4; Q.poly("葉_暗",[f(a,u,.88),f(b,u,.88),f(b,v,.88),f(a,v,.88)] if j<3 else [f(a,u,.88),f(b,u,.88),(0,0,.10+.46*.88)])
    for _ in range(1050):
        a,b=r.uniform(0,math.tau),math.asin(r.uniform(-.12,1)); b=max(-.2,b); g=ki.unit((math.cos(a)*math.cos(b)+r.gauss(0,.45),math.sin(a)*math.cos(b)+r.gauss(0,.45),math.sin(b)+r.gauss(0,.45))); q=r.random()+max(0,b)*.12; ki.leaf(Q,"葉_明" if q>.93 else "生垣" if q>.16 else "葉_暗",f(a,max(0,b),r.uniform(.93,1.03)) if b>=0 else (*f(a,0)[:2],.10+b*.4),g,r.uniform(.026,.040),r,.1)
def saku(P,a,b,z):
    l=math.dist(a,b); n=max(1,round(l/2)); Q=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]; [drum(P,"柵",*q,.03,.03,z,z+.8,6) for q in Q]; [bar(P,"柵",(*a,z+h),(*b,z+h),.022,5) for h in(.36,.76)]
def lamp(P,x,y,z,a):
    drum(P,"柵",x,y,.085,.055,z,z+7.2,10); c,s=math.cos(a),math.sin(a)
    for g in(1,-1): bar(P,"柵",(x,y,z+7.1),(x+g*c*1.5,y+g*s*1.5,z+7.4),.032); u,v=x+g*c*1.75,y+g*s*1.75; Q=kit.Put(P.M,*P.p(u,v,0)[:2],math.atan2(P.s,P.c)+a,P.z); Q.box("街灯",-.32,.32,-.12,.12,z+7.33,z+7.43,bottom=True); michi.LAMPS.append((*P.p(u,v,z+7.3),1))
def hiroba(P,l,w,d,r,L):
    import kuruma; r=R("駅前広場"); loc=lambda p:((p[0]-P.x)*P.c+(p[1]-P.y)*P.s,-(p[0]-P.x)*P.s+(p[1]-P.y)*P.c); O=[]
    for q in map(loc,l["p"]):
        if not O or math.dist(q,O[-1])>.05: O.append(q)
    O=O[:-1] if math.dist(O[0],O[-1])<.05 else O; P.M.quad("道",[(q[0],q[1],l["z"]) for q in l["p"]])
    i=min(range(len(O)),key=lambda i:math.dist(O[i],(-1.1,20.6))); O=O[i:]+O[:i]; o,e=O[0],O[-1]                       # 駅前通りの口の、東の角 o から、ふちを一回りして西の角 e へ
    m=lambda t:(o[0]+(e[0]-o[0])*t,o[1]+(e[1]-o[1])*t); A,B=m(.1625),m(.8375); f=(-(o[1]-e[1])/math.dist(o,e),-(e[0]-o[0])/math.dist(o,e))      # f は広場へ入る向き
    X0,X1,Y0,Y1=-25.5,27.6,-9.3,13.0; K=fillet([B,(B[0]+f[0]*3.2,Y1),(25.6,Y1),(29.2,Y0),(X0,Y0),(X0,14.6),(A[0]+f[0]*5.2,14.6),A],[0,2.2,4.5,5.5,5.5,4.5,3.4,0]); men(P,"歩道",O+K,H); fuchi(P,K,H,False)
    isl=fillet([(-17.6,-1.6),(18.6,-1.6),(16.6,6.8),(-17.6,6.8)],[4,4,4,4],8); men(P,"歩道",isl,H); fuchi(P,isl,H,True)
    if L<2: return
    U=lambda x,y,a=0.,z=0.: kit.Put(P.M,*P.p(x,y,0)[:2],math.atan2(P.s,P.c)+a,P.z+z)
    # 白線
    u=(-f[1],f[0]); M=m(.5); k=-4.75
    while k<4.7: a=(M[0]+u[0]*(k+.22)+f[0]*.5,M[1]+u[1]*(k+.22)+f[1]*.5); sen(P,a,(a[0]+f[0]*3,a[1]+f[1]*3),.45); k+=.92
    for a,b,n in(((22,-5.6),(-17,-5.6),11),((-21.7,-2),(-21.7,8.5),3),((-15,10.4),(-3,10.4),3)): [sen(P,(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n),(a[0]+(b[0]-a[0])*(i+.55)/n,a[1]+(b[1]-a[1])*(i+.55)/n)) for i in range(n)]
    for x0,x1 in((-20.6,-8.4),): [sen(P,p,q,.12) for p,q in(((x0,Y0+.35),(x0,-6.1)),((x0,-6.1),(x1,-6.1)),((x1,-6.1),(x1,Y0+.35)))]
    [sen(P,p,q,.12) for p,q in(((13.2,Y0+.35),(13.2,-6.7)),((13.2,-6.7),(26.4,-6.7)))]; [sen(P,p,q,.12) for p,q in(((X0+.35,-2.2),(-22.3,-2.2)),((-22.3,-2.2),(-22.3,9.4)),((-22.3,9.4),(X0+.35,9.4)))]
    T=Yuka(P,(-1.2,-7.4),(-1,0)); omote.text(T,"線","バス",1.0,2.0,1.35,0,w=.62,bold=.11); [ya(P,*q) for q in((6,-3.6,(-1,0)),(-19.6,1.5,(0,1)),(22.4,4.5,(.12,-.99)),(-6,8.7,(1,0)))]
    # 島。芝と低い植え込み、木、石の梨、時計
    bed=offset(isl,1.15,True); men(P,"芝",bed,H+.03); fuchi(P,bed,H+.09,True,.1)
    michi_tree=lambda x,y,h:(michi.leafy(P,x,y,h,r,1,1) if L>=3 else __import__("shisetsu").trees(P,L,[(x,y)],r,(5,7),1)); [michi_tree(x,y,h) for x,y,h in((-12.6,2.4,6.4),(-6.6,3.4,5.6),(8.2,2.0,6.0),(13.4,3.0,5.4))]
    F="TOWN_駅前の噴水"
    if parts.has(F): parts.rust(F,"石"); parts.on(P,F,0,2.6,H)
    else: share.MARU["石の梨"]=40; share.put(P,"石の梨",nashi,0,2.6,H,0)
    share.put(P,"駅前の時計",tokei,4.6,2.6,H,0); [lamp(P,x,2.6,H,0) for x in(-9.6,10.9)]
    share.put(P,"バス乗り場の屋根",noriba(12,2.1,"バス_緑","バスノリバ"),-14.6,Y0-1.7,H,0); share.put(P,"タクシー乗り場の屋根",noriba(6.8,1.9,"看板_青","タクシー"),17.6,Y0-1.6,H,0)
    bus(P,-14.4,Y0+1.62,math.pi/2,0); bus(P,X0+1.62,3.4,0,1)
    if L<3: return
    tsu=offset(bed,.62,True); q=0.                                            # ふちのツツジの植え込みと、梨のまわりの花
    for a,b in zip(tsu,tsu[1:]+tsu[:1]):
        l=math.dist(a,b)
        while q<l: t=q/l; k=r.randrange(3); o=share.put(P,f"刈り込んだツツジ{k}",lambda Q:tsutsuji(Q,k),a[0]+(b[0]-a[0])*t+r.uniform(-.07,.07),a[1]+(b[1]-a[1])*t+r.uniform(-.07,.07),H+.02,r.uniform(0,6.28),r.uniform(.85,1.1)); q+=r.uniform(.74,.9)
        q-=l
    [share.put(P,f"刈り込んだツツジ{i%3}",lambda Q:tsutsuji(Q,i%3),2.05*math.cos(math.tau*i/14),2.6+2.05*math.sin(math.tau*i/14),H+.02,i,.62) for i in range(14)]; import kusa; [kusa.tuft(P,r.uniform(-15,15),r.uniform(.4,4.8),r,r.choice((.5,.7)),H+.03) for _ in range(26)]
    [share.put(P,"停留所の札",hyou,x,y,H,a) for x,y,a in((-21.2,Y0-.75,math.pi/2),(X0-.75,8.2,0))]; share.put(P,"駅前の案内図",annai,-8.9,-13.2,H,0)
    [taxi(P,x,Y0+1.35,math.pi/2,r) for x in(15.8,21.4)]; kuruma.put(P,"ミニバン","車_銀",X1-.15,2.6,math.pi+.36*.45,r)
    # 点字ブロック、柵、植え込みの箱、ベンチ、自転車を止めない札
    [P.box("黄",a,b,Y0-.72,Y0-.42,H,H+.005) for a,b in((-20.6,-8.6),(13.4,21.8))]; P.box("黄",-8.6,13.4,-12.3,-12.0,H,H+.005); [P.box("黄",x,x+.3,-12.3,Y0-.42,H,H+.005) for x in(-8.6,13.4)]
    for a,b in(((-7.4,Y0+.0),(12.4,Y0+.0)),((X0,-4.2),(X0,-2.6)),((X0,9.8),(X0,10.6)),((-19.5,14.6),(-3.6,14.6)),((13.8,Y1),(21.2,Y1))): n=(0,-.3) if a[1]==Y0 else(0,.3) if a[1]>12 else(-.3,0); saku(P,(a[0]+n[0],a[1]+n[1]),(b[0]+n[0],b[1]+n[1]),H)
    for x,y,a in((-27.9,-7,0),(-27.9,12.4,0),(16.4,16.2,1),(-6.4,18.6,1),(-14,18.6,1),(30.6,-9.5,0)):
        Q=U(x,y,0 if a else math.pi/2,H); Q.box("タイル_茶",-1.1,1.1,-.35,.35,0,.5,"土"); [share.put(Q,f"刈り込んだツツジ{i%3}",lambda K:tsutsuji(K,i%3),-.75+.5*i,0,.46,i*1.7,.6) for i in range(4)]
    import shisetsu; [share.put(P,"ベンチ",shisetsu.bench,x,y,H,a) for x,y,a in((-10.6,17.4,math.pi),(-17.6,17.4,math.pi),(-3.4,-.95,0),(2.6,-.95,0))]
