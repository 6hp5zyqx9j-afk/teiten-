"""庭木。塀の上から頭の出る木で、町の道に緑を足す。昭和の家は、玉に刈った槙、松、金木犀、椿、足もとのサツキ。平成の終わりからの塀の無い家は、細い幹が何本か立つ木を1本。
   形は少しだけ作って share.py で使い回す。庭の広さ、門と車の口、家の年に合わせて置く"""
import math,random
import share
from ki import leaf,rod,unit
R=lambda *a: random.Random("/".join(map(str,a)))
def tama(P,c,a,b,h,r,m="葉",t=.036,per=620,core=.80):
    """葉のかたまり。c は中心、a と b は横の半径、h はたての半径。表に葉をすき間なく、中に暗い芯"""
    n,k=10,5; G=[[(c[0]+a*core*math.cos(math.tau*i/n)*math.cos(math.pi*(j/k-.5)),c[1]+b*core*math.sin(math.tau*i/n)*math.cos(math.pi*(j/k-.5)),c[2]+h*core*math.sin(math.pi*(j/k-.5))) for i in range(n)] for j in range(k+1)]
    for u,v in zip(G,G[1:]): [P.poly("葉_暗",[u[i],u[(i+1)%n],v[(i+1)%n],v[i]]) for i in range(n)]
    w=[r.uniform(0,6.28) for _ in range(4)]; area=4*math.pi*((a*b)**1.6/3+2*(math.sqrt(a*b)*h)**1.6/3)**(1/1.6)
    for _ in range(int(area*per)):
        z=r.uniform(-1,1); q=r.uniform(0,math.tau); s=math.sqrt(1-z*z); u=(s*math.cos(q),s*math.sin(q),z); k=1-.16*r.random()**1.5+.05*math.sin(3*q+w[0]+4*z)+.04*math.sin(5*q+w[1]-6*z); N=unit((u[0]/a,u[1]/b,u[2]/h)); e=u[2]+r.uniform(-.5,.5)
        leaf(P,"葉_明" if e>.75 else "葉_暗" if e<-.35 or m=="葉_暗" and e<.45 else m,(c[0]+a*u[0]*k,c[1]+b*u[1]*k,c[2]+h*u[2]*k),unit((N[0]+r.gauss(0,.45),N[1]+r.gauss(0,.45),N[2]+.35+r.gauss(0,.4))),t*r.uniform(.75,1.2),r,.1)
def miki(P,Q,r0,r1):
    """曲がった幹。Q は通る点"""
    n=len(Q)-1; D=[unit(tuple(Q[min(n,i+1)][k]-Q[max(0,i-1)][k] for k in range(3))) for i in range(n+1)]; [rod(P,"幹",Q[i],Q[i+1],r0+(r1-r0)*i/n,r0+(r1-r0)*(i+1)/n,9,D[i],D[i+1]) for i in range(n)]
def maki(P,r):
    """玉散らしの槙。曲がった幹から枝を出して、先を1つずつ丸く刈る"""
    H=2.55; a=r.uniform(0,6.28); X=lambda z:(.17*math.sin(z*2.3+a),.13*math.cos(z*2.0+a)); Z=[-.2,0,.35,.75,1.15,1.55,1.9,2.2]; miki(P,[(*X(z),z) for z in Z],.075,.035); tama(P,(*X(H-.22),H-.22),.36,.34,.25,r)
    q=a
    for i,z in enumerate((.95,1.2,1.45,1.7,1.95,1.05,1.55)):
        q+=2.4+r.uniform(-.3,.3); l=(.72-.20*(z-.9))*r.uniform(.85,1.1); s=.31-.05*(z-.9)+r.uniform(-.02,.04); o=X(z-.12); c=(o[0]+l*math.cos(q),o[1]+l*math.sin(q),z+.06); rod(P,"幹",(*o,z-.12),(o[0]+l*.55*math.cos(q+.25),o[1]+l*.55*math.sin(q+.25),z-.10),.032,.024,6); rod(P,"幹",(o[0]+l*.55*math.cos(q+.25),o[1]+l*.55*math.sin(q+.25),z-.10),(c[0],c[1],z-.05),.024,.016,6); tama(P,c,s,s*.95,.17,r)
