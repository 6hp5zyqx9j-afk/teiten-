"""家の足もとと、道との高さの差。坂の横の家は、道より高い敷地なら石段と掘りこみの車庫、低い敷地なら下りの段を付ける。
   foot(l) が、道の高さと敷地の高さ（l["z"]）から、切りこみの場所を決める。敷地の地面と擁壁は doboku.pad が切りこみの所をあけ、段と車庫は ashi が作る。
   けあげは 17.5cm まで、踏みづらは 27cm。敷地の座標は kit.Put と同じ（+y が道の側、z=0 が敷地の地面）"""
import math,functools,city,kit,parts
from city import R
KE,FU,TAME=.175,.27,.70                                                     # けあげ、踏みづら、道から1段目までの踊り場
SOROE=(.45,.90,1.50)                                                       # 門の所の高さをそろえる値（けあげ15cmで3、6、10段。dotsくんの石段と合う）
def run(h): n=next((k for k,v in((3,.45),(6,.90),(10,1.50)) if abs(abs(h)-v)<.012),0) or max(1,math.ceil(abs(h)/KE-.02)); return n,TAME+(n-1)*FU        # 段の数と、段がのびる長さ
def local(l,p): x,y,a,*_=l["r"]; c,s=math.cos(a),math.sin(a); return (p[0]-x)*c+(p[1]-y)*s,(p[1]-y)*c-(p[0]-x)*s
def front(Q,x,y0):
    """敷地の形 Q の中を、x の所で道の方へ進んで、ふちに当たる y"""
    H=[a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a,b in zip(Q,Q[1:]+Q[:1]) if (a[0]-x)*(b[0]-x)<=0 and abs(a[0]-b[0])>1e-6]; H=[h for h in H if h>y0]; return max(H) if H else None
def road(l,P,x,y):
    """そこの前の道の高さ（歩道があれば、歩道の面）"""
    r=city.roads()[l["e"]]; q,o,_=r.near(*P.p(x,y,0)[:2]); return r.h(q)+(.13 if r.walk else 0)
@functools.lru_cache(None)
def _foot(k): return _make(_by()[k])
@functools.lru_cache(None)
def _by(): return {l["s"]:l for l in city.chizu()["敷地"] if l["use"]=="家"}
def foot(l):
    """この家の足もと。段も車庫も要らなければ None"""
    return _foot(l["s"]) if l["use"]=="家" and "r" in l and l.get("e") is not None and l["s"] in _by() and min(l["r"][3:])>=4.5 else None
def gx(l,f,w,d):
    """家の四角と、玄関のまん中"""
    import madori; X,Y,a,*_=l["r"]; P=kit.Put(None,X,Y,a,0); P.era=l.get("y",1990); P.l=l; q=kit.plan(f,w,d,kit.tane(l)); return q,madori.ie(P,*q,w,d,madori.key(P),f.get("kagami",False))["gx"]
