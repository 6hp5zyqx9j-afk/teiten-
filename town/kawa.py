"""谷川と橋。町の谷を下る、コンクリートの護岸の川。低い水、草の生えた中州、川ぞいの道と桜の並木、橋。大きな梨野川は oogawa.py
   座標は川の中心から: x は流れに沿って、y は左へ。高さは岸から。曲がりと傾きには、そのまま沿う"""
import math,city,kit,michi,senro,functools,suimon,michishita
from city import R
Y=0; EDGE=5.4; FOOT=4.6; BERM=3.4; DEEP=-2.55; WATER=-3.0; OUT=11.5      # 岸の上、壁の足もと、足場の先、足場の高さ、水面、川の土地の端
class On(kit.Put):
    """川に沿って置く。岸の外は、まわりの地面の高さへつなぐ"""
    def __init__(s,M,x,y=0): W=city.brook(); s.W,s.X,s.Y=W,x,y; kit.Put.__init__(s,M,*W.at(x,y),W.ang(x),0); s.z=s.p(0,0,0)[2]
    def p(s,x,y,z):
        x+=s.X; y+=s.Y; a=s.W.at(x,y); h=s.W.h(x); k=max(0,min(1,(abs(y)-9)/(OUT-9))); g=0
        if k>0: g=(city.ground(*s.W.at(x,math.copysign(OUT,y)))-h)*k
        return (*a,h+g+z)
@functools.lru_cache(None)
def over():
    """川をまたぐ道: (川の道のり, 道, 道の道のり, 川に沿った幅の半分, ずれ)"""
    W=city.brook(); out=[]
    for r in city.roads():
        if r.kind=="段" and r.w<2: continue
        x=[p[0] for p in r.q]; y=[p[1] for p in r.q]
        if max(x)<-275 or min(x)>75 or max(y)<-625 or min(y)>945: continue
        for i,(p,q) in enumerate(zip(r.q,r.q[1:])):
            for j,(u,v) in enumerate(zip(W.q,W.q[1:])):
                a,b=q[0]-p[0],q[1]-p[1]; c,d=v[0]-u[0],v[1]-u[1]; k=a*d-b*c
                if abs(k)<1e-9: continue
                t=((u[0]-p[0])*d-(u[1]-p[1])*c)/k; w=((u[0]-p[0])*b-(u[1]-p[1])*a)/k
                if 0<=t<1 and 0<=w<1: n=math.hypot(a,b)*math.hypot(c,d); sn=max(.35,abs(k)/n); out.append((W.d[j]+w*(W.d[j+1]-W.d[j]),r,r.d[i]+t*(r.d[i+1]-r.d[i]),r.w/2/sn,(a*c+b*d)/n/sn))
    Q=sorted(o[0] for o in out); G=[10.]+Q+[W.L-20]                                      # 道の橋が遠い所には、人だけの橋
    for u,v in zip(G,G[1:]):
        n=int((v-u)/125)
        for i in range(1,n+1): q=u+(v-u)*i/(n+1); h=W.h(q)+.03; l=city.Line([W.at(q,o) for o in(-7,-2.5,2.5,7)],[h,h+.22,h+.22,h],no=90000+int(q),w=1.8,walk=0,kind="人道橋",name="",spans=[],ends=[None,None]); out.append((q,l,7.,.9,0.))
    return sorted(out,key=lambda t:t[0])
def runs(x0,x1,pad,only=None):
    """橋や道の所を空けた区間"""
    return senro.clear(x0,x1,[(q-w-abs(k)*EDGE-pad,q+w+abs(k)*EDGE+pad) for q,r,_,w,k in over()])
def cut(a,b,n): k=max(1,math.ceil((b-a)/n-1e-6)); return [(a+(b-a)*i/k,a+(b-a)*(i+1)/k) for i in range(k)]
def face(P,m,x0,x1,a,b,s):
    """岸に沿う面。a,b は (|y|, z)。s=1 が南の岸"""
    q=[(x0,s*a[0],a[1]),(x1,s*a[0],a[1]),(x1,s*b[0],b[1]),(x0,s*b[0],b[1])]; P.poly(m,q if s>0 else q[::-1])
