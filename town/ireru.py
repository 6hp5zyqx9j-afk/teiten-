"""中に入れる建物を、街から取り出す（散歩アプリ用）。どの建物も、外の形は街とまったく同じ。壁に扉と窓の穴を空け、扉の板と硝子を別にする
   使い方: import ireru; for h in ireru.near(lambda x,y: 歩く所までの距離, 8): …
   h["J"]     間取りを作るための数。id,kind（家／店）,shop,W,D,floors,ceil,open,matrix（中の座標 → 街）,s（敷地の番号。街を建てるときの omit に入れる）,year
   h["家"] h["扉"] h["硝子"]   面 [(材質, [(x,y,z)…], 足もとの標高)]。街の座標
   置いた物（自転車、植木鉢、木など）は share.put がいつもどおり街の物として並べる"""
import math,random
import city,kit,ie,omote,biru,saka
from city import R
TH=.12                                                                      # 外の壁の厚み
class Rec(kit.Put):
    """面を、敷地の座標のまま覚えておく"""
    def __init__(s,*a):
        kit.Put.__init__(s,*a); s.F=[]; s.M=type("m",(),{"L":3})()
        s.M.quad=lambda m,P,base=None: s.F.append((m,[((x-s.x)*s.c+(y-s.y)*s.s,(y-s.y)*s.c-(x-s.x)*s.s,z-s.z) for x,y,z in P]))      # 別の向きで置いた物も、敷地の座標に直す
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
    J=dict(id=f"{kind}_{round(X)}_{round(Y)}",kind=kind,W=round(wi,3),D=round(di,3),floors=[round(f,3) for f in floors],ceil=ceil if isinstance(ceil,list) else [ceil]*len(floors),open=O,matrix=[[-c,s,0,ox],[-s,-c,0,oy],[0,0,1,oz],[0,0,0,1]],year=l.get("y"),state=l.get("st"),s=l["s"],here=[[P.c,-P.s,0,X],[P.s,P.c,0,Y],[0,0,1,l["z"]],[0,0,0,1]],lot=dict(z=l["z"],p=l["p"],r=l["r"]),hinge=dict(door_u=[d["u0"],d["u1"]]))
    if shop: J["shop"]=shop
    return J
PL=dict(F=3,B=2,L=0,R=1)
def house(l):
    """ふつうの家。間取り（madori.py）から、壁の穴、扉、窓を出す。J["間取り"] に、部屋、中の壁と戸、階段がある"""
    X,Y,a,w,d=l["r"]; P=Rec(None,X,Y,a,l["z"]); P.era=l.get("y",1990); P.d=d; P.open=1; P.l=l; P.g=l.get("g"); P.saka=saka.foot(l); kit.house(P,min(w,17),d,kit.tane(l),3); D=P.D; R1=D["R"][0]
    H=[[o["f"],o["face"],o["u0"],o["u1"],o["z0"],o["z1"],"door" if o["k"] in("玄関","勝手口") else "window",D["R"][o["f"]][PL[o["face"]]],o["k"],o["room"]] for o in D["mado"]]; F=P.F; keep,leaf,glass=split_(F,H); P.F=[]
    for m,R,u,v in P.kabe:
        for sd in "FBLR": at=R[PL[sd]]; holed(P,m,sd,at,*(R[:2] if sd in "FB" else R[2:]),u,v,[o for o in H if o[1]==sd and abs(o[7]-at)<.01])
    for h in H:
        if h[8]=="玄関": P.box("段石",h[2]-.06,h[3]+.06,R1[3]-TH,R1[3]+.055,.0,h[4]-.002)                # 敷居の下と、外の段までのすき間をふさぐ石
        R=[*D["R"][h[0]]]; reveal(P,[h],*R)
    J=record(P,l,"家",*R1,[YUKA+2.85*f for f in range(D["n"])],[h[:7] for h in H]); [o.update(name=h[8],room=h[9]) for o,h in zip(J["open"],H)]; J["間取り"]=naka(D); D["hh"]>.5 and J["hinge"].update(how="引き違い",leaves=(lambda t,c:[[t[0],c],[c,t[1]]])([round(R1[1]-TH-D["gx"]-D["hh"],3),round(R1[1]-TH-D["gx"]+D["hh"],3)],round(R1[1]-TH-D["gx"],3))[::-1]); return pack(P,l,J,keep+P.F,leaf,glass)
