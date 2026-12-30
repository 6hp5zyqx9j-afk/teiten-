"""土地そのもの。坂と崖の自然の地面、擁壁、敷地の地面、高い道（盛り土の壁、橋げた、橋脚）、池、林、梨畑、畑、田。
   高さは city.ground と chizu.json.gz の値だけで決まる。Slant は、地面の傾きのとおりに物を立てる置き方"""
import math,random,city,kit,share,functools,saka
from city import R
C={"擁壁":(.33,.325,.305),"間知":(.27,.265,.245),"石垣":(.30,.275,.22),"煉瓦":(.24,.085,.05),"煉瓦壁":(.24,.085,.05),"煤":(.012,.012,.012),"鉄橋":(.075,.12,.11),"林床":(.088,.070,.042),"草地":(.082,.105,.040),"田":(.085,.125,.035),"池":(.035,.050,.036),"稲":(.13,.21,.05),"段石":(.215,.205,.180),"蹴上":(.118,.112,.094),"手すり":(.205,.230,.205)}
STONE=("擁壁","間知","石垣","煉瓦")
KIND={"林":"林床","奥":"地面","畑":"畑土","農地":"畑土","梨園":"草地","線路":"草地","高架":"地面","すき間":"地面","公園":"土","塚山公園":"林床","墓地":"砕石","池":"草地","田":"田"}
class Slant(kit.Put):
    """地面の傾きのとおりに立てる。z は、その場所の地面から"""
    def __init__(s,M,x,y,a=0.): kit.Put.__init__(s,M,x,y,a,city.ground(x,y))
    def p(s,x,y,z): a=(s.x+x*s.c-y*s.s,s.y+x*s.s+y*s.c); return (*a,city.ground(*a)+z)
def inside(p,x,y):
    c=False
    for (a,b),(d,e) in zip(p,p[1:]+p[:1]):
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
    return c
def rim(p,x,y):
    """ふちまでの距離"""
    m=1e9
    for a,b in zip(p,p[1:]+p[:1]): dx,dy=b[0]-a[0],b[1]-a[1]; l=dx*dx+dy*dy or 1; t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/l)); m=min(m,math.hypot(x-a[0]-t*dx,y-a[1]-t*dy))
    return m
def area(p): return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1])))/2
def scatter(p,n,r):
    """多角形の中の、ばらばらの点"""
    T=[(p[0],p[i],p[i+1]) for i in range(1,len(p)-1)]; W=[abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])) for a,b,c in T]
    if not sum(W): return
    for a,b,c in r.choices(T,W,k=n):
        u,v=r.random(),r.random(); u,v=(1-u,1-v) if u+v>1 else (u,v); yield a[0]+(b[0]-a[0])*u+(c[0]-a[0])*v,a[1]+(b[1]-a[1])*u+(c[1]-a[1])*v
def far_tree(M,x,y,z,h,r):
    """遠くの木。ひとかたまりの葉"""
    k=h*r.uniform(.26,.36); n=6; a=r.uniform(0,6.28); Q=[(1,z+h*.34,.7),(1,z+h*.62,1.),(1,z+h*.88,.62)]; ring=[[(x+k*f*math.cos(a+math.tau*i/n),y+k*f*math.sin(a+math.tau*i/n),v) for i in range(n)] for _,v,f in Q]; m=r.choice(("葉","葉","葉_暗"))
    for A,B in zip(ring,ring[1:]): [M.quad(m,[A[i],A[(i+1)%n],B[(i+1)%n],B[i]]) for i in range(n)]
    M.quad(m,ring[-1]); M.quad("葉_暗",ring[0][::-1]); M.quad("幹",[(x-.12,y,z),(x+.12,y,z),(x+.12,y,z+h*.4),(x-.12,y,z+h*.4)]); M.quad("幹",[(x,y-.12,z),(x,y+.12,z),(x,y+.12,z+h*.4),(x,y-.12,z+h*.4)])
def tree(M,x,y,h,r,L,kind=None):
    if L<3: far_tree(M,x,y,city.ground(x,y),h,r)
    else: import ki; ki.tree(kit.Put(M,x,y,r.uniform(0,6.28),city.ground(x,y)-.05),0,0,h,r,kind)
# ---- 自然の地面と、道ぎわの土どめ
def kuchi(f):
    """トンネルの口で、線路の上に土がこぼれないように、口の前と口のすぐ中の土の高さを、線路の地面にそろえる"""
    import senro; W=city.rail()
    for q,d in zip(senro.tunnel(),(1,-1)):
        c=W.at(q)
        if min(math.dist(c,p[:2]) for p in f)<6:
            o=[]
            for p in f: n=W.near(*p[:2]); o.append((*p[:2],min(p[2],W.h(n[0]))) if abs(n[1])<2.5 and -3<(n[0]-q)*d<.9 else p)
            f=o
    return f
