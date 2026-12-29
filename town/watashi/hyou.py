"""間取りの設計図を、小さな表にして渡す。アプリは、近づいた家だけをこの表からその場で組める（表 → 部屋、壁、戸、階段、窓）
   表は整数だけの列。長さの単位は、部屋と壁が 22.75cm（91cmの4分の1）のます、ほかは 1mm。読む側の手本は hyou.mjs。両方で同じ物が出ることを tameshi() で確かめる
   python town/watashi/hyou.py 出力.json.gz [中心x,y,半径]    … その範囲の家の表を書き出す
   [版, 階の数, 南の面(0F 1B 2L 3R), 原点x, 原点y (壁の内がわの角。敷地の座標), 外x0,x1,y0,y1 (階ごと),
    部屋の数, (階, 名, 階段の下か, 四角の数, (x0,x1,y0,y1 ます)…)…, 壁の数, (階, 向き 0:x 1:y, 場所, 始, 終 ます)…,
    戸の数, (階, 向き, 場所 ます, 始, 終, 種類, 間の名 a, b)…, 階段があるか, (四角 ます4, 上がり口 x,y, 下り口 x,y),
    窓と外の扉の数, (階, 面, 始, 終, 下, 上, 種類, 部屋)…]"""
import sys,os,json,gzip,math; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,".."))
HAN=1; U=.2275; YUKA,KAI=.45,2.85
NA=["玄関","ホール","廊下","便所","物入れ","洗面","風呂","台所","居間","居間台所","食堂","寝室","洋室","和室","縁側","押し入れ","階段","納戸"]      # 足す時は後ろへ。順番は変えない（hyou.mjs にも足す）
KI=["開口","開き戸","折れ戸","引き戸","引き戸2","階段口","ふすま","障子","硝子戸"]; MA=["玄関","勝手口","掃き出し","腰窓","細窓","すり","玄関引き戸"]; MEN="FBLR"
def tsukuru(D):
    x0=min(r[0] for x in _shi(D) for r in x["四角"]); y0=min(r[2] for x in _shi(D) for r in x["四角"]); N=_n(D); g=lambda v,o:_masu(v,o); O=[HAN,N["階"],MEN.index(N["南"]),round(x0*1000),round(y0*1000)]
    for R in N["外"]: O+=[round(v*1000) for v in R]
    if len(N["外"])<N["階"]: raise ValueError("外")
    O.append(len(N["部屋"]))
    for r in N["部屋"]:
        O+=[r["階"],_i(NA,r["名"]),int(r["階段の下"]),len(r["四角"])]
        for a,b,p,q in r["四角"]: O+=[g(a,x0),g(b,x0),g(p,y0),g(q,y0)]
    O.append(len(N["壁"]))
    for w in N["壁"]: k=w["向き"]=="y"; a,u=(x0,y0) if k else (y0,x0); O+=[w["階"],int(k),g(w["at"],a),g(w["u"][0],u),g(w["u"][1],u)]
    O.append(len(N["戸"]))
    for w in N["戸"]: k=w["向き"]=="y"; O+=[w["階"],int(k),g(w["at"],x0 if k else y0),round(w["u"][0]*1000),round(w["u"][1]*1000),_i(KI,w["種類"]),*(_i(NA,v) for v in w["間"])]
    s=N["階段"]; O.append(int(bool(s)))
    if s: a,b,p,q=s["四角"]; O+=[g(a,x0),g(b,x0),g(p,y0),g(q,y0),*(round(v*1000) for v in (*s["上がり口"],*s["下り口"]))]
    O.append(len(D["mado"]))
    for o in D["mado"]: O+=[o["f"],MEN.index(o["face"]),*(round(v*1000) for v in(o["u0"],o["u1"],o["z0"],o["z1"])),_i(MA,"玄関引き戸" if o.get("hiki") else o["k"]),_i(NA,o["room"])]
    return O
def _n(D):
    if "_n" not in D: import ireru; D["_n"]=ireru.naka(D)
    return D["_n"]
def _shi(D): return _n(D)["部屋"]
def _i(L,v): return L.index(v)
def _masu(v,o):
    n=(v-o)/U; k=round(n)
    if abs(n-k)>.03: raise ValueError(("ますに乗らない",v,o,n))
    return k