def _make(l):
    x,y,a,w,d=l["r"]; w=min(w,17); P=kit.Put(None,x,y,a,0); Q=[local(l,p) for p in l["p"]]; z=l["z"]; hata=l.get("st")=="旗竿"; r=R("足もと",l["s"]); f=dict(ana=[],car=None,hata=hata,gap=0,mae=0,h=0)
    if hata:                                                                # 旗竿地: 通路の道ぎわに段を、家の前に門を
        ym=max(q[1] for q in Q); X=[q[0] for q in Q if q[1]>d/2+(ym-d/2)*.4]
        if ym<d/2+3 or not X: return None
        g=(min(X),max(X)); yf=front(Q,sum(g)/2,0) or ym; h=z-road(l,P,sum(g)/2,yf); f.update(g=g,yf=yf,h=h,mae=1.7,sao=(d/2,yf)); n,dep=run(h)
        if h>.21: f.update(n=n,dep=dep,mono="段"); f["ana"].append((g[0],g[1],yf-dep))
        return f
    zs=[z-road(l,P,u,d/2) for u in(-w/2+.8,0,w/2-.8)]; hm=max(zs,key=abs); up=zs[1]>0
    if max(abs(v) for v in zs)>.3: f["gap"]=2.95 if w>=9.3 and r.random()<.78 else 0
    if max(abs(v) for v in zs)>.21: f["mae"]=run(hm)[1]+1.47
    if d<7.9 and max(abs(v) for v in zs)>.1:                                # 奥行の浅い敷地は、道とのちがいのいちばん小さい所に玄関を置く
        f["gap"]=0; C=[]
        for q in(0,.25,.5,.75,1): f["q"]=q; u=gx(l,f,w,d)[1]; C.append((abs(z-road(l,P,u,d/2)-.05),q))
        f["q"]=min(C)[1]; f["mae"]=0 if min(C)[0]<.2 else f["mae"]
    ka=city.nashi().get(l["s"])=="左右"; f["kagami"]=ka; (x0,x1,y0,y1),c_=gx(l,f,w,d); naname=lambda c:abs((front(Q,c-.7,0) or 0)-(front(Q,c+.7,0) or 0))
    if not ka and naname(c_)>.9:                                                       # 道が斜めで門の前がせまい時は、左右を入れかえた間取りにする
        f["kagami"]=True; c2=gx(l,f,w,d)[1]
        if naname(c2)<naname(c_)-.3: c_=c2
        else: f["kagami"]=False
    g=(max(-w/2,c_-.72),c_+.72); yf=front(Q,sum(g)/2,0) or d/2; yf=min(yf,d/2+4); h=z-road(l,P,sum(g)/2,yf); n,dep=run(h); f.update(g=g,yf=yf,h=h,n=n,dep=dep)
    if abs(h)>.21: f["mono"]="段" if h>0 else "下り"
    if h>.21: f["ana"].append((*g,yf-dep))
    L,Rr=x0+w/2,w/2-x1; s=1 if Rr>=L else -1; gap=max(L,Rr)                  # 車は、あいている方の横
    if gap>=2.55:
        W=min(3.0,gap-.2); c=(x1+w/2)/2+.05 if s>0 else (x0-w/2)/2-.05; c=max(-w/2+.12+W/2,min(w/2-.12-W/2,c)); yc=min(front(Q,c,0) or d/2,d/2+4); hc=z-road(l,P,c,yc); D=min(5.5,d-.9)
        if hc>=2.35 and D>4.8: f["car"]=dict(k="掘りこみ",x=(c-1.35,c+1.35),y=yc,dep=D,h=hc)
        elif hc>.35 and D>4.6: f["car"]=dict(k="切りこみ",x=(c-W/2,c+W/2),y=yc,dep=D,h=hc)
        elif hc>.07: f["car"]=dict(k="すりつけ",x=(c-W/2,c+W/2),y=yc,dep=min(3.2,max(.6,hc/.13)),h=hc)
        elif hc>-.36: f["car"]=dict(k="下りすりつけ" if hc<-.04 else "平ら",x=(c-W/2,c+W/2),y=yc,dep=max(.6,-hc/.13),h=hc)
        if f["car"] and f["car"]["k"] in("切りこみ","すりつけ"): f["ana"].append((*f["car"]["x"],yc-f["car"]["dep"]))
    return f
def clip(P,k,v,s):
    """多角形を、直線（k=0: x=v、k=1: y=v）の s の側だけにする"""
    out=[]
    for a,b in zip(P,P[1:]+P[:1]):
        i,j=(a[k]-v)*s,(b[k]-v)*s
        if i>=0: out.append(a)
        if i*j<0: t=i/(i-j); out.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
    return out if len(out)>2 and abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(out,out[1:]+out[:1])))>.01 else []
def half(P,a,b,s):
    """多角形の、直線 a→b の左（s=1）か右（s=-1）の側"""
    g=lambda q:((b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0]))*s; out=[]
    for p,q in zip(P,P[1:]+P[:1]) if P else []:
        i,j=g(p),g(q)
        if i>=0: out.append(p)
        if i*j<0: t=i/(i-j); out.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return out if len(out)>2 and abs(sum(u[0]*v[1]-u[1]*v[0] for u,v in zip(out,out[1:]+out[:1])))>.01 else []
def holes(l,p):
    """切りこみをのぞいた、敷地の地面（街の座標の多角形）"""
    f=foot(l)
    if l["use"]=="地下道":                                                  # 階段の穴
        import chikado; H=[tuple(q) for q in chikado.hole(l)]; out=[]; F=list(map(tuple,p)); k=1 if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(H,H[1:]+H[:1]))>0 else -1
        for a,b in zip(H,H[1:]+H[:1]): g=half(F,a,b,-k); g and out.append(g); F=half(F,a,b,k) or []
        return out
    if not f or not f["ana"]: return [p]
    x,y,a,*_=l["r"]; P=kit.Put(None,x,y,a,0); L=[[local(l,q) for q in p]]
    for a0,a1,y0 in f["ana"]: L=[q for F in L for q in(clip(F,0,a0,-1),clip(F,0,a1,1),clip(clip(clip(F,0,a0,1),0,a1,-1),1,y0,-1) if clip(clip(F,0,a0,1),0,a1,-1) else []) if q]
    return [[P.p(u,v,0)[:2] for u,v in F] for F in L]