def nature(M,tx,ty,L):
    import kusa,senro
    X=city.chizu(); k=f"{tx}_{ty}"; r=R("自然",k); S=random.Random(r.random())
    for kind,F in X["自然"].get(k,[]):
        m=KIND.get(kind,"地面")
        for f in F:
            f=[tuple(q) for q in f]
            if kind=="線路": f=kuchi(f)
            M.quad(m,f); a=area(f)
            if L<2 or a<1: continue
            if kind in("林","塚山公園"):
                for x,y in scatter(f,int(a/26+r.random()),r): tree(M,x,y,r.uniform(6,12.5),r,L,r.choice((0,1,1,2)))
                if L>=3: floor(M,f,a,S)
            elif kind=="奥":
                for x,y in scatter(f,int(a/130+r.random()),r): tree(M,x,y,r.uniform(3,7),r,L)
                if L>=3: [grass(M,x,y,S,r.choice((.9,1,1.5))) for x,y in scatter(f,int(a/2.2+r.random()),r)]
            elif L>=3 and kind=="線路": [grass(M,x,y,S,r.choice((.9,1.5))) for x,y in scatter(f,int(a/1.1+r.random()),r) if city.rail().near(x,y)[2]>4.6 and not senro.forecourt(x,y)]
            elif L>=3 and kind in("高架","池","すき間"): [grass(M,x,y,S,r.choice((.9,1))) for x,y in scatter(f,int(a/1.6+r.random()),r)]
    for x0,y0,x1,y1,a,b,c,d in X["土どめ"].get(k,[]):
        n=r.choice(STONE[:2]); hi=max(abs(c-a),abs(d-b)); n="擁壁" if hi>4.5 else n; retain(M,(x0,y0),(x1,y1),a,b,c,d,n)      # 高い壁は、ひとつながりのコンクリート
        if L>=3 and hi>1.6: takai(M,(x0,y0),(x1,y1),min(a,c),min(b,d),max(a,c),max(b,d))
