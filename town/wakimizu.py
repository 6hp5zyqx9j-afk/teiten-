"""湧き水の水くみ場。台地にしみた雨が、谷のふちの粘土の上を通って出てくる所。昔は、この水で米をとぎ、野菜を洗った。いまも近所の人が、花にやる水をくみに来る。
   石垣から竹の樋で石の水ばちへ、あふれた水は石の溝を通って道の側溝へ。小さい水神の祠、ひしゃく、掃除の道具。梨野湯の西の谷の、道と斜面のあいだの細い空き地にある（銭湯も、もとはこの谷の水を使った）。
   道から石段を4つ上がった台の上。斜面の土は削らず、台と石垣を足しただけ"""
import math,random,functools
import city,kit,omote,michi,kusa,share
from michi import bar,drum
omote.K.setdefault("ズ",omote.K["ス"]+omote.T)
BASHO=(551.5,-249.5); MICHI="549.-251"; ZT=.74                               # 場所、わきの道の名ふだ、台の高さ（道から）
@functools.lru_cache(None)
def basho():
    """(ますの番号, 置く所の x, y, 向き, 標高, 道のはしまでの長さ)"""
    r=next((r for r in city.roads() if r.id==MICHI),None)
    if not r: return None,0,0,0,0,0
    q=max(4,min(r.L-4,r.near(*BASHO)[0])); h=r.h(q)
    s=max((1,-1),key=lambda s:city.ground(*r.at(q,s*13))-h); o=r.w/2+3.7; x,y=r.at(q,s*o); return city.key(x,y),x,y,r.ang(q)+(math.pi if s>0 else 0),h,3.7
def ishi(P,x,y,z,a,b,c,r,m="石垣"):
    """角の取れた石。上がせまい、ゆがんだ八角"""
    n=8; j=[r.uniform(.86,1.1) for _ in range(n)]; O=[(math.cos(math.tau*i/n+.2)*k,math.sin(math.tau*i/n+.2)*k) for i,k in enumerate(j)]; T=((0,1.),(.6,.98),(1,.7))
    for (t,p),(u,q) in zip(T,T[1:]):
        for (c0,s0),(c1,s1) in zip(O,O[1:]+O[:1]): P.poly(m,[(x+a*p*c0,y+b*p*s0,z+c*t),(x+a*p*c1,y+b*p*s1,z+c*t),(x+a*q*c1,y+b*q*s1,z+c*u),(x+a*q*c0,y+b*q*s0,z+c*u)])
    P.poly(m,[(x+a*.7*p,y+b*.7*q,z+c) for p,q in O])
def bachi(P):
    """石の水ばち。まわりはごつごつ、中は四角く彫ってある。水は、ふちまで"""
    r=random.Random("水ばち"); A,B,H=.74,.46,.52; n=20; O=[(math.copysign(abs(math.cos(math.tau*i/n))**.55,math.cos(math.tau*i/n)),math.copysign(abs(math.sin(math.tau*i/n))**.55,math.sin(math.tau*i/n))) for i in range(n)]; j=[[r.uniform(.955,1.03) for _ in O] for _ in range(5)]
    Z=((0,.93),(.14,1.0),(.36,1.0),(.48,.97),(H,.93)); R=[[(A*k*g*c,B*k*g*s,z) for (c,s),g in zip(O,j[i])] for i,(z,k) in enumerate(Z)]
    for a,b in zip(R,R[1:]): [P.poly("石垣",[p,q,v,u]) for p,q,u,v in zip(a,a[1:]+a[:1],b,b[1:]+b[:1])]
    T=R[-1]; I=[(.60*c,.32*s,H-.005) for c,s in O]; [P.poly("石垣",[p,q,v,u]) for p,q,u,v in zip(T,T[1:]+T[:1],I,I[1:]+I[:1])]; J=[(x*.97,y*.97,H-.06) for x,y,_ in I]; [P.poly("苔",[p,q,v,u]) for p,q,u,v in zip(I,I[1:]+I[:1],J,J[1:]+J[:1])]; P.poly("池",[(x,y,H-.022) for x,y,_ in I])