def matsu(P,r):
    """松。ななめに立つ幹と、平らな段の葉"""
    a=r.uniform(-.5,.5); X=lambda z:(.30*math.sin(z*1.35)+.10*z,.12*math.sin(z*2.1+a)); Z=[-.2,0,.4,.85,1.3,1.75,2.2,2.6,2.95]; miki(P,[(*X(z),z) for z in Z],.10,.04); q=a
    def dan(c,s):
        n=int(s*s*520)
        for _ in range(n):
            u=s*math.sqrt(r.random()); w=r.uniform(0,math.tau); p=(c[0]+u*math.cos(w),c[1]+u*math.sin(w)*.9,c[2]+.13*(1-(u/s)**2)+r.uniform(-.03,.03))
            for _ in range(6): e=unit((r.gauss(0,.55)+.35*math.cos(w)*u/s,r.gauss(0,.55)+.35*math.sin(w)*u/s,1.)); l=r.uniform(.07,.12); g=unit((-e[1],e[0],0) if abs(e[2])<.99 else (1,0,0)); P.poly("葉_暗" if r.random()<.62 else "葉",[(p[0]-g[0]*.004,p[1]-g[1]*.004,p[2]),(p[0]+g[0]*.004,p[1]+g[1]*.004,p[2]),(p[0]+e[0]*l+g[0]*.002,p[1]+e[1]*l+g[1]*.002,p[2]+e[2]*l),(p[0]+e[0]*l-g[0]*.002,p[1]+e[1]*l-g[1]*.002,p[2]+e[2]*l)])
        for i in range(7): w=math.tau*i/7+r.uniform(-.2,.2); rod(P,"幹",(c[0],c[1],c[2]-.03),(c[0]+s*.8*math.cos(w),c[1]+s*.72*math.sin(w),c[2]+.03),.012,.005,4)
    dan((*X(3.0),2.98),.52)
    for i,z in enumerate((1.45,1.8,2.1,2.4,2.68,1.6,2.25)):
        q+=2.45+r.uniform(-.3,.3); l=(1.05-.42*(z-1.4))*r.uniform(.85,1.12); o=X(z-.1); c=(o[0]+l*math.cos(q),o[1]+l*math.sin(q),z); k=(o[0]+l*.5*math.cos(q+.2),o[1]+l*.5*math.sin(q+.2),z+.02); rod(P,"幹",(*o,z-.1),k,.045,.03,7); rod(P,"幹",k,(c[0],c[1],z-.02),.03,.014,6); dan(c,.50-.09*(z-1.4)+r.uniform(-.04,.05))
def mokusei(P,r):
    """金木犀。丸い大きなかたまり"""
    miki(P,[(0,0,-.2),(0,0,.0),(.03,.02,.45),(.0,.03,.9)],.075,.055); [rod(P,"幹",(.01,.02,.55),(.45*math.cos(a),.45*math.sin(a),1.1),.04,.02,6) for a in(.4,2.4,4.5)]; tama(P,(0,0,1.78),.88,.84,1.08,r,"葉",.043,470,.84)
def tsubaki(P,r):
    """椿。上の細い、濃い緑"""
    miki(P,[(0,0,-.2),(0,0,0),(.02,0,.5),(.0,.02,.9)],.055,.04); tama(P,(0,0,1.15),.62,.60,.62,r,"葉_暗",.040,520,.82); tama(P,(.03,0,1.72),.46,.45,.62,r,"葉_暗",.040,520,.78)
