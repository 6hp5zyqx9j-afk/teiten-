"""道ばた。側溝、歩道、白線、止まれ、横断歩道、信号、電柱と電線、階段、自販機、植木鉢、自転車。
   場所は「どの道の、どこまで進んだ所（q）で、中心から左へどれだけ（o）」で決める。道の曲がりと坂には、そのまま沿う。道は city.Line"""
import math,city,kit
from city import R
ARMS=((8.55,(-.75,0,.75)),(7.75,(-.75,.75)),(6.6,(.12,)),(6.25,(.12,)),(5.9,(.12,)))       # 電線の高さと横の位置
class Way(kit.Put):
    """道の上の1点。x は進む向き（d=1 で数字が増える方）、y は左"""
    def __init__(s,M,way,q,o,d=1): x,y=way.at(q,o); kit.Put.__init__(s,M,x,y,way.ang(q)+(0 if d>0 else math.pi),way.h(q)); s.way,s.q,s.o,s.d=way,q,o,d
class Lay(kit.Put):
    """道に沿って、曲がりも坂もなぞって置く。x は q0 からの道のり、y は左への横"""
    def __init__(s,M,way,q0=0.,o0=0.): kit.Put.__init__(s,M,*way.at(q0,o0),way.ang(q0),way.h(q0)); s.way,s.q0,s.o0=way,q0,o0
    def p(s,x,y,z): return (*s.way.at(s.q0+x,s.o0+y),s.way.h(s.q0+x)+z)
DENKYU=[]     # 屋台などの裸電球（x,y,標高）。夜だけ、まわりをあたたかく照らす
LAMPS=[]      # 街灯の場所（x,y,標高, 0=電柱の小さい灯 1=大通りの灯）。夜の写真と、散歩アプリの夜が使う
def stops(way,a,b,step=12):
    """a〜b を、道の折れ目と step で切る"""
    k=[a]+[d for d in way.d if a+.05<d<b-.05]+[b]; out=[]
    for u,v in zip(k,k[1:]): n=max(1,math.ceil((v-u)/step)); out+=[u+(v-u)*i/n for i in range(n)]
    return out+[b]
def band(M,m,way,a,b,o0,o1,z,z1=None,step=12,rim=None):
    """道に沿う帯。z1 を書くと、o0 の所に立つ面（縁石の横など）。rim は、o1 の側が塀ぎわの帯のはば（際の泥。hosou.grime）"""
    if b-a<.005: return
    if z1 is None and o0*o1<0 and abs(o1-o0)>.2: band(M,m,way,a,b,o0,0,z,None,step,None); band(M,m,way,a,b,0,o1,z,None,step,None); return      # まん中の高まりをまたぐ帯は、2つに分ける
    K=stops(way,a,b,step)
    for s,e in zip(K,K[1:]):
        A,B=way.at(s,o0),way.at(e,o0); u,v=way.h(s),way.h(e)
        if z1 is not None: M.quad(m,[(*A,u+z),(*B,v+z),(*B,v+z1),(*A,u+z1)]); continue
        C,D=way.at(e,o1),way.at(s,o1); T=way.top; P=[(*A,T(s,o0)+z),(*B,T(e,o0)+z),(*C,T(e,o1)+z),(*D,T(s,o1)+z)]; M.quad(m,P if o1>o0 else P[::-1])
        if rim: M.uv.setdefault(m,{})[len(M.f[m])-1]=[(rim,1),(rim,1),(0,1),(0,1)][::1 if o1>o0 else -1]
@__import__("functools").lru_cache(None)
def _beside():
    """道の番号 → 面している敷地の [(道のり, 右左, 半分のはば, 使い道)]"""
    G={}
    for l in city.chizu()["敷地"]:
        if "r" in l and l.get("e") is not None: q,o,_=city.roads()[l["e"]].near(*l["r"][:2]); G.setdefault(l["e"],[]).append((q,1 if o>0 else -1,l["r"][3]/2,l["use"]))
    return G
SWEPT={"店":.16,"ビル":.2,"沿道店":.2,"スーパー":.12,"大型店":.12,"診療所":.25,"コンビニ":.12,"駅前広場":.12,"マンション":.45,"アパート":.8,"家":.75,"梨くんのアパート":.9,"駐車場":1.25,"空き地":1.6,"すき間":1.5}      # 掃く人のいる所ほど、草も葉も少ない
def brink(M,way,a,b):
    """道の端。際の草、吹きだまりの落ち葉、側溝の継ぎ目の小さな草。群れになる所と、何も無い所がある"""
    import kusa
    r=R("道の端",way.id); w=way.w/2; big=way.walk>0; e=w-way.walk; N=_beside().get(way.no,())
    for s in(-1,1):
        f=[r.uniform(0,6.283) for _ in range(3)]; near=lambda q:next((SWEPT.get(u,.9) for c,t,h,u in N if t==s and abs(c-q)<h),1.); thick=lambda q:max(0,.42+.38*math.sin(q*.31+f[0]+1.2*math.sin(q*.13+f[1]))+.30*math.sin(q*1.07+f[2]))
        def lay(n,q,o,z,size,flip=1):
            t=kusa.put(Way(M,way,q,o),n,0,0,r,z,size)
            if t: d=.3; t.rotation_euler=(0,-math.atan2(way.h(min(way.L,q+d))-way.h(max(0,q-d)),min(way.L,q+d)-max(0,q-d))*s*flip,way.ang(q)+(0 if s*flip>0 else math.pi))      # +y を塀の方へ。写真では、遠い物は間引かれて None になる
        q=a+r.uniform(.3,1)
        while q<b-.35:
            k=near(q)*thick(q)*(.55 if big else 1)
            if r.random()<k*.80: lay("際の草",q,s*(w-.006),.13 if big else .009,r.uniform(.55,1.2))
            if r.random()<k*.34: lay("吹きだまり",q+r.uniform(-.2,.2),s*(w-.004),.132 if big else .011,r.uniform(.8,1.15))
            if r.random()<k*.16: lay("際の草",q,s*(e-.42),.004,r.uniform(.28,.5),-1)      # 舗装とふたの境目
            q+=r.uniform(.55,.95)
