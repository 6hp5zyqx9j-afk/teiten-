"""敷地の足もと。塀や家の壁ぎわ、敷地のふち、塀の外の細い帯に、草、苔のような低い草、リュウノヒゲ、小石を置く。
   人の通る所（門から玄関、車）と、打ったコンクリートのまん中には生えない。手入れの良い家と、しない家がある"""
import math,random,kit,kusa,niwaki,doboku,share,roji
G=.12                                                                         # 場所を調べる升目の大きさ
def fusagi(M,n0,z,x0,y0,nx,ny):
    """建てた面から、ふさがっている升を作る。高さ6cm〜50cmに何かある所"""
    B=bytearray(nx*ny)
    def mark(a,b,c,d):
        for j in range(max(0,int((c-y0)/G)),min(ny-1,int((d-y0)/G))+1):
            i0,i1=max(0,int((a-x0)/G)),min(nx-1,int((b-x0)/G))
            if i1>=i0: B[j*nx+i0:j*nx+i1+1]=b"\x01"*(i1-i0+1)
    for m,F in M.f.items():
        V=M.v[m]
        for f in F[n0.get(m,0):]:
            P=[V[i] for i in f]; zs=[p[2]-z for p in P]
            if min(zs)>.5 or max(zs)<.06: continue
            a,b,c,d=min(p[0] for p in P),max(p[0] for p in P),min(p[1] for p in P),max(p[1] for p in P)
            if b-a<G*2 or d-c<G*2 or max(zs)-min(zs)<.02: mark(a,b,c,d) if (b-a)*(d-c)<30 else None; continue
            for p,q in zip(P,P[1:]+P[:1]):                                    # ななめの壁は、下の辺に沿って
                n=int(math.dist(p[:2],q[:2])/G)+1
                for k in range(n+1): u=p[0]+(q[0]-p[0])*k/n; v=p[1]+(q[1]-p[1])*k/n; mark(u,u,v,v)
    return B
def oku(M,P,l,m,n0):
    Q=l["p"]; r=random.Random("足もと"+l["s"]); z=l["z"]; xs=[p[0] for p in Q]; ys=[p[1] for p in Q]; x0,y0=min(xs),min(ys); nx,ny=int((max(xs)-x0)/G)+1,int((max(ys)-y0)/G)+1
    if nx*ny>120000 or len(Q)<3: return
    B=fusagi(M,n0,z,x0,y0,nx,ny); ok=lambda x,y: 0<=(i:=int((x-x0)/G))<nx and 0<=(j:=int((y-y0)/G))<ny and not B[j*nx+i]
    def tikai(x,y,R):                                                         # R 以内に、壁か塀があるか
        i,j,k=int((x-x0)/G),int((y-y0)/G),int(R/G)+1; return any(1 in B[max(0,(j+b)*nx+max(0,i-k)):max(0,(j+b)*nx+min(nx,i+k+1))] for b in range(-k,k+1) if 0<=j+b<ny)
    T=1.5 if l.get("st")=="空き家" else r.choice((.2,.3,.5)) if l["use"] in("店","ビル","商店","診療所") else r.choice((.25,.5,.8,1.,1.2))*(.6 if l.get("y",1990)>2005 else 1.); ne={"土":1.,"地面":.8,"砕石":.7,"土間":.45,"道_古い":.4}.get(m,.6); ryu=r.random()<.28; gx=getattr(P,"gx",None); d2=l["r"][4]/2
    F=(getattr(P,"saka",None) or {}); ana=[(u-.15,v+.15,w-.15) for u,v,w in F.get("ana",())]; car=F.get("car"); ana+=[(car["x"][0]-.1,car["x"][1]+.1,car["y"]-car["dep"])] if car else []
    def michi(x,y):                                                           # 門から玄関と、車の所
        a,b=(x-P.x)*P.c+(y-P.y)*P.s,(y-P.y)*P.c-(x-P.x)*P.s
        return (gx is not None and abs(a-gx)<.75 and b>0) or any(u<a<v and b>w for u,v,w in ana)
    W=kit.Put(M,0,0,0,z-.012); o=1 if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(Q,Q[1:]+Q[:1]))>0 else -1
    for a,b in zip(Q,Q[1:]+Q[:1]):                                            # ふち
        n=math.dist(a,b)
        if n<.5: continue
        ux,uy=(b[0]-a[0])/n,(b[1]-a[1])/n; t=r.uniform(.1,.4); mura=r.random()*9
        while t<n-.1:
            k=r.uniform(.14,.30); x,y=a[0]+ux*t-uy*k*o,a[1]+uy*t+ux*k*o; t+=.15 if ryu else r.uniform(.22,.6)
            if not ok(x,y) or michi(x,y): continue
            obi=tikai(x-uy*.3*o,y+ux*.3*o,.18)                                # 塀の外の、細い帯
            if obi and ryu: kusa.put(W,"細い草",x,y,r,0,r.uniform(.42,.62)); continue
            if r.random()<ne*T*(1.1 if obi else .85)*(.35+.65*(math.sin(t*.9+mura)>-.2)): kusa.tuft(W,x,y,r,r.choice((.5,.5,.8,1.)))
    if l["use"]=="家" and T<1.5:                                              # 塀の無いふちの、低い植え込み。つつじ、小さい玉の木、鉢
        ki_=r.random()
        for a,b in zip(Q,Q[1:]+Q[:1]):
            n=math.dist(a,b)
            if n<2.4 or r.random()>.62: continue
            ux,uy=(b[0]-a[0])/n,(b[1]-a[1])/n; t=r.uniform(.5,.9); e=min(n-.4,t+r.uniform(2.5,9)); size=r.uniform(.55,.95); ma=r.uniform(.62,1.25)
            while t<e:
                x,y=a[0]+ux*t-uy*.46*o,a[1]+uy*t+ux*.46*o; t+=ma*r.uniform(.8,1.2)
                if not ok(x,y) or tikai(x,y,.30) or michi(x,y) or not doboku.inside(Q,x,y): continue
                if m in("土間","道_古い"):                                     # 打った面には植えられないので、鉢とプランター
                    k=f"路地のプランター{r.randrange(6)}" if ki_<.5 else f"路地の鉢{r.randrange(6)}"; share.put(W,k,roji.MONO[k][0],x,y,0,math.atan2(uy,ux)+r.gauss(0,.05)); t+=.15 if ki_<.5 else .45; continue
                if ki_<.55: niwaki.put(W,"サツキ",x,y,r,size*r.uniform(.8,1.15))
                elif ki_<.72: kusa.put(W,"低い木",x,y,r,0,size*r.uniform(.5,.8))
                else: [kusa.put(W,"敷き草" if r.random()<.5 else "茎の草",x+r.gauss(0,.12),y+r.gauss(0,.12),r,0,r.uniform(.5,.8)) for _ in range(3)]
    for _ in range(int((nx*ny*G*G)*1.5*ne*T)):                                # 壁ぎわと、まん中
        x,y=r.uniform(x0,x0+nx*G),r.uniform(y0,y0+ny*G)
        if not ok(x,y) or not doboku.inside(Q,x,y) or michi(x,y): continue
        q=r.random()
        if tikai(x,y,.14): q<.75 and kusa.tuft(W,x,y,r,r.choice((.5,.5,.8,1.)))
        elif m in("土","地面") and q<.22*T: kusa.tuft(W,x,y,r,.5 if q<.12 else .8)
        elif m=="砕石" and q<.10*T: kusa.tuft(W,x,y,r,.5)
