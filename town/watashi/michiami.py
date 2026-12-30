"""人の通り道の網。歩道、道の端、角、横断、階段、踏切、地下道、門から玄関の扉までを、1つにつながった点と線で書き出す
   住人もゾンビも電車を待つ人も、この線の上を歩けば、塀や車道のまん中を通らない。坂は、点の高さの差で分かる
   python town/watashi/michiami.py 出力.json.gz [中心x,y,半径]
   {"版":1,"種類":[…],"点":[[x,y,z]…],"線":[[点a,点b,種類,はばcm]…],"扉":{敷地の番号:点}}  座標は街の座標（m、z は標高）
   家の中は、間取りの表（hyou.py）の部屋と戸から naka(l) で同じ形の網になる"""
import sys,os,json,gzip,math,functools; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(HERE,".."),HERE]
import city,saka,kit
SHU=["歩道","道の端","細い道","角","横断","階段","踏切","高架の道","地下道","門まで","玄関まで","扉","部屋"]; S={k:i for i,k in enumerate(SHU)}      # 足す時は後ろへ
KERB=.13; TATE={"家","店","アパート","マンション","ビル","農家","町工場","沿道店","コンビニ","団地","倉庫","スーパー","学校","幼稚園","交番","公民館","銭湯","郵便局","詰所","梨くんのアパート"}
class Ami:
    def __init__(s): s.V=[]; s.E=[]; s.D={}; s.sen=[]                                  # sen: 道の線 (点の列, 種類, はば, 道, 横) 。扉をつなぐ時に、まん中へ点を足す
    def v(s,x,y,z): s.V.append((round(x,2),round(y,2),round(z,2))); return len(s.V)-1
    def e(s,a,b,k,w=100): a!=b and s.E.append([a,b,S[k],int(w)])
def yoko(r):
    """道を歩く線の、中心からの横の距離、種類、はば（m）、面からの高さ"""
    if r.kind=="段": return [(0,"階段",r.w,0)]
    if r.walk>0: return [(o*(r.w/2-r.walk/2),"高架の道" if r.kind=="高" else "歩道",r.walk,KERB) for o in(1,-1)]
    if r.w>=5: return [(o*(r.w/2-.75),"道の端",1.2,0) for o in(1,-1)]
    return [(0,"細い道",r.w,0)]
def oriru(r):
    """点を置く道のり。曲がりと、坂の変わり目を残してまびく"""
    q=[0.]; D=r.d; n=len(D)
    for i in range(1,n-1):
        a=r.ang((q[-1]+D[i])/2); b=r.ang((D[i]+D[i+1])/2); g=(r.z[i]-r.h(q[-1]))/max(.1,D[i]-q[-1]); h=(r.z[i+1]-r.z[i])/max(.1,D[i+1]-D[i])
        if abs(math.remainder(a-b,math.tau))>.05 or abs(g-h)*(D[i+1]-D[i])>.04 or D[i]-q[-1]>24: q.append(D[i])
    return q+[r.L]