def bar(P,m,a,b,t,n=4):
    """2点をつなぐ細い棒"""
    d=[b[i]-a[i] for i in range(3)]; l=math.sqrt(sum(k*k for k in d)) or 1; d=[k/l for k in d]; u=(-d[1],d[0],0) if abs(d[2])<.95 else (1,0,0); k=math.sqrt(sum(i*i for i in u)); u=[i/k for i in u]; v=[d[1]*u[2]-d[2]*u[1],d[2]*u[0]-d[0]*u[2],d[0]*u[1]-d[1]*u[0]]
    O=[[t*(math.cos(6.2832*i/n)*u[j]+math.sin(6.2832*i/n)*v[j]) for j in range(3)] for i in range(n)]
    for i in range(n): p,q=O[i],O[(i+1)%n]; P.poly(m,[tuple(a[j]+p[j] for j in range(3)),tuple(a[j]+q[j] for j in range(3)),tuple(b[j]+q[j] for j in range(3)),tuple(b[j]+p[j] for j in range(3))])
def drum(P,m,x,y,r0,r1,z0,z1,n=10,top=True):
    c=[(math.cos(6.2832*i/n),math.sin(6.2832*i/n)) for i in range(n)]
    for i in range(n): a,b=c[i],c[(i+1)%n]; P.poly(m,[(x+r0*a[0],y+r0*a[1],z0),(x+r0*b[0],y+r0*b[1],z0),(x+r1*b[0],y+r1*b[1],z1),(x+r1*a[0],y+r1*a[1],z1)])
    if top: P.poly(m,[(x+r1*a,y+r1*b,z1) for a,b in c])
class World:
    """電線のように、街の座標をそのまま使う物"""
    def __init__(s,M): s.M=M
    def poly(s,m,P): s.M.quad(m,P)
def wire(M,a,b,sag,t=.011,n=7):
    W=World(M); P=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,a[2]+(b[2]-a[2])*i/n-sag*4*(i/n)*(1-i/n)) for i in range(n+1)]
    for p,q in zip(P,P[1:]): bar(W,"電線",p,q,t,3)
# ---- 電柱。並びは chizu の「電柱」。p は (x,y,標高,道の向き,右左,道の幅)
def arms(w): return ARMS[1:] if w<4.3 else ARMS
def taka(p):
    """線路をまたぐ線の、両わきの電柱に足す高さ"""
    import kasen; return kasen.takai().get((p[0],p[1]),0)
def post(M,p): return kit.Put(M,p[0],p[1],p[3],p[2])
def pole(M,p,no=0):
    r=R("柱",p[0],p[1]); P=post(M,p); s=1 if p[4]>0 else -1; A=arms(p[5]); up=taka(p); h=A[0][0]+.65+up
    drum(P,"電柱",0,0,.165,.105,-.4,h,10)
    for z,a in((8.55+up,1.0),(7.75+up,.9))[-len(A)+3:]:
        P.box("鉄",-.045,.045,-a,a,z-.13,z-.05)
        for y in((-.75,0,.75) if a==1 else (-.75,.75)): drum(P,"碍子",0,y,.045,.03,z-.05,z+.02,6)
    if r.random()<.55: drum(P,"変圧器",.0,s*.42,.27,.27,6.75,7.5,12); P.box("鉄",-.04,.04,min(0,s*.4),max(0,s*.4),6.7,6.76)
    if r.random()<.6: P.box("変圧器",.12,.5,-.12,.12,5.35,5.72); P.box("鉄",-.03,.4,-.03,.03,5.5,5.55)
    for i in range(9): z=2.1+i*.45; y=.17 if i%2 else -.17; P.box("鉄",-.012,.012,min(y,y*1.9),max(y,y*1.9),z,z+.02)
    if r.random()<.6:                                                                     # 足もとの黄と黒
        for i in range(6): drum(P,"黄" if i%2 else "鉄",0,0,.172,.171,.35+i*.2,.55+i*.2,10,False)
    if r.random()<.5: r.choice("1234")                                                    # 元の巻き看板の分の乱数。札と標識は hashira.py
    import hashira; hashira.hashira(P,p,h,no)
    if r.random()<.55: bar(P,"鉄",(0,0,5.0),(0,s*-1.1,5.25),.02); P.box("街灯",-.09,.09,min(s*-1.0,s*-1.5),max(s*-1.0,s*-1.5),5.2,5.29,bottom=True); LAMPS.append((*P.p(0,s*-1.25,5.16),0))       # 街灯
    import kusa; k=R("根もと",p[0],p[1]); k.random()<.72 and kusa.put(P,"柱の草",0,0,k,.009,k.uniform(.95,1.1))
    if r.random()<.7: bar(P,"鉄",(-.13,s*.05,0),(-.13,s*.05,6),.025)                          # 引き下げの管
def ends(p): P=post(None,p); up=taka(p); return [P.p(0,y,z+up) for z,Y in arms(p[5]) for y in Y]
def poles(M,L):
    """このますの電柱と、次の柱への電線。L は city.items の「電柱」"""
    for p,q,i in L:
        pole(M,p,i)
        if q:
            l=math.dist(p[:2],q[:2]); A,B=ends(p),ends(q); m=min(len(A),len(B)); [wire(M,a,b,l*.012*(1+.25*(k%3)),.011 if k<5 else .017) for k,(a,b) in enumerate(zip(A[-m:],B[-m:]))]
    return [p for p,_,_ in L]
# ---- 道の面
TOMARE=([[(.55,.97),(.55,.08)],[(.55,.55),(.9,.55)],[(.22,.64),(.22,.08)],[(.03,.08),(.97,.08)]],
 [[(.12,.8),(.88,.8)],[(.17,.58),(.83,.58)],[(.53,.98),(.53,.28),(.42,.1),(.22,.08),(.12,.18),(.22,.3),(.5,.27),(.9,.07)]],
 [[(.27,.98),(.27,.02)],[(.05,.74),(.42,.74),(.05,.26)],[(.05,.3),(.4,.62),(.58,.78),(.69,.68),(.65,.25),(.73,.09),(.97,.24)]])