def bank(M,x0,x1,L):
    P=On(M,0); michishita.bind(P,x0,x1)
    for a,b in cut(x0,x1,6):
        P.poly("川",[(a,-BERM-.2,WATER),(b,-BERM-.2,WATER),(b,BERM+.2,WATER),(a,BERM+.2,WATER)])
        for s in(-1,1):
            face(P,"護岸",a,b,(FOOT,DEEP),(EDGE+.02,.05),s); face(P,"歩道",a,b,(BERM,DEEP),(FOOT,DEEP),s); face(P,"護岸",a,b,(BERM-.15,WATER-.2),(BERM,DEEP),s)
    for a,b in(runs(x0,x1,.45) if L>=2 else []):
        for c,d in cut(a,b,10):
            for s in(-1,1): u,v=sorted((s*(EDGE-.12),s*(EDGE+.33))); P.box("歩道",c,d,u,v,-.12,.26)
    if L<3: return
    for s in(-1,1):
        r=R("護岸",round(x0),s); W=lambda t:(FOOT+(EDGE+.02-FOOT)*t,DEEP+(.05-DEEP)*t)      # 壁の上の点。t は足もとが 0
        def on(m,a,b,t0,t1,k=.012): u,v=W(t0),W(t1); face(P,m,a,b,(u[0]-k,u[1]),(v[0]-k,v[1]),s)
        q=x0+2.5
        while q<x1: on("鉄_灰",q-.012,q+.012,0,1,.006); q+=5                   # 壁の継ぎ目
        wet=lambda x,k: abs(math.sin(x*.31+s+k))*.55+abs(math.sin(x*1.7+k))*.28+abs(math.sin(x*6.3+2*k))*.17
        for a,b in cut(x0,x1,.35):                                        # 水ぎわの苔。高さは波のように変わる
            u,v=W(.02+.13*wet(a,0)),W(.02+.13*wet(b,0)); q=[(a,s*(FOOT-.004),DEEP),(b,s*(FOOT-.004),DEEP),(b,s*(v[0]-.004),v[1]),(a,s*(u[0]-.004),u[1])]; P.poly("苔",q if s>0 else q[::-1])
            u,v=wet(a,2)*.62,wet(b,2)*.62; q=[(a,s*BERM,DEEP+.006),(b,s*BERM,DEEP+.006),(b,s*(BERM+v),DEEP+.006),(a,s*(BERM+u),DEEP+.006)]; P.poly("苔",q if s>0 else q[::-1])
        q=x0+r.uniform(1,4)
        while q<x1-1:                                                    # 水抜きの管と、その下の跡
            t=r.choice((.32,.62)); y,z=W(t); on("苔",q-.045,q+.045,.02,t*.97,.008); c=[(q+.075*math.cos(.785*i),s*(y-.03),z+.075*math.sin(.785*i)) for i in range(8)]; P.poly("サッシ",[(a,b-s*.0,c_) for a,b,c_ in c][::-s]); c=[(q+.055*math.cos(.785*i),s*(y-.036),z+.055*math.sin(.785*i)) for i in range(8)]; P.poly("電線",c[::-s]); q+=r.uniform(3.6,5.4)
        for _ in range(3):                                               # 下水の口
            q=r.uniform(x0+3,x1-3)
            if any(abs(q-p)<w+2.5 for p,_,_,w,_ in over()): continue
            u,v=sorted((s*(FOOT-.28),s*(EDGE-.1))); P.box("側溝",q-.75,q+.75,u,v,DEEP,DEEP+1.35); e=s*(FOOT-.287); P.poly("電線",[(q-.5,e,DEEP+.12),(q+.5,e,DEEP+.12),(q+.5,e,DEEP+1.1),(q-.5,e,DEEP+1.1)][::-s]); face(P,"苔",q-.35,q+.35,(BERM,DEEP+.01),(FOOT-.28,DEEP+.01),s)
        for a,b in cut(x0,x1,1.6):                                       # 足場と水ぎわの草
            if math.sin(a*.17+2*s)+r.uniform(-.6,.6)>.25: senro.tuft(Low(M,a,Y+s*r.uniform(BERM+.1,FOOT-.1),DEEP),0,0,_z(r),1)
    shoals(M,x0,x1)
