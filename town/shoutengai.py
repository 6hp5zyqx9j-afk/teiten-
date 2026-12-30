"""本町の商店街。梨野街道の、店の多い約500m（線路の南から、横丁の先まで）
   昭和30年代に商店会が立てた、すずらんの形の街灯と、両はしの入口の門。屋根は無い（梨野の大きさでは、アーケードは不自然）
   街灯の柱には、町の名と、梨の花の飾り。飾りは色があせている"""
import math,random
import kit,city,michi,omote,tenpo,yokocho,mise2
from michi import bar,drum,Way
from ichiba import at
Y0,Y1=-392,166; STEP=15.; _T=[]
def touri():
    """商店街になる道の番号（南から順）"""
    if not _T: _T.extend(sorted((r.no for r in city.roads() if getattr(r,"name","")=="梨野街道" and Y0<r.at(r.L/2)[1]<Y1),key=lambda n:city.roads()[n].at(0)[1]))
    return _T
def suzuran(P,x,y,z,r=.115):
    """下を向いた、すずらんの形の白い灯"""
    n=12; Q=[(.035,.0),(.075,-.045),(.105,-.12),(r,-.20),(.125,-.245)]
    for (a,u),(b,v) in zip(Q,Q[1:]): [P.poly("街灯",[(x+a*math.cos(math.tau*i/n),y+a*math.sin(math.tau*i/n),z+u),(x+b*math.cos(math.tau*i/n),y+b*math.sin(math.tau*i/n),z+v),(x+b*math.cos(math.tau*(i+1)/n),y+b*math.sin(math.tau*(i+1)/n),z+v),(x+a*math.cos(math.tau*(i+1)/n),y+a*math.sin(math.tau*(i+1)/n),z+u)][::-1]) for i in range(n)]
    P.poly("街灯",[(x+.12*math.cos(-math.tau*i/n),y+.12*math.sin(-math.tau*i/n),z-.235) for i in range(n)]); drum(P,"看板_緑",x,y,.055,.03,z-.01,z+.05,10)
def tou(P,s,r):
    """街灯1本。道の上へ2つ、店の側へ1つ、灯が出る。s は柱の立つ側"""
    m="看板_緑"; drum(P,"側溝",0,0,.17,.15,-.1,.10,12); drum(P,m,0,0,.085,.075,.1,.9,12); drum(P,m,0,0,.055,.042,.9,4.65,12); drum(P,m,0,0,.095,.095,.88,.94,12); tenpo.ball(P,"看板_黄",0,0,4.74,.07,1.,8)
    for dx,dy in((.0,-s*.78),(.55,-s*.30),(-.55,-s*.30)):
        q=[(dx*t,dy*t,4.15+.62*math.sin(math.pi*.62*t)-.05*t) for t in[i/7 for i in range(8)]]; [bar(P,m,a,b,.017,7) for a,b in zip(q,q[1:])]; suzuran(P,q[-1][0],q[-1][1],q[-1][2]-.05)
    michi.LAMPS.append((*P.p(0,-s*.6,4.0),0))
    for o in(1,-1):                                                                 # 町の名の板。道の両方から読める
        Q=at(P,0,-s*.36,o*math.pi/2); o>0 and(Q.box("看板_白",-.17,.17,-.012,.012,2.75,3.75,bottom=True), Q.box(m,-.18,.18,-.014,.014,3.75,3.80,bottom=True), Q.box(m,-.18,.18,-.014,.014,2.70,2.75,bottom=True)); omote.text(Q,"看板_緑","ホンチョウ",.09,3.70,.17,.0135,down=True,bold=.15)
    [bar(P,"車_銀",(0,0,z),(0,-s*.54,z),.008,5) for z in(3.78,2.72)]
    for k in range(2):                                                              # あせた梨の花の飾り
        a=k*math.pi+.5; b=(.38*math.cos(a),.38*math.sin(a),3.9+.18*k); bar(P,"幹",(0,0,3.7),b,.008,4)
        for i in range(9): t=.3+.08*i; x,y,z=(b[0]*t+r.gauss(0,.05),b[1]*t+r.gauss(0,.05),3.7+(b[2]-3.7)*t+r.gauss(0,.05)); [P.poly("看板_白" if i%3 else "葉_明",[(x,y,z),(x+.05*math.cos(q),y+.05*math.sin(q),z+.012),(x+.055*math.cos(q+.7),y+.055*math.sin(q+.7),z),(x+.03*math.cos(q+1.1),y+.03*math.sin(q+1.1),z-.01)][::e]) for q in[1.257*j for j in range(5)] for e in(1,-1)]