def tomare(M,way,q,o,d,w=1.25,h=1.75):
    z=.0125                                            # 重なる所が黒くならないように、1画ずつわずかに高くする
    for k,S in enumerate(TOMARE):
        b=-(k+1)*(h+.45)
        for s in S:
            for (a0,c0),(a1,c1) in zip(s,s[1:]):
                z+=.0003; x0,y0,x1,y1=a0*w,c0*h,a1*w,c1*h; n=math.hypot(x1-x0,y1-y0); tx,ty=(x1-x0)/n,(y1-y0)/n; e=.05; Q=[(x0-tx*e-ty*.085,y0-ty*e+tx*.085*1.3),(x1+tx*e-ty*.085,y1+ty*e+tx*.085*1.3),(x1+tx*e+ty*.085,y1+ty*e-tx*.085*1.3),(x0-tx*e+ty*.085,y0-ty*e-tx*.085*1.3)]
                M.quad("線",[(*way.at(q+d*(b+y),o+d*(w/2-x)),way.top(q+d*(b+y),o+d*(w/2-x))+z) for x,y in Q][::-1])
def node(j): return city.chizu()["交差点"][j]
def rule(way,i):
    """i の端の交差点での立場: (ほかの道の数, いちばん広い相手の幅, 止まる側か, 信号か)"""
    n=node(way.ends[i]); O=[(city.roads()[k],m) for k,m in n["e"] if not(k==way.no and m==i)]; O=[(r,m) for r,m in O if r.kind!="段"]
    if len(O)<2: return len(O),max([r.w for r,_ in O],default=0),False,False
    u=lambda r,m:(lambda a,b:math.atan2(b[1]-a[1],b[0]-a[0]))(r.at(0 if m==0 else r.L),r.at(min(8,r.L) if m==0 else max(0,r.L-8))); me=u(way,i); st=min(O,key=lambda t:abs(math.cos(u(*t)-me)+1)); go=math.cos(u(*st)-me)<-.86; big=max(r.w for r,_ in O); cross=max((r.w for r,m in O if (r,m)!=st or not go),default=0)
    stop=(not go and cross>=way.w-.6) or cross>way.w+.6 or(abs(cross-way.w)<=.6 and way.no%2==1 and len(O)>2); W=sorted([way.w]+[r.w for r,_ in O])[::-1]; sig=(W[0]>=14 and any(r.w>=6.4 for r,m in O+[(way,i)] if r.w<14) or sum(w>=14 for w in W)>2) and way.w>=5; return len(O),cross,stop,sig
def surface(M,way,m="道"):
    """道の面。交差点の形とぴったり合う"""
    k=1+hosou.lane(way.w); w=way.w/2; c=way.swell(); e=w-way.walk; O=(w,-w) if max(c)<=0 else (w,0,-w) if not way.walk else (w,e,0,-e,-w)      # まん中が少し高い
    for i in range(len(way.d)-1):
        d0,d1=way.d[i],way.d[i+1]
        for o0,o1 in zip(O,O[1:]):
            M.quad(m,[(*way.at(d,o),way.top(d,o)) for d,o in((d0,o1),(d1,o1),(d1,o0),(d0,o0))])
            if m=="道": M.uv.setdefault(m,{})[len(M.f[m])-1]=[(o1,k),(o1,k),(o0,k),(o0,k)]      # わだちの場所
    for o in(w,-w): band(M,"側溝",way,0,way.L,o,0,-.35,0)
    for d,t in((0,-1),(way.L,1)): a=way.ang(d); c_,s_=math.cos(a)*t*.08,math.sin(a)*t*.08; (x,y),(u,v)=way.at(d,w),way.at(d,-w); h=way.h(d)-.008; Q=[(x-c_,y-s_,h),(x+c_,y+s_,h),(u+c_,v+s_,h),(u-c_,v-s_,h)]; M.quad("道",Q if t<0 else Q[::-1])      # 交差点との1cmほどの合わせ目から、下の空が見えないように
def futa(M,way,q,o,r):
    """道のまん中の丸い鉄のふた。まわりを切って詰めたモルタル、枠、すき間、すべり止めの模様。まれに、黄色の枠の消火栓"""
    k=16; f=lambda a,b,h:(*way.at(q+a,o+b),way.top(q+a,o+b)+h); ring=lambda m,r0,r1,h:[M.quad(m,[f(r1*math.cos(t),r1*math.sin(t),h),f(r1*math.cos(u),r1*math.sin(u),h),f(r0*math.cos(u),r0*math.sin(u),h),f(r0*math.cos(t),r0*math.sin(t),h)]) for t,u in((6.28319*i/k,6.28319*(i+1)/k) for i in range(k))]
    kind=r.random(); ring("道_継ぎ" if kind<.6 else "側溝",.335,.415,.0068); ring("鉄",.302,.338,.0092); ring("電線",.29,.303,.0074); M.quad("鉄ぶた",[f(.292*math.cos(6.28319*i/k),.292*math.sin(6.28319*i/k),.0084) for i in range(k)])
    a=r.uniform(0,3.14); c_,s_=math.cos(a),math.sin(a); g=lambda u,v:f(u*c_-v*s_,u*s_+v*c_,.0112)
    if kind<.45:                                                                          # 升目のでっぱり
        for i in range(-4,5):
            for j in range(-4,5):
                u,v=i*.058,j*.058
                if math.hypot(abs(u)+.02,abs(v)+.02)<.275: M.quad("鉄",[g(u-.019,v-.019),g(u+.019,v-.019),g(u+.019,v+.019),g(u-.019,v+.019)])
    else:                                                                                 # 輪と放射の模様
        for r0,n in((.055,6),(.125,12),(.195,18),(.258,24)):
            for i in range(n): t=6.28319*(i+.5*(n%4==0))/n; e=1.9/n; M.quad("鉄",[g(x*math.cos(w),x*math.sin(w)) for x,w in((r0-.02,t-e*.55),(r0+.02,t-e*.55),(r0+.02,t+e*.55),(r0-.02,t+e*.55))][::1])
    if kind>.93: [M.quad("黄",[f(a0,b0,.0098),f(a1,b0,.0098),f(a1,b1,.0098),f(a0,b1,.0098)]) for a0,a1,b0,b1 in((-.62,.62,.46,.54),(-.62,.62,-.54,-.46),(-.62,-.54,-.46,.46),(.54,.62,-.46,.46))]
