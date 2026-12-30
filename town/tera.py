"""梨雲寺（りうんじ）。宿場ができたころからの寺。いまの本堂は江戸の終わりに建て直し、屋根は昭和にふき直した。
   梨野にふつうにある、檀家が守る寺。観光の寺ではないので、金ぴかでも大きすぎもしない。昼は本堂の戸が1つあいていて、上がって手を合わせられる
   山門、手を洗う所、鐘つき堂、六地蔵、大いちょう、掲示板、お坊さんの家（庫裏）、墓地とおけの棚"""
import math,random
import kit,share,michi,omote,ie
from michi import bar,drum
from ichiba import at
K="屋根_灰"; F0=1.15
def tatami(P,x0,x1,y0,y1,z):
    """たたみ。1まい 0.9 x 1.8 に近い大きさで、たがいちがい"""
    m=max(1,round((y1-y0)/.91)); h=(y1-y0)/m; n=max(1,round((x1-x0)/1.82)); w=(x1-x0)/n
    P.poly("布_紺",[(x0,y0,z-.004),(x1,y0,z-.004),(x1,y1,z-.004),(x0,y1,z-.004)])
    for j in range(m):
        U=[x0]+[x0+w*(i+(.5 if j%2 else 1)) for i in range(n)]+([x1] if j%2 else []); [P.poly("畳",[(a+.006,y0+h*j+.028,z),(b-.006,y0+h*j+.028,z),(b-.006,y0+h*(j+1)-.028,z),(a+.006,y0+h*(j+1)-.028,z)]) for a,b in zip(U,U[1:]) if b-a>.05]
def yane(P,X,Y,z,h,t1,Xg,L,sori=.42,n=14,T=.22,g=.36):
    """反りのある、入母屋（いりもや）の大屋根。X,Y: 軒の半分の幅、z: 軒の高さ、h: 棟までの高さ、t1: 横の屋根が終わる所(0-1)、Xg: 上の三角の半分の幅"""
    H=lambda t:h*(.62*t+.38*t**2.2); XX=lambda t:X-(X-Xg)*min(1,t/t1); YY=lambda t:Y*(1-t); up=lambda u,t:sori*abs(u)**3.2*max(0,1-t/t1)**1.5
    f=lambda u,t,s:(s*u*XX(t),s*YY(t),z+H(t)+up(u,t)); e=lambda u,t,s:(s*XX(t),-s*u*YY(t),z+H(t)+up(u,t)); m=10
    for q,tt in((f,1.),(e,t1)):
        N=max(2,round(n*tt)) if L>=3 else max(2,round(5*tt)); mm=m if L>=2 else 4
        for s in(1,-1):
            for i in range(N):
                a,b=tt*i/N,tt*(i+1)/N; k=.035 if L>=3 else 0
                for j in range(mm):
                    u,v=-1+2*j/mm,-1+2*(j+1)/mm; A,B,C,D=q(u,a,s),q(v,a,s),q(v,b,s),q(u,b,s); w=lambda p,o:(p[0],p[1],p[2]+o); P.poly(K,[w(A,k),w(B,k),w(C,0),w(D,0)][::-1]); k and P.poly(K,[w(A,0),w(B,0),w(B,k),w(A,k)][::-1]); a<.45 and P.poly("木",[w(A,-T),w(B,-T),w(C,-T),w(D,-T)])
                    if i==0: P.poly("鼻_茶",[w(A,-T),w(B,-T),w(B,.0),w(A,.0)][::-1])
            if L>=3:                                                                 # 丸い瓦のすじ。先に丸いふた
                G=XX if q is f else YY; k=int(2*G(0)/g)
                for i in range(k+1):
                    c=-G(0)+g*i+(2*G(0)-g*k)/2; T1=tt
                    if abs(c)>G(tt)+.02: T1=next((j/40*tt for j in range(41) if G(j/40*tt)<abs(c)),tt)
                    if T1<.03: continue
                    M=max(2,round(7*T1/tt)); V=[q(c/G(T1*j/M),T1*j/M,s) for j in range(M+1)]; [bar(P,K,(a[0],a[1],a[2]+.045),(b[0],b[1],b[2]+.045),.062,6) for a,b in zip(V,V[1:])]
                    d=(0,s) if q is f else (s,0); p=V[0]; o=(-d[1],d[0]); P.poly(K,[(p[0]+d[0]*.03+o[0]*.075*math.cos(math.tau*j/8),p[1]+d[1]*.03+o[1]*.075*math.cos(math.tau*j/8),p[2]+.045+.075*math.sin(math.tau*j/8)) for j in range(8)])
    def mune(a,b,w,k,step=3):                                                        # 棟。のし瓦を重ねる
        dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy)
        for i in range(step):
            o=w*(1-.22*i); c=k*i/step; g_=k*(i+1)/step; nx,ny=-dy/l*o/2,dx/l*o/2; q=lambda p,s,zz:(p[0]+s*nx,p[1]+s*ny,p[2]+zz)
            [P.poly(K,[q(a,s,c),q(b,s,c),q(b,s,g_),q(a,s,g_)][::-s]) for s in(1,-1)]; P.poly(K,[q(a,-1,g_),q(a,1,g_),q(b,1,g_),q(b,-1,g_)][::-1]); [P.poly(K,[q(p,-1,c),q(p,1,c),q(p,1,g_),q(p,-1,g_)][::e_]) for p,e_ in((a,-1),(b,1))]
        bar(P,K,(a[0],a[1],a[2]+k),(b[0],b[1],b[2]+k),w*.26,8)
    def oni(x,y,zz,dx,dy,k): o=(-dy,dx); [P.poly(K,[(x+dx*e_+o[0]*u*k,y+dy*e_+o[1]*u*k,zz+v*k) for u,v in((-.42,0),(.42,0),(.50,.35),(.30,.62),(.12,.95),(-.12,.95),(-.30,.62),(-.50,.35))][::g_]) for e_,g_ in((.0,-1),(.10,1))]
    zt=z+h; mune((-Xg-.35,0,zt-.05),(Xg+.35,0,zt-.05),.46,.62,4); [oni(s*(Xg+.42),0,zt-.2,s,0,1.05) for s in(1,-1)]
    for sx in(1,-1):
        for sy in(1,-1):
            V=[(sx*XX(t),sy*YY(t),z+H(t)+up(1,t)) for t in[t1*j/6 for j in range(7)]]; [mune(a,b,.30,.26,2) for a,b in zip(V[1:],V[2:])] if L>=2 else 0; mune(V[0],V[1],.24,.16,1); d=math.hypot(X-Xg,Y*t1); oni(V[1][0],V[1][1],V[1][2],sx*(X-Xg)/d,sy*Y*t1/d,.52) if L>=3 else 0
            V=[(sx*(Xg-.05),sy*YY(t),z+H(t)) for t in[t1+(1-t1)*j/4 for j in range(5)]]; [mune(a,b,.26,.2,1) for a,b in zip(V,V[1:])]
        q=[(sx*(Xg-.75),y,z+H(t)-.1) for t in(t1,(1+t1)/2,1) for y in(YY(t),)]; T_=[(sx*(Xg-.75),-y,zz) for _,y,zz in q]; G=[q[0],q[1],q[2],T_[1],T_[0]]; P.poly("壁_白",G[::sx])
        for sy in(1,-1): V=[(sx*(Xg+.02),sy*YY(t),z+H(t)) for t in[t1+(1-t1)*j/4 for j in range(5)]]; [[P.poly("木",[(a[0]-sx*x_,a[1],a[2]-.42),(b[0]-sx*x_,b[1],b[2]-.42),(b[0]-sx*x_,b[1],b[2]),(a[0]-sx*x_,a[1],a[2])][::g_]) for g_,x_ in((-sx*sy,0),(sx*sy,.06))] for a,b in zip(V,V[1:])]
        y=YY(t1); P.box("木",*sorted((sx*(Xg-.74),sx*(Xg-.55))),-y*.86,y*.86,z+H(t1)+.05,z+H(t1)+.32,bottom=True); [P.box("木",*sorted((sx*(Xg-.74),sx*(Xg-.62))),u-.07,u+.07,z+H(t1)+.3,z+H(1-abs(u)/Y)-.35) for u in(-y*.5,-y*.25,0,y*.25,y*.5)]; [P.poly("木",[(sx*(Xg+.05-x_),u*.5,z+h-.35+v*.8) for u,v in((-.5,0),(.5,0),(.62,-.45),(.2,-.62),(0,-1.),(-.2,-.62),(-.62,-.45))][::g_]) for g_,x_ in((-sx,0),(sx,.04))]
    return H