def cut(l,u,v,all_=False):
    """線分 u-v（街の座標）の、切りこみに入らない部分。[(t0,t1)]。all_ は、掘りこみの車庫の口もあける"""
    f=foot(l); T=[(0.,1.)]
    if not f: return T
    A=list(f["ana"]); c=f["car"]
    if all_ and c and c["k"]=="掘りこみ": A.append((*c["x"],c["y"]-1.6))
    p,q=local(l,u),local(l,v); n=math.dist(p,q)
    for a,b,y0 in A:
        t0,t1=0.,1.
        for k,w,s in((0,a,1),(0,b,-1),(1,y0+.02,1)):
            i,j=(p[k]-w)*s,(q[k]-w)*s
            if i<0 and j<0: t1=-1; break
            if i<0: t0=max(t0,i/(i-j))
            elif j<0: t1=min(t1,i/(i-j))
        if t1-t0>1e-4: T=[(m,k) for s,e in T for m,k in((s,min(e,t0)),(max(s,t1),e)) if (k-m)*n>.01]
    return T
def omote(l,u,v):
    """表の塀の下の擁壁か（塀があるので、上の柵は要らない）"""
    f=foot(l); return bool(f) and not f["hata"] and all(local(l,p)[1]>l["r"][4]/2-1.2 for p in(u,v))
class Shift(kit.Put):
    """高さをずらした所に、同じ物を置く"""
    def __init__(s,P,dz,dy=0.): s.__dict__.update({k:v for k,v in P.__dict__.items() if k!="F"}); s.o,s.dz,s.dy=P,dz,dy; s.z=P.z+dz
    def p(s,x,y,z): return s.o.p(x,y+s.dy,z+s.dz)
    def poly(s,m,Q): s.o.poly(m,[(x,y+s.dy,z+s.dz) for x,y,z in Q])