def yomu(O):
    """表 → J["間取り"] と同じ形。windows は J["窓"] に"""
    p=[0]
    def t(n=1): p[0]+=n; return O[p[0]-n:p[0]] if n>1 else O[p[0]-1]
    m=lambda v:v/1000; assert t()==HAN; n,S,x0,y0=t(4); x0,y0=m(x0),m(y0); X=lambda i:round(x0+i*U,3); Y=lambda i:round(y0+i*U,3); q4=lambda:(lambda a:[X(a[0]),X(a[1]),Y(a[2]),Y(a[3])])(t(4))
    J=dict(階=n,床=[round(YUKA+KAI*f,2) for f in range(n)],外=[[m(v) for v in t(4)] for _ in range(n)],部屋=[],壁=[],戸=[],窓=[],南=MEN[S])
    for _ in range(t()): f,k,u,c_=t(4); J["部屋"].append(dict(階=f,名=NA[k],階段の下=bool(u),四角=[q4() for _ in range(c_)]))
    for _ in range(t()): f,k,a,u,v=t(5); A,B=(X,Y) if k else (Y,X); J["壁"].append({"階":f,"向き":"xy"[k],"at":A(a),"u":[B(u),B(v)]})
    for _ in range(t()): f,k,a,u,v,s,g,h=t(8); J["戸"].append({"階":f,"向き":"xy"[k],"at":(X if k else Y)(a),"u":[m(u),m(v)],"種類":KI[s],"間":[NA[g],NA[h]]})
    J["階段"]=None
    if t(): r=q4(); a=[m(v) for v in t(4)]; J["階段"]=dict(四角=r,上がり口=a[:2],下り口=a[2:])
    for _ in range(t()): f,k,a,b,u,v,s,r=t(8); J["窓"].append({"階":f,"面":MEN[k],"u":[m(a),m(b)],"z":[m(u),m(v)],"種類":MA[s],"部屋":NA[r]})
    assert p[0]==len(O); return J
def ie(l):
    """敷地 → 間取り D（kit.house と同じ物）"""
    import saka,kit,madori
    P=kit.Put(None,*l["r"][:3],l["z"]); P.era=l.get("y",1990); P.l=l; w,d=min(l["r"][3],17),l["r"][4]; f=saka.foot(l); return madori.ie(P,*kit.plan(f,w,d,kit.tane(l)),w,d,madori.key(P),bool(f and f.get("kagami")))
def rei(l): return l["use"]=="家" and "r" in l and min(l["r"][3:])>=4.5
def hitotsu(l): return l["s"],[*(round(v,3) for v in l["r"][:3]),l["z"]],tsukuru(ie(l))
def main(a):
    import city,multiprocessing as mp; X,Y,R=map(float,a[1].split(",")) if len(a)>1 else (0,0,1e9); L=[l for l in city.chizu()["敷地"] if rei(l) and math.dist(l["r"][:2],(X,Y))<R]
    with mp.get_context("fork").Pool(4) as p: O=p.map(hitotsu,L,80)
    b=json.dumps({"版":HAN,"家":{s:[r,h] for s,r,h in O}},ensure_ascii=False,separators=(",",":")).encode(); open(a[0],"wb").write(gzip.compress(b,9,mtime=0)); print("家",len(O),"もと",round(len(b)/1e3),"KB 縮めて",round(os.path.getsize(a[0])/1e3),"KB 1軒",round(os.path.getsize(a[0])/max(1,len(O))),"バイト")
def tameshi(n=40):
    """表から戻した物が、もとの間取りと同じか。hyou.mjs でも同じか"""
    import city,subprocess,tempfile; L=[l for l in city.chizu()["敷地"] if rei(l)][::n]; e=0.; T=[]
    def d(a,b,p=""):
        nonlocal e
        if isinstance(a,float) or isinstance(b,float): e=max(e,abs(a-b)); assert abs(a-b)<.004,(p,a,b)
        elif isinstance(a,dict): assert set(a)<=set(b),(p,set(a)-set(b)); [d(a[k],b[k],p+"/"+k) for k in a]
        elif isinstance(a,(list,tuple)): assert len(a)==len(b),p; [d(u,v,p+f"/{i}") for i,(u,v) in enumerate(zip(a,b))]
        else: assert a==b,(p,a,b)
    for l in L: D=ie(l); O=tsukuru(D); N=dict(_n(D)); N.pop("天井"); N["階段"]=N["階段"] or None; d(N,yomu(O)); T.append(O)
    f=tempfile.mktemp(".json"); json.dump(T,open(f,"w")); J=json.loads(subprocess.run(["node","--input-type=module","-e",f"import {{yomu}} from '{HERE}/hyou.mjs'; import fs from 'fs'; console.log(JSON.stringify(JSON.parse(fs.readFileSync('{f}')).map(yomu)))"],check=True,capture_output=True,text=True).stdout)
    for O,j in zip(T,J): d(yomu(O),j)
    print("よい",len(L),"軒 ずれは最大",round(e*1000,1),"mm")
if __name__=="__main__": tameshi() if len(sys.argv)<2 else main(sys.argv[1:])