@functools.lru_cache(None)
def _woods():
    G={}
    for F in city.chizu()["自然"].values():
        for kind,L in F:
            if kind in("林","塚山公園"):
                for f in L: X,Y=[q[0] for q in f],[q[1] for q in f]; p=[tuple(q[:2]) for q in f]; [G.setdefault((i,j),[]).append(p) for i in range(int(min(X)//5),int(max(X)//5)+1) for j in range(int(min(Y)//5),int(max(Y)//5)+1)]
    return G
def woods(x,y):
    """林の地面の上か"""
    return any(inside(f,x,y) for f in _woods().get((int(x//5),int(y//5)),()))
def floor(M,f,a,r):
    """林の地面。落ち葉がすき間なく重なり、笹は群れで、シダと低い木はところどころ。高さと傾きは、置く面そのものから取る"""
    import kusa
    n=[0.,0.,0.]
    for p,q in zip(f,f[1:]+f[:1]): n[0]+=(p[1]-q[1])*(p[2]+q[2]); n[1]+=(p[2]-q[2])*(p[0]+q[0]); n[2]+=(p[0]-q[0])*(p[1]+q[1])
    if abs(n[2])<1e-6: return
    n=[v/n[2] for v in n]; o=[sum(q[i] for q in f)/len(f) for i in range(3)]; Z=lambda x,y:o[2]-n[0]*(x-o[0])-n[1]*(y-o[1]); drift=lambda x,y:math.sin(x*.21+1.7*math.sin(y*.13))+math.sin(y*.27+1.3*math.sin(x*.17+2))+.5*math.sin(x*.9+y*.7)
    def lay(name,per,k,room,size=(.8,1.2),on=None):
        for x,y in scatter(f,int(a/per+r.random()),r):
            if on and not on(x,y) or any(not woods(x+u,y+v) for u,v in((room,0),(-room,0),(0,room),(0,-room))): continue
            kusa.lean(kusa.put(kit.Put(M,x,y,0,Z(x,y)),name,0,0,r,0,r.uniform(*size)),n,k)
    lay("落ち葉",1.05,1,.62); lay("笹",.85,.25,.2,(.75,1.3),lambda x,y:drift(x,y)>.55); lay("しだ",9,.5,.3,(.7,1.25)); lay("低い木",13,.1,.5,(.75,1.35),lambda x,y:drift(x,y)<.9); lay("落ち枝",20,1,.7,(.7,1.4)); lay("細い草",7,.3,.1)
def grass(M,x,y,r,k=1.): import senro; senro.tuft(kit.Put(M,x,y,0,city.ground(x,y)-.01),0,0,r,k)
def retain(M,p,q,a0,b0,a1,b1,m):
    """2点の間に立つ壁。a0,b0 は片方の高さ、a1,b1 はもう片方"""
    lo0,lo1=min(a0,a1),min(b0,b1); hi0,hi1=max(a0,a1),max(b0,b1); l=math.dist(p,q)
    if l<.01 or max(hi0-lo0,hi1-lo1)<.02: return
    if max(hi0-lo0,hi1-lo1)<.4: m="側溝"
    lo0-=.12; lo1-=.12; M.quad(m,[(*p,lo0),(*q,lo1),(*q,hi1),(*p,hi0)],min(lo0,lo1)); i=len(M.f[m])-1; M.uv.setdefault(m,{})[i]=[(0,lo0),(l,lo1),(l,hi1),(0,hi0)]
def takai(M,p,q,a,b,c,d,o=0,s0=None,cap=True):
    """道ぎわの高い擁壁の面。打ち継ぎの線、6mごとの控えの柱、水抜きの穴としみ、下りてくる管、上のふちから垂れる草。a..b が下、c..d が上"""
    import kusa; l=math.dist(p,q)
    if l<.05: return
    ux,uy=(q[0]-p[0])/l,(q[1]-p[1])/l; mx,my=(p[0]+q[0])/2,(p[1]+q[1])/2; o=o or (1 if city.ground(mx-uy*1.2,my+ux*1.2)<city.ground(mx+uy*1.2,my-ux*1.2) else -1); hi=min(c-a,d-b)      # o は、低い側
    f=lambda t,z,k:(p[0]+ux*t-uy*o*k,p[1]+uy*t+ux*o*k,z); lo=lambda t: a+(b-a)*t/l; up=lambda t: c+(d-c)*t/l
    def slab(m,t0,t1,z0,z1,k):
        """壁から k だけ出た板。z0,z1 は t の式"""
        F=[f(t0,z0(t0),k),f(t1,z0(t1),k),f(t1,z1(t1),k),f(t0,z1(t0),k)]; M.quad(m,F[::1 if o<0 else -1]); T=[f(t0,z1(t0),0),f(t1,z1(t1),0),f(t1,z1(t1),k),f(t0,z1(t0),k)]; M.quad(m,T[::1 if o>0 else -1]); M.quad(m,[f(t0,z0(t0),0),f(t1,z0(t1),0),f(t1,z0(t1),k),f(t0,z0(t0),k)][::1 if o<0 else -1])
        for t,g in((t0,1),(t1,-1)): M.quad(m,[f(t,z0(t),0),f(t,z0(t),k),f(t,z1(t),k),f(t,z1(t),0)][::g*o])
    s0=p[0]*ux+p[1]*uy if s0 is None else s0; at=lambda step,off=0: [v*step+off-s0 for v in range(math.floor((s0-off)/step),math.ceil((s0+l-off)/step)+1) if 0<=v*step+off-s0<l]      # 街の座標でそろえるので、つづきの壁とも線がつながる
    z=math.ceil(max(a,b)/2.4)*2.4
    while z<min(c,d)-.7:
        if z>max(a,b)+.5: slab("側溝",0,l,lambda t: z-.035,lambda t: z+.035,.022)
        z+=2.4
    if cap: slab("側溝",0,l,lambda t: up(t)-.32,lambda t: up(t)+.10,.10)
    if hi>3.2: [slab("擁壁" if 0 else "側溝",max(0,t-.22),min(l,t+.22),lambda t: lo(t)-.1,lambda t: up(t)-.32,.16) for t in at(6.0)]
    for j,z in enumerate([.45,1.9,3.8,5.7,7.6]):
        for t in at(2.0,1.0+(j%2)):
            g=lo(t)+z
            if g>up(t)-.6: continue
            M.quad("電線",[f(t+.045*math.cos(.785*i),g+.045*math.sin(.785*i),.012) for i in range(8)][::1 if o<0 else -1]); S=R("水抜き",round(f(t,0,0)[0]*3),round(f(t,0,0)[1]*3),j)
            if S.random()<.3: x,y,v=f(t,g-.03,.01); kusa.tuft(kit.Put(M,x,y,S.random()*6.28,v),0,0,S,S.choice((.35,.5,.7)))      # 穴から生えた草
    import michi; W=michi.World(M); [michi.bar(W,"雨どい",f(t,lo(t)+.1,.09),f(t,up(t)-.1,.09),.055,6) for t in at(18.0,2.6) if hi>2.4]
    for i in range(int(l*1.6)):
        t=(i+.5)/1.6; S=R("垂れ草",round(f(t,0,0)[0]*3),round(f(t,0,0)[1]*3))
        if S.random()<.45 and cap: x,y,z=f(t,up(t)+.08,-.05); kusa.tuft(kit.Put(M,x,y,S.random()*6.28,z),0,0,S,S.choice((.8,1,1.4)))
        if S.random()<.5: x,y,z=f(t,0,.12); kusa.tuft(kit.Put(M,x,y,S.random()*6.28,lo(t)),0,0,S,S.choice((.6,.9,1.3)))
def pad(M,l,L,m="地面"):
    """敷地の地面と、まわりの擁壁"""
    z=l["z"]; P=l["p"]; [M.quad(m,[(x,y,z-.012) for x,y in q]) for q in(saka.holes(l,P) if L>=2 else [P])]; r=R("擁壁",l["s"]); s=r.choice(("擁壁","擁壁","間知","間知","石垣" if l.get("y",1990)<1985 else "間知")); H=l.get("h",[])
    G={}                                                                                  # 擁壁の下の高さ。角を落とした短い辺には擁壁が無いので、となりの擁壁の下までふさぐ
    for q in H: G[round(q[0],2),round(q[1],2)]=q[4]; G[round(q[2],2),round(q[3],2)]=q[5]
    W={(round(q[0],2),round(q[1],2),round(q[2],2),round(q[3],2)) for q in H}; low=lambda p,o: min((G[k] for k in((round(p[0],2),round(p[1],2)),(round(o[0],2),round(o[1],2))) if k in G),default=z)
    t=.004*(1 if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1]))>0 else -1)
    for (a,b),(c,e) in zip(P,P[1:]+P[:1]):                                                # 敷地のふちの立ち上がり。無いと、道との数cmの段から下の空が見える。4mm内がわなので、擁壁のある所では裏に隠れる
        n=math.hypot(c-a,e-b)
        if n>.01:
            K=[round(q,2) for q in(a,b,c,e)]; D=.42 if n>1.2 or tuple(K) in W else max(.42,z-low((a,b),(c,e))+.12); i,j=-(e-b)/n*t,(c-a)/n*t; g=lambda t:(a+(c-a)*t+i,b+(e-b)*t+j); [M.quad("側溝",[(*g(u),z-D),(*g(v),z-D),(*g(v),z-.012),(*g(u),z-.012)]) for u,v in(saka.cut(l,(a,b),(c,e)) if L>=2 else [(0,1)])]
    if L>=3:                                                                              # ふちの下の細い帯。となりの敷地や道との、1〜10cmのすき間から下の空が見えないように
        E={(round(q[0],2),round(q[1],2)):(q[4],q[5]) for q in H}
        for (a,b),(c,e) in zip(P,P[1:]+P[:1]):
            n=math.hypot(c-a,e-b)
            if n<.01: continue
            u,v=E.get((round(a,2),round(b,2)),(None,None)); w=low((a,b),(c,e)); u,v=(min(w,z-.04)-.10,)*2 if u is None or n<1.2 else (min(u,z)-.08,min(v,z)-.08); s_=1 if t>0 else -1; i,j=(e-b)/n*s_,-(c-a)/n*s_; k,h_=.16,(c-a)/n*.1; g_=(e-b)/n*.1
            Q=[(a-h_+i*k,b-g_+j*k,u),(c+h_+i*k,e+g_+j*k,v),(c+h_-i*.05,e+g_-j*.05,v),(a-h_-i*.05,b-g_-j*.05,u)]; M.quad("土",Q if s_>0 else Q[::-1])
    ENDS=[(round(q[i],1),round(q[i+1],1)) for q in H for i in(0,2) if max(z-q[4],z-q[5])>.5]
    if L>=2: kado(M,z,H)
    for no,(x0,y0,x1,y1,a,b,k) in enumerate([(q[0]+(q[2]-q[0])*u,q[1]+(q[3]-q[1])*u,q[0]+(q[2]-q[0])*v,q[1]+(q[3]-q[1])*v,q[4]+(q[5]-q[4])*u,q[4]+(q[5]-q[4])*v,q[6]) for q in H for u,v in(saka.cut(l,q[:2],q[2:4],True) if L>=2 else [(0,1)])]):
        u,v=(x0,y0),(x1,y1); retain(M,u,v,a,b,z-.012,z-.012,s); d=max(z-a,z-b)
        if L>=2 and d>.5:                                                                 # 擁壁の上のふち
            dx,dy=x1-x0,y1-y0; n=math.hypot(dx,dy) or 1; o=(dy/n*.05,-dx/n*.05); i=(-dy/n*.14,dx/n*.14); A,B,E,F=(x0+o[0],y0+o[1]),(x1+o[0],y1+o[1]),(x1+i[0],y1+i[1]),(x0+i[0],y0+i[1]); lf=z+.06+.0015*(no%3); M.quad("側溝",[(*A,lf),(*B,lf),(*E,lf),(*F,lf)])                    # 角で重なるふた石は、少しずつ高さを変える（同じ高さに重なると黒く抜ける）
            M.quad("側溝",[(*A,z-.08),(*B,z-.08),(*B,z+.06),(*A,z+.06)]); [M.quad("側溝",[(*g_,w_),(*h_,w_),(*h_,z+.06),(*g_,z+.06)]) for g_,h_,w_,e_ in((E,B,max(b,z-1.6)-.02,v),(A,F,max(a,z-1.6)-.02,u)) if ENDS.count((round(e_[0],1),round(e_[1],1)))<2]; M.quad("側溝",[(*F,z-.02),(*E,z-.02),(*E,z+.06),(*F,z+.06)][::-1])
            if L>=3 and d>1.6 and n>1 and not saka.omote(l,u,v): P=kit.Put(M,x0,y0,math.atan2(dy,dx),z+.06); fence(P,0,n,.03)
        if L>=3 and d>1.1:                                                                # 水抜きの穴と、その下のしみ
            q=.9; n=math.dist(u,v)
            while q<n-.3: t=q/n; g=a+(b-a)*t; P=kit.Put(M,x0+(x1-x0)*t,y0+(y1-y0)*t,math.atan2(y1-y0,x1-x0),g); [(P.poly("電線",[(.04*math.cos(.785*i),-.012,w+.04*math.sin(.785*i)) for i in range(8)]),r.random()<.4 and P.poly("苔",[(-.018,-.008,w*.35),(.012,-.008,w*.3),(.026,-.008,w-.03),(-.026,-.008,w-.03)])) for w in([.45,1.6] if z-g>2.4 else [.45]) if w<z-g-.2]; q+=2.1
def kado(M,z,H):
    """擁壁のふちが、外へ折れる角で開くすき間をうめる留め"""
    for q in H:
        for p in H:
            if p is q or math.dist(q[2:4],p[:2])>.02 or min(z-q[5],z-p[4])<.5: continue
            d,e=((k[2]-k[0],k[3]-k[1]) for k in(q,p)); d,e=((v[0]/math.hypot(*v),v[1]/math.hypot(*v)) for v in(d,e) if math.hypot(*v)>.02) if min(math.hypot(*d),math.hypot(*e))>.02 else ((1,0),(1,0)); o,n=(d[1],-d[0]),(e[1],-e[0]); c=d[0]*e[0]+d[1]*e[1]
            if n[0]*d[0]+n[1]*d[1]<.02 or c<-.8: continue
            V=q[2:4]; g=lambda v,k=.05:(V[0]+v[0]*k,V[1]+v[1]*k); A,B,X=g(o),g(n),g((o[0]+n[0],o[1]+n[1]),.05/(1+c)); f=lambda P,h:[(*t,h) for t in P]; M.quad("側溝",f([V,A,X,B],z+.06)); M.quad("側溝",f([V,B,X,A],z-.08)); [M.quad("側溝",[(*u,z-.08),(*w,z-.08),(*w,z+.06),(*u,z+.06)]) for u,w in((A,X),(X,B))]
def fence(P,a,b,y,h=1.1):
    """落ちないための、低い柵"""
    import michi; n=max(1,round((b-a)/2)); X=[a+(b-a)*i/n for i in range(n+1)]; [P.box("柵",x-.025,x+.025,y-.025,y+.025,-.05,h) for x in X]; [michi.bar(P,"柵",(a,y,z),(b,y,z),.018,4) for z in(h*.35,h*.68,h)]
# ---- 高い道
def elevated(M,r,L):
    """盛り土の壁と、橋の所の桁と橋脚、両がわの欄干"""
    import michi
    w=r.w/2; K=michi.stops(r,0,r.L,6); W=michi.World(M); on=lambda q:next((k for a,b,k in r.spans if a<=q<=b),None); cut=sorted(set(K+[v for a,b,_ in r.spans for v in(a,b)])); base=michi.band
    for a,b in zip(cut,cut[1:]):
        k=on((a+b)/2)
        for s in(-1,1):
            base(M,"擁壁",r,a,b,s*(w+.02),0,-1.0 if k else -.4,-.05,6); base(M,"歩道",r,a,b,s*(w-.02),s*(w+.32),.95,None,6); [base(M,"擁壁",r,a,b,s*o,0,-.05 if o>w+.1 else 0,.95,6) for o in(w-.02,w+.32)]; base(M,"擁壁",r,a,b,s*(w+.02),s*(w+.32),-.05,None,6)
            if not k:
                A,B=r.at(a,s*w),r.at(b,s*w); g,h=city.ground(*r.at(a,s*(w+1.2))),city.ground(*r.at(b,s*(w+1.2))); M.quad("擁壁",[(*A,min(g,r.h(a)-.2)-.5),(*B,min(h,r.h(b)-.2)-.5),(*B,r.h(b)-.04),(*A,r.h(a)-.04)],min(g,h))
                if L>=3 and min(r.h(a)-g,r.h(b)-h)>1.8: c=r.at(a,s*(w+1)); v=(-(B[1]-A[1])*(c[0]-A[0])+(B[0]-A[0])*(c[1]-A[1])); takai(M,A,B,g,h,r.h(a)-.06,r.h(b)-.06,1 if v>0 else -1,a,False)
            if L>=2: q=r.at(a,s*(w+.15)),r.at(b,s*(w+.15)); michi.bar(W,"柵",(*q[0],r.h(a)+1.18),(*q[1],r.h(b)+1.18),.035,6); P=michi.Way(M,r,a,s*(w+.15)); P.box("柵",-.04,.04,-.04,.04,.95,1.18)
        if k: base(M,"擁壁",r,a,b,w,-w,-1.0,None,6); [[base(M,"鉄橋",r,a,b,o+t,0,-2.0,-1.0,6) for t in(-.02,.02)] for o in [(-w+1)+(2*w-2)*i/max(1,round(w/1.6)) for i in range(max(1,round(w/1.6))+1)]] if k!="線路" else 0
    for a,b,k in r.spans:                                                                 # 橋脚と橋台
        n=1 if k in("線路","道") else max(1,round((b-a)/24)); rv=city.river()
        for i in range(n+1):
            q=a+(b-a)*i/n; P=michi.Way(M,r,q,0); g=min(city.ground(*r.at(q,o)) for o in(-w,0,w))-r.h(q)
            if rv.near(*r.at(q))[2]<18: g=min(g,rv.h(0)-7-r.h(q))
            if i in(0,n):
                P.box("擁壁",-.5,.5,-w,w,g-1,-1.0); e=1 if i==0 else -1; A,B=P.p(.5*e,-w,0),P.p(.5*e,w,0); c=P.p(2*e,-w,0)
                if L>=3 and k!="線路" and g<-3: takai(M,A[:2],B[:2],city.ground(*A[:2]),city.ground(*B[:2]),r.h(q)-1.02,r.h(q)-1.02,1 if -(B[1]-A[1])*(c[0]-A[0])+(B[0]-A[0])*(c[1]-A[1])>0 else -1,0,False); [(P.box("鉄_灰",*sorted((e*.5,e*.62)),v-.32,v+.32,-2.55,-2.42,bottom=True),P.poly("店の灯_夜通し",[(e*.51,v-.3,-2.555),(e*.61,v-.3,-2.555),(e*.61,v+.3,-2.555),(e*.51,v+.3,-2.555)][::-e])) for v in(-w*.5,w*.5)]      # ガード下の灯り
                continue
            P.box("擁壁",-.8,.8,-w*.5,w*.5,g-1,-2.7); P.box("擁壁",-1.1,1.1,-w,w,-2.75,-2.0,bottom=True)
# ---- 池
def water(M,q,L):
    M.quad("川" if q["name"]!="弁天池" else "池",[(x,y,q["z"]) for x,y in q["p"]])
    if L<3: return
    r=R("池",q["name"]); P=q["p"]; import kusa
    for a,b in zip(P,P[1:]+P[:1]):
        l=math.dist(a,b)
        for i in range(int(l*1.3+r.random())):
            t=r.random(); x,y=a[0]+(b[0]-a[0])*t+r.gauss(0,.35),a[1]+(b[1]-a[1])*t+r.gauss(0,.35); kusa.tuft(kit.Put(M,x,y,0,max(q["z"]-.05,city.ground(x,y)-.02)),0,0,r,r.choice((1,1.4,1.5,2.8)))
# ---- 梨畑、畑、田。形は小さなひと区切りだけ作って、使い回す
PEAR=6.0
def pear(P,r):
    """梨の棚。腰の高さで4本に分かれた枝が、針金の棚の上を横にはう。葉は棚の上に1枚の屋根のように広がる"""
    import ki; H=1.85; s=PEAR/2; t=lambda *a:ki.rod(P,"幹",*a); t((0,0,0),(.05,.02,.75),.11,.09,8)
    for i in range(4):
        a=.785+1.5708*i+r.uniform(-.2,.2); b=(.9*math.cos(a),.9*math.sin(a),1.72); c=(2.0*math.cos(a+.1),2.0*math.sin(a+.1),H+.03); d=(3.7*math.cos(a+.05),3.7*math.sin(a+.05),H+.05); t((.05,.02,.72),b,.07,.052,6); t(b,c,.052,.04,6); t(c,d,.04,.018,5)
        for k in range(5): f=(k+1)/6; u=tuple(b[j]+(d[j]-b[j])*f for j in range(3)); [t(u,(u[0]+e*math.cos(a+g*1.57),u[1]+e*math.sin(a+g*1.57),H+r.uniform(.02,.22)),.014,.006,3) for g in(-1,1) for e in(r.uniform(.5,1.1),)]
    for i in range(3300):
        x,y=r.uniform(-s,s),r.uniform(-s,s); z=H+.04+abs(r.gauss(0,.11))+.1*(math.sin(x*3.1)*math.cos(y*2.7)>.2); m="葉_明" if r.random()<.3 else "葉" if r.random()<.8 else "葉_暗"; ki.leaf(P,m,(x,y,z),ki.unit((r.gauss(0,.35),r.gauss(0,.35),1)),r.uniform(.060,.105),r,.1)
    for i in range(70): x,y=r.uniform(-s,s),r.uniform(-s,s); q=.045; z=H-r.uniform(.12,.2); P.box(r.choice(("看板_白","壁_クリーム","壁_クリーム")),x-q,x+q,y-q*.8,y+q*.8,z-.07,z+.05,bottom=True)      # 紙の袋をかけた梨
    import michi
    for i in range(12): c=-s+PEAR*i/12; michi.bar(P,"電線",(c,-s,H),(c,s,H),.003,3); michi.bar(P,"電線",(-s,c,H),(s,c,H),.003,3)
def tilt(o,P,dx,dy,l):
    """使い回す形を、地面の傾きに合わせて傾ける"""
    a=math.atan2(P.s,P.c)+o.rotation_euler[2]*0; g=lambda x,y:city.ground(P.x+x*P.c-y*P.s,P.y+x*P.s+y*P.c); x,y=P.at; o.rotation_euler=(math.atan2(g(x,y+l)-g(x,y-l),2*l),-math.atan2(g(x+l,y)-g(x-l,y),2*l),a)
def orchard(M,l,L):
    """梨園。棚を並べ、まわりに柱と防鳥の網、道ぎわに直売の小屋"""
    import michi
    p=l["p"]; x,y,a,w,d=l["r"]; r=R("梨",l["s"]); P=kit.Put(M,x,y,a,0); X=[(q[0]-x)*P.c+(q[1]-y)*P.s for q in p]; Y=[-(q[0]-x)*P.s+(q[1]-y)*P.c for q in p]; f=lambda u,v:(x+u*P.c-v*P.s,y+u*P.s+v*P.c)
    n,m=math.ceil((max(X)-min(X))/PEAR),math.ceil((max(Y)-min(Y))/PEAR); cx,cy=(max(X)+min(X))/2,(max(Y)+min(Y))/2; on=set()
    for i in range(n):
        for j in range(m):
            u,v=cx+(i-(n-1)/2)*PEAR,cy+(j-(m-1)/2)*PEAR; q=f(u,v)
            if inside(p,*q) and rim(p,*q)>2.6 and not(v>d/2-5 and abs(u)<3.2): on.add((i,j)); z=city.ground(*q); P.z=z; P.at=(u,v)
            else: continue
            if L>=3: o=share.put(P,f"梨棚{(i*7+j*3)%4}",lambda Q,k=(i*7+j*3)%4: pear(Q,R("梨の木",k)),u,v,0,0); tilt(o,P,u,v,2.5)
            else:
                g=lambda b,c:(*f(u+b,v+c),city.ground(*f(u+b,v+c))+1.98); k=PEAR/2; M.quad(("葉","葉","葉_明")[(i+j)%3],[g(-k,-k),g(k,-k),g(k,k),g(-k,k)]); S=kit.Put(M,*q,a,z); L>=2 and S.box("幹",-.1,.1,-.1,.1,0,1.9)
    if L<3: return
    for i,j in on:                                                                        # 棚のはしの柱と、ひかえの針金
        for di,dj in((1,0),(-1,0),(0,1),(0,-1)):
            if (i+di,j+dj) in on: continue
            for t in(-.5,0,.5):
                u=cx+(i-(n-1)/2)*PEAR+(di*.5 or t)*PEAR*(1 if di else 1); v=cy+(j-(m-1)/2)*PEAR+(dj*.5 or t)*PEAR; S=Slant(M,*f(u,v),a); S.box("枕木",-.055,.055,-.055,.055,-.1,1.98); michi.bar(S,"電線",(0,0,1.9),(di*1.1,dj*1.1,0),.005,3)
    if w*d>1200 and r.random()<.5: stall(Slant(M,*f(0,d/2-2.4),a),r)
def stall(P,r):
    """梨の直売所。屋根とのぼりと台"""
    import omote
    for x in(-1.7,1.7):
        for y in(-1,1): P.box("木",x-.05,x+.05,y-.05,y+.05,0,2.3+.2*(y>0))
    P.poly("屋根_灰",[(-2,-1.4,2.3),(2,-1.4,2.3),(2,1.5,2.62),(-2,1.5,2.62)]); P.box("木",-1.6,1.6,.2,.9,.72,.77); [P.box("木",x-.03,x+.03,y-.03,y+.03,0,.72) for x in(-1.5,1.5) for y in(.27,.83)]; P.box("看板_白",-1.5,1.5,1.05,1.1,2.02,2.45,bottom=True); omote.text(P,"看板_緑","フルーツ",.76,2.41,.36,1.104)
    for x,m in((-2.5,"看板_緑"),(2.5,"看板_黄")): P.box("サッシ",x-.015,x+.015,1.2,1.23,0,2.6); P.poly(m,[(x+.02,1.215,.8),(x+.55,1.23,.82),(x+.55,1.2,2.55),(x+.02,1.215,2.55)])
    for i in range(7): x=-1.35+.42*i; P.box("段ボール",x,x+.34,.28,.8,.77,.9); [P.box("壁_クリーム",x+.03+.1*j,x+.11+.1*j,.34+.13*k,.43+.13*k,.9,.97) for j in range(3) for k in range(3)]
def rows(M,l,L):
    """畑。畝を地面の傾きにそわせる"""
    import kusa
    p=l["p"]; x,y,a,w,d=l["r"]; r=R("畑",l["s"]); P=kit.Put(M,x,y,a,0); X=[(q[0]-x)*P.c+(q[1]-y)*P.s for q in p]; Y=[-(q[0]-x)*P.s+(q[1]-y)*P.c for q in p]; f=lambda u,v:(x+u*P.c-v*P.s,y+u*P.s+v*P.c); u=min(X)+.9; crop=r.choice((0,0,1,1,2,3)); c=0; S=4.0
    while u<max(X)-.6:
        if c<=0: crop=r.choice((0,0,1,1,2,3,None)); c=r.randint(4,14)
        c-=1; v=min(Y)+.6+S/2
        while v<max(Y)-.6:
            q=f(u,v)
            if inside(p,*f(u,v-S/2)) and inside(p,*f(u,v+S/2)) and rim(p,*q)>.7:
                P.z=city.ground(*q); P.at=(u,v)
                if L>=3: k=r.randrange(2); o=share.put(P,f"畝{crop}{k}",lambda Q,n=crop,j=k:(kusa.ridge(Q,0,-S/2,S/2,R("畝",n,j)),kusa.row(Q,0,-S/2-.2,S/2+.2,R("苗",n,j),n) if n is not None else 0),u,v,0,0); tilt(o,P,u,v,1.9)
                elif L>=2: T=Slant(M,*q,a); T.box("畑土" if crop is None else "葉",-.32,.32,-S/2,S/2,0,.17 if crop is None else .3)
            v+=S+(.0 if r.random()<.92 else 1.2)
        u+=1.15
def paddy(M,l,L):
    """田。あぜに囲まれ、稲がまっすぐ並ぶ"""
    p=l["p"]; x,y,a,w,d=l["r"]; z=l["z"]; P=kit.Put(M,x,y,a,z); r=R("田",l["s"]); f=lambda u,v:(x+u*P.c-v*P.s,y+u*P.s+v*P.c); M.quad("田",[(*q,z-.15) for q in p])
    for (a0,b0),(a1,b1) in zip(p,p[1:]+p[:1]): dx,dy=a1-a0,b1-b0; n=math.hypot(dx,dy) or 1; o=lambda k:(-dy/n*k,dx/n*k); g=lambda e,k,h:(e[0]+o(k)[0],e[1]+o(k)[1],z+h); A,B=(a0,b0),(a1,b1); M.quad("草地",[g(A,0,.05),g(B,0,.05),g(B,.55,.05),g(A,.55,.05)]); M.quad("畑土",[g(A,0,-.45),g(B,0,-.45),g(B,0,.05),g(A,0,.05)]); M.quad("畑土",[g(A,.55,.05),g(B,.55,.05),g(B,.8,-.16),g(A,.8,-.16)])
    if L<3: return
    S=3.; n,m=int(w/S)+3,int(d/S)+3
    for i in range(n):
        for j in range(m):
            u,v=(i-(n-1)/2)*S,(j-(m-1)/2)*S; q=f(u,v)
            if inside(p,*q) and rim(p,*q)>1.7: k=(i*5+j*3)%4; share.put(P,f"稲{k}",lambda Q,k=k: rice(Q,R("稲",k)),u,v,-.15)
    for (a0,b0),(a1,b1) in zip(p,p[1:]+p[:1]): l_=math.dist((a0,b0),(a1,b1)); [grass_(M,a0+(a1-a0)*t,b0+(b1-b0)*t,z+.04,r) for t in [r.random() for _ in range(int(l_*1.2))]]
def grass_(M,x,y,z,r): import senro; senro.tuft(kit.Put(M,x,y,0,z),0,0,r,1)
def rice(P,r):
    import kusa
    for i in range(10):
        for j in range(16):
            x,y=-1.35+.3*i+r.gauss(0,.012),-1.41+.188*j+r.gauss(0,.012)
            for _ in range(9): kusa.blade(P,"稲" if r.random()<.8 else "草_若",x+r.gauss(0,.012),y+r.gauss(0,.012),0,r.uniform(0,6.283),r.uniform(.34,.55),.0045,r.uniform(.03,.3),r.uniform(.2,.9),3)
# ---- 材質
GRASS=("草地","芝生","林床")
def turf(t,b,n,c):
    """草や落ち葉の地面。緑と枯れ色と土がまだらに混じる"""
    from hosou import Net
    N=Net(t); big=N.noise(.13,4,.62).outputs[0]; mid=N.noise(1.9,5,.72).outputs[0]; fine=N.noise(27,4,.8).outputs[0]; dry,soil=((.215,.185,.105),(.135,.108,.072)) if n!="林床" else ((.150,.098,.045),(.060,.046,.030))
    col=N.scale(c,N.m("MULTIPLY",N.ramp(fine,.30,.70,.45,1.55),N.ramp(big,.3,.7,.78,1.22))); col=N.mix(N.m("MULTIPLY",N.ramp(N.m("ADD",N.m("MULTIPLY",mid,.6),N.m("MULTIPLY",fine,.4)),.46,.62),.62 if n!="芝生" else .28),col,N.scale(dry,N.ramp(fine,.3,.7,.6,1.3))); k=N.m("ADD",N.m("MULTIPLY",mid,.7),N.m("MULTIPLY",big,.3)); col=N.mix(N.ramp(k,.57,.66,0,.8 if n!="芝生" else .35),col,N.scale(soil,N.ramp(fine,.3,.7,.7,1.2)))
    if n=="林床":                                                                         # 朽ちた落ち葉の重なり。黒い土が、すき間に見える
        g=N.cell(21,"F1",N.bend(11,.05)); w=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(g.outputs[1],w.inputs[0]); k=N.m("MULTIPLY",N.ramp(w.outputs[0],0,1,.42,1.45),N.ramp(g.outputs[0],.25,.75,1.08,.50)); col=N.mix(N.ramp(w.outputs[1],.55,.95),N.scale((.105,.074,.048),k),N.scale((.165,.122,.074),k)); col=N.scale(col,N.ramp(big,.3,.7,.72,1.18)); col=N.mix(N.m("MULTIPLY",N.ramp(mid,.57,.68),.55),col,N.scale((.058,.074,.026),N.ramp(fine,.3,.7,.7,1.2)))
    t.links.new(col,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=1; b.inputs["Specular IOR Level"].default_value=.1; p=t.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value=1; p.inputs["Distance"].default_value=.06; t.links.new(fine,p.inputs["Height"]); t.links.new(p.outputs[0],b.inputs["Normal"])
def surface(t,b,n,c):
    """石や煉瓦を積んだ面。UV は (横, 高さ) の m"""
    from hosou import Net
    N=Net(t); u=t.nodes.new("ShaderNodeUVMap"); u.uv_map="道"; m=t.nodes.new("ShaderNodeMapping"); t.links.new(u.outputs[0],m.inputs[0]); q=t.nodes.new("ShaderNodeTexBrick"); t.links.new(m.outputs[0],q.inputs["Vector"]); q.inputs["Scale"].default_value=1; q.inputs["Bias"].default_value=0
    w,h,g,o,rot={"擁壁":(3.0,30,.012,0,0),"間知":(.42,.42,.022,0,.7854),"石垣":(.88,.29,.014,.5,0),"煉瓦":(.225,.075,.010,.5,0)}[n]; q.offset=o; m.inputs["Rotation"].default_value=(0,0,rot); q.inputs["Brick Width"].default_value=w; q.inputs["Row Height"].default_value=h; q.inputs["Mortar Size"].default_value=g; q.inputs["Mortar Smooth"].default_value=.3
    k=.0 if n=="擁壁" else .16 if n!="煉瓦" else .28; q.inputs["Color1"].default_value=tuple(v*(1-k) for v in c)+(1,); q.inputs["Color2"].default_value=tuple(v*(1+k) for v in c)+(1,); q.inputs["Mortar"].default_value=tuple(v*(.45 if n!="煉瓦" else 1.1) for v in c)+(1,)
    s=t.nodes.new("ShaderNodeVectorMath"); s.operation="MULTIPLY"; s.inputs[1].default_value=(2.6,2.6,.22); t.links.new(N.P,s.inputs[0]); run=N.ramp(N.noise(1,5,.62,s.outputs[0]).outputs[0],.46,.72,1,.55); tone=N.m("MULTIPLY",run,N.ramp(N.noise(1.4,5,.7).outputs[0],.3,.7,.76,1.14)); col=N.scale(q.outputs["Color"],tone)
    moss=N.m("MULTIPLY",N.ramp(N.noise(.6,4,.65).outputs[0],.52,.68),N.ramp(N.noise(7,3,.7).outputs[0],.4,.6)); col=N.mix(N.m("MULTIPLY",moss,.45),col,(.055,.068,.03)); t.links.new(col,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.92
    p=t.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value=.8; p.inputs["Distance"].default_value=.02 if n!="擁壁" else .006; p.invert=True; t.links.new(q.outputs["Fac"],p.inputs["Height"]); t.links.new(p.outputs[0],b.inputs["Normal"])