def butsuzo(P):
    """木の仏さま。高さ1.1m。金はうすくはげている"""
    m="金箔"; [drum(P,m,0,0,a,b,z0,z1,16) for a,b,z0,z1 in((.34,.30,0,.10),(.24,.36,.10,.24),(.36,.30,.24,.28))]; [drum(P,m,0,0,a,b,z0,z1,14,z1>1.) for a,b,z0,z1 in((.30,.31,.28,.40),(.31,.20,.40,.52),(.17,.20,.52,.74),(.20,.15,.74,.86),(.06,.06,.86,.92),(.085,.105,.92,1.0),(.105,.075,1.0,1.10),(.045,.03,1.10,1.16))]
    [bar(P,m,(s*.19,0,.80),(s*.22,.09,.58),.045,7) for s in(-1,1)]; [bar(P,m,(s*.22,.09,.58),(0,.19,.53),.04,7) for s in(-1,1)]; n=24
    for R,w in((.42,.05),(.30,.02)): [bar(P,m,(R*math.cos(math.tau*i/n),-.13,.86+R*math.sin(math.tau*i/n)),(R*math.cos(math.tau*(i+1)/n),-.13,.86+R*math.sin(math.tau*(i+1)/n)),w*.5,5) for i in range(n)]
    [bar(P,m,(.30*math.cos(a),-.13,.86+.30*math.sin(a)),(.41*math.cos(a),-.13,.86+.41*math.sin(a)),.008,3) for a in[math.tau*i/20 for i in range(20)]]
def mokugyo(P):
    """木魚と座ぶとん、ばち"""
    P.box("看板_赤",-.26,.26,-.26,.26,0,.09); n=12; V=[(.19*math.cos(math.pi*(i/8-.5)),.17+.15*math.sin(math.pi*(i/8-.5))) for i in range(9)]; [drum(P,"朱",0,0,a,b,p,q,n,False) for (a,p),(b,q) in zip(V,V[1:])]; P.box("鉄",-.17,.17,.12,.195,.11,.13,bottom=True); bar(P,"木",(.28,-.2,.11),(.34,.2,.11),.012,5); drum(P,"布_白",.345,.22,.03,.03,.09,.14,8)
def rin(P):
    """大きいりん"""
    P.box("木",-.2,.2,-.2,.2,0,.26); drum(P,"看板_赤",0,0,.19,.16,.26,.33,14); drum(P,"金箔",0,0,.13,.18,.33,.55,16,False); drum(P,"金箔",0,0,.17,.12,.54,.36,16,False); bar(P,"鼻_茶",(-.1,.2,.28),(.16,.26,.30),.014,5)
def isu_zu(P):
    """法事のときに使う、低いいす"""
    P.box("布_紺",-.21,.21,-.18,.18,.27,.32,bottom=True); [bar(P,"車_銀",(s*.19,-.16,0),(s*.19,.16,.27),.011,4) for s in(-1,1)]; [bar(P,"車_銀",(s*.17,.16,0),(s*.17,-.16,.27),.011,4) for s in(-1,1)]
def tourou(P):
    """つり灯ろう。中に小さい明かり"""
    drum(P,"金箔",0,0,.03,.20,.34,.24,6); drum(P,"看板灯_黄",0,0,.13,.13,.02,.24,6); [bar(P,"金箔",(.14*math.cos(a),.14*math.sin(a),0),(.14*math.cos(a),.14*math.sin(a),.25),.012,4) for a in[math.tau*i/6 for i in range(6)]]; drum(P,"金箔",0,0,.17,.17,-.02,.02,6); bar(P,"金箔",(0,0,.34),(0,0,1.0),.006,3)
def tengai(P):
    """上から下がる、金のかざり"""
    drum(P,"金箔",0,0,.62,.30,0,.16,8); drum(P,"金箔",0,0,.64,.64,-.05,0,8); [[drum(P,"金箔",.6*math.cos(a),.6*math.sin(a),.012,.018,-.12-.09*k,-.06-.09*k,5) for k in range(4)] for a in[math.tau*i/16 for i in range(16)]]; bar(P,"金箔",(0,0,.16),(0,0,.9),.012,4)
