"""自転車。かごと荷台の付いた町乗り車（またぎやすい低い骨）と、黒い実用車（まっすぐな骨、大きい荷台）
   前が +x、両立てスタンドで立つ。形は michi.bike から share で使い回す（名前「自転車＋色」）"""
import math
from michi import bar
R=.318; A=(-.535,.0,.335); B=(.555,.0,.335); K=(-.095,0,.285)            # 車輪の半径、後ろと前の軸、ペダルの軸
def wa(P,c,r,t,m,n=30,k=6):
    """車輪の輪。r は太さの中心までの半径、t は太さの半分"""
    g=lambda i,j:(c[0]+(r+t*math.cos(math.tau*j/k))*math.cos(math.tau*i/n),t*math.sin(math.tau*j/k),c[2]+(r+t*math.cos(math.tau*j/k))*math.sin(math.tau*i/n))
    for i in range(n):
        for j in range(k): P.poly(m,[g(i,j),g(i,j+1),g(i+1,j+1),g(i+1,j)][::-1])
def kan(P,m,L,t,n=7): [bar(P,m,a,b,t,n) for a,b in zip(L,L[1:])]
def mage(a,b,c,n=7): return [tuple((1-t)**2*p+2*t*(1-t)*q+t*t*s for p,q,s in zip(a,b,c)) for t in[i/n for i in range(n+1)]]
def doroyoke(P,m,c,a0,a1,w=.030,r=R+.036,n=14):
    """車輪にかぶさる泥よけ"""
    f=lambda i,k,e=0:(c[0]+(r+e)*math.cos(a0+(a1-a0)*i/n),k,c[2]+(r+e)*math.sin(a0+(a1-a0)*i/n))
    for i in range(n):
        for (k0,e0),(k1,e1) in(((-w,-.014),(-w*.5,0)),((-w*.5,0),(w*.5,0)),((w*.5,0),(w,-.014))): q=[f(i,k0,e0),f(i,k1,e1),f(i+1,k1,e1),f(i+1,k0,e0)]; P.poly(m,q); P.poly(m,[(x,y,z) for x,y,z in[f(i,k0,e0-.002),f(i,k1,e1-.002),f(i+1,k1,e1-.002),f(i+1,k0,e0-.002)]][::-1])