def tsukuru(tobira=True,R=None):
    """R: (x,y,半径) の中の道だけ"""
    A=Ami(); R_=city.roads(); inr=lambda r: not R or r.near(R[0],R[1])[2]<R[2]; FU=city.fumikiri(); ends={}
    for r in R_:
        if not inr(r): continue
        Q=oriru(r); T=[]
        for o,k,w,up in yoko(r):
            ids=[A.v(*r.at(q,o),r.top(q,o)+up) for q in Q]; A.sen.append([list(zip(Q,ids)),"踏切" if r.no in FU and r.walk==0 and k!="階段" else k,w,r,o,up]); T.append((o,ids))
        ends[r.no,0]=[t[1][0] for t in T]; ends[r.no,1]=[t[1][-1] for t in T][::-1]                        # 交差点から出ていく向きで見て、左、右の順
    for n in city.chizu()["交差点"]:
        E=[(k,i) for k,i in n["e"] if (k,i) in ends]
        if not E: continue
        def u(t): r=R_[t[0]]; a,b=r.at(0 if t[1]==0 else r.L),r.at(min(6,r.L) if t[1]==0 else max(0,r.L-6)); return math.atan2(b[1]-a[1],b[0]-a[0])
        E.sort(key=u); m=len(E)
        for i,t in enumerate(E):
            a=ends[t]; r=R_[t[0]]
            if len(a)>1: A.e(a[0],a[1],"横断",300 if r.w>=8 else 200)
            if m>1: b=ends[E[(i+1)%m]]; A.e(a[0],b[-1],"角",120)                                            # となりの道の、こちらがわの端へ
    chikado(A)
    if tobira:
        import multiprocessing as mp; global _near; _near=mado(A); L=[l for l in city.chizu()["敷地"] if l["use"] in TATE and "r" in l and (not R or math.dist(l["r"][:2],R[:2])<R[2])]
        with mp.get_context("fork").Pool(4) as p:
            for l,(C,b) in zip(L,p.map(tobi,L,60)): b and tsunagu(A,l,C,b)
    for q,k,w,r,o,up in A.sen:
        q.sort(); [A.e(a,b,k,w*100) for (_,a),(_,b) in zip(q,q[1:])]
    return A