YUKA=.45
def naka(D):
    """中を作るための数。敷地の座標（m、J["here"] で街へ）。z は敷地の地面から"""
    import madori; q=lambda R:[round(v,3) for v in R]
    return dict(階=D["n"],床=[YUKA+2.85*f for f in range(D["n"])],天井=madori.TEN,外=[q(R) for R in D["R"]],部屋=[dict(階=x["f"],名=x["n"],四角=[q(k) for k in madori.kakera(x)],階段の下=bool(x.get("under"))) for x in D["rooms"]],
        壁=[dict(階=f,向き="xy"[1-ax],at=round(at,3),u=[round(u,3),round(v,3)]) for f,ax,at,u,v in D["walls"]],戸=[dict(階=o["f"],向き="xy"[1-o["ax"]],at=round(o["at"],3),u=[round(o["u0"],3),round(o["u1"],3)],種類=o["k"],間=[o["a"],o["b"]]) for o in D["doors"]],
        階段=D["stair"] and dict(四角=q(D["stair"]["r"]),上がり口=q(D["stair"]["up"]),下り口=q(D["stair"]["dn"])),南=D["S"])
def split_(F,H):
    """split と同じ。壁の場所が面ごとにちがう家の分（H の8つ目が、壁の場所）"""
    keep=[];leaf=[];glass=[]
    for m,q in F:
        A=[span(q,i) for i in range(3)]; vert=min(A[0][1]-A[0][0],A[1][1]-A[1][0])<.02; h=None
        for o in H:
            i=0 if o[1] in "FB" else 1; k=1-i
            if abs((A[k][0]+A[k][1])/2-o[7])<.16 and A[i][0]>o[2]-.09 and A[i][1]<o[3]+.09 and A[2][0]>o[4]-.09 and A[2][1]<o[5]+.09: h=o; break
        if h:
            big=(A[i][1]-A[i][0])>=(h[3]-h[2])*.98 and (A[2][1]-A[2][0])>=(h[5]-h[4])*.98 and vert
            if h[6]=="door":
                if m=="サッシ" and big: continue
                (leaf if A[i][0]>h[2]-.01 and A[i][1]<h[3]+.01 and A[2][0]>=h[4]-.01 and A[2][1]<=h[5]+.01 else keep).append((m,q)); continue
            if m=="サッシ" and big or m.startswith("カーテン"): continue
            if m in("窓","すりガラス","硝子"): glass.append((m,q)); continue
        keep.append((m,q))
    return keep,leaf,glass
def pack(P,l,J,keep,leaf,glass):
    T=lambda F:[(m,[kit.Put.p(P,*p) for p in q],l["z"]) for m,q in F]; return dict(J=J,家=T(keep),扉=T(leaf),硝子=T(glass))