def make(P,m):
    j=m=="鉄"; S="車_銀"; m="車_黒" if j else m; T=(-.245,0,.70 if not j else .76); H0,H1=(.385,0,.60),(.335,0,.86)
    for c in(A,B):
        wa(P,c,R-.004,.0175,"タイヤ"); wa(P,c,R-.030,.010,S,30,4); [bar(P,S,(c[0],-.028,c[2]),(c[0],.028,c[2]),.017,8)]
        for i in range(28): a=math.tau*i/28; k=.026*(1 if i%2 else -1); b=a+.5*(1 if i%4<2 else -1); bar(P,S,(c[0]+.017*math.cos(b),k,c[2]+.017*math.sin(b)),(c[0]+(R-.034)*math.cos(a),0,c[2]+(R-.034)*math.sin(a)),.0013,3)
    doroyoke(P,m if j else S,A,math.radians(5),math.radians(205)); doroyoke(P,m if j else S,B,math.radians(20),math.radians(190))
    # 骨
    if j: kan(P,m,[(T[0]+.005,0,T[2]-.03),(H1[0]+.012,0,H1[2]-.06)],.0145); kan(P,m,[K,(H0[0]+.0,0,H0[2]+.03)],.0165)
    else: kan(P,m,mage((H0[0]+.0,0,H0[2]+.03),(.16,0,.30),(K[0],0,K[2]+.012)),.0175); kan(P,m,mage((H1[0]+.02,0,H1[2]-.11),(.10,0,.46),(-.165,0,.49)),.0125)
    kan(P,m,[K,T],.0145); kan(P,S,[T,(T[0]-.028,0,T[2]+.12)],.0125); kan(P,m,[H0,H1],.0185,9)
    for k in(-1,1):
        kan(P,m,[(K[0],.028*k,K[2]),(A[0],.052*k,A[2])],.0085,6); kan(P,m,[(T[0]+.01,.02*k,T[2]-.06),(A[0],.052*k,A[2])],.0070,6); kan(P,m if j else S,[(H0[0]+.004,.036*k,H0[2]-.01),(.445,.048*k,.45),(B[0],.050*k,B[2])],.0095,7)
        kan(P,S,[(A[0],.066*k,A[2]),(A[0]-.10,.105*k,.012),(A[0]-.02,.112*k,.012)],.0065,6)       # スタンド
        kan(P,S,[(A[0]-.02,.052*k,A[2]),(-.60 if not j else -.70,.055*k,.745)],.0045,5)
    P.box(m if j else S,.35,.40,-.045,.045,.575,.60,bottom=True); kan(P,S,[(A[0]-.02,-.112,.012),(A[0]-.02,.112,.012)],.0065,6)
    # 荷台
    a,b,w=(-.86,-.32,.085) if j else (-.80,-.36,.062); [kan(P,S,[(a,o*w,.748),(b,o*w,.752)],.0065,6) for o in(-1,1)]; [kan(P,S,[(a+(b-a)*i/4,-w,.75),(a+(b-a)*i/4,w,.75)],.0045,5) for i in range(5)]; kan(P,S,[(b,0,.752),(T[0]-.01,0,T[2]-.01)],.006,5); P.box("看板_赤",a-.014,a-.002,-.028,.028,.70,.735,bottom=True)
    # 鎖のおおい、ペダル
    n=9; q=[(K[0]+.098*math.cos(-math.pi/2+math.pi*i/n),K[2]+.098*math.sin(-math.pi/2+math.pi*i/n)) for i in range(n+1)]+[(A[0]+.055*math.cos(math.pi/2+math.pi*i/n),A[2]+.055*math.sin(math.pi/2+math.pi*i/n)) for i in range(n+1)]
    P.poly(m if j else S,[(x,-.070,z) for x,z in q]); P.poly(m if j else S,[(x,-.042,z) for x,z in q][::-1]); [P.poly(m if j else S,[(x0,-.070,z0),(x0,-.042,z0),(x1,-.042,z1),(x1,-.070,z1)]) for (x0,z0),(x1,z1) in zip(q,q[1:]+q[:1])]
    for k in(-1,1): e=(K[0]+.115*k,.085*k,K[2]+.115*k*.75); kan(P,S,[(K[0],.080*k,K[2]),e],.0085,6); P.box("車_樹脂",e[0]-.045,e[0]+.045,*sorted((.095*k,.185*k)),e[2]-.012,e[2]+.012,bottom=True); kan(P,S,[(K[0],0,K[2]),(K[0],.085*k,K[2])],.011,7)
    # いす
    X,Z=T[0]-.03,T[2]+.125; U=[(-.13,.0,.012),(-.12,.075,.02),(-.03,.082,.022),(.05,.040,.014),(.14,.018,.006),(.155,.0,.0)]; top=[(X+u,-v,Z+.035+h) for u,v,h in U]+[(X+u,v,Z+.035+h) for u,v,h in U[-2:0:-1]]; c=(X-.01,0,Z+.062); bot=[(X+(x-X)*.97,y*.95,Z) for x,y,z in top]
    for i in range(len(top)): p,q_=top[i],top[(i+1)%len(top)]; P.poly("車_樹脂",[p,q_,c]); P.poly("車_樹脂",[bot[i],bot[(i+1)%len(top)],q_,p])
    P.poly("車_樹脂",bot[::-1]); [kan(P,S,[(X-.085,.045*k+.014*math.cos(i*1.6),Z-.055+.0075*i),(X-.085+.014*math.sin(i*1.6),.045*k+.014*math.cos(i*1.6+1.6),Z-.0475+.0075*i)],.003,4) for k in(-1,1) for i in range(7)]
    # ハンドル
    Y=1.005 if not j else .985; kan(P,S,[H1,(.318,0,.94),(.335,0,Y)],.0115,8)
    for k in(-1,1):
        L=[(.335,0,Y),(.345,.09*k,Y+.012),(.30,.205*k,Y+.022),(.20,.262*k,Y+.008),(.115,.272*k,Y-.006)]; kan(P,S,L,.0105,8); kan(P,"車_樹脂",[(.215,.255*k,Y+.009),(.095,.274*k,Y-.009)],.0155,9); kan(P,S,[(.27,.232*k,Y+.008),(.235,.262*k,Y-.022),(.13,.292*k,Y-.030)],.0045,5); kan(P,"車_樹脂",mage((.262,.225*k,Y+.004),(.44,.12*k,Y-.02),(.375,.02*k,.70),6),.0028,4)
    kan(P,S,[(.285,.175,Y+.03),(.285,.175,Y+.052)],.020,10)                                      # ベル
    # 前かご
    F=lambda u,v,t:(.425+(.30+.035*t)*u,(.145+.028*t)*v,.735+.235*t); W=.0021
    if not j:
        for t in(0,.25,.5,.75,1): kan(P,S,[F(0,-1,t),F(1,-1,t),F(1,1,t),F(0,1,t),F(0,-1,t)],.0040 if t in(0,1) else W,5 if t in(0,1) else 3)
        for i in range(11): u=i/10; [kan(P,S,[F(u,o,0),F(u,o,1)],W,3) for o in(-1,1)]; kan(P,S,[F(u,-1,0),F(u,1,0)],W,3)
        for i in range(1,10): v=-1+.2*i; [kan(P,S,[F(e,v,0),F(e,v,1)],W,3) for e in(0,1)]; kan(P,S,[F(0,v,0),F(1,v,0)],W,3)
        [kan(P,S,[(B[0],.056*k,B[2]),(.60,.075*k,.735)],.0045,5) for k in(-1,1)]
    P.box("車_銀",.455,.52,.062,.112,.545,.605,bottom=True); P.box("前照灯",.519,.524,.066,.108,.55,.60,bottom=True); kan(P,"車_樹脂",[(.46,.05,.57),(.46,.07,.57)],.006,5)
    kan(P,"車_樹脂",[(-.33,-.04,.56),(-.33,.045,.56)],.010,6)