def mado(A):
    """場所から、いちばん近い道の線をさがす"""
    G={}
    for i,(q,k,w,r,o,up) in enumerate(A.sen):
        if k in("高架の道",): continue
        for z in range(int(r.L/8)+2): x,y=r.at(min(r.L,z*8),o); G.setdefault((int(x//20),int(y//20)),set()).add(i)
    def f(x,y,e=None):
        a,b=int(x//20),int(y//20); C={i for u in(-1,0,1) for v in(-1,0,1) for i in G.get((a+u,b+v),())}; B=None
        for i in C:
            q,k,w,r,o,up=A.sen[i]; t,_,_=r.near(x,y); t=max(0,min(r.L,t)); p=r.at(t,o); d=math.dist(p,(x,y))-(3 if r.no==e else 0)
            if B is None or d<B[0]: B=(d,i,t)
        return B
    return f
def tobi(l):
    """門（敷地の道ぎわ）→ 玄関。家は石段の下、上、扉の前。ほかの建物は、敷地の表のまん中まで（入口の細かい場所は、それぞれの shell の J にある）"""
    P=kit.Put(None,*l["r"][:3],0); w,d=l["r"][3:]; f=saka.foot(l) if l["use"]=="家" else None; C=[]
    if f:
        import hyou; D=hyou.ie(l); gx,y1=D["gx"],D["R"][0][3]; m=sum(f["g"])/2; C=[(m,f["yf"]+.15,l["z"]-f["h"],"門まで")]
        if f.get("mono"): C.append((m,f["yf"]-f["dep"]-.1 if f["h"]>0 else f["yf"]-f["dep"]-.1,l["z"],"階段"))
        if abs(m-gx)>.4: C.append((m,max(y1+1.5,min(C[-1][1],y1+1.6)),l["z"],"玄関まで")); C.append((gx,y1+1.3,l["z"],"玄関まで"))
        C.append((gx,y1+.45,l["z"]+.3,"玄関まで")); C.append((gx,y1,l["z"]+.45,"扉"))
    else: C=[(0,d/2+.1,l["z"],"門まで")]
    C=[(*P.p(u,v,0)[:2],z,k) for u,v,z,k in C]; b=_near(*C[0][:2],l.get("e")); return C,b if b and b[0]<25 else None
def tsunagu(A,l,C,b):
    q,k,w_,r,o,up=A.sen[b[1]]; t=b[2]; j=min(q,key=lambda c:abs(c[0]-t))
    if abs(j[0]-t)<.6: a=j[1]
    else: a=A.v(*r.at(t,o),r.top(t,o)+up); q.append((t,a)); q.sort()
    for x,y,z,k in C: c=A.v(x,y,z); A.e(a,c,k,90); a=c
    A.D[l["s"]]=a
def chikado(A):
    """駅の西の地下道。南の入口、階段、通路、階段、北の入口"""
    import chikado as K; T=[]; f=mado(A)
    for l in city.chizu()["敷地"]:
        if l["use"]!="地下道": continue
        P=K.put(None,l); out,_,H,y=K.steps(l); mid=[(a,b,z) for a,b,z in out if a-b>1][0]; z0=K.floor(); a=A.v(*P.p(0,K.TOP+.8,0)[:2],l["z"]); b=f(*A.V[a][:2])
        if not b: return
        q,k,w,r,o,up=A.sen[b[1]]; m=min(q,key=lambda c:abs(c[0]-b[2]))[1] if min(abs(c[0]-b[2]) for c in q)<.6 else A.v(*r.at(b[2],o),r.top(b[2],o)+up)
        if (b[2],m) not in q and m==len(A.V)-1: q.append((b[2],m)); q.sort()
        A.e(m,a,"門まで",200); L=[(K.TOP,H),(mid[0],mid[2]),(mid[1],mid[2]),(y,0)]
        for u,z in L: c=A.v(*P.p(0,u,0)[:2],z0+z); A.e(a,c,"階段" if u<K.TOP else "門まで",240); a=c
        T.append(a)
    if len(T)==2: A.e(*T,"地下道",240)
def naka(l):
    """家の中の網。部屋のまん中と戸の口を点にする。点0が玄関の扉。(点, 線)。座標は敷地の座標で、z は敷地の地面から"""
    import hyou; D=hyou.ie(l); N=hyou._n(D); V=[(D["gx"],D["R"][0][3],.45)]; E=[]; at={}
    for r in N["部屋"]:
        if r["階段の下"] and r["名"]!="便所": continue
        a,b,c,d=max(r["四角"],key=lambda q:(q[1]-q[0])*(q[3]-q[2])); V.append(((a+b)/2,(c+d)/2,N["床"][r["階"]])); at.setdefault(r["階"],[]).append((r,len(V)-1))
    def heya(f,x,y): return min(at.get(f,[]),key=lambda t:min(max(q[0]-x,0,x-q[1])+max(q[2]-y,0,y-q[3]) for q in t[0]["四角"]),default=(None,0))[1]
    E.append((0,heya(0,V[0][0],V[0][1]-.5),S["扉"]))
    for t in N["戸"]:
        if t["種類"]=="階段口": continue
        m=sum(t["u"])/2; p=(lambda s:(t["at"]+s,m)) if t["向き"]=="y" else (lambda s:(m,t["at"]+s)); V.append((*p(0),N["床"][t["階"]])); k=len(V)-1
        E+=[(heya(t["階"],*p(-.3)),k,S["部屋"]),(k,heya(t["階"],*p(.3)),S["部屋"])]
    if N["階段"]: a,b=N["階段"]["上がり口"],N["階段"]["下り口"]; V+=[(*a,N["床"][0]),(*b,N["床"][1])]; n=len(V); c=[sum(N["階段"]["四角"][:2])/2,sum(N["階段"]["四角"][2:])/2]; g=lambda p:(p[0]+(p[0]-c[0])*.4,p[1]+(p[1]-c[1])*.4); E+=[(heya(0,*g(a)),n-2,S["部屋"]),(n-2,n-1,S["階段"]),(n-1,heya(1,*g(b)),S["部屋"])]
    return V,E
def tsunagari(n,E):
    p=list(range(n))
    def f(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    for a,b,*_ in E: p[f(a)]=f(b)
    import collections; return collections.Counter(f(i) for i in range(n)),f
def main(a):
    R=tuple(map(float,a[1].split(","))) if len(a)>1 else None; A=tsukuru(True,R); b=json.dumps({"版":1,"種類":SHU,"点":A.V,"線":A.E,"扉":A.D},ensure_ascii=False,separators=(",",":")).encode(); open(a[0],"wb").write(gzip.compress(b,9,mtime=0)); C,f=tsunagari(len(A.V),A.E); g=C.most_common(3)
    print("点",len(A.V),"線",len(A.E),"扉",len(A.D),"いちばん大きなつながり",round(100*g[0][1]/len(A.V),2),"%",g[1:],round(os.path.getsize(a[0])/1e3),"KB")
if __name__=="__main__": main(sys.argv[1:])