def road(M,way,L):
    """1本の道。端は交差点の手前まで"""
    if way.kind=="段": return steps(M,way,L)
    surface(M,way)
    if L<2: return
    w=way.w; e=w/2-way.walk; big=way.walk>0; r=R("道ばた",way.id); a,b=0,way.L; E=[rule(way,i) if way.ends[i] is not None else (0,0,False,False) for i in(0,1)]; pad=lambda t: 3.4 if t[1]>=6 and w>=6 else 1.0 if t[0]>1 else 0; A,B=a+pad(E[0]),b-pad(E[1]); hi=way.kind=="高"
    for s in(-1,1):
        band(M,"側溝",way,a,b,s*(e-.42),s*e,.009,rim=None if big else .42)
        if big: band(M,"歩道",way,a,b,s*e,s*w/2,.13,rim=way.walk); band(M,"側溝",way,a,b,s*e,0,0,.13); band(M,"側溝",way,a,b,s*e,s*(e+.16),.134); band(M,"側溝",way,a,b,s*w/2,0,-.03,.13); [M.quad("側溝",[(*way.at(z,s*e),way.h(z)),(*way.at(z,s*w/2),way.h(z)),(*way.at(z,s*w/2),way.h(z)+.13),(*way.at(z,s*e),way.h(z)+.13)]) for z in(a,b)]
        if (big or w>=5 or r.random()<.55) and B-A>1: k=.62 if w<5 else .95; band(M,"線",way,A,B,s*(e-k),s*(e-k+.14),.012)
    if e>=3.6 and B-A>8:                                                                  # 中央の線
        q=A+3
        while q+3<B-2: band(M,"線",way,q,q+3.2,-.07,.07,.012); q+=8
    if L<3: return
    for s in(-1,1):                                                                       # 側溝のふたの継ぎ目と、ます目の鉄ぶた
        q=a+r.uniform(.3,2)
        while q<b-.6: band(M,"鉄",way,q,q+.018,s*(e-.42),s*e,.0105); q+=2
        q=a+r.uniform(2,9)
        while q<b-1: band(M,"鉄",way,q,q+.55,s*(e-.38),s*(e-.05),.0118); q+=r.uniform(12,20)
    if b-a>4:
        for i in range(int((b-a)/16+r.random())):                                         # 掘り返した跡
            q=r.uniform(a,b-3); l=min(b-q,r.uniform(1.5,11)); o=r.uniform(-e+.6,e-1.6); band(M,r.choice(("道_継ぎ","道_継ぎ","道_古い")),way,q,q+l,o,o+r.uniform(.6,1.3),.0052+.0003*(i%12))      # 重なっても黒く抜けないように、高さを変える
        for _ in range(int((b-a)/26+r.random())):                                         # マンホール
            q=r.uniform(a+1,b-1); o=r.uniform(-e*.6,e*.6); futa(M,way,q,o,r)
    g=max((abs(v-u)/max(.5,d1-d0) for u,v,d0,d1 in zip(way.z,way.z[1:],way.d,way.d[1:])),default=0)
    if not hi and b-a>1: brink(M,way,a,b); import roji; roji.okimono(M,way,a,b)
    if big and b-a>14: walk(M,way,a,b,r,hi)
    elif w>=4 and not hi and b-a>12 and way.no not in city.fronts(): rail_guard(M,way,A+4,B-4,r.choice((-1,1))*(w/2-.12),r)
    for i,t in((0,-1),(1,1)):                                                             # 交差点の手前
        if way.ends[i] is None: continue
        n,cross,stop_,sig=E[i]; q=b-.35 if i else a+.35; import nagare
        nagare.tateru(M,way,i,n); hairu=nagare.iriguchi(way,i)                              # 一方通行の入口。止まる車は来ない
        if n<2 or b-a<9: continue
        zeb=w>=6 and cross>=6 or sig
        if zeb:
            o=-e+.55
            while o+.45<e-.4: band(M,"線",way,min(q,q-t*2.6),max(q,q-t*2.6),o,o+.45,.0122); o+=.92
            q-=t*3.4
        if hairu and stop_: r.random(); r.random(); stop_=False
        if not hairu and (zeb or(stop_ and r.random()<.8)):
            band(M,"線",way,min(q,q-t*.4),max(q,q-t*.4),-t*(e-(1 if w>=5 else .5)) if nagare.deguchi(way,i) else t*.12,t*(e-(1 if w>=5 else .5)),.0121)
            if not zeb and b-a>13: tomare(M,way,q-t*.7,t*min(e*.5,e-1.15),t)
        if zeb and not sig and not hairu: import hashira; hashira.zebra(Way(M,way,q+t*3.0,t*(w/2-.12),t))
        if stop_ and not zeb and r.random()<.6: stop(Way(M,way,q,t*(w/2-.12),t))
        if sig and not hairu: signal(Way(M,way,b-.4 if i else a+.4,t*(w/2-.35),t),min(4.2,e*.75))
        if stop_ and not zeb and w<7 and r.random()<.2: s=r.choice((-1,1)); mirror(Way(M,way,b if i else a,s*(w/2+.12),1),-s)