def yashiro(P):
    """石の小さい祠。水神さま。紙の下がった縄と、コップの花"""
    P.box("石垣",-.42,.42,-.34,.40,0,.30); P.box("墓石",-.25,.25,-.22,.2,.30,.80); P.front("煤",-.15,.15,.38,.70,.203); [P.box("墓石",*sorted((s*.15,s*.25)),.2,.235,.30,.80) for s in(-1,1)]
    X=.40
    for s in(1,-1): A=[(-X,s*.36,.77),(X,s*.36,.77),(X,0,1.02),(-X,0,1.02)]; B=[(x,y,z+.07) for x,y,z in A]; P.poly("墓石",B if s<0 else B[::-1]); P.poly("墓石",A[::-1] if s<0 else A); C=[A[0],A[1],B[1],B[0]]; P.poly("墓石",C if s<0 else C[::-1])
    for x in(-X,X): [P.poly("墓石",q[::g]) for q in([(x,-.36,.77),(x,0,1.02),(x,0,1.09),(x,-.36,.84)],[(x,.36,.77),(x,0,1.02),(x,0,1.09),(x,.36,.84)]) for g in(1,-1)]; P.poly("墓石",[(x*.6,-.22,.8),(x*.6,.2,.8),(x*.6,0,.98)][::1 if x>0 else -1])
    P.box("墓石",-X-.02,X+.02,-.06,.06,1.06,1.17,bottom=True); q=[(-.24+.06*i,.25,.76-.05*(1-((i-4)/4)**2)) for i in range(9)]; [bar(P,"稲",a,b,.013,5) for a,b in zip(q,q[1:])]
    for u in(-.13,0,.13): [P.poly("看板_白",[(u+.03*k-.022,.262+.002*k,.70-.045*k),(u+.03*k+.022,.262+.002*k,.70-.045*k),(u+.03*k+.022-.02,.262+.002*k,.65-.045*k),(u+.03*k-.022-.02,.262+.002*k,.65-.045*k)][::g]) for k in range(3) for g in(1,-1)]
    for u in(-.33,.33): drum(P,"硝子",u,.32,.028,.033,.30,.39,8); [bar(P,"葉",(u,.32,.32),(u+.05*math.cos(a),.32+.05*math.sin(a),.55+.03*k),.004,3) for k,a in enumerate((0,2,4))]; [drum(P,m,u+.05*math.cos(a),.32+.05*math.sin(a),.0,.024,.545+.03*k,.575+.03*k,6) for k,(a,m) in enumerate(((0,"看板_白"),(2,"橙"),(4,"看板_白")))]
