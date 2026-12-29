"""中に入れる建物を、街から取り出す（散歩アプリ用）。どの建物も、外の形は街とまったく同じ。壁に扉と窓の穴を空け、扉の板と硝子を別にする
   使い方: import ireru; for h in ireru.near(lambda x,y: 歩く所までの距離, 8): …
   h["J"]     間取りを作るための数。id,kind（家／店）,shop,W,D,floors,ceil,open,matrix（中の座標 → 街）,s（敷地の番号。街を建てるときの omit に入れる）,year
   h["家"] h["扉"] h["硝子"]   面 [(材質, [(x,y,z)…], 足もとの標高)]。街の座標
   置いた物（自転車、植木鉢、木など）は share.put がいつもどおり街の物として並べる"""
import math,random
import city,kit,ie,omote
from city import R
TH=.12                                                                      # 外の壁の厚み
class Rec(kit.Put):
    """面を、敷地の座標のまま覚えておく"""
    def __init__(s,*a): kit.Put.__init__(s,*a); s.F=[]; s.M=type("m",(),{"L":3})()
    def poly(s,m,P): s.F.append((m,[tuple(q) for q in P]))
def span(P,i): return min(q[i] for q in P),max(q[i] for q in P)
def openings(F,x0,x1,y0,y1,z0,fh,doors=("玄関戸",),glass=("窓","すりガラス")):
    """硝子と扉の面から、壁の穴を見つける: [階, 面 F/B/L/R, a0,a1, z0,z1, 種類]。a は敷地の座標"""
    out=[]
    for m,P in F:
        if m not in glass+doors or len(P)!=4: continue
        X,Y,Z=(span(P,i) for i in range(3))
        if Z[1]-Z[0]<.4: continue
        if Y[1]-Y[0]<.02 and X[1]-X[0]>.6: sd="F" if abs(Y[0]-y1)<.12 else "B" if abs(Y[0]-y0)<.12 else None; a=X
        elif X[1]-X[0]<.02 and Y[1]-Y[0]>.4: sd="R" if abs(X[0]-x1)<.12 else "L" if abs(X[0]-x0)<.12 else None; a=Y
        else: continue
        if not sd: continue
        k=[max(0,int((Z[0]-z0+.05)/fh)),sd,a[0],a[1],Z[0],Z[1],"door" if m in doors else "window"]
        if not any(o[1]==sd and min(o[3],k[3])-max(o[2],k[2])>.1 and min(o[5],k[5])-max(o[4],k[4])>.1 for o in out): out.append(k)
    return out
def holed(P,m,sd,at,a,b,z0,z1,H,out=1):
    """穴のある壁の面"""
    U=sorted({a,b,*(v for h in H for v in h[2:4] if a<v<b)}); V=sorted({z0,z1,*(v for h in H for v in h[4:6] if z0<v<z1)}); f=(lambda u,z:(u,at,z)) if sd in "FB" else (lambda u,z:(at,u,z)); flip=(sd in "FL")^(out<0)
    for u,v in zip(U,U[1:]):
        for s,t in zip(V,V[1:]):
            if any(h[2]<=(u+v)/2<=h[3] and h[4]<=(s+t)/2<=h[5] for h in H): continue
            q=[f(u,s),f(v,s),f(v,t),f(u,t)]; P.poly(m,q[::-1] if flip else q)
def reveal(P,H,x0,x1,y0,y1,m="木"):
    """穴のまわりの、壁の厚み"""
    for o in H:
        sd,u,v,z,t=o[1:6]; at=dict(F=y1,B=y0,L=x0,R=x1)[sd]; e=at+(-1 if sd in "FR" else 1)*TH; g=(lambda c,k,q:(c,k,q)) if sd in "FB" else (lambda c,k,q:(k,c,q))
        for A,D in(((u,z),(u,t)),((v,t),(v,z)),((u,t),(v,t)),((v,z),(u,z))): q=[g(A[0],at,A[1]),g(D[0],at,D[1]),g(D[0],e,D[1]),g(A[0],e,A[1])]; P.poly(m,q); P.poly(m,q[::-1])
def split(F,H,x0,x1,y0,y1):
    """窓と玄関の前後にある面を、外の形・扉の板・硝子に分ける"""
    keep=[];leaf=[];glass=[]
    for m,q in F:
        A=[span(q,i) for i in range(3)]; vert=min(A[0][1]-A[0][0],A[1][1]-A[1][0])<.02
        on=[h for h in H if (h[1] in "FB" and abs((A[1][0]+A[1][1])/2-(y1 if h[1]=="F" else y0))<.16 and A[0][0]>h[2]-.09 and A[0][1]<h[3]+.09 or h[1] in "LR" and abs((A[0][0]+A[0][1])/2-(x1 if h[1]=="R" else x0))<.16 and A[1][0]>h[2]-.09 and A[1][1]<h[3]+.09) and A[2][0]>h[4]-.09 and A[2][1]<h[5]+.09]
        if on:
            h=on[0]; i=0 if h[1] in "FB" else 1; big=(A[i][1]-A[i][0])>=(h[3]-h[2])*.98 and (A[2][1]-A[2][0])>=(h[5]-h[4])*.98 and vert
            if h[6]=="door":
                if m=="サッシ" and big: continue
                (leaf if A[0][0]>h[2]-.01 and A[0][1]<h[3]+.01 and A[2][0]>=h[4]-.01 and A[2][1]<=h[5]+.01 else keep).append((m,q)); continue
            if m=="サッシ" and big or m.startswith("カーテン"): continue                                               # 硝子の裏の板と、描いたカーテン
            if m in("窓","すりガラス","硝子"): glass.append((m,q)); continue
        keep.append((m,q))
    return keep,leaf,glass