class _z:
    """tuft に渡す乱数"""
    def __new__(c,r): import random; return random.Random(r.random())
class Low(On):
    """高さを下げて置く"""
    def __init__(s,M,x,y,z): On.__init__(s,M,x,y); s.z=z
    def p(s,x,y,z): a=On.p(s,x,y,z); return (a[0],a[1],a[2]+s.z)
def shoals(M,x0,x1):
    """中州。左右の岸に寄って、丸く長い砂利の島。まわりは浅い"""
    r=R("中州",round(x0)); q=x0+r.uniform(3,10); s=r.choice((-1,1)); island=[]
    while q<x1-12:
        l=r.uniform(9,24); l=min(l,x1-q-1); w=r.uniform(1.7,3.4); w=min(w,2.3); c=s*(BERM-w*.62); n=26; f=[r.uniform(0,6.28) for _ in range(3)]; rim=[]
        for i in range(n): a=2*math.pi*i/n; k=1+.13*math.sin(3*a+f[0])+.08*math.sin(5*a+f[1]); rim.append((q+l/2+l/2*k*math.cos(a),max(-BERM+.02,min(BERM-.02,c+w*k*math.sin(a)))))
        P=On(M,0); cx=q+l/2
        for (g,z0),(h,z1) in(((1.0,WATER+.008),(.80,WATER+.10)),((.80,WATER+.10),(.35,WATER+.24)),((.35,WATER+.24),(0,WATER+.27))):
            for i in range(n):
                (a,b),(d,e)=rim[i],rim[(i+1)%n]; v=lambda x,y,t,z:(cx+(x-cx)*t,c+(y-c)*t,z); P.poly("砕石" if g<1 else "土",[v(a,b,g,z0),v(d,e,g,z0),v(d,e,h,z1),v(a,b,h,z1)])
        for _ in range(int(l*w*2.6)):
            a=r.uniform(0,6.283); k=r.random()**.6*.86; x,y=cx+l/2*k*math.cos(a),c+w*k*math.sin(a)
            if abs(y)<BERM-.05: senro.tuft(Low(M,x,Y+y,WATER+.10),0,0,_z(r),r.choice((1,1.4,2,2.8,3.2)))
        for _ in range(int(l*1.2)): a=r.uniform(0,6.283); k=r.uniform(.75,1.08); stone(Low(M,cx+l/2*k*math.cos(a),Y+max(-BERM+.2,min(BERM-.2,c+w*k*math.sin(a))),WATER),r)
        island.append((q+l*.5,c-s*w*1.12)); q+=l+r.uniform(5,16); s=-s
    if island: x,y=r.choice(island); heron(Low(M,x,Y+y,WATER-.05),r)
def stone(P,r):
    k=r.uniform(.07,.22); n=6; h=k*r.uniform(.5,.9); c=[(k*r.uniform(.75,1.1)*math.cos(1.047*i),k*r.uniform(.75,1.1)*math.sin(1.047*i)) for i in range(n)]
    for i in range(n): a,b=c[i],c[(i+1)%n]; P.poly("側溝",[(*a,-.03),(*b,-.03),(b[0]*.7,b[1]*.7,h),(a[0]*.7,a[1]*.7,h)])
    P.poly("側溝",[(a*.7,b*.7,h) for a,b in c])