def tateru(M,L):
    _,x,y,a,z,D=basho(); P=kit.Put(M,x,y,a,z); r=random.Random("湧き水"); g=lambda u,v:city.ground(*P.p(u,v,0)[:2])-z; W=2.7; B=-.1; H=ZT+.80; F=D-1.24
    # 石の台と、道からの石段
    nx,ny=9,4; X=[-W+2*W*i/nx for i in range(nx+1)]; Y=[B+(F-B)*i/ny for i in range(ny+1)]; h=lambda u,v:ZT+max(0,(F-v))*.006
    for i in range(nx):
        for j in range(ny): c=(X[i],Y[j],X[i+1],Y[j+1]); P.poly("段石",[(c[0],c[1],h(0,c[1])),(c[2],c[1],h(0,c[1])),(c[2],c[3],h(0,c[3])),(c[0],c[3],h(0,c[3]))])
    for i in range(4): z1=ZT*(i+1)/4; v1,v0=D-.12-.28*i,(D-.12-.28*(i+1) if i<3 else F-.02); P.box("段石",-W+.02,W-.02,v0,v1,-.3,z1-(0 if i<3 else .004))
    for s in(-1,1): P.box("石垣",*sorted((s*W,s*(W+.24))),B-.1,F+.12,-.5,ZT+.12); C=[(F+.12,ZT+.12),(D-.10,.16),(D-.10,-.4),(F+.12,-.4)]; [P.poly("石垣",[(s*(W+o),v,z) for v,z in C][::g]) for o in(0,.24) for g in(1,-1)]; P.poly("石垣",[(s*W,F+.12,ZT+.12),(s*(W+.24),F+.12,ZT+.12),(s*(W+.24),D-.10,.16),(s*W,D-.10,.16)][::-s]); P.box("石垣",*sorted((s*W,s*(W+.24))),D-.11,D-.10,-.4,.16)
    if L>=3:
        for v in Y[1:-1]: P.box("苔",-W,W,v-.012,v+.012,0,h(0,v)+.003)
        for j in range(ny): [P.box("苔",u-.01,u+.01,Y[j],Y[j+1],0,h(0,Y[j])+.003) for u in(X[k]+(.3 if j%2 else 0) for k in range(1,nx))]
        for i in range(4): P.box("苔",-W+.05,W-.05,D-.12-.28*(i+1),D-.12-.28*(i+1)+.035,ZT*(i+1)/4-.01,ZT*(i+1)/4+.004)
    # 石垣。大きい石を、段ごとにずらして積む。両わきは崖へ折れて入る
    P.box("石垣",-W-.2,W+.2,B-.5,B-.12,-.4,H-.05)
    if L>=2:
        v=ZT-.05
        while v<H-.12:
            t=min(H-v,r.uniform(.26,.36)); u=-W-.2+r.uniform(-.2,0)
            while u<W+.2: w=r.uniform(.38,.72); e=min(u+w,W+.3); _men(P,u+.012,e-.012,v+.01,v+t-.01,B-.14,r); u=e
            v+=t
    tsuchi=lambda u,v:max(H-.03,g(u,v)+.01); U=[-W-.2+(2*W+.4)*i/8 for i in range(9)]; V=(B-.45,B-1.0,B-1.6)      # 石垣の裏に土を入れて、奥の土どめまで平らに
    for u,q in zip(U,U[1:]):
        for v,t in zip(V,V[1:]): P.poly("林床",[(u,t,tsuchi(u,t)),(q,t,tsuchi(q,t)),(q,v,tsuchi(q,v)),(u,v,tsuchi(u,v))])
    [P.box("石垣",*sorted((s*(W+.05),s*(W+.24))),V[-1],B-.3,-.3,H) for s in(-1,1)]; P.box("石垣",-W-.05,W+.05,V[-1],V[-1]+.15,-.3,H)
    if L<2: return
    # 竹の樋、水、水ばち、溝
    bx=.35; by=B+.62; hz=h(0,by); share.put(P,"湧き水の水ばち",bachi,bx,by,hz); Z=hz+.70; m="笹の葉"
    bar(P,"穂",(bx,B-.2,Z+.10),(bx,by-.1,Z),.042,9); [bar(P,"草_枯",(bx,B+k,Z+.075-k*.18),(bx,B+k+.02,Z+.072-k*.18),.047,9) for k in(.12,.36)]
    n=7; f=[(bx,by-.1+.12*(i/n),Z-.02-(Z-.02-hz-.50)*(i/n)**2) for i in range(n+1)]; [bar(P,"硝子",p,q,.013,5) for p,q in zip(f,f[1:])]; [bar(P,"看板_白",(bx+.05*math.cos(k*1.3),by+.02+.05*math.sin(k*1.3),hz+.499),(bx+.09*math.cos(k*1.3),by+.02+.09*math.sin(k*1.3),hz+.5),.004,3) for k in range(5)]
    ex=bx+.74; e0,e1=ex+.07,ex+.29; [P.box("石垣",u-.045,u+.045,by-.1,F,ZT-.2,h(0,by)+.04) for u in(ex+.03,ex+.33)]; P.poly("池",[(e0,by-.1,h(0,by)+.008),(e1,by-.1,h(0,by)+.008),(e1,F,h(0,F)+.008),(e0,F,h(0,F)+.008)])
    K=[(F,ZT+.04),(D-.12,.20),(D-.12,-.1),(F,-.1)]; [P.poly("石垣",[(u,v,z) for v,z in K][::q]) for u in(ex-.02,ex+.38) for q in(1,-1)]; P.poly("石垣",[(ex-.02,F,ZT+.04),(ex+.38,F,ZT+.04),(ex+.38,D-.12,.20),(ex-.02,D-.12,.20)]); P.poly("池",[(e0,F,ZT+.048),(e1,F,ZT+.048),(e1,D-.12,.208),(e0,D-.12,.208)]); P.poly("池",[(e0,D-.115,.208),(e1,D-.115,.208),(e1,D-.115,.02),(e0,D-.115,.02)][::-1]); P.poly("石垣",[(ex-.02,D-.12,.2),(ex+.38,D-.12,.2),(ex+.38,D-.12,-.1),(ex-.02,D-.12,-.1)])
    P.box("鉄ぶた",ex-.02,ex+.38,D-.11,D+.12,-.05,.016)
    # 屋根。細い柱4本にトタン
    x0,x1,y0,y1=bx-1.15,bx+1.35,B+.05,B+1.65; [P.box("木",u-.045,u+.045,v-.045,v+.045,h(0,v),ZT+(2.15 if v>B+1 else 2.42)) for u in(x0,x1) for v in(y0,y1)]; [bar(P,"木",(u,y0-.25,ZT+2.47),(u,y1+.3,ZT+2.10),.045,4) for u in(x0,(x0+x1)/2,x1)]; [P.box("木",x0-.1,x1+.1,v-.04,v+.04,ZT+zz-.09,ZT+zz,bottom=True) for v,zz in((y0,2.42),(y1,2.15))]
    A=[(x0-.3,y0-.35,ZT+2.545),(x1+.3,y0-.35,ZT+2.545),(x1+.3,y1+.42,ZT+2.115),(x0-.3,y1+.42,ZT+2.115)]; P.poly("鉄板_緑",A); P.poly("木",[(u,v,w-.03) for u,v,w in A][::-1]); [bar(P,"鉄板_緑",(x0-.3+.18*i,y0-.35,ZT+2.55),(x0-.3+.18*i,y1+.42,ZT+2.12),.014,4) for i in range(18)]; P.box("木",x0-.3,x1+.3,y1+.40,y1+.425,ZT+2.03,ZT+2.11,bottom=True)
    if L<3: return
    bar(P,"木",(bx-.95,by-.1,hz+.98),(bx-.45,by-.1,hz+.98),.014,5); [bar(P,"木",(u,by-.1,hz),(u,by-.1,hz+1.0),.014,5) for u in(bx-.95,bx-.45)]
    for i,u in enumerate((bx-.84,bx-.58)): drum(P,"車_銀" if i else "木",u,by-.02,.05,.055,hz+.66,hz+.75,10,False); bar(P,"木",(u,by-.06,hz+.72),(u,by-.10,hz+1.06),.007,4)      # 掛けたひしゃく
    share.put(P,"水神の祠",yashiro,-1.55,B+.42,h(0,B)); S=(-1.55,B+1.25); [P.box("側溝",S[0]-.12,S[0]+.12,S[1]-.1,S[1]+.1,h(0,S[1]),h(0,S[1])+.12)]
    for i,(u,v,m) in enumerate(((1.95,B+.35,"布_青"),(2.2,B+.62,"変圧器"))): w=h(0,v); drum(P,m,u,v,.12,.15,w,w+.27,14,False); drum(P,m,u,v,.11,.11,w+.01,w+.02,14)      # 置いてあるバケツ
    w=h(0,B); bar(P,"木",(2.45,B+.02,w+.0),(2.38,B-.06,w+1.35),.013,5); [bar(P,"稲",(2.45+.03*k,B+.05,w+.02),(2.43+.008*k,B+.0,w+.42),.006,3) for k in range(-4,5)]
    u,v=-W+.35,F-.35; w=h(0,v); [P.box("木",u+k-.035,u+k+.035,v-.03,v+.03,w,w+1.5) for k in(-.3,.95)]; P.box("木",u-.38,u+1.03,v-.01,v+.035,w+.82,w+1.5,bottom=True); T=_T(P,0,v+.037); s="ナシノノワキミズ"; k=.135; T.poly("看板_白",[(u+1.0,0,w+.86),(u-.35,0,w+.86),(u-.35,0,w+1.46),(u+1.0,0,w+1.46)]); omote.text(T,"鉄",s,u+.325+omote.width(s,k)/2,w+1.41,k,.002); [P.box("鉄_灰",u+.93-c,u+.93,v+.038,v+.0395,w+1.17-.09*i,w+1.19-.09*i,bottom=True) for i,c in enumerate((1.15,1.05,1.2,.7))]
    for _ in range(26): e=r.uniform(-W-.2,W+.2); kusa.put(P,r.choice(("しだ","しだ","低い木","細い草")),e,(b:=B-.45-r.random()*.9),r,tsuchi(e,b)-.02,r.uniform(.35,.7))
    for _ in range(14): s=r.choice((-1,1)); v=r.uniform(B+.1,D-.5); kusa.put(P,r.choice(("しだ","細い草")),s*(W+.34+.25*r.random()),v,r,g(s*(W+.45),v)-.01,r.uniform(.5,.9))