def record(P,l,kind,x0,x1,y0,y1,floors,H,shop=None,ceil=2.45):
    """間取りを作るための数。原点は、玄関の側から見て左手前の、壁の内がわ"""
    wi,di=x1-x0-2*TH,y1-y0-2*TH; O=[]
    for f,sd,u,v,z,t,k in H:
        u0,u1=(x1-TH-v,x1-TH-u) if sd in "FB" else (y1-TH-v,y1-TH-u); O.append(dict(f=f,side={"F":"F","B":"B","L":"R","R":"L"}[sd],u0=round(u0,3),u1=round(u1,3),z0=round(z,3),z1=round(t,3),kind=k))
    c,s=P.c,P.s; ox,oy,oz=kit.Put.p(P,x1-TH,y1-TH,0); X,Y=l["r"][:2]; d=next(o for o in O if o["kind"]=="door" and o["f"]==0)
    J=dict(id=f"{kind}_{round(X)}_{round(Y)}",kind=kind,W=round(wi,3),D=round(di,3),floors=[round(f,3) for f in floors],ceil=ceil if isinstance(ceil,list) else [ceil]*len(floors),open=O,matrix=[[-c,s,0,ox],[-s,-c,0,oy],[0,0,1,oz],[0,0,0,1]],year=l.get("y"),state=l.get("st"),s=l["s"],lot=dict(z=l["z"],p=l["p"],r=l["r"]),hinge=dict(door_u=[d["u0"],d["u1"]]))
    if shop: J["shop"]=shop
    return J
def house(l):
    """ふつうの家"""
    X,Y,a,w,d=l["r"]; P=Rec(None,X,Y,a,l["z"]); P.era=l.get("y",1990); P.d=d; P.open=1; kit.house(P,min(w,17),d,R(l["s"]),3)
    W=[q for m,q in P.F if m=="基礎"][:4]; x0,x1=min(p[0] for q in W for p in q)+.03,max(p[0] for q in W for p in q)-.03; y0,y1=min(p[1] for q in W for p in q)+.03,max(p[1] for q in W for p in q)-.03
    wl,wq=next((m,q) for m,q in P.F if m.startswith(("壁_","板壁")) and abs(min(p[2] for p in q)-.45)<1e-6 and max(p[2] for p in q)>2.9); top=max(p[2] for p in wq); n=round((top-.45)/2.85); H=openings(P.F,x0,x1,y0,y1,.45,2.85); near=lambda v,u:abs(v-u)<1e-6; F=[]
    for m,q in P.F:
        A=[span(q,i) for i in range(3)]
        if m==wl and near(A[2][0],.45) and near(A[2][1],top) and min(A[0][1]-A[0][0],A[1][1]-A[1][0])<.02: continue     # もとの壁
        if near(*A[2]) and (A[0][1]-A[0][0])*(A[1][1]-A[1][0])>.5*(x1-x0)*(y1-y0) and top-.1>A[2][0]>.3: continue         # 家いっぱいの水平の面
        F.append((m,q))
    keep,leaf,glass=split(F,H,x0,x1,y0,y1); P.F=[]
    for sd,at,lo,hi in(("F",y1,x0,x1),("B",y0,x0,x1),("L",x0,y0,y1),("R",x1,y0,y1)): holed(P,wl,sd,at,lo,hi,.45,top,[o for o in H if o[1]==sd])
    reveal(P,H,x0,x1,y0,y1); return pack(P,l,record(P,l,"家",x0,x1,y0,y1,[.45+2.85*f for f in range(n)],H),keep+P.F,leaf,glass)
def pack(P,l,J,keep,leaf,glass):
    T=lambda F:[(m,[kit.Put.p(P,*p) for p in q],l["z"]) for m,q in F]; return dict(J=J,家=T(keep),扉=T(leaf),硝子=T(glass))
def shell(l):
    """敷地1つ。入れる形にできなければ None"""
    import tenpo
    if "r" not in l or l.get("st")=="空き家": return None
    if tenpo.is_(l): return tenpo.shell(l)
    h=house(l) if l["use"]=="家" and min(l["r"][3:])>=4.5 else None; J=h and h["J"]
    return h if h and min(J["W"],J["D"])>=4.1 and max(J["W"],J["D"])>=(5.9 if len(J["floors"])>1 else 4.6) else None                # 細すぎる家は、部屋がおさまらない
def near(dist,reach=8):
    """dist(x,y) が reach 以内の、入れる建物ぜんぶ"""
    for l in city.chizu()["敷地"]:
        if "r" in l and dist(*l["r"][:2])<reach+max(l["r"][3:])/2:
            h=shell(l)
            if h: yield h
def into(M,F):
    """面を kit.Mesh に足す"""
    for m,q,b in F: M.quad(m,list(q),b)
    return M