def rooms(l):
    """アパートの1棟。部屋ごとの間取りのもとを J["部屋"] に入れて返す。玄関は裏の外廊下、窓は表。2階へは横の外階段（J["階段"] がある棟だけ）"""
    import shisetsu
    X,Y,a,w,d=l["r"]; fl=l.get("fl",2)
    if l["use"]!="アパート" or w<4.6 or d<6: return None
    B=kit.Put(None,X,Y,a,l["z"]); cx,cy=B.p(0,max(0,(d-16)/2),0)[:2]; d=min(d,16); P=Rec(None,cx,cy,a,l["z"]); P.era=l.get("y",1990); P.d=d; P.apt=1; got={}; f0,k0,s0=biru.front,biru.corridor,biru.kaidan
    def fr(P,x0,x1,y,wl,H,nb,floors,shop,bal): got.update(x0=x0,x1=x1,y1=y,wl=wl,H=H,nb=nb); return f0(P,x0,x1,y,wl,H,nb,floors,shop,bal)
    def co(P,x0,x1,y0,*k): got["y0"]=y0; return k0(P,x0,x1,y0,*k)
    def ka(P,*k): got["st"]=k[5]; return s0(P,*k)
    biru.front,biru.corridor,biru.kaidan=fr,co,ka
    try: kit.block(P,min(w,30),d,R(l["s"]),3,fl)
    finally: biru.front,biru.corridor,biru.kaidan=f0,k0,s0
    x0,x1,y0,y1,wl,H,nb=(got[i] for i in("x0","x1","y0","y1","wl","H","nb")); s=(x1-x0)/nb; keep=[];leaf={};gl=[]; n=lambda v,u:abs(v-u)<1e-6; O=[]
    for f in range(fl):
        for i in range(nb): u=x0+s*i; z=.2+3.05*f; O.append((f,i,"B",u+.4,u+1.25,z+.02,z+2.05,"door")); (O.append((f,i,"B",u+1.6,min(u+s-.45,u+2.6),z+1.1,z+1.85,"window")) if s>2.7 else 0); O.append((f,i,"F",u+.5,u+s-.7,z+.13,z+2.1,"window"))
    for m,q in P.F:
        A=[span(q,k) for k in range(3)]
        if m==wl and n(A[1][0],y0) and n(A[1][1],y0) and n(A[0][0],x0) and n(A[0][1],x1) and n(A[2][0],0) and n(A[2][1],H): continue                        # 裏の壁
        if m.startswith("カーテン"): continue
        if A[1][1]-A[1][0]<.05 and A[0][1]-A[0][0]>.2 and y0-.05<A[1][0]<y0+.001:
            h=next((o for o in O if o[2]=="B" and A[0][0]>o[3]-.07 and A[0][1]<o[4]+.07 and A[2][0]>o[5]-.07 and A[2][1]<o[6]+.07),None)
            if h and h[7]=="door": leaf.setdefault(h[:2],[]).append((m,q)); continue
            if h: (gl.append((m,q)) if m=="すりガラス" else keep.append((m,q)) if m!="サッシ" or A[0][1]-A[0][0]<.9 else 0); continue
        if m=="窓" and A[1][1]>y1-.25: gl.append((m,q)); continue
        keep.append((m,q))
    P.F=[]; HB=[(o[0],o[2],*o[3:]) for o in O if o[2]=="B"]; holed(P,wl,"B",y0,x0,x1,0,H,HB); reveal(P,HB,x0,x1,y0,y1,wl); U=[]
    for f in range(fl):
        for i in range(nb):
            u=x0+s*i; T=.18; W,D=s-.16,y1-y0-T-.12; ox,oy,oz=kit.Put.p(P,u+.08,y0+.12,.2+3.05*f); c,q=P.c,P.s
            op=[dict(f=0,side="F" if o[2]=="B" else "B",u0=round(o[3]-u-.08,3),u1=round(o[4]-u-.08,3),z0=round(o[5]-.2-3.05*f,3),z1=round(o[6]-.2-3.05*f,3),kind=o[7]) for o in O if o[:2]==(f,i)]
            U.append(dict(id=f"部屋_{round(X)}_{round(Y)}_{f+1}0{i+1}",kind="部屋",no=f"{f+1}0{i+1}",W=round(W,3),D=round(D,3),floors=[.10],ceil=[2.4],open=op,matrix=[[c,-q,0,ox],[q,c,0,oy],[0,0,1,oz],[0,0,0,1]],year=l.get("y"),s=l["s"],floor=f,hinge=dict(door_u=[.32,1.17])))
    J=dict(id=f"アパート_{round(X)}_{round(Y)}",kind="アパート",s=l["s"],部屋=U,階段=got.get("st",0),floors=[.2+3.05*f for f in range(fl)],corridor=[y0-1.2,y0],x=[x0,x1],y=[y0,y1],here=[[P.c,-P.s,0,cx],[P.s,P.c,0,cy],[0,0,1,l["z"]],[0,0,0,1]])
    h=pack(P,l,J,P.F+keep,[],gl); h["扉"]=[pack(P,l,None,[],leaf.get((u["floor"],int(u["no"][1:])-1),[]),[])["扉"] for u in U]; return h
def shell(l):
    """敷地1つ。入れる形にできなければ None"""
    import tenpo
    if "r" not in l or l.get("st")=="空き家": return None
    if tenpo.is_(l): return tenpo.shell(l)
    h=house(l) if l["use"]=="家" and min(l["r"][3:])>=4.5 else None; J=h and h["J"]
    return h if h and min(J["W"],J["D"])>=3.25 and max(J["W"],J["D"])>=(5.7 if len(J["floors"])>1 else 4.4) else None                # 細すぎる家は、部屋がおさまらない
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