def heron(P,r):
    """1羽だけ立っている白いサギ"""
    t=r.uniform(0,6.28); c,s=math.cos(t),math.sin(t); f=lambda u,z,k=0:(u*c-k*s,u*s+k*c,z); m="看板_白"
    for k in(-.035,.035): michi.bar(P,"電線",f(0,0,k),f(.01,.34,k),.007,4)
    B=[(-.30,.40,.012),(-.20,.43,.05),(-.06,.44,.085),(.08,.48,.075),(.15,.54,.045)]; N=[(.15,.54,.036),(.19,.62,.026),(.15,.70,.021),(.13,.77,.019),(.17,.83,.022),(.22,.84,.026),(.26,.84,.013)]
    for C in(B,N):
        for (a,z,q),(b,w,e) in zip(C,C[1:]):
            for i in range(9):
                i0,i1=.698*i,.698*(i+1); g=lambda u,h,k,j:f(u,h+k*math.sin(j),k*.8*math.cos(j)); P.poly(m,[g(a,z,q,i0),g(a,z,q,i1),g(b,w,e,i1),g(b,w,e,i0)])
    michi.bar(P,"黄",f(.255,.84),f(.38,.825),.009,5)
def rails(P,a,b,s,L):
    """岸の柵。低い壁の上に、柱と2本の管"""
    n=max(1,round((b-a)/2)); y=s*(EDGE+.1); X=[a+.1+(b-a-.2)*i/n for i in range(n+1)]
    for x in X: P.box("柵",x-.035,x+.035,y-.035,y+.035,.26,1.12)
    for u,v in zip(X,X[1:]):
        for z,t in((.62,.018),(1.08,.028)): michi.bar(P,"柵",(u,y,z),(v,y,z),t,6)
def side(M,x0,x1,L):
    """川ぞいの道、並木、ベンチ"""
    P=On(M,0); michishita.bind(P,x0,x1)
    for s in(-1,1):
        r=R("川ぞい",round(x0),s)
        for c,d in cut(x0,x1,6):
            for m,u,v,z in(("道_古い",EDGE+.3,8.3,.01),("土",8.3,OUT,.03)): u,v=sorted((s*u,s*v)); u_=[u,(u+v)/2,v] if m=="土" else [u,v]; [P.poly(m,[(c,a,z),(d,a,z),(d,b,z),(c,b,z)]) for a,b in zip(u_,u_[1:])]
        if L<3: continue
        for a,b in runs(x0,x1,.45): rails(P,a,b,s,3)
        for a,b in runs(x0,x1,0):
            for c,d in cut(a,b,6): u,v=sorted((s*8.3,s*8.42)); P.box("側溝",c,d,u,v,-.04,.07)
            for _ in range(int((b-a)/9)): q=r.uniform(a+.5,b-2.5); y=s*r.uniform(6,7.2); P.poly("道_継ぎ",[(q,y,.014),(q+r.uniform(1,2.2),y,.014),(q+1.8,y+s*.8,.014),(q+.1,y+s*.8,.014)][::s])
            for _ in range(int((b-a)*3.5)): senro.tuft(On(M,r.uniform(a+.1,b-.1),s*(8.5+2.8*r.random()**.7)),0,0,_z(r),.8)
        for a,b in runs(x0,x1,1.7):
            q=a+r.uniform(.5,3); n=0
            while q<b:
                T=On(M,q,s*9.7); michi.leafy(T,0,0,r.uniform(4.6,6.4),_z(r),.42,2)
                if n%3==1 and q+4.4<b: bench(On(M,q+3.6,s*8.9),s)
                q+=r.uniform(6.6,8.4); n+=1
def bench(P,s):
    for x in(-.6,.6): P.box("側溝",x-.06,x+.06,-.18,.18,0,.38)
    for y in(-.16,0,.16): P.box("木",-.8,.8,y-.065,y+.065,.38,.42)
class Over(kit.Put):
    """道に沿って置く。y が道の進む向き、x は右"""
    def __init__(s,M,r,q): s.W,s.q=r,q; kit.Put.__init__(s,M,*r.at(q),r.ang(q)-math.pi/2,r.h(q))
    def p(s,x,y,z): q=s.q+y; return (*s.W.at(q,-x),s.W.h(q)+z)