def satsuki(P,r):
    """足もとの、低く丸いサツキ"""
    tama(P,(0,0,.20),.46,.42,.32,r,"葉",.021,1250,.86)
def kabu(P,r):
    """細い幹が何本か立つ木。葉はまばらで、向こうが透ける"""
    for i in range(5):
        a=math.tau*i/5+r.uniform(-.3,.3); s=r.uniform(.8,1.1); H=3.3*s; X=lambda z:(math.cos(a)*(.07+.13*z),math.sin(a)*(.07+.13*z)); Z=[-.15,.0,.6,1.2,1.8,2.4,H]; miki(P,[(X(z)[0]+.03*math.sin(z*3+i),X(z)[1]+.03*math.cos(z*2.4+i),z) for z in Z],.024,.007)
        for _ in range(15):
            z=r.uniform(1.15,H); q=r.uniform(0,math.tau); l=r.uniform(.22,.52)*(1.15-.18*z/1.5); o=(*X(z),z); c=(o[0]+l*math.cos(q),o[1]+l*math.sin(q),z+l*.35); rod(P,"幹",o,c,.007,.003,3)
            for _ in range(26): e=r.uniform(.25,1.12); leaf(P,r.choice(("葉","葉","葉_明")),(o[0]+(c[0]-o[0])*e+r.gauss(0,.075),o[1]+(c[1]-o[1])*e+r.gauss(0,.075),o[2]+(c[2]-o[2])*e+r.gauss(0,.06)),unit((r.gauss(0,.5),r.gauss(0,.5),1)),r.uniform(.026,.042),r)
SHU={"槙":(maki,3,.95),"松":(matsu,2,1.25),"金木犀":(mokusei,2,.9),"椿":(tsubaki,2,.66),"サツキ":(satsuki,3,.45),"株立ち":(kabu,3,.7)}
def put(P,k,x,y,r,size=1): f,n,_=SHU[k]; i=r.randrange(n); return share.put(P,f"庭木｜{k}{i}",lambda Q:f(Q,R("庭木",k,i)),x,y,0,r.uniform(0,6.283),size)
def oku(P,w,d,y1,t,E,ake,ana,r):
    """表の庭へ置く。ana は、門や車の口で空ける所（x の始めと終わり）"""
    D=d/2-t-y1
    if D<.95: return
    old=E<1990; kind=(("松",1.2 if E<1978 else .3),("槙",2.2),("金木犀",1.6),("椿",1.2)) if old else (("株立ち",3),("金木犀",.8),("槙",.4)); n=r.choice((1,2,2,3) if old else (0,1,1)); S=[]
    if not ake and D<1.5 or ake and D<1.3: kind=(("サツキ",1),); n=r.choice((1,2,3))
    def yoi(x,k): return -w/2+t+k*.75<x<w/2-t-k*.75 and all(x+k*.8<a or x-k*.8>b for a,b in ana) and all(abs(x-u)>k+v-.25 for u,v in S)
    for _ in range(n):
        k=r.choices([a for a,_ in kind],[b for _,b in kind])[0]; s=r.uniform(.82,1.12); q=SHU[k][2]*s
        if q*1.7>D: s*=D/(q*1.7); q=SHU[k][2]*s
        if s<.55: continue
        X=[x for x in(r.uniform(-w/2,w/2) for _ in range(14)) if yoi(x,q)]
        if not X: continue
        x=X[0]; put(P,k,x,d/2-t-q*.88-r.uniform(.02,max(.03,(D-q*1.8)*.4)),r,s); S.append((x,q))
    for _ in range(r.choice((0,1,2,3)) if D>1.5 else 0):
        X=[x for x in(r.uniform(-w/2,w/2) for _ in range(8)) if -w/2+t+.4<x<w/2-t-.4 and all(x+.5<a or x-.5>b for a,b in ana)]
        if X: put(P,"サツキ",X[0],d/2-t-.5-r.uniform(0,.3),r,r.uniform(.75,1.1))