def corner(M,n,L):
    """交差点の面と、角をまわる歩道"""
    P=n["p"]; z=n["z"]
    if not P: return
    M.quad("道",[(x,y,z) for x,y in P]); [M.quad("側溝",[(*a,z-.35),(*b,z-.35),(*b,z),(*a,z)]) for a,b in zip(P,P[1:]+P[:1])]
    if L<2: return
    E=[(city.roads()[k],i) for k,i in n["e"]]; E=[t for t in E if t[0].kind!="段"]; m=len(E)
    if m<2: return
    def cut(r,i,o): """出ていく向きで見て、左へ o の点"""; return r.at(0 if i==0 else r.L,o if i==0 else -o)
    import bisect
    ix=lambda p: min(range(len(P)),key=lambda k:math.dist(P[k],p))
    for k in range(m):
        (r,i),(s,j)=E[k],E[(k+1)%m]
        if r is s or not(r.walk and s.walk): continue
        a0,a1=cut(r,i,r.w/2-r.walk),cut(r,i,r.w/2); b1,b0=cut(s,j,-s.w/2),cut(s,j,-s.w/2+s.walk); u,v=ix(a1),ix(b1); C=[]; q=u
        while q!=v and len(C)<9: q=(q+1)%len(P); C.append(tuple(P[q])) if q!=v else None
        ra,sa=r.ang(0 if i==0 else r.L)+(math.pi if i else 0),s.ang(0 if j==0 else s.L)+(math.pi if j else 0); d=math.sin(sa-ra); inner=[]
        if abs(d)>.25: t=((b0[0]-a0[0])*math.sin(sa)-(b0[1]-a0[1])*math.cos(sa))/d; c=(a0[0]+math.cos(ra)*t,a0[1]+math.sin(ra)*t); inner=[c] if math.dist(c,a0)<9 and math.dist(c,b0)<9 else []
        Q=[a1,*C,b1,b0,*inner,a0]; M.quad("歩道",[(*p,z+.13) for p in Q]); I=[b0,*inner,a0]; [M.quad("側溝",[(*p,z),(*q_,z),(*q_,z+.13),(*p,z+.13)]) for p,q_ in zip(I,I[1:])]
def rail_guard(M,way,a,b,o,r):
    """ガードレール。歩道の無い、少し広い道の片がわ"""
    if b-a<6: return
    m=r.choice(("看板_白","看板_白","柵")); K=stops(way,a,b,2)
    for q in K: drum(Way(M,way,q,o),"柵",0,0,.055,.055,0,.78,8)
    W=World(M); s=1 if o>0 else -1
    for u,v in zip(K,K[1:]):
        for z0,z1,k in((.42,.52,.05),(.52,.62,.085),(.62,.72,.05)): A,B=way.at(u,o-s*k),way.at(v,o-s*k); W.poly(m,[(*A,way.h(u)+z0),(*B,way.h(v)+z0),(*B,way.h(v)+z1),(*A,way.h(u)+z1)])
def steps(M,way,L):
    """階段の道。けあげ16cmほど、ところどころに踊り場。段の角は少し前へ出て影を落とし、両わきに袖の壁、横かまん中に古い手すり。林の中では、段のすみに落ち葉がたまる"""
    import doboku,kusa
    w=way.w/2; H=.165; W=World(M); T=[(0.,way.z[0])]; n=max(2,int(way.L/.03)); lv=way.z[0]; lip=.028; SL=.17      # SL は袖の幅
    for i in range(1,n+1):
        q=way.L*i/n; z=way.h(q)
        if abs(z-lv)>=H and q-T[-1][0]>=.235: k=min(.21,max(H,abs(z-lv)*.96)); lv+=k if z>lv else -k; T.append((q,lv))      # 急な所は、けあげを21cmまで高くして追いつく
    T.append((way.L,way.z[-1])); r=R("手すり",way.id); under=lambda q,o:min(city.ground(*way.at(q,o)),city.ground(*way.at(q,o*1.35)))-.35; S=[]
    for (a,z),(b,y) in zip(T,T[1:]):
        t=z; flat=b-a>3; h0,h1=(t,way.h(b)) if flat and abs(way.h(b)-t)>.1 else (t,t); A,B,C,D=way.at(a,-w),way.at(b,-w),way.at(b,w),way.at(a,w); m="歩道" if flat else "段石"
        M.quad(m,[(*A,h0),(*B,h1),(*C,h1),(*D,h0)]); lo,hi=min(h1,y),max(h1,y)
        if hi-lo>.01:                                                                      # けあげ。上の段の角を、少し前へ出す
            M.quad("蹴上",[(*B,lo),(*C,lo),(*C,hi),(*B,hi)])
            if L>=3 and hi-lo>.08:
                g=-lip if y>h1 else lip; e=b+g; k=min(way.L,max(0,e)); P,Q=way.at(k,-w),way.at(k,w); M.quad("段石",[(*P,hi-.045),(*Q,hi-.045),(*Q,hi+.002),(*P,hi+.002)]); M.quad("段石",[(*P,hi+.002),(*Q,hi+.002),(*C,hi+.002),(*B,hi+.002)][::1 if g<0 else -1]); M.quad("蹴上",[(*P,hi-.045),(*B,hi-.045),(*C,hi-.045),(*Q,hi-.045)])
        if L>=2:
            for o in(-w,w): p,q_=way.at(a,o),way.at(b,o); M.quad("蹴上" if not flat else "塀_ブロック",[(*p,min(h0-.4,under(a,o))),(*q_,min(h1-.4,under(b,o))),(*q_,h1),(*p,h0)])
        S.append((a,b,h0,h1,not flat and b-a<1.3))
    if L<3: return
    on=[(a,b) for a,b,_,_,k in S if k]; run=[]
    for a,b in on: run[-1].__setitem__(1,b) if run and abs(run[-1][1]-a)<.01 else run.append([a,b])
    for a,b in run:                                                                        # 袖の壁。段の続く所だけ。平らな所では、家へ入れるように切る
        if b-a<1: continue
        K=stops(way,a,b,2.); up=max(0,max(h-way.h(q) for u,v,h0,h1,_ in S if u>a-.01 and v<b+.01 for q,h in((u,h0),(v,h1))))+.11; top=lambda q:way.h(q)+up      # どの段の角よりも上を通る、まっすぐな線
        for o in(-w,w):
            i=o-SL*(1 if o>0 else -1)
            for u,v in zip(K,K[1:]):
                p,q,c,d=way.at(u,o),way.at(v,o),way.at(v,i),way.at(u,i); g,h=top(u),top(v); M.quad("段石",[(*p,g),(*q,h),(*c,h),(*d,g)] if o<0 else [(*d,g),(*c,h),(*q,h),(*p,g)]); M.quad("蹴上",[(*p,g-.8),(*q,h-.8),(*q,h),(*p,g)]); M.quad("蹴上",[(*d,g-.8),(*c,h-.8),(*c,h),(*d,g)])
            for e in(a,b): p,d=way.at(e,o),way.at(e,i); M.quad("蹴上",[(*p,top(e)-.8),(*d,top(e)-.8),(*d,top(e)),(*p,top(e))])
    for a,b,h0,h1,k in S:                                                                  # 吹き寄せの落ち葉。上る壁ぎわと、袖のきわ
        c=(a+b)/2
        if not k or not(doboku.woods(*way.at(c,w+1.6)) or doboku.woods(*way.at(c,-w-1.6))): continue
        up=way.h(b)>way.h(a); e=(b if up else a)
        for o in(-w+SL+.22,w-SL-.22,r.uniform(-.6,.6)):
            if r.random()>=(.62 if abs(o)>.7 else .3): continue
            q=e+(-.035 if up else .035); t=kusa.put(Way(M,way,q,o+r.uniform(-.08,.08)),"段の葉",0,0,r,h0+.003-way.h(q),r.uniform(.7,1.1))
            if t: t.rotation_euler=(0,0,way.ang(c)+(-math.pi/2 if up else math.pi/2)+r.uniform(-.1,.1))      # 写真では、遠い物は間引かれて None になる
    K=stops(way,.3,way.L-.3,1.8); O=(0,) if way.w>=3 else (r.choice((-1,1))*(w-SL/2),)
    for o in O:
        for q in K: drum(Way(M,way,q,o),"手すり",0,0,.024,.024,-.15,.86,8)
        for u,v in zip(K,K[1:]): [bar(W,"手すり",(*way.at(u,o),way.h(u)+z),(*way.at(v,o),way.h(v)+z),t,8) for z,t in((.86,.024),(.5,.017))]