def mon(P,w):
    """入口の門。鉄の柱と、山形の看板。裏表とも読める"""
    X=w/2+.42; m="看板_緑"
    for o in(-1,1):
        [bar(P,m,(dx,o*X,0),(dx,o*X,6.3),.06,10) for dx in(-.22,.22)]; P.box("側溝",-.38,.38,*sorted((o*(X-.2),o*(X+.2))),-.1,.35); [bar(P,m,(-.22,o*X,z),(.22,o*X,z+.55),.018,6) for z in[.6+.8*i for i in range(7)]]; [bar(P,m,(.22,o*X,z),(-.22,o*X,z+.55),.018,6) for z in[1.0+.8*i for i in range(6)]]
    n=16; f=lambda t,k:(k,-X+2*X*t,5.15+.85*math.sin(math.pi*t))                                    # 下の弧
    for k in(-.22,.22):
        for i in range(n): a,b=f(i/n,k),f((i+1)/n,k); bar(P,m,a,b,.035,7); bar(P,m,(k,a[1],6.95),(k,b[1],6.95),.035,7) if 1<=i<n-1 else 0; bar(P,m,a,(k,a[1],6.95),.014,5) if 1<=i<n else 0
    t="ホンチョウショウテンガイ"
    for o in(1,-1):
        Q=at(P,0,0,-o*math.pi/2); W=X-.55; Q.box("看板_白",-W,W,.23,.27,6.02,6.92,bottom=True); Q.box("看板_赤",-W,W,.272,.276,6.02,6.12,bottom=True); h=min(.56,(2*W-.4)/omote.width(t,1)); omote.text(Q,"看板_緑",t,omote.width(t,h)/2,6.53+h/2,h,.274,bold=.16); [tenpo.ball(Q,"看板灯_白",-W+.1+(2*W-.2)*i/14,.30,6.96,.035,1.,6) for i in range(15)]
    michi.LAMPS.append((*P.p(0,0,5.9),0))
_J={}
def jama(way):
    """この道ばたで、街灯を立てられない所。[(道の右左, 道にそった場所, 半分の幅)]。電柱、店の入口、敷地の門"""
    if way.no in _J: return _J[way.no]
    N=[(way.at(way.L*i/200),way.L*i/200) for i in range(201)]; O=[]
    def add(x,y,h):
        (p,q)=min(N,key=lambda n:(n[0][0]-x)**2+(n[0][1]-y)**2); e=way.at(min(q+.1,way.L)); f=way.at(max(q-.1,0)); c=(e[0]-f[0])*(y-p[1])-(e[1]-f[1])*(x-p[0]); d=math.hypot(p[0]-x,p[1]-y); (d<way.w/2+3) and O.append((1 if c>0 else -1,q,h))
    for l in city.chizu()["敷地"]:
        if l.get("e")==way.no: x,y,a,w,d=l["r"]; add(x-d/2*math.sin(a),y+d/2*math.cos(a),min(1.7,w*.3))
    for c in city.chizu()["電柱"]: [add(p[0],p[1],1.4) for p in c if min((n[0][0]-p[0])**2+(n[0][1]-p[1])**2 for n in N[::20])<900]
    _J[way.no]=O; return O
def yokeru(way,q,s):
    """じゃまの無い、いちばん近い場所"""
    O=[o for o in jama(way) if o[0]==s]; c=[q+.5*i for i in range(-12,13) if 1.<q+.5*i<way.L-1.]
    return min(c,key=lambda t:abs(t-q)+30*sum(max(0,o[2]-abs(o[1]-t)) for o in O)) if c else None
def tatsu(M,way,a,b):
    """道の a〜b の間に、街灯と門を立てる"""
    T=touri()
    if way.no not in T: return
    i=T.index(way.no); q0=sum(city.roads()[n].L+7 for n in T[:i]); q=(-q0)%STEP; k=round((q0+q)/STEP); O=city.roads(); w=way.w/2
    fwd=way.at(way.L)[1]>way.at(0)[1]
    while q<way.L-1.:
        s=1 if k%2 else -1; t=yokeru(way,q,s)
        if t is not None and a<=t<b: tou(Way(M,way,t,s*(w+.10)),s,random.Random(f"すずらん{way.no}{k}"))
        q+=STEP; k+=1
    for no,e in((T[0],7.),(T[-1],-7.)):
        if way.no==no: q=(e if e>0 else way.L+e) if fwd else (way.L-e if e>0 else -e); (a<=q<b) and mon(Way(M,way,q,0),way.w)