def rail(P,x,Y,m="手すり"):
    """段の手すり。Y は [(y,足もとの z)]"""
    from michi import bar
    for (a,b),(c,e) in zip(Y,Y[1:]): bar(P,m,(x,a,b+.82),(x,c,e+.82),.019,6)
    for a,b in Y[::max(1,len(Y)-1)] if len(Y)<3 else (Y[0],Y[len(Y)//2],Y[-1]): bar(P,m,(x,a,b),(x,a,b+.82),.017,5)
def ashi(P,l,f,L,r):
    """段と車庫を作る。P は敷地の座標"""
    import michi; h=f["h"]; m=R("擁壁",l["s"]).choice(("擁壁","擁壁","間知")); g0,g1=f["g"]; yf=f["yf"]; q=r.random(); st="段石" if l.get("y",1990)<1986 else "側溝"
    if f.get("mono")=="段":
        n,dep=f["n"],f["dep"]; k=h/n; y0=yf-dep; T=f"TOWN_坂の玄関階段_{n:02d}段_"+("新品" if l.get("y",1990)>=2010 else "色あせ" if l.get("y",1990)>=1988 else "錆"); own=L>=3 and abs(k-.15)<.004 and parts.has(T)
        if own: parts.on(Shift(P,-h),T,(g0+g1)/2,yf-.02)
        P.poly("側溝",[(g0,yf-TAME,-h+.004),(g1,yf-TAME,-h+.004),(g1,yf+.03,-h+.004),(g0,yf+.03,-h+.004)])
        for i in range(0 if own else n):
            a=yf-TAME-i*FU; z=-h+k*(i+1); b=a-FU if i<n-1 else a-.32; P.poly("蹴上" if L>=3 else st,[(g1,a,z-k),(g0,a,z-k),(g0,a,z-.035),(g1,a,z-.035)]); P.poly(st,[(g1,a+.02,z-.035),(g0,a+.02,z-.035),(g0,a+.02,z),(g1,a+.02,z)]); P.poly(st,[(g0,b,z),(g1,b,z),(g1,a+.02,z),(g0,a+.02,z)])
        for x,o in((g0,-1),(g1,1)): P.box(m,*sorted((x,x+o*.13)),y0-.3,yf-.005,-h-.12,.07)      # 両わきの壁
        if h>.75 and L>=2 and not own: rail(P,g1-.09,[(yf-TAME-.05,-h),(y0+.02,0),(y0-.45,0)])
    elif f.get("mono")=="下り":
        H=-h; n,dep=f["n"],f["dep"]; k=H/n; P.box(st,g0,g1,yf-TAME-.1,yf-.004,-.1,H)
        for i in range(n-1): a=yf-TAME-.1-i*FU; P.box(st,g0,g1,a-FU,a,-.1,H-k*(i+1))
        if H>.6 and L>=2: rail(P,g1-.05,[(yf-.1,H),(yf-TAME-.1,H),(yf-dep-.1,0)]); rail(P,g0+.05,[(yf-.1,H),(yf-TAME-.1,H),(yf-dep-.1,0)]) if H>1 else 0
    if f["hata"]:                                                           # 旗竿地の通路
        a,b=f["sao"]; b=yf-f.get("dep",0); P.poly("道_古い" if q<.5 else "砕石" if q<.75 else "歩道",[(g0+.12,a-.3,.006),(g1-.12,a-.3,.006),(g1-.12,b,.006),(g0+.12,b,.006)])
    c=f["car"]
    if not c: return
    x0,x1=c["x"]; y=c["y"]; D=c["dep"]; h=c["h"]; X=lambda u: city.roads()[l["e"]]; za,zb=(road(l,kit.Put(None,*l["r"][:3],0),u,y)-l["z"] for u in(x0,x1)); zc=(za+zb)/2
    if c["k"]=="平ら": return
    if c["k"] in("すりつけ","下りすりつけ"): P.poly("歩道",[(x0,y-D,.004),(x1,y-D,.004),(x1,y+.02,zb+.006),(x0,y+.02,za+.006)]); [P.poly("側溝",[(x,y-D,-.02),(x,y,min(z,0)-.05),(x,y,max(z,0)),(x,y-D,.004)][::o]) for x,z in((x0,za),(x1,zb)) for o in(1,-1)]; return
    zc=min(za,zb,zc)+.05; P.poly("歩道",[(x0,y-1.1,zc),(x1,y-1.1,zc),(x1,y+.02,zb+.005),(x0,y+.02,za+.005)]); P.poly("歩道",[(x0,y-D,zc+.03),(x1,y-D,zc+.03),(x1,y-1.1,zc),(x0,y-1.1,zc)])
    if c["k"]=="切りこみ":
        P.box(m,x0-.15,x1+.15,y-D-.15,y-D,zc-.2,.08); [P.box(m,*sorted((x,x+o*.15)),y-D,y-.005,zc-.25,.08) for x,o in((x0,-1),(x1,1))]
        if -zc>1.0 and L>=2:                                                 # 落ちないように、上に柵
            from doboku import fence; W=[(x0-.08,y-.1),(x0-.08,y-D-.08),(x1+.08,y-D-.08),(x1+.08,y-.1)]
            for u,v in zip(W,W[1:]): n=max(1,round(math.dist(u,v)/1.4)); [michi.bar(P,"柵",(u[0]+(v[0]-u[0])*i/n,u[1]+(v[1]-u[1])*i/n,.05),(u[0]+(v[0]-u[0])*i/n,u[1]+(v[1]-u[1])*i/n,.95),.02,4) for i in range(n+1)]; [michi.bar(P,"柵",(*u,t),(*v,t),.016,4) for t in(.35,.65,.95)]
    else:
        t=zc+2.12; hi=lambda M,a,b,c_,d_,e,f_: P.box(M,a,b,c_,d_,e,f_)
        P.box("擁壁",x0-.4,x1+.4,y-.22,y+.03,t,.10); [P.box("擁壁",*sorted((x,x+o*.4)),y-.22,y+.03,min(za,zb)-.3,t) for x,o in((x0,-1),(x1,1))]                                    # 口の枠
        P.side("壁_灰",y-D,y,zc-.2,t,x0,1); P.side("壁_灰",y-D,y,zc-.2,t,x1,-1); P.front("壁_灰",x0,x1,zc-.2,t,y-D,1); P.poly("壁_灰",[(x0,y,t),(x1,y,t),(x1,y-D,t),(x0,y-D,t)])
        if q<.45: P.front("シャッター",x0,x1,max(za,zb)+.02,t,y-.12,1); P.box("サッシ",x0,x1,y-.14,y-.1,max(za,zb)+.02,max(za,zb)+.1,bottom=True); c["shut"]=1
    if not c.get("shut") and L>=2 and r.random()<.7: kit.car(Shift(P,zc+.02),(x0+x1)/2,y-D/2-.05,r)