# 車の出入り口。使い道 → (敷地の x の中心, 半分の幅)。w は敷地の間口。大通りの柵と並木は、ここをあける
DEGUCHI={"小さい場所":lambda w:[(0,min(6.,w*.3))],"大きい施設":lambda w:[(-w*.3,3.5),(w*.3,3.5)] if w>20 else [(0,2.)],"車の店":lambda w:[(-w*.27,3.2),(w*.2,3.2)] if w>13 else [(0,4.)],"老人ホーム":lambda w:[(0,min(16,w*.36))],"給食センター":lambda w:[(w*.2,4.),(-w*.25,3.)],"タクシー会社":lambda w:[(-2.1,w/2-2.6)],"整備工場":lambda w:[(-1.6,min(5.,w/2-2))],"消防署":lambda w:[(min(w-14,34)/2+1-min(w-14,34)+10,9.6)],"警察署":lambda w:[(-w/2+9.5,8.5),(w/2-3-min(w-20,27)/2,3.5)],"給油所":lambda w:[(-w*.3,4.),(w*.3,4.)],"駐車場":lambda w:[(0,min(3.5,w/2))],"コンビニ":lambda w:[(0,min(5.,w/2))],"沿道店":lambda w:[(-w*.28,3.5),(w*.28,3.5)],"スーパー":lambda w:[(-w*.3,4.),(w*.3,4.)],"大型店":lambda w:[(-w*.3,4.5),(w*.3,4.5)],"倉庫":lambda w:[(0,4.)],"資材置き場":lambda w:[(0,4.)],"車庫":lambda w:[(0,7.)],"病院":lambda w:[(-w*.3,4.)],"町工場":lambda w:[(0,3.)]}
_DE={}
def deguchi(x,y,m=0.):
    """x,y の歩道のふちが、車の出入り口の前か。m は、余分にあける長さ"""
    if not _DE:
        import city; _DE[None]=1
        for l in city.chizu()["敷地"]:
            if l["use"] in DEGUCHI and l.get("r"):
                u,v,a,w,d=l["r"]; c,n=math.cos(a),math.sin(a)
                for k,h in DEGUCHI[l["use"]](w): X,Y=u+k*c-d/2*n,v+k*n+d/2*c; [_DE.setdefault((int(X//30)+i,int(Y//30)+j),[]).append((X,Y,c,n,h)) for i in(-1,0,1) for j in(-1,0,1)]
    return any(abs((x-X)*c+(y-Y)*n)<h+m and -3<-(x-X)*n+(y-Y)*c<6.5 for X,Y,c,n,h in _DE.get((int(x//30),int(y//30)),()))
def walk(M,way,a,b,r,hi=False):
    """大通りの歩道。防護柵、街路樹、街灯"""
    w,wk=way.w,way.walk
    for s in(-1,1):
        o=s*(w/2-wk+.32); q=a+3; n=0; tree=w>=14 and not hi; k=R("並木",way.name or way.id).randrange(3)
        while q<b-3:
            e=not hi and deguchi(*way.at(q+1,o),1.1)
            if e: pass
            elif n%6==3 and tree: T=Way(M,way,q,o+s*.25); T.box("土",-.5,.5,-.45,.45,.1,.137); leafy(T,0,0,r.uniform(4.6,6.6),r,1,k)
            elif (n%6!=0 or not tree) and q+2<b-3:
                A,B=Way(M,way,q,o),way.at(q+2,o); W=World(M); g,h=way.h(q),way.h(q+2); drum(A,"柵",0,0,.03,.03,.13,.93,6)
                for z in(.5,.88): bar(W,"柵",(A.x,A.y,g+z),(*B,h+z),.022,5)
            if n%16==8: T=Way(M,way,q,o); drum(T,"柵",0,0,.08,.05,.1,7,8); bar(T,"柵",(0,0,6.9),(0,-s*1.7,7.3),.035); T.box("街灯",-.12,.12,min(-s*1.5,-s*2.2),max(-s*1.5,-s*2.2),7.24,7.36,bottom=True); LAMPS.append((*T.p(0,-s*1.85,7.2),1))
            q+=2; n+=1
def stop(P):
    """止まれの標識。1辺80cmの角の丸い三角。裏は、灰色の板と、とめる金具。道の先（-x）から来る車に向く"""
    import share; share.put(P,"止まれの標識",_stop,0,0)
def _stop(P):
    import omote; drum(P,"看板_白",0,0,.03,.03,0,2.74,8); c=2.482; f=[(math.sin(math.tau*(i+.5)/3+q*.35),math.cos(math.tau*(i+.5)/3+q*.35)) for i in range(3) for q in(-1.5,-1,-.5,0,.5,1,1.5)]      # 角の丸い三角の向き。下がとがる
    def tri(m,R,q,x,o):
        V=[(math.sin(math.tau*(i+.5)/3),math.cos(math.tau*(i+.5)/3)) for i in range(3)]; g=(R-2*q); A=[(g*V[k//7][0]+q*a,c+g*V[k//7][1]+q*b) for k,(a,b) in enumerate(f)]; P.poly(m,[(x,u,z) for u,z in A][::o])
    tri("看板_白",.462,.05,-.045,1); tri("看板_赤",.436,.043,-.0475,1); tri("変圧器",.462,.05,-.032,-1); [P.box("鉄_灰",-.032,-.02,-u,u,z-.02,z+.02,bottom=True) for u,z in((.27,2.61),(.15,2.38))]
    class T:                                                                 # 字は、板の上で書く
        poly=staticmethod(lambda m,A:P.poly(m,[(-.049-y,x,z) for x,y,z in A]))
    h=.142; omote.text(T,"看板_白","止まれ",omote.width("止まれ",h)/2,2.655,h,0,bold=.15)
def mirror(P,s):
    """カーブミラー。丸い鏡と、橙の裏とひさし。s は横へ少し向ける向き"""
    drum(P,"橙",0,0,.045,.045,0,2.9,8); n=18; c,q=math.cos(.45*s),math.sin(.45*s); f=lambda x,y,z:(-x*c-y*q,-x*q*-1+y*c,2.55+z); O=[(math.cos(math.tau*i/n),math.sin(math.tau*i/n)) for i in range(n)]
    for m,k,x,g in(("橙",.36,.05,1),("橙",.36,.07,-1),("鏡",.31,.078,1)): P.poly(m,[f(x,k*a,k*b) for a,b in O][::g]); g==1 and m=="鏡" and P.poly(m,[f(x,k*a,k*b) for a,b in O][::-1])
    for (a,b),(d,e) in zip(O[1:n//2],O[2:n//2+1]): [P.poly("橙",[f(.06,.36*a,.36*b),f(.06,.36*d,.36*e),f(.22,.36*d,.36*e),f(.22,.36*a,.36*b)][::g]) for g in(1,-1)]
def signal(P,a):
    drum(P,"鉄_灰",0,0,.1,.08,0,5.7,8); bar(P,"鉄_灰",(0,0,5.45),(0,-a,5.55),.045,6); x=-.1; P.box("鉄_灰",x-.1,x+.1,-a-.6,-a+.6,5.2,5.62,bottom=True)
    for i,m in enumerate(("信号_青","信号_黄","信号_赤")): P.poly(m,[(x-.11,-a+(.38-.38*i)+.15*math.cos(k*.6283),5.41+.15*math.sin(k*.6283)) for k in range(10)][::-1])
    P.box("鉄_灰",-.3,-.1,-.16,.16,2.5,3.1); P.poly("信号_赤",[(-.305,-.11,2.84),(-.305,.11,2.84),(-.305,.11,3.04),(-.305,-.11,3.04)][::-1])
# ---- 建物の前
def vending(P,x,y,r):
    m=r.choice(("看板_白","看板_赤","看板_白","看板_青")); P.box(m,x-.5,x+.5,y-.36,y+.36,.06,1.86); P.front("サッシ",x-.44,x+.44,.92,1.76,y+.364); P.front("灯",x-.41,x+.41,.95,1.73,y+.368)
    for j in range(3):
        for i in range(9): u=x-.37+i*.0925; P.front(r.choice(("看板_赤","看板_青","看板_緑","看板_黄","鉄","看板_白","壁_茶")),u-.03,u+.03,1.02+j*.25,1.16+j*.25,y+.373)
        P.front("鉄",x-.4,x+.4,.985+j*.25,1.0+j*.25,y+.375)
    P.front("鉄",x-.36,x+.2,.2,.42,y+.366); P.front("サッシ",x+.25,x+.42,.5,.85,y+.366)
    if r.random()<.6: P.box("変圧器",x+.56,x+.9,y-.3,y+.1,0,.85); P.box("鉄",x+.62,x+.84,y+.101,y+.105,.6,.72)
def pots(P,x0,x1,y,r):
    x=x0
    while x<x1:
        k=r.uniform(.1,.17); h=k*r.uniform(1.5,2); drum(P,r.choice(("素焼き","素焼き","看板_白","壁_茶")),x,y,k*.72,k,0,h,9); bush(P,x,y,h,k*r.uniform(1.3,2.2),r); x+=k*2+r.uniform(.05,.5)
def bush(P,x,y,z,s,r,n=22,m="葉"):
    """小さな葉のあつまり"""
    for _ in range(n):
        a,b,c=r.uniform(0,6.283),r.uniform(-.5,1),r.random()**.4*s; u,v,w=x+c*math.cos(a)*(1-abs(b)*.5),y+c*math.sin(a)*(1-abs(b)*.5),z+s*.75+b*s*.8; t=r.uniform(.22,.4)*s; g,h=r.uniform(0,6.283),r.uniform(-.9,.9); p=(t*math.cos(g),t*math.sin(g),0); q=(-t*math.sin(g)*math.cos(h)*.6,t*math.cos(g)*math.cos(h)*.6,t*math.sin(h)*.6)
        P.poly(m,[(u-p[0],v-p[1],w),(u-q[0],v-q[1],w-q[2]),(u+p[0],v+p[1],w),(u+q[0],v+q[1],w+q[2])])
def bike(P,x,y,a,r):
    import share; m=r.choice(("鉄","車_銀","看板_赤","看板_青","車_銀")); share.put(P,"自転車"+m,lambda Q: _bike(Q,m),x,y,0,a)
def _bike(P,m,x=0,y=0,a=0):
    c,s=math.cos(a),math.sin(a); f=lambda u,z,k=0:(x+u*c-k*s,y+u*s+k*c,z)
    for u in(-.54,.54):
        O=[f(u+.32*math.cos(.4488*i),.33+.32*math.sin(.4488*i)) for i in range(15)]
        for p,q in zip(O,O[1:]): bar(P,"タイヤ",p,q,.018,3)
        for i in range(0,14,3): P.poly("車_銀",[f(u-.004,.33),f(u+.004,.33),O[i]])
    for A,B in((f(-.54,.33),f(-.1,.3)),(f(-.1,.3),f(-.22,.86)),(f(-.1,.3),f(.4,.78)),(f(.54,.33),f(.36,.98)),(f(-.54,.33),f(-.2,.7))): bar(P,m,A,B,.016,5)
    bar(P,"車_銀",f(.34,1.0,-.27),f(.34,1.0,.27),.012,4); P.poly("鉄",[f(-.36,.9,-.08),f(-.08,.9,-.03),f(-.08,.9,.03),f(-.36,.9,.08)])
    for k in(-.16,.16): P.poly("鉄",[f(.42,.68,k),f(.75,.68,k),f(.78,.92,k*1.15),f(.42,.92,k*1.15)])
    P.poly("鉄",[f(.42,.68,-.16),f(.42,.68,.16),f(.75,.68,.16),f(.75,.68,-.16)]); P.poly("鉄",[f(.75,.68,-.16),f(.75,.68,.16),f(.78,.92,.18),f(.78,.92,-.18)])
SCOOTERS={"白":(.60,.59,.53),"青緑":(.10,.22,.22),"赤":(.30,.045,.03),"茶":(.20,.11,.06)}
def scooter(P,x,y,a,key,z=.01):
    """dotsくんの古い実用スクーター。長さ1.74m、幅0.73m。a=0 で前が +y。届いていなければ何も置かず False"""
    import parts,omote
    if getattr(P.M,"L",3)<3 or not parts.has("TOWN_スクーター"): return False
    k=omote.rnd(P,f"スクーター{key}"); N=parts.colors("TOWN_スクーター","TOWN_スクーター_塗装",SCOOTERS); parts.on(P,N[k.choice((0,0,1,1,2,3))],x,y,z,turn=a+k.uniform(-.06,.06)); return True
def shopfront(P,x0,x1,y,d,r,shop):
    """店やビルの入口。y は表の壁、d は敷地の端"""
    x=x0+r.uniform(.5,1.5)
    if r.random()<(.5 if shop else .35): vending(P,x+.2,y+.4,r); x+=2
    if r.random()<.45: [bike(P,*((x+.4+i*.62,y+.95,1.57+r.uniform(-.12,.12)) if d-y>1.25 else (x+.9+i*1.9,y+.36,r.uniform(-.05,.05))),r) for i in range(r.randint(1,4)) if (x+i*.62<x1-1.2 if d-y>1.25 else x+i*1.9<x1-1.9)]
    elif r.random()<.5: pots(P,max(x,x1-r.uniform(1.5,4)),x1-.4,y+.22,r)
    if shop and r.random()<.5: u=r.uniform(x0+1,x1-1); m=r.choice(("看板_白","看板_黄","看板_緑","看板_赤")); P.poly(m,[(u-.28,y+.85,.05),(u+.28,y+.85,.05),(u+.28,y+.7,.95),(u-.28,y+.7,.95)][::-1]); P.poly("鉄",[(u-.28,y+.45,.05),(u+.28,y+.45,.05),(u+.28,y+.7,.95),(u-.28,y+.7,.95)])      # 立て看板
    if shop and r.random()<.35:                                                          # 日よけ
        m=r.choice(("看板_赤","看板_緑","看板_青","壁_茶")); P.poly(m,[(x0+.3,y+.05,2.60),(x1-.3,y+.05,2.60),(x1-.3,y+1.05,2.24),(x0+.3,y+1.05,2.24)][::-1]); P.front(m,x0+.3,x1-.3,2.06,2.24,y+1.05)
def yard(P,x0,x1,y,d,r):
    """家の前。植木鉢、自転車、郵便受け、メーター"""
    g=getattr(P,"gx",x0+1.0); hh=getattr(P,"hh",.45); a,b=(g+hh+.65,x1-.3) if x1-g>=g-x0 else (x0+.3,g-hh-.55); e=r.uniform(.6,3)                      # 玄関の横の、広い方
    if r.random()<.6 and b-a>.5: import roji; roji.kabegiwa(P,a,min(b,a+e),y,r) if b-a>1.3 else pots(P,a,min(b,a+e),y+.24,r)
    if r.random()<.45 and b-a>1.4: u=(min(b-.7,a+r.uniform(.8,2.6)),y+.62,r.choice((0,3.14))+r.uniform(-.1,.1)); d-y>1.25 and bike(P,*u,r)      # 塀までのあきが足りなければ置かない
    P.box("変圧器",*((x0+.1,x0+.34) if g-x0>1 else (x1-.34,x1-.1)),y,y+.14,1.5,1.9); P.box(r.choice(("鉄","看板_赤","サッシ")),g+hh+.15,g+hh+.5,y,y+.16,1.15,1.42)
def drop(M,P,x,y,z,ps):
    """いちばん近い電柱から建物へ引く線"""
    b=P.p(x,y,z); near=sorted(ps,key=lambda q:(q[0]-b[0])**2+(q[1]-b[1])**2)[:1]
    for a in near:
        l=math.hypot(a[0]-b[0],a[1]-b[1])
        if 1.5<l<30: wire(M,(a[0],a[1],a[2]+7.3),b,l*.022,.009,6); wire(M,(a[0],a[1],a[2]+6.1),(b[0]+.15,b[1],b[2]-.25),l*.028,.007,6)
def leafy(P,x,y,h,r,n=1,kind=None):
    """木。形は ki.py。n は前の作り方のなごりで、いまは使わない"""
    import ki; ki.tree(P,x,y,h,r,kind)
import hosou
