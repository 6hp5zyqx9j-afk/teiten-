"""梨野の街。約4km四方（16km²、渋谷区と同じくらい）を、250m のますに分けて建てる。
   配置は全部 chizu.json.gz と takasa.npz に入っている（作るのは keikaku/、手で決めるのは keikaku/sekkei.py だけ）。ここは、それを読んで渡す所
   座標は m。x は西へ、y は南へ、z は標高（上へ）。まん中が 0,0"""
import math,random,json,os,gzip,runpy,functools
HERE=os.path.dirname(os.path.abspath(__file__)); T=250; N=8; G=0.0                       # ますは -8〜7。高さは標高そのもの
def R(*k): return random.Random("梨野"+"/".join(map(str,k)))
@functools.lru_cache(None)
def nashi():
    """門の前に道が無い家の直し（keikaku/setudo.py が作る）。「左右」は間取りの左右を入れかえ、「空き地」は家を建てない（道に2m以上つかない土地には、本物の街でも家が建たない）"""
    f=os.path.join(HERE,"keikaku","setudo.json"); return json.load(open(f,encoding="utf8")) if os.path.exists(f) else {}
@functools.lru_cache(None)
def chizu():
    """街の表。敷地は s 番号、p 形、z 高さ、r 四角、use 使い道、y 建った年、消 消えた年、前 前にあった物"""
    C=json.load(gzip.open(os.path.join(HERE,"chizu.json.gz"),"rt",encoding="utf8")); N=nashi(); K=json.load(open(os.path.join(HERE,"keikaku","mukashi.json"),encoding="utf8"))["敷地"]
    for l in C["敷地"]:
        if N.get(l["s"])=="空き地" and l["use"]=="家": l["use"]="空き地"
        m=K.get(l["s"],{}); l["消"]=m.get("消"); l["前"]=m.get("前",[])           # 消えた年と、前にあった物（昔の梨野へ行けるように。中身はまだ空）
    C["街"]=[dict(名="",masu=(-8,-8,7,7),道=0,交差点=0,敷地=0,電柱=0,点=0)]
    for n in machi(): tsugu(C,n)
    return C
def machi():
    """つないだ、となりの街（machi/名前/）。先に作った順。machi/ima.json が今の一覧で、試す時は環境の TOWN_MACHI（コンマ区切り）"""
    e=os.environ.get("TOWN_MACHI"); return [n for n in e.split(",") if n] if e is not None else json.load(open(os.path.join(HERE,"machi","ima.json"),encoding="utf8"))
def tsugu(C,n):
    """となりの街の表を、番号をずらして足す"""
    D=json.load(gzip.open(os.path.join(HERE,"machi",n,"chizu.json.gz"),"rt",encoding="utf8")); o=len(C["道"]); S={s["名"]:s["道"] for s in C["街"]}; C["街"].append(dict(名=n,masu=tuple(D["masu"]),**{k:len(C[k]) for k in("道","交差点","敷地","電柱","点")}))
    for q in D["交差点"]: q["e"]=[[e+o,i] for e,i in q["e"]]
    for l in D["敷地"]: e=l["e"]; l["e"]=e+o if isinstance(e,int) else S[e.split(":")[0]]+int(e.split(":")[1]); l["消"]=None; l["前"]=[]
    for k in("道","交差点","敷地","電柱","点","施設"): C[k]+=D[k]
    for t in("自然","土どめ"):
        for k,v in D[t].items(): C[t].setdefault(k,[]).extend(v)
def masu():
    """建てるますの一覧"""
    O=[]
    for a,b,c,d in(s["masu"] for s in chizu()["街"]): O+=[q for q in((x,y) for x in range(a,c+1) for y in range(b,d+1)) if q not in O]
    return O
@functools.lru_cache(None)
def _z():
    import numpy as np; d=np.load(os.path.join(HERE,"takasa.npz")); return d["z"],float(d["o"][0]),float(d["o"][1])
@functools.lru_cache(None)
def _zt():
    """となりの街の地面の表と、その範囲"""
    import numpy as np; O=[]
    for s in chizu()["街"][1:]: d=np.load(os.path.join(HERE,"machi",s["名"],"takasa.npz")); a,b,c,e=s["masu"]; O.append((a*T,b*T,(c+1)*T,(e+1)*T,d["z"],float(d["o"][0]),float(d["o"][2]),float(d["o"][1])))
    return O