def dan(P,Z):
    """仏だん。黒い段に、像、ろうそく、花、香炉、お供え"""
    P.box("車_黒",-2.3,2.3,-1.0,.45,0,1.0); P.box("朱",-2.36,2.36,-1.0,.51,.92,1.0,bottom=True); [P.box("金箔",-2.2+.55*i,-1.80+.55*i,.451,.456,.2,.8,bottom=True) for i in range(8)]; [P.box("車_黒",s*2.1-.05,s*2.1+.05,-.95,-.85,1.0,Z) for s in(-1,1)]; [P.box("金箔",s*2.1-.055,s*2.1+.055,-.955,-.845,z,z+.1) for s in(-1,1) for z in(1.0,Z-.3)]
    P.box("車_黒",-.55,.55,-.95,-.15,1.0,1.42); P.box("金箔",-.5,.5,-.149,-.146,1.08,1.34,bottom=True); share.put(P,"木の仏さま",butsuzo,0,-.55,1.42,0); P.box("金箔",-2.05,2.05,-.98,-.96,1.0,Z,bottom=True)
    P.box("車_黒",-1.0,1.0,.75,1.25,0,.72,bottom=True); P.box("看板_赤",-1.0,1.0,1.251,1.256,.25,.70,bottom=True); [P.box("金箔",-.9+.3*i,-.74+.3*i,1.257,1.26,.38,.55,bottom=True) for i in range(7)]
    drum(P,"金箔",0,1.0,.09,.12,.72,.90,12); P.poly("側溝",[(.1*math.cos(math.tau*i/10),1.+.1*math.sin(math.tau*i/10),.89) for i in range(10)]); [bar(P,"看板_緑",(u,1.02,.88),(u,1.02,1.06),.003,3) for u in(-.03,.0,.03)]
    for s in(-1,1): drum(P,"金箔",s*.45,1.0,.07,.02,.72,.80,10); drum(P,"金箔",s*.45,1.0,.02,.02,.80,1.0,8); drum(P,"看板_白",s*.45,1.0,.016,.016,1.0,1.18,8); drum(P,"看板灯_黄",s*.45,1.0,.012,.002,1.18,1.235,6); drum(P,"金箔",s*.82,1.0,.05,.09,.72,.98,10,False); r=random.Random(s+5); [(bar(P,"葉_暗",(s*.82,1.0,.95),(q:=(s*.82+r.uniform(-.16,.16),1.0+r.uniform(-.1,.1),1.2+r.uniform(0,.2))),.006,3),michi.drum(P,r.choice(("看板_白","看板_黄","看板_白","布_桃")),q[0],q[1],.03,.05,q[2],q[2]+.03,7)) for _ in range(9)]
    for s in(-1,1): [drum(P,r_,s*1.5+.09*(i%3-1)*(1-i//5*.6),.1,.055,.05,1.0+.085*(i//3),1.08+.085*(i//3),8) for i,r_ in enumerate(("橙","橙","橙","橙","橙","橙","橙"))]; drum(P,"鼻_茶",s*1.5,.1,.17,.2,.99,1.01,12)
def hondo(P,L,r):
    """本堂。原点は建物のまん中。+y が表"""
    a,b=8.4,7.2; Z=4.55; U=[-a+2*a*i/7 for i in range(8)]; V=[-b+2*b*i/5 for i in range(6)]
    P.box("石垣",-a-1.7,a+1.7,-b-1.7,b+2.2,0,.32,"側溝"); [drum(P,"墓石",u,v,.24,.20,.32,.45,10) for u in U for v in(-b,b,b+1.5)] if L>=2 else 0
    P.box("木",-a-1.35,a+1.35,-b-1.35,b+1.75,F0-.14,F0,bottom=True)                                                                                                      # 縁側
    if L<3: P.box("壁_白",-a,a,-b,b,F0,Z); [P.box("木",u-.15,u+.15,b-.1,b+.12,F0,Z) for u in U]; [P.front("木",u+.3,u+2.1,F0,3.4,b+.03) for u in U[:-1]]; yane(P,a+3.0,b+3.0,Z+.05,6.6,.52,a-1.2,L); return
    [P.box("木",u-.09,u+.09,v-.09,v+.09,.32,F0-.14) for u in[-a-1.2+(2*a+2.4)*i/8 for i in range(9)] for v in(-b-1.2,b+1.6)]; [P.box("木",u-.09,u+.09,v-.09,v+.09,.32,F0-.14) for v in[-b+2*b*i/5 for i in range(6)] for u in(-a-1.2,a+1.2)]
    P.box("鉄",-a+.1,a-.1,-b+.1,b-.1,.32,.34); [P.box("木",u-.16,u+.16,v-.16,v+.16,.34,Z+.25) for u in U for v in(-b,b)]; [P.box("木",u-.16,u+.16,v-.16,v+.16,.34,Z+.25) for v in V[1:-1] for u in(-a,a)]; [P.box("木",u-.15,u+.15,b+1.35,b+1.65,.4,Z+.1) for u in(-2.62,2.62)]
    # 壁。横と裏は白い壁と板、表は6間。まん中の2間の戸をあけてある
    for x,o in((-a,-1),(a,1)):
        for i,(p,q) in enumerate(zip(V,V[1:])):
            p,q=p+.16,q-.16
            if i in(3,4): P.side("木",p,q,F0,3.1,x+o*.02,o); shoji(P,x,p,q,F0,3.1,"x",-o)
            else: P.side("板壁",p,q,F0,2.1,x+o*.05,o); P.side("壁_白",p,q,2.1,3.1,x+o*.05,o); P.side("内_白",p,q,F0,3.1,x-o*.05,-o)
            P.side("壁_白",p,q,3.3,Z,x+o*.05,o); P.side("内_白",p,q,3.3,Z,x-o*.05,-o)
        P.box("木",x-.1,x+.1,-b,b,3.1,3.3,bottom=True)
    P.front("板壁",-a,a,F0,2.1,-b-.05,-1); P.front("壁_白",-a,a,2.1,Z,-b-.05,-1); P.front("内_白",-a,a,F0,Z,-b+.05)
    for i,(p,q) in enumerate(zip(U,U[1:])):
        p,q=p+.16,q-.16; P.front("壁_白",p,q,3.3,Z,b+.05); P.front("内_白",p,q,3.3,Z,b-.05,-1); m=(p+q)/2
        if i==3: pass                                                                   # まん中は、あけてある
        elif i in(2,4): g=(p,m) if i==2 else (m,q); tobira(P,*g,F0,3.1,b+.02); tobira(P,*g,F0,3.1,b-.07)      # 横の戸は半分あけてある。上がる人はここから
        else: tobira(P,p,m,F0,3.1,b+.0); tobira(P,m,q,F0,3.1,b+.0)
        P.box("木",p,q,b-.05,b+.05,3.72,3.80,bottom=True); [P.box("木",p+(q-p)*j/9-.02,p+(q-p)*j/9+.02,b-.03,b+.07,3.36,3.72) for j in range(1,9)]                                      # 欄間
    P.box("木",-a,a,b-.12,b+.12,3.1,3.3,bottom=True); P.box("木",-a,a,b-.12,b+.12,F0,F0+.05); P.box("木",-a-.2,a+.2,b-.13,b+.13,Z,Z+.28,bottom=True); P.box("木",-a-.2,a+.2,-b-.13,-b+.13,Z,Z+.28,bottom=True); [P.box("木",x-.13,x+.13,-b,b,Z,Z+.28,bottom=True) for x in(-a,a)]
    [masu(P,u,v,Z+.28) for u in U for v in(b,)]; [masu(P,x,v,Z+.28) for x in(-a,a) for v in V[1:-1]]
    # 軒。たるきを二重に
    X,Y=a+3.0,b+3.0; z=Z+.72; H=yane(P,X,Y,z,6.6,.52,a-1.2,3); k=int(2*X/.42); up=lambda u:.42*abs(u)**3.2*.8
    Xg=a-1.2; ty=lambda t:Y*(1-t); tx=lambda t:X-(X-Xg)*min(1,t/.52)
    for s in(1,-1):
        for c in[-X+.3+.42*i for i in range(k)]:
            t=1-(b-.1)/Y; t=min(t,(X-abs(c))/(X-Xg)*.52-.03) if abs(c)<X else 0
            if t>.02: bar(P,"木",(c,s*ty(t),z+H(t)-.36),(c,s*(Y-.12),z+up(c/X)-.28),.045,4)
        for c in[-Y+.3+.42*i for i in range(int(2*Y/.42))]:
            t=min(.52*(X-a+.1)/(X-Xg),1-abs(c)/Y-.03)
            if t>.02: bar(P,"木",(s*tx(t),c,z+H(t)-.36),(s*(X-.12),c,z+up(c/Y)-.28),.045,4)
    q=z+H(1-b/Y)-.20; [P.front("壁_白",-a,a,Z+.26,q,s*b,s) for s in(1,-1)]; q=z+H(.52*(X-a)/(X-Xg))-.20; [P.side("壁_白",-b,b,Z+.26,q,s*a,s) for s in(1,-1)]                  # 軒の下のすき間をふさぐ
    P.poly("木",[(-a,-b,Z+.3),(a,-b,Z+.3),(a,b,Z+.3),(-a,b,Z+.3)])
    # 階段、さいせん箱、すずと綱、がく
    for i in range(5): P.box("木",-2.4,2.4,b+1.75+.30*i-.02,b+2.05+.30*i,.32 if i<4 else 0,F0-.17*(i+1)-(.0 if i<4 else .05),bottom=True)
    [bar(P,"木",(s*2.5,b+1.7,F0+.75),(s*2.5,b+3.1,.95),.05,6) for s in(-1,1)]; [drum(P,"木",s*2.5,v,.07,.07,zz,zz+h_,8) for s in(-1,1) for v,zz,h_ in((b+1.65,F0,.95),(b+3.15,.32,.85))]; [drum(P,"銅板",s*2.5,v,.08,.03,zz,zz+.14,8) for s in(-1,1) for v,zz in((b+1.65,F0+.95),(b+3.15,1.17))]
    for z_ in(.35,.72):                                                              # 縁側の手すり
        [bar(P,"木",(s*2.6,b+1.62,F0+z_),(s*(a+1.25),b+1.62,F0+z_),.035,6) for s in(-1,1)]; [bar(P,"木",(s*(a+1.25),b+1.62,F0+z_),(s*(a+1.25),-b-1.25,F0+z_),.035,6) for s in(-1,1)]
    [P.box("木",s*u-.045,s*u+.045,b+1.575,b+1.665,F0,F0+.72) for s in(-1,1) for u in(4.2,5.9,7.7,a+1.25)]; [P.box("木",s*(a+1.25)-.045,s*(a+1.25)+.045,v-.045,v+.045,F0,F0+.72) for s in(-1,1) for v in V]
    P.box("木",-.62,.62,b+.62,b+1.15,F0,F0+.62); [P.box("木",-.58+.115*i,-.525+.115*i,b+.58,b+1.12,F0+.62,F0+.645) for i in range(11)]; omote.text(kit.Put(P.M,*P.p(0,b+1.15,0)[:2],math.atan2(P.s,P.c),P.z),"金箔","ホウノウ",.48,F0+.44,.26,.004)
    drum(P,"金箔",0,b+1.42,.20,.20,3.42,3.52,16); drum(P,"金箔",0,b+1.42,.14,.20,3.36,3.42,16); q=[(.03*math.sin(i*1.3),b+1.42+.03*math.cos(i*1.3),3.36-.14*i) for i in range(12)]; [bar(P,("布_白","看板_赤","布_白","布_紺")[i%4],x_,y_,.035,6) for i,(x_,y_) in enumerate(zip(q,q[1:]))]
    P.box("鼻_茶",-1.0,1.0,b+.10,b+.16,3.36,4.06,bottom=True); P.box("金箔",-.95,.95,b+.16,b+.163,3.41,4.01,bottom=True); P.box("鼻_茶",-.9,.9,b+.163,b+.166,3.46,3.96,bottom=True); omote.text(P,"金箔","リウンジ",.74,3.92,.40,b+.17,bold=.14)
    # 中。手前はたたみ、奥は一段上がった板の間
    yn=-1.6; tatami(P,-a+.17,a-.17,yn,b-.13,F0+.02); P.box("板_脱衣",-a+.1,a-.1,-b+.1,yn,F0,F0+.24); P.box("車_黒",-a+.1,a-.1,yn-.02,yn+.08,F0,F0+.25)
    P.poly("木",[(-a,b,Z-.05),(a,b,Z-.05),(a,-b,Z-.05),(-a,-b,Z-.05)]); [P.box("鼻_茶",-a,a,v-.035,v+.035,Z-.13,Z-.05,bottom=True) for v in[-b+.9*i for i in range(1,16)]]; [P.box("鼻_茶",u-.035,u+.035,-b,b,Z-.125,Z-.05,bottom=True) for u in[-a+.93*i for i in range(1,18)]]                 # 格子の天井
    for s in(-1,1): drum(P,"木",s*2.9,yn,.17,.17,F0,Z,14); drum(P,"木",s*5.7,yn,.17,.17,F0,Z,14); P.box("木",*sorted((s*2.9,s*5.7)),yn-.06,yn+.06,3.2,3.4,bottom=True); P.box("金箔",*sorted((s*3.1,s*5.5)),yn-.02,yn+.02,3.45,4.1,bottom=True); [P.box("鼻_茶",s*u-.02,s*u+.02,yn-.03,yn+.03,3.45,4.1) for u in(3.7,4.3,4.9)]; P.box("内_白",*sorted((s*5.85,s*(a-.1))),yn-.05,yn+.05,F0+.24,Z-.1)
    P.box("木",-2.9,2.9,yn-.08,yn+.08,3.55,3.8,bottom=True); P.box("金箔",-2.7,2.7,yn-.025,yn+.025,3.82,4.35,bottom=True); [P.box("布_白" if i%2 else "布_紺",-2.7+.36*i,-2.34+.36*i,yn+.09,yn+.10,3.28,3.60,bottom=True) for i in range(15)]
    D=at(P,0,-b+1.5,0); D=kit.Put(D.M,*P.p(0,-b+1.5,0)[:2],math.atan2(P.s,P.c),P.z+F0+.24); dan(D,Z-F0-.34)
    share.put(P,"金のかざり",tengai,0,-b+3.6,3.55,0); [share.put(P,"つり灯ろう",tourou,s*u,yn+.7,2.95,0) for s in(-1,1) for u in(1.6,4.3)]; [michi.DENKYU.append((*P.p(u,v,F0+2.7),e)) for u,v,e in((0,-b+3.2,1.6),(-4.3,.6,1.2),(4.3,.6,1.2))]
    from gakko import lamp; [lamp(P,x_,-b+4.6,Z-.25,1.3,.3) for x_ in(-1.6,0,1.6)]; [lamp(P,x_,-b+2.2,Z-.25,1.3,.3) for x_ in(-1.3,1.3)]; [lamp(P,s*3.6,v,Z-.35,1.3) for s in(-1,1) for v in(1.2,4.6)]
    share.put(P,"木魚",mokugyo,.95,-b+4.25,F0+.24,0); share.put(P,"大きいりん",rin,-.95,-b+4.25,F0+.24,0); P.box("看板_赤",-.42,.42,-b+3.85,-b+4.6,F0+.24,F0+.34); P.box("車_黒",-.45,.45,-b+3.25,-b+3.6,F0+.24,F0+.55,bottom=True); P.box("看板_黄",-.16,.16,-b+3.3,-b+3.52,F0+.55,F0+.58)
    X_=a-1.6; drum(P,"木",X_,-b+2.6,.05,.05,F0+.24,F0+.9,8); import shoubou; shoubou.drum2(P,"朱",X_-.45,-b+2.6,F0+1.35,.42,.9,1,18); shoubou.drum2(P,"布_白",X_-.47,-b+2.6,F0+1.35,.37,.94,1,18)                        # 太鼓
    [share.put(P,"低いいす",isu_zu,s*(1.5+.62*i),1.4+.85*j,F0+.02,math.pi) for s in(-1,1) for i in range(6) for j in range(3)]; [P.box("布_紺",-a+.5,-a+1.0,2.2+.0,2.7,F0+.02+.07*i,F0+.08+.07*i,bottom=True) for i in range(9)]
    P.box("木",a-1.0,a-.35,b-2.4,b-1.2,F0+.02,F0+.72); P.box("看板_白",a-.85,a-.5,b-2.1,b-1.7,F0+.72,F0+.73); P.box("看板_白",a-.12,a-.10,b-2.6,b-1.0,F0+1.1,F0+1.9,bottom=True)
def masu(P,u,v,z):
    """柱の上の、軒を受ける組み木"""
    P.box("木",u-.22,u+.22,v-.22,v+.22,z,z+.14,bottom=True); P.box("木",u-.6,u+.6,v-.08,v+.08,z+.14,z+.28,bottom=True); P.box("木",u-.08,u+.08,v-.6,v+.6,z+.14,z+.28,bottom=True); [P.box("木",u+p-.1,u+p+.1,v+q-.1,v+q+.1,z+.28,z+.38,bottom=True) for p,q in((-.5,0),(.5,0),(0,.5),(0,-.5))]
def tobira(P,x0,x1,z0,z1,y):
    """板とさんの、おもい戸。上は格子"""
    P.box("木",x0+.01,x1-.01,y-.02,y+.02,z0+.05,z1,bottom=True); [P.box("木",x0+.01,x1-.01,y-.045,y+.045,z,z+.08,bottom=True) for z in(z0+.06,z0+.72,z1-.09)]; [P.box("木",x,x+.07,y-.04,y+.04,z0+.06,z1) for x in(x0+.01,x1-.08)]; n=max(2,int((x1-x0)/.14))
    for e in(1,-1): P.front("布_白",x0+.09,x1-.09,z0+.84,z1-.12,y+e*.024,e)
    [P.box("木",x0+.08+(x1-x0-.16)*i/n-.012,x0+.08+(x1-x0-.16)*i/n+.012,y-.036,y+.036,z0+.80,z1-.09) for i in range(1,n)]; [P.box("木",x0+.08,x1-.08,y-.034,y+.034,z,z+.024,bottom=True) for z in[z0+.80+.17*i for i in range(1,int((z1-z0-.9)/.17))]]
def shoji(P,x,y0,y1,z0,z1,d,o):
    P.side("布_白",y0,y1,z0+.45,z1,x+o*.03,o); P.side("木",y0,y1,z0,z0+.45,x+o*.03,o); [P.box("木",*sorted((x+o*.03,x+o*.055)),y-.012,y+.012,z0,z1) for y in[y0+(y1-y0)*i/8 for i in range(9)]]; [P.box("木",*sorted((x+o*.03,x+o*.055)),y0,y1,z,z+.024,bottom=True) for z in[z0+.45+.3*i for i in range(int((z1-z0-.45)/.3)+1)]]
def sanmon(P,L):
    """山門。4本の柱と控えの柱、板の戸、瓦の屋根"""
    [P.box("木",x-.2,x+.2,-.2,.2,.12,3.9) for x in(-1.75,1.75)]; [P.box("木",x-.14,x+.14,v-.14,v+.14,.12,3.3) for x in(-1.75,1.75) for v in(-1.45,1.45)]; [P.box("墓石",x-.32,x+.32,v-.32,v+.32,0,.13) for x in(-1.75,1.75) for v in(-1.45,0,1.45)]
    P.box("木",-2.5,2.5,-.16,.16,3.25,3.6,bottom=True); P.box("木",-2.3,2.3,-.12,.12,2.75,2.95,bottom=True); [P.box("木",x-.08,x+.08,-1.6,1.6,2.9,3.1,bottom=True) for x in(-1.75,1.75)]; P.box("木",-1.55,1.55,-.12,.12,0.,.10); [P.box("木",-2.6,2.6,v-.1,v+.1,3.3,3.48,bottom=True) for v in(-1.45,1.45)]
    if L>=3:
        koyane(P,"切妻",K,-2.6,2.6,-1.6,1.6,3.55,1.45,SR(),.75); [bar(P,"木",(-3.2+.32*i,s*.05,4.78),(-3.2+.32*i,s*2.25,2.79),.035,4) for i in range(21) for s in(-1,1)]
        for s in(-1,1): T=[(s*1.66+.0,-.05,0)]; [P.box("木",s*1.55-.05,s*1.55+.05,-1.52,-.05,.12,2.70,bottom=True) ,*[P.box("木",*sorted((s*1.50,s*1.44)),-1.52,-.05,z,z+.12,bottom=True) for z in(.3,1.3,2.4)]]; [drum(P,"鉄",s*1.43,-1.35+.3*i,.03,.03,z,z+.04,6) for i in range(5) for z in(.36,1.36,2.46)]
        P.box("木",1.98,2.24,.16,.22,1.1,2.6,bottom=True); omote.text(P,"看板_白","リウンジ",2.18,2.5,.28,.225,down=True); P.box("鼻_茶",-.7,.7,.16,.22,3.0,3.24,bottom=True)
        for s in(-1,1): P.box("壁_白",*sorted((s*2.1,s*4.4)),-.14,.14,.3,1.9,bottom=True); P.box("板壁",*sorted((s*2.1,s*4.4)),-.16,.16,0,.75); koyane(P,"切妻",K,*sorted((s*2.15,s*4.35)),-.14,.14,1.95,.22,SR(),.18)
    else: kit.gable(P,K,"木",-2.6,2.6,-1.6,1.6,3.55,1.45,.75)
def koyane(P,shape,m,x0,x1,y0,y1,z,h,r=None,e=.45):
    """寺の小さい屋根。ie.roof と同じ寸法で、雨どいとアンテナが無い"""
    X0,X1,Y0,Y1=x0-e,x1+e,y0-e,y1+e; cx,cy=(x0+x1)/2,(y0+y1)/2; long=x1-x0>=y1-y0; T=.12; dn=lambda p,k:(p[0],p[1],p[2]-k); up=lambda p:(p[0],p[1],p[2]+.05); kind="瓦"
    if shape=="切妻":
        q=e*h/(min(x1-x0,y1-y0)/2); ze=z-q; t=z+h
        if long: S=[((X0,Y0,ze),(X1,Y0,ze),(X1,cy,t),(X0,cy,t)),((X1,Y1,ze),(X0,Y1,ze),(X0,cy,t),(X1,cy,t))]; R_=((X0-.02,cy,t),(X1+.02,cy,t))
        else: S=[((X0,Y1,ze),(X0,Y0,ze),(cx,Y0,t),(cx,Y1,t)),((X1,Y0,ze),(X1,Y1,ze),(cx,Y1,t),(cx,Y0,t))]; R_=((cx,Y0-.02,t),(cx,Y1+.02,t))
        H_=[]
        for g in((x0,x1) if long else (y0,y1)): V=[(g,y0,z-.02),(g,y1,z-.02),(g,cy,z+h-.1)] if long else [(x0,g,z-.02),(x1,g,z-.02),(cx,g,z+h-.1)]; [P.poly("壁_白" if x1-x0>1.5 and y1-y0>1.5 else "木",V[::o]) for o in(1,-1)]
    else:
        ze=z-.12; t=z+h; i=min(X1-X0,Y1-Y0)/2
        if long: a,b=(X0+i,cy,t),(X1-i,cy,t); S=[((X0,Y0,ze),(X1,Y0,ze),b,a),((X1,Y1,ze),(X0,Y1,ze),a,b),((X0,Y1,ze),(X0,Y0,ze),a,a),((X1,Y0,ze),(X1,Y1,ze),b,b)]
        else: a,b=(cx,Y0+i,t),(cx,Y1-i,t); S=[((X0,Y0,ze),(X1,Y0,ze),a,a),((X1,Y1,ze),(X0,Y1,ze),b,b),((X0,Y1,ze),(X0,Y0,ze),a,b),((X1,Y0,ze),(X1,Y1,ze),b,a)]
        R_=(a,b); H_=[((X0,Y0,ze),a),((X1,Y1,ze),b),((X0,Y1,ze),a if long else b),((X1,Y0,ze),b if long else a)]
    for A,B,b_,a_ in S:
        ie.slope(P,m,A,B,b_,a_,kind); P.poly("木",[dn(p,T) for p in(A,a_,b_,B)]); P.poly("鼻_茶",[dn(A,T+.02),dn(B,T+.02),dn(B,-.03),dn(A,-.03)])
        if shape=="切妻": [P.poly("鼻_茶",[dn(u,T+.06),dn(v,T+.06),dn(v,-.03),dn(u,-.03)][::o]) for u,v in((A,a_),(B,b_)) for o in(1,-1)]
    if math.dist(*R_)>.1: P.box(m,*((R_[0][0],R_[1][0],cy-.13,cy+.13) if long else (cx-.13,cx+.13,R_[0][1],R_[1][1])),t-.05,t+.18); bar(P,m,(R_[0][0],R_[0][1],t+.2),(R_[1][0],R_[1][1],t+.2),.075,8); [P.box(m,p[0]-.17,p[0]+.17,p[1]-.17,p[1]+.17,t-.12,t+.42) for p in R_] if h>.7 else 0
    for p,c in H_: bar(P,m,up(p),up(c),.10,6)
class SR(random.Random):
    """屋根をかならず瓦にする、さいころ"""
    def __init__(s): random.Random.__init__(s,3); s.n=0
    def random(s): return .3
def kane(P,L):
    """鐘つき堂。石を積んだ台、ころびの付いた4本の柱、鐘、つく丸太"""
    P.box("石垣",-2.5,2.5,-2.5,2.5,0,1.05,"側溝"); [P.box("側溝",-.8,.8,2.5+.28*i,2.78+.28*i,0,.84-.21*i) for i in range(4)]; z=1.05
    [bar(P,"木",(x*1.75,y*1.75,z),(x*1.5,y*1.5,4.35),.16,8) for x in(-1,1) for y in(-1,1)]; [P.box("木",-1.95,1.95,v-.07,v+.07,q,q+.2,bottom=True) for v in(-1.62,1.62) for q in(3.55,4.25)]; [P.box("木",v-.07,v+.07,-1.95,1.95,q+.1,q+.3,bottom=True) for v in(-1.62,1.62) for q in(3.55,4.25)]; P.box("木",-.12,.12,-1.6,1.6,4.42,4.62,bottom=True)
    if L>=3: koyane(P,"寄棟",K,-1.8,1.8,-1.8,1.8,4.6,1.7,SR(),1.0); [P.poly("木",[(-2.7,-2.7,4.44),(-2.7,2.7,4.44),(2.7,2.7,4.44),(2.7,-2.7,4.44)])]
    else: kit.hip(P,K,-1.8,1.8,-1.8,1.8,4.6,1.7,1.)
    V=((.44,2.35),(.46,2.45),(.42,2.6),(.41,3.1),(.38,3.5),(.28,3.72),(.0,3.8)); [drum(P,"銅板",0,0,a,b,p,q,20,False) for (a,p),(b,q) in zip(V,V[1:])]; [drum(P,"銅板",0,0,b,a,q,p,20,False) for (a,p),(b,q) in zip(V[:4],V[1:4])]; [drum(P,"銅板",0,0,.435,.435,q,q+.03,20,False) for q in(2.62,2.95,3.3)]; bar(P,"銅板",(0,0,3.78),(0,0,4.42),.05,6)
    if L>=3: [bar(P,"銅板",(.41*math.cos(a),.41*math.sin(a),q),(.44*math.cos(a),.44*math.sin(a),q),.02,5) for a in[math.tau*i/16 for i in range(16)] for q in(3.38,3.46)]; bar(P,"木",(-.75,0,2.72),(-2.2,0,2.72),.10,10); [bar(P,"草_枯",(x,0,2.72),(x,0,3.55),.014,4) for x in(-1.0,-1.9)]; bar(P,"草_枯",(-2.15,0,2.7),(-2.35,.1,1.9),.016,4)
def jizou(P):
    """石のお地蔵さん。赤いよだれかけ"""
    drum(P,"墓石",0,0,.17,.15,0,.12,12); [drum(P,"墓石",0,0,a,b,p,q,12,q>.8) for a,b,p,q in((.13,.12,.12,.45),(.12,.09,.45,.58),(.05,.06,.58,.61),(.075,.085,.61,.68),(.085,.05,.68,.78),(.05,.0,.78,.80))]; n=7; A=[math.pi*(.5+.42*(i/n*2-1)) for i in range(n+1)]; [[P.poly("看板_赤",[(.105*math.cos(p),.105*math.sin(p),.60),(.105*math.cos(q),.105*math.sin(q),.60),(.15*math.cos(q),.15*math.sin(q),.42),(.15*math.cos(p),.15*math.sin(p),.42)][::e]) for e in(1,-1)] for p,q in zip(A,A[1:])]; drum(P,"看板_赤",0,0,.088,.075,.715,.76,12,False)
def okeya(P):
    """墓参りの、水くみ場。おけとひしゃくの棚"""
    [P.box("木",x-.05,x+.05,y-.05,y+.05,0,2.2) for x in(-1.3,1.3) for y in(-.45,.45)]; koyane(P,"切妻","屋根_青",-1.35,1.35,-.5,.5,2.2,.4,SR(),.25)
    for z in(.35,.85,1.35): P.box("木",-1.3,1.3,-.42,-.02,z,z+.03,bottom=True); [(drum(P,"木",-1.08+.31*i,-.22,.10,.12,z+.03,z+.25,10,False),drum(P,"鼻_茶",-1.08+.31*i,-.22,.118,.12,z+.16,z+.19,10,False),bar(P,"木",(-1.19+.31*i,-.22,z+.36),(-.97+.31*i,-.22,z+.36),.012,4)) for i in range(8)]
    P.box("側溝",-.7,.7,.0,.5,0,.5); P.poly("池",[(-.6,.08,.505),(.6,.08,.505),(.6,.42,.505),(-.6,.42,.505)]); bar(P,"車_銀",(0,-.02,.4),(0,-.02,.95),.02,6); bar(P,"車_銀",(0,-.02,.95),(0,.15,.95),.018,6); [bar(P,"木",(.9+.07*i,.3,0),(.95+.07*i,.2,1.2),.012,4) for i in range(2)]
def chozu(P):
    """手を洗う所。4本の柱と屋根、石の水ばち"""
    [P.box("木",x-.08,x+.08,y-.08,y+.08,.1,2.4) for x in(-1.1,1.1) for y in(-.8,.8)]; P.box("側溝",-1.5,1.5,-1.2,1.2,0,.1); [P.box("木",-1.2,1.2,v-.05,v+.05,2.2,2.36,bottom=True) for v in(-.8,.8)]; [P.box("木",v-.05,v+.05,-.9,.9,2.3,2.44,bottom=True) for v in(-1.1,1.1)]; koyane(P,"切妻",K,-1.2,1.2,-.9,.9,2.45,.75,SR(),.55)
    P.box("墓石",-.62,.62,-.36,.36,.1,.68); P.poly("池",[(-.5,-.25,.683),(.5,-.25,.683),(.5,.25,.683),(-.5,.25,.683)]); [bar(P,"草_枯",(-.7,k,.72),(.7,k,.72),.015,6) for k in(-.1,.1)]; [(bar(P,"木",(-.3+.3*i,.3,.75),(-.26+.3*i,-.18,.75),.009,4),drum(P,"木",-.255+.3*i,-.2,.035,.035,.71,.79,8,False)) for i in range(3)]; bar(P,"草_枯",(-.55,-.7,1.0),(-.3,-.05,.92),.025,8)
def kuri(P,W,D,L,r):
    """庫裏。お坊さんの家。古い大きな民家の形"""
    x0,x1,y0,y1=-W/2,W/2,-D/2,D/2; P.box("側溝",x0-.1,x1+.1,y0-.1,y1+.1,0,.35); P.box("板壁",x0,x1,y0,y1,.35,1.25); P.box("壁_白",x0+.02,x1-.02,y0+.02,y1-.02,1.25,3.3); [P.box("木",u-.07,u+.07,y1-.04,y1+.05,.35,3.3) for u in[x0+W*i/7 for i in range(8)]]; [P.box("木",u-.07,u+.07,y0-.05,y0+.04,.35,3.3) for u in[x0+W*i/7 for i in range(8)]]
    if L>=3: koyane(P,"寄棟",K,x0,x1,y0,y1,3.3,3.1,SR(),1.0)
    else: kit.hip(P,K,x0,x1,y0,y1,3.3,3.1,1.)
    for i in range(7):
        a,b=x0+W*i/7+.12,x0+W*(i+1)/7-.12
        if i==2: P.box("木",a-.6,b+.6,y1+1.5,y1+1.62,2.45,2.6,bottom=True); [P.box("木",u-.07,u+.07,y1+1.48,y1+1.62,.1,2.5) for u in(a-.5,b+.5)]; P.front("玄関戸",a,b,.4,2.3,y1+.06); [P.box("木",a+(b-a)*j/8-.012,a+(b-a)*j/8+.012,y1+.06,y1+.085,.4,2.3) for j in range(9)]; (koyane(P,"切妻",K,a-.5,b+.5,y1-.2,y1+1.6,2.65,.9,SR(),.4) if L>=3 else 0); P.box("側溝",a-.6,b+.6,y1,y1+1.7,0,.2); P.box("木",b+.2,b+.36,y1+.05,y1+.08,1.5,2.1,bottom=True); share.put(P,"かさ立て",kasa,a-.35,y1+.4,.2,0) if L>=3 else 0
        elif i not in(1,): kit.window(P,a+.1,b-.1,.95 if i>3 else 1.4,2.4,y1+.03,1,L)
        kit.window(P,a+.2,b-.2,1.5,2.4,y0-.03,-1,L) if i%2 else 0
def kasa(P): drum(P,"素焼き",0,0,.12,.14,0,.48,12,False); [bar(P,m,(.05*math.cos(a),.05*math.sin(a),.05),(.11*math.cos(a),.11*math.sin(a),.85),.02,5) for a,m in((.3,"布_紺"),(2.4,"看板_緑"),(4.4,"鉄"))]
def keiji(P):
    """山門のわきの掲示板。月の言葉と、行事の紙"""
    [P.box("木",x-.05,x+.05,-.05,.05,0,1.95) for x in(-1.0,1.0)]; P.box("木",-1.08,1.08,-.04,.02,.75,1.85,bottom=True); P.box("鼻_茶",-1.2,1.2,-.22,.22,1.95,2.0,bottom=True); P.box("看板_白",-.85,-.15,.02,.025,.85,1.75,bottom=True); omote.text(P,"鉄","アリガトウ",-.22,1.68,.155,.029,down=True); omote.text(P,"鉄","ヒビ",-.52,1.55,.155,.029,down=True); P.box("布_黄",.05,.5,.02,.025,1.2,1.75,bottom=True); P.box("看板_白",.55,.9,.02,.025,1.0,1.6,bottom=True); [P.box("鉄_灰",.60,.85,.026,.028,1.1+.07*i,1.115+.07*i,bottom=True) for i in range(6)]; [P.box("鉄_灰",.1,.45,.026,.028,1.3+.08*i,1.315+.08*i,bottom=True) for i in range(4)]
def make(P,l,w,d,r,L):
    import shisetsu; from shisetsu import trees,toro,graves,fence
    r=random.Random("梨雲寺"); P.M.quad("地面",[(q[0],q[1],l["z"]+.004) for q in l["p"]]); hx,hy=0.,-d/2+12.5; H=kit.Put(P.M,*P.p(hx,hy,0)[:2],math.atan2(P.s,P.c),P.z); hondo(H,L,r); yf=hy+7.2
    # 山門から本堂へ、石の道。まん中だけ少しずれる
    gx=0.; G=kit.Put(P.M,*P.p(gx,d/2-3.2,0)[:2],math.atan2(P.s,P.c),P.z); sanmon(G,L); y=yf+3.6; Y=[]
    while y<d/2-.05: h=min(r.uniform(.75,1.15),d/2-y); Y.append((y,y+h)); y+=h+.015
    for i,(p,q) in enumerate(Y):
        t=(p-yf-3.6)/(d/2-yf-3.6); c=hx+(gx-hx)*min(1,max(0,t*1.6-.3)); n=r.choice((2,3,3)); U=[c-1.35]+sorted(c+r.uniform(-.5,.5)+(2.7*k/n-1.35) for k in range(1,n))+[c+1.35]; [P.box("歩道" if (i+k)%4 else "側溝",a+.008,b-.008,p,q,0,.045+.004*((i*7+k*3)%3)) for k,(a,b) in enumerate(zip(U,U[1:]))] if L>=2 else P.box("歩道",c-1.35,c+1.35,p,q,0,.05)
    P.poly("砕石",[(hx-13,hy-10,.012),(hx+13,hy-10,.012),(hx+13,yf+9,.012),(hx-13,yf+9,.012)])
    if L>=2: [toro(P,hx+s*2.6,yf+5.2+4.5*i) for s in(-1,1) for i in range(2)]
    kx=min(w*.32,w/2-9); K_=kit.Put(P.M,*P.p(kx,d/2-9,0)[:2],math.atan2(P.s,P.c),P.z); kane(K_,L); graves(P,w*.2,w/2-2,-d/2+2,d/2-20,r,L)
    ux=max(-w/2+8.5,hx-19.5); U=kit.Put(P.M,*P.p(ux,hy+1.0,0)[:2],math.atan2(P.s,P.c),P.z); kuri(U,min(13,2*(ux+w/2)-3),9.,L,r)
    if L>=3:
        p,q=ux+min(13,2*(ux+w/2)-3)/2,hx-8.4-1.3; [P.box("木",u-.06,u+.06,hy+v-.06,hy+v+.06,.0,3.0) for u in[p+(q-p)*i/3 for i in range(4)] for v in(-1.,1.)]; P.box("木",p,q,hy-1.05,hy+1.05,F0-.2,F0-.08,bottom=True); koyane(P,"切妻",K,p,q,hy-1.0,hy+1.0,3.0,.6,SR(),.35)      # 本堂へのわたり廊下
        share.put(P,"手を洗う所",chozu,gx+4.4,d/2-10.5,.0,math.pi/2); share.put(P,"おけの棚",okeya,w*.2-1.9,d/2-22,.0,math.pi/2); share.put(P,"寺の掲示板",keiji,gx-5.7,d/2-2.0,.0,0)
        X,y=gx+6.2,d/2-6.0; P.box("側溝",X-1.7,X+1.7,y-.3,y+.3,0,.3); [share.put(P,"お地蔵さん",jizou,X-1.4+.56*i,y,.3,0) for i in range(6)]; [P.box("木",X+s*1.75-.05,X+s*1.75+.05,y-.35,y+.35,0,1.5) for s in(-1,1)]; koyane(P,"切妻",K,X-1.8,X+1.8,y-.4,y+.4,1.5,.35,SR(),.25)
        P.box("木",X-1.6,X+1.6,y+.32,y+.36,.18,.22); [share.put(P,"花の筒",hana,X-1.12+.56*i,y+.24,.3,0) for i in range(5)]
        import kusa; [kusa.put(P,r.choice(("細い草","根生え")),r.uniform(-w/2+1.5,w*.18),r.uniform(yf+10,d/2-1.2),r,0,r.uniform(.35,.7)) for _ in range(40)]
        share.MARU.update({"木魚":60,"木の仏さま":50,"大きいりん":50,"お地蔵さん":50}); michi.LAMPS.append((*P.p(gx+3.4,d/2-1.2,3.3),0))
    fence(P.M,l,L,r,"塀_白",9.2,1.7); trees(P,L,[(-w*.30,d/2-12)],r,(13.5,14.4),1); trees(P,L,[(-w*.44+3.1*i,d/2-3.0) for i in range(6) if abs(-w*.44+3.1*i+w*.30)>4]+[(r.uniform(hx-13,hx+12),-d/2+1.6) for _ in range(5)]+[(-w/2+2.0,hy+9+4*i) for i in range(4)],r,(4,7)); trees(P,L,[(hx+12.4,yf+2.5),(hx-12.6,yf+6.5)],r,(5.5,7),0)
def hana(P):
    drum(P,"車_銀",0,0,.03,.035,0,.18,8,False); r=random.Random(4); [(bar(P,"葉_暗",(0,0,.15),(q:=(r.uniform(-.09,.09),r.uniform(-.06,.06),.3+r.uniform(0,.12))),.004,3),drum(P,r.choice(("看板_白","看板_黄","布_桃","看板_赤")),q[0],q[1],.015,.032,q[2],q[2]+.02,6)) for _ in range(7)]
KAMEI=("ヤマダ","サトウ","ワタナベ","ナシダ","オオタ","イトウ","カワイ","タナカ","モリ","キシ","ノザワ","ハヤシ","コバヤシ","スギ")
def haka(P,r):
    """お墓1つ。幅1.3m、奥行1.5m。+y が前。石の色、形、家の名、花、線香、板の塔婆（とうば）が1つずつちがう"""
    m=r.choice(("墓石","墓石","側溝","壁_灰","変圧器")); g=r.random(); na=r.choice(KAMEI)+"ケ"; b=lambda M,x0,x1,y0,y1,z0,z1,**k:P.box(M,x0,x1,y0,y1,z0,z1,bottom=True,**k)
    for q in((-.65,.65,-.75,-.65),(-.65,-.55,-.65,.65),(.55,.65,-.65,.65),(-.65,-.22,.65,.75),(.22,.65,.65,.75)): b("側溝",*q,0,.24)
    P.poly("砕石",[(-.55,-.65,.12),(.55,-.65,.12),(.55,.65,.12),(-.55,.65,.12)]); b("側溝",-.22,.22,.50,.76,0,.145); y=-.24; ink="鉄" if m!="変圧器" else "看板_白"
    if g<.74:                                                                       # たてに長い、ふつうの墓
        b(m,-.42,.42,y-.36,y+.40,.12,.36); b(m,-.32,.32,y-.27,y+.28,.36,.60); b(m,-.23,.23,y-.20,y+.20,.60,.72); h=r.uniform(.58,.82); b(m,-.155,.155,y-.15,y+.15,.72,.72+h); t=.72+h; [P.poly(m,[(p[0]*.155,y+p[1]*.15,t),(q[0]*.155,y+q[1]*.15,t),(0,y,t+.05)]) for p,q in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1)))]; k=min(.155,(h-.12)/(len(na)*1.12)); omote.text(P,ink,na,k*.5,t-.07,k,y+.1512,down=True,bold=.13)
    elif g<.90:                                                                     # 横に長い、新しい墓
        b(m,-.48,.48,y-.30,y+.36,.12,.32); b(m,-.40,.40,y-.16,y+.14,.32,.42); P.poly(m,[(-.36,y+.10,.42),(.36,y+.10,.42),(.36,y-.02,.98),(-.36,y-.02,.98)][::-1]); P.poly(m,[(-.36,y-.13,.42),(.36,y-.13,.42),(.36,y-.13,.98),(-.36,y-.13,.98)]); P.poly(m,[(-.36,y-.13,.98),(.36,y-.13,.98),(.36,y-.02,.98),(-.36,y-.02,.98)]); [P.poly(m,[(x,y-.13,.42),(x,y+.10,.42),(x,y-.02,.98),(x,y-.13,.98)][::o]) for x,o in((.36,1),(-.36,-1))]; k=.12; omote.text(P,ink,na,omote.width(na,k)/2,.80,k,y+.075,bold=.13)
    else:                                                                           # 古い、石を5つ重ねた塔
        b(m,-.30,.30,y-.30,y+.30,.12,.30); b(m,-.17,.17,y-.17,y+.17,.30,.56); V=((.10,.56),(.17,.64),(.17,.76),(.10,.84)); [drum(P,m,0,y,p,q,u,v,10) for (p,u),(q,v) in zip(V,V[1:])]; [drum(P,m,0,y,p,q,u,v,4) for p,q,u,v in((.27,.29,.84,.90),(.29,.10,.90,1.04))]; drum(P,m,0,y,.05,.08,1.04,1.12,8); drum(P,m,0,y,.08,.0,1.12,1.26,8)
    f=y+.44
    for x in(-.27,.27):
        b(m,x-.07,x+.07,f-.08,f+.06,.12,.40); drum(P,"車_銀",x,f-.01,.028,.034,.40,.50,8,False)
        if r.random()<.55:
            for _ in range(6): u,v,z=x+r.uniform(-.08,.08),f+r.uniform(-.06,.06),.60+r.uniform(0,.16); bar(P,"葉_暗",(x,f-.01,.45),(u,v,z),.005,3); drum(P,r.choice(("看板_白","看板_黄","布_桃","葉_暗","葉_暗")),u,v,.016,.032,z,z+.022,6)
    b(m,-.13,.13,f-.08,f+.08,.12,.34); P.poly("側溝",[(-.09,f-.05,.342),(.09,f-.05,.342),(.09,f+.05,.342),(-.09,f+.05,.342)]); r.random()<.4 and [bar(P,"看板_緑",(u,f,.34),(u,f,.41),.003,3) for u in(-.03,0,.03)]; r.random()<.25 and drum(P,r.choice(("看板_白","車_銀")),.0,f+.16,.032,.032,.12,.24,8)
    if r.random()<.45: k=r.randint(1,4); [b("草_枯" if i%2 else "木",-.30+.11*i,-.225+.11*i,-.70,-.685,.12,1.35+.12*((i*2+k)%3)) for i in range(k)]; b("鉄_灰",-.36,.36,-.683,-.66,.78,.81)
    if r.random()<.35: b(m,.36,.44,-.55,-.10,.12,.78)