def cross(M,way,q0,w0,k0,L):
    """橋。桁、欄干、親柱。面と白線は道の側が描く"""
    w=way.w; P=Over(M,way,q0); r=R("橋",getattr(way,"id",way.no)); h=w/2; b=(EDGE+.45)*w0/h+h*abs(k0)*.6; big=w>=14
    e=h+.42
    for c,d in cut(-b,b,1.1):                                            # 桁は短く刻んで、道の波に沿わせる（1枚だと、道のくぼみで上へ出る）
        P.poly("護岸",[(-e,c,-.05),(e,c,-.05),(e,d,-.05),(-e,d,-.05)]); P.poly("護岸",[(-e,d,-.62),(e,d,-.62),(e,c,-.62),(-e,c,-.62)]); [P.poly("護岸",[(x,c,-.62),(x,d,-.62),(x,d,-.02),(x,c,-.02)][::-1 if x<0 else 1]) for x in(-e,e)]
    for y in(-b,b): P.poly("護岸",[(e,y,-.62),(-e,y,-.62),(-e,y,-.05),(e,y,-.05)][::1 if y>0 else -1])
    n=max(2,round(w/1.9)); [P.box("側溝",x-.16,x+.16,-b,b,-1.02,-.62,bottom=True) for x in [(-h+.3)+(2*h-.6)*i/n for i in range(n+1)]]
    if way.kind=="人道橋": [michi.band(M,"歩道",way,0,way.L,-h,h,.0,None,3),michi.band(M,"側溝",way,0,way.L,h,0,-.3,0,3),michi.band(M,"側溝",way,0,way.L,-h,0,-.3,0,3)]
    if L<3: return
    k=r.choice((0,1,2)) if not big else 2; m=r.choice(("壁_薄緑","柵","屋根_青","柵"))
    for s in(-1,1):
        u,v=sorted((s*h,s*(h+.42))); P.box("歩道",u,v,-b,b,-.02,.24); x=s*(h+.22)
        for y in(-b+.05,b-.05):                                          # 親柱
            P.box("歩道",x-.27,x+.27,y-.27,y+.27,-.1,1.22); P.box("側溝",x-.32,x+.32,y-.32,y+.32,1.22,1.32,bottom=True); P.box("側溝",x-.2,x+.2,y-.2,y+.2,1.32,1.40)
            g=1 if y>0 else -1; P.poly("鉄ぶた",[(x-.15,y+g*.273,.62),(x+.15,y+g*.273,.62),(x+.15,y+g*.273,1.05),(x-.15,y+g*.273,1.05)][::-g])      # 橋の名の板。字は無い
        Q=[-b+.4+(2*b-.8)*i/10 for i in range(11)]
        if k==0:                                                         # 太い格子のコンクリート
            P.box("歩道",x-.13,x+.13,-b+.3,b-.3,.92,1.06,bottom=True); [P.box("歩道",x-.09,x+.09,y-.10,y+.10,.24,.92) for y in [-b+.55+(2*b-1.1)*i/34 for i in range(35)]]
        else:
            for y in Q[1:-1]: P.box(m,x-.045,x+.045,y-.045,y+.045,.24,1.05)
            for c,d in zip(Q,Q[1:]):
                michi.bar(P,m,(x,c,1.08),(x,d,1.08),.042,6)
                if k==1: [michi.bar(P,m,(x,c,z),(x,d,z),.02,5) for z in(.42,.63,.84)]
                else: [michi.bar(P,m,(x,c,z),(x,d,z),.018,4) for z in(.34,.94)]; [michi.bar(P,m,(x,c+(d-c)*(i+.5)/12,.34),(x,c+(d-c)*(i+.5)/12,.94),.011,4) for i in range(12)]
    for y in(-b,b): P.poly("鉄",[(-h,y-.03,.013),(h,y-.03,.013),(h,y+.03,.013),(-h,y+.03,.013)])      # 橋の継ぎ目
def river(M,x,L):
    """このますの谷川ぜんぶ。x はますの四角 (x0,x1,y0,y1)"""
    for a,b in city.brook().inside(*x):
        b=min(b,suimon.owari())                                                  # 梨野川の土手の水門の所まで
        if b-a<.5: continue
        bank(M,a,b,L); side(M,a,b,L)
        for q,r,q0,w,k in over():
            if a<=q<b and r.kind not in("段",): cross(M,r,q0,w,k,L)