def ground(x,y):
    """直したあとの地面の標高（道や敷地の面ではなく、土の面）"""
    if max(abs(x),abs(y))>N*T:
        for x0,y0,x1,y1,z,ox,oy,s in _zt():
            if x0<=x<x1 and y0<=y<y1: i,j=(y-oy)/s,(x-ox)/s; a,b=int(i),int(j); u,v=i-a,j-b; return float((z[a,b]*(1-u)+z[a+1,b]*u)*(1-v)+(z[a,b+1]*(1-u)+z[a+1,b+1]*u)*v)/50
    z,o,s=_z(); i,j=(y-o)/s,(x-o)/s; n=z.shape[0]-2; a,b=max(0,min(n,int(i))),max(0,min(n,int(j))); u,v=max(0.,min(1.,i-a)),max(0.,min(1.,j-b)); return float((z[a,b]*(1-u)+z[a+1,b]*u)*(1-v)+(z[a,b+1]*(1-u)+z[a+1,b+1]*u)*v)/50
class Line:
    """道や線路のすじ。q は進んだ道のり、o は左への横の距離"""
    def __init__(s,q,z,n=None,**k):
        s.q,s.z=q,z; s.d=[0.]; [s.d.append(s.d[-1]+math.dist(a,b)) for a,b in zip(q,q[1:])]; s.L=s.d[-1]; s.__dict__.update(k)
        if n is None:
            n=[]
            for i in range(len(q)): a,b=q[max(0,i-1)],q[min(len(q)-1,i+1)]; l=math.dist(a,b) or 1; n.append((-(b[1]-a[1])/l,(b[0]-a[0])/l))
        s.n=n
    def seg(s,q):
        import bisect; k=max(0,min(len(s.d)-2,bisect.bisect_right(s.d,q)-1)); l=s.d[k+1]-s.d[k]; return k,(q-s.d[k])/(l or 1)
    def at(s,q,o=0):
        k,t=s.seg(q); u=max(0,min(1,t)); a,b=s.q[k],s.q[k+1]; m,n=s.n[k],s.n[k+1]; return a[0]+(b[0]-a[0])*t+(m[0]+(n[0]-m[0])*u)*o,a[1]+(b[1]-a[1])*t+(m[1]+(n[1]-m[1])*u)*o
    def h(s,q): k,t=s.seg(q); t=max(0,min(1,t)); return s.z[k]+(s.z[k+1]-s.z[k])*t
    def swell(s):
        """道のまん中の高まり（水はけのため、まん中が少し高い）と、舗装のゆるい波。折れ目ごとの値で、両はしは 0。橋、階段、踏切の道は平ら"""
        if "sw" not in s.__dict__:
            n=len(s.q); w=getattr(s,"w",0); r=R("舗装の波",getattr(s,"id",0)); c=0 if getattr(s,"kind","")!="道" or s.no in fumikiri() or w<2.5 else min(.055,.0125*w); a=[r.uniform(0,6.28),r.uniform(0,6.28)]
            s.sw=[0. if i in(0,n-1) else c*(1+.28*math.sin(s.d[i]*.19+a[0])+.18*math.sin(s.d[i]*.53+a[1])) for i in range(n)]
        return s.sw
    def top(s,q,o=0.):
        """道の面の高さ。o は中心からの横の距離"""
        k,t=s.seg(q); c=s.swell(); t=max(0,min(1,t)); e=getattr(s,"w",2)/2-getattr(s,"walk",0); return s.h(q)+(c[k]+(c[k+1]-c[k])*t)*max(0.,1-abs(o)/max(e,.3))
    def ang(s,q): k,t=s.seg(q); a,b=s.q[k],s.q[k+1]; return math.atan2(b[1]-a[1],b[0]-a[0])
    def near(s,x,y):
        """いちばん近い点の (道のり, 横, 距離)"""
        best=None
        for k in range(len(s.q)-1):
            a,b=s.q[k],s.q[k+1]; dx,dy=b[0]-a[0],b[1]-a[1]; l=dx*dx+dy*dy or 1; t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/l)); u,v=x-a[0]-t*dx,y-a[1]-t*dy; d=u*u+v*v
            if best is None or d<best[0]: best=(d,s.d[k]+t*math.sqrt(l),(dx*v-dy*u)/math.sqrt(l))
        return best[1],best[2],math.sqrt(best[0])
    def inside(s,x0,x1,y0,y1,step=2.):
        """四角に入る道のりの区間"""
        out=[]; q=0.; on=None
        while q<=s.L+step:
            p=min(q,s.L); a,b=s.at(p); i=x0<=a<x1 and y0<=b<y1
            if i and on is None: on=p
            if not i and on is not None: out.append((on,p)); on=None
            q+=step
        if on is not None: out.append((on,s.L))
        return out