class _T:
    def __init__(s,P,x,y): s.P,s.y=P,y
    def poly(s,m,A): s.P.poly(m,[(x,s.y+y,z) for x,y,z in A])
def _men(P,x0,x1,z0,z1,y,r):
    """石垣の石1つの、ふくらんだ表"""
    d=r.uniform(.03,.07); b=.045; o=[(x0+r.uniform(0,.05),z0),(x1-r.uniform(0,.05),z0),(x1,z0+(z1-z0)*.5),(x1-r.uniform(0,.06),z1),(x0+r.uniform(0,.06),z1),(x0,z0+(z1-z0)*.5)]; c=(sum(p[0] for p in o)/6,sum(p[1] for p in o)/6); i=[(p[0]+(c[0]-p[0])*b*3.2/max(.2,x1-x0),p[1]+(c[1]-p[1])*b*3.2/max(.2,z1-z0)) for p in o]
    m=r.choice(("石垣","石垣","石垣","苔")) if z0<.35 else "石垣"
    for (p,q),(u,v) in zip(zip(o,o[1:]+o[:1]),zip(i,i[1:]+i[:1])): P.poly(m,[(p[0],y,p[1]),(u[0],y+d,u[1]),(v[0],y+d,v[1]),(q[0],y,q[1])])
    P.poly(m,[(p[0],y+d,p[1]) for p in i][::-1])
def build(M,tx,ty,L):
    if basho()[0]==(tx,ty): tateru(M,L)