def naf(q): p=q[len(q)//2]; return f"{p[0]:.0f}.{p[1]:.0f}"             # 道の名ふだ。番号は街を作り直すと変わるので、乱数は場所から取る。となりの街が増えても、同じ所は同じ形
@functools.lru_cache(None)
def roads():
    """道ぜんぶ。w 幅、walk 歩道の幅、kind（道、段、奥、高）、name、ends 両はしの交差点の番号"""
    out=[]
    for i,e in enumerate(chizu()["道"]): out.append(Line(e["q"],e["z"],e["n"],no=i,id=naf(e["q"]),w=e["w"],walk=e.get("walk",0),kind=e.get("kind","道"),name=e.get("name",""),era=e.get("era",""),spans=e.get("spans",[]),ends=[None,None]))
    for j,n in enumerate(chizu()["交差点"]):
        for e,i in n["e"]: out[e].ends[i]=j
    return out
@functools.lru_cache(None)
def fumikiri(): return {k["e"] for k in chizu()["線路と道"]}
@functools.lru_cache(None)
def rail(): d=chizu()["線路"]; return Line(d["q"],d["z"])
@functools.lru_cache(None)
def river(): q=chizu()["川"]; return Line(q,[5.9+p[0]*.00075 for p in q])
@functools.lru_cache(None)
def brook():
    """谷川。岸の高さは、両がわの低い方"""
    q=chizu()["谷川"]; l=Line(q,[0]*len(q)); z=[min(ground(*l.at(d,o)) for o in(-10,-8,8,10)) for d in l.d]
    for _ in range(12): z=[z[0]]+[min(b,(a+2*b+c)/4+.02) for a,b,c in zip(z,z[1:],z[2:])]+[z[-1]]
    l.z=z; return l
def key(x,y): return math.floor(x/T),math.floor(y/T)
@functools.lru_cache(None)
def index():
    """ますごとの、道、交差点、敷地、電柱の列、点"""
    import bisect; I={}; X=chizu(); W=X["街"]
    def add(k,t,v,no):
        a,b,c,d=W[bisect.bisect_right([w[t] for w in W],no)-1]["masu"]; I.setdefault((max(a,min(c,k[0])),max(b,min(d,k[1]))),{}).setdefault(t,[]).append(v)      # 端から少しはみ出した物は、その街の端のますに入れる
    for r in roads(): add(key(*r.at(r.L/2)),"道",r,r.no)
    for j,n in enumerate(X["交差点"]): add(key(*n["c"]),"交差点",n,j)
    for j,l in enumerate(X["敷地"]): p=l["p"]; add(key(*(l["r"][:2] if "r" in l else [sum(q[i] for q in p)/len(p) for i in(0,1)])),"敷地",l,j)
    for j,c in enumerate(X["電柱"]):
        for i,p in enumerate(c): add(key(*p[:2]),"電柱",(p,c[i+1] if i+1<len(c) else None,i),j)
    for j,p in enumerate(X["点"]): add(key(*p[1:3]),"点",p,j)
    return I
@functools.lru_cache(None)
def fronts():
    """敷地が面している道の番号"""
    return {l["e"] for l in chizu()["敷地"]}
def items(tx,ty,t): return index().get((tx,ty),{}).get(t,[])
def lots(tx,ty): return items(tx,ty,"敷地")
def place(name):
    """施設の場所（x,y）"""
    return next((p[2],p[3]) for p in chizu()["施設"] if p[0]==name)
def level(tx,ty):
    L=json.load(open(os.path.join(HERE,"tiles.json"))); return int(L.get(f"{tx}_{ty}",3))
def special(tx,ty):
    """手で作った場所。town/special/<tx>_<ty>.py の build(kit,put,ground)、自動の建物をやめる敷地 SKIP={"施設の名前",…}、見に行く向き VIEW"""
    f=os.path.join(HERE,"special",f"{tx}_{ty}.py"); return runpy.run_path(f,run_name="town") if os.path.exists(f) else None
if __name__=="__main__":
    import sys
    for a in sys.argv[1:]:                                               # python town/city.py 0_-1 … そのますに何があるか
        from collections import Counter; k=tuple(map(int,a.split("_"))); print(a,"敷地",dict(Counter(l["use"] for l in lots(*k))),"道",len(items(*k,"道")),[p[:4] for p in chizu()["施設"] if key(p[2],p[3])==k])
