"""家の間取り。部屋を先に決め、窓、玄関、2階の大きさ、屋根のかかり方がそこから出る。外（kit.house）も中（散歩アプリ）も、ここの1つの答えを使う。
   ものさしは尺貫の 1間の半分（91cm）。水回りと階段は北に寄せ、居間は南。1階と2階の壁は、なるべくそろえる
   引く時は (p,q) の図: p は南の壁にそう向き、q は北の壁から南へ。最後に、家の座標（x 左右、y 奥から道の側、m）へ移す
   make(...) の答え: n 階の数, S 南の面, R=[1階の四角, 2階の四角], rooms=[dict(f,n,r,ana)], walls=[(f,x0,y0,x1,y1)], doors=[dict(f,at,u0,u1,ax,k,a,b)], stair, mado=[dict(f,face,u0,u1,z0,z1,k,room)], gx 玄関のまん中, bal ベランダ, geya 下の屋根
   四角はどれも (x0,x1,y0,y1)。原点は家のまん中でなく、敷地の座標。壁の厚みは外 .15、中 .10"""
import math,random,kit
from city import R as RND
G=.91; OUT=.075; KAI=2.85; YUKA=.45; TEN=2.42                               # 1ます、外壁の厚みの半分、階の高さ、1階の床、天井の高さ
def minami(c,s):
    """敷地の座標で、南に近い面と、2番目に近い横の面。c,s は敷地の向き"""
    F=max((("F",c),("B",-c),("R",s),("L",-s)),key=lambda t:t[1])[0]; return F,("R" if s>=0 else "L") if F in "FB" else ("F" if c>=0 else "B")
class Zu:
    """(p,q) の図"""
    def __init__(s): s.rooms=[]; s.doors=[]; s.stair=None; s.gk=None
    def add(s,f,n,p0,p1,q0,q1,**k):
        if p1-p0>.3 and q1-q0>.3: s.rooms.append(dict(f=f,n=n,r=[p0,p1,q0,q1],ana=[],**k)); return s.rooms[-1]
def wake(a,k,lo=3.,ref=()):
    """幅 a を k つに分ける所。下の階の壁 ref に近ければ、そこに合わせる"""
    C=[]
    for i in range(1,k):
        t=round(a*i/k*2)/2; n=[v for v in ref if abs(v-t)<=1 and v-(C[-1] if C else 0)>=lo and a-v>=lo*(k-i)]; C.append(min(n,key=lambda v:abs(v-t)) if n else t)
    return C
def ichi(z,a,b,era,gk,n,r,ikidai):
    """1階。gk は玄関の場所: 北（N、北の列の中。戸は北の面）、端（E、北の列の p=0 の端。戸は端の面）、南（S、南の列の端。戸は南の面）"""
    roka=b>=6; qs=3 if roka else 2; ds=b-qs; engawa=era<1978 and ds>=4 and r.random()<.75; g=2.; st=2. if n>1 else 0; old=era<1980; p=0.
    if gk!="S":
        if gk=="N" and st and a>=8 and r.random()<.4: z.stair=[0,st,0,2]; p=st; z.gk=(p,p+g); z.add(0,"玄関",p,p+g,0,2); p+=g
        else: z.gk=(0,g); z.add(0,"玄関",0,g,0,2); p=g; z.stair=[p,p+st,0,2] if st else None; p+=st
    else: z.stair=[0,st,0,2] if st else None; p=st
    rem=a-p; seki=0
    if not roka: under=bool(st); wc=0 if under else 1
    else: under=bool(st) and rem<4.9; wc=0 if under else 1
    if under: z.add(0,"便所",z.stair[0]+1,z.stair[1],0,2,under=1)
    if wc: z.add(0,"便所",p,p+1,0,2); p+=1; rem-=1
    if rem>=3:                                                              # 洗面と風呂を横に並べる
        w=2. if rem>=4 else rem/2; l_=rem-w-min(2.,rem-w)
        if l_>=1 and not(l_>=2.5 and gk=="S"): z.add(0,"物入れ" if l_<2 else "納戸",p,p+l_,0,2); p+=l_; rem-=l_                  # あまりは、廊下から入る物入れに
        z.add(0,"洗面",p,p+w,0,2); e=p+w; bw=min(2.,rem-w); left=rem-w-bw
        if 0<left<1: bw+=left; left=0
        if left>=2.5 and gk=="S": z.add(0,"風呂",e,e+bw,0,2); z.add(0,"台所",e+bw,a,0,3 if roka else 2); seki=e+bw
        else: z.add(0,"風呂",e,e+bw,0,2)
        re=e
    elif rem>=1.5 and roka: z.add(0,"風呂",p,a,0,1.5); z.add(0,"洗面",p,a,1.5,3); re=p; e=p
    elif rem>=2.5: z.add(0,"洗面",p,p+1,0,2); z.add(0,"風呂",p+1,a,0,2); re=p+1
    elif rem>=1: z.add(0,"風呂",p,a,0,2); re=p
    else: re=a
    if roka:
        q1=3
        if seki: z.add(0,"廊下",0,seki,2,3); osi=None                          # 台所が北の角にある家は、廊下を台所と居間の口までのばす（和室を通らせない）
        elif rem>=3 and a-re>=1: z.add(0,"廊下",0,re,2,3); osi=(re,seki or a)         # 廊下の先は、南の部屋の押し入れ
        elif rem>=1.5: z.add(0,"廊下",0,re,2,3); osi=None
        else: z.add(0,"廊下",0,a,2,3); osi=None
    else: osi=None
    s0=0.
    if gk=="S":
        t=min(2.,max(1.5,ds-1.)); z.gk=(0,2); z.add(0,"玄関",0,2,b-t,b); ds-t>.4 and z.add(0,"ホール",0,2,qs,b-t); s0=2.
    q1=b-1 if engawa else b; W=a-s0
    if engawa: z.add(0,"縁側",s0,a,q1,b)
    kit=not seki
    if W<6 or (not roka and gk=="S" and seki): L=[("居間台所" if kit else "居間",s0,a)]
    elif W<8.5: k=round((W*.5)*2)/2; L=[("和室" if old else "居間",s0,s0+k),("台所" if old else "食堂",s0+k,a)] if kit else [("和室",s0,s0+k),("居間",s0+k,a)]; L=[("居間台所",s0,a)] if era>=1996 and kit and W<8 else L
    else:
        d=3.; m=round((W-d)/2*2)/2 if W>=9 else 0
        if m>=3: L=[("和室",s0,s0+m),("居間",s0+m,a-d if kit else a)]+([("台所",a-d,a)] if kit else [])
        else: L=[("居間",s0,a-3.5),("台所" if old else "食堂",a-3.5,a)] if kit else [("和室",s0,s0+4),("居間",s0+4,a)]
    if ikidai and len(L)>1 and gk!="S": L=[(nn,a-v+s0,a-u+s0) for nn,u,v in L][::-1]
    if not roka and gk!="S":                                                # 廊下の無い家は、北の列の境に部屋の境をそろえて、どの戸も付くように
        E=sorted({x["r"][0] for x in z.rooms if x["f"]==0 and x["r"][2]==0 and x["r"][0]>0}); L=[list(t) for t in L]
        for i in range(1,len(L)):
            v=min(E,key=lambda e:abs(e-L[i][1]))
            if abs(v-L[i][1])<=1 and v-L[i-1][1]>=2.5 and L[i][2]-v>=2.5: L[i-1][2]=L[i][1]=v
    for nn,u,v in L: z.add(0,nn,u,v,qs,q1)
    S=[x for x in z.rooms if x["f"]==0 and x["n"] in("和室","居間","居間台所","食堂","台所") and x["r"][2]>=qs and x["r"][0]<(seki or 99)]
    if osi:
        t=next((x for x in S if x["r"][0]<=osi[0]+.6 and x["r"][1]>=a-.01),S[-1]); z.add(0,"押し入れ" if t["n"]=="和室" or old else "物入れ",*osi,2,3,of=t["n"])
    for x in S:
        if x["n"]=="和室" and not(osi and x is t) and x["r"][1]-x["r"][0]>=4: i=0 if x["r"][0]>s0+.1 or r.random()<.5 else 1; u=x["r"][0] if i==0 else x["r"][1]-1; oshi(z,x,(u,u+1,qs,min(q1,qs+2)) if roka else (u,u+1,q1-2,q1))      # 和室の押し入れ
    return qs
def oshi(z,x,c,n="押し入れ"): x["ana"].append(list(c)); z.add(x["f"],n,*c,oya=z.rooms.index(x))
def ni(z,a,b,a2,b2,era,r):
    """2階。階段は1階と同じ所。南に寝る部屋、北に小さな部屋と便所"""
    s0,s1=z.stair[:2]; roka=b2>=6; q=3 if roka or b2>=5.5 else 2; k=1 if a2<5.5 else 2 if a2<9 or r.random()<.35 else 3; ref=[v for x in z.rooms if x["f"]==0 and x["r"][2]>=2 for v in x["r"][:2]]; C=[0]+wake(a2,k,2.5,ref)+[a2]; S=list(zip(C,C[1:])); N=[]
    if s0>=.5: N.append((0,s0))
    if a2-s1>=.5: N.append((s1,a2))
    c0,c1=s0,s1                                                              # 廊下は、どの部屋の戸にも届く長さ
    if q==3:
        for u,v in S: c0=min(c0,v-1); c1=max(c1,u+1)
        big=[]
        for u,v in N:
            w=v-u
            if w>=4 and era>=1975: t=u if u>=s1-.01 else v-1; z.add(1,"便所",t,t+1,0,2); (c1:=max(c1,t+1)) if t>=s1 else (c0:=min(c0,t)); u,v=(u+1,v) if t==u else (u,v-1); w-=1
            if w>=2.5: far=(c1<=v-1 and u>=s1) or (c0>=u+1 and v<=s0); big.append((u,v))
            elif w>=1: z.add(1,"便所" if w<2 and era>=1975 else "納戸",u,v,0,2); (c1:=max(c1,u+1)) if u>=s1 else (c0:=min(c0,v-1))
            else: z.add(1,"物入れ",u,v,0,2)
        for u,v in big:
            if u>=s1: c1=max(c1,min(u+.0,a2)); e=max(c1,u); z.add(1,"洋室",u,v,0,2,L=(e,v,2,3)) if v-e>=1.5 else (z.add(1,"洋室",u,v,0,2),)
            else: c0=min(c0,v); e=min(c0,v); z.add(1,"洋室",u,v,0,2,L=(u,e,2,3)) if e-u>=1.5 else (z.add(1,"洋室",u,v,0,2),)
        z.add(1,"廊下",c0,c1,2,3); used=[(c0,c1)]+[(x["L"][0],x["L"][1]) for x in z.rooms if x["f"]==1 and x.get("L")]
        for u,v in((0,c0),(c1,a2)):                                          # 残りは、南の部屋の押し入れ
            for g,h in used[1:]: u,v=(u,min(v,g)) if g>u+.01 else (max(u,h),v)
            if v-u>=.5: z.add(1,"押し入れ",u,v,2,3,of="南")
    else:                                                                    # 奥行きの浅い2階は、階段の前に小さなホール
        h0,h1=s0-(1 if N and N[0][0]<s0 else 0),s1+(1 if N and N[-1][1]>s1 else 0); hole=[max(0,h0),min(a2,h1),2,3]; z.add(1,"ホール",*hole); [z.add(1,"納戸" if v-u<2.5 else "洋室",u,v,0,2) for u,v in N]
    for i,(u,v) in enumerate(S):
        c_=None
        if q==2 and not(v<=hole[0] or u>=hole[1]):                           # ホールの分を欠く
            if hole[0]<=u+.01 and hole[1]>=v-.01: z.add(1,("和室" if era<1985 and i==0 else "寝室" if i==0 else "洋室"),u,v,3,b2); continue
            c_=[max(u,hole[0]),min(v,hole[1]),2,3]
        x=z.add(1,("和室" if era<1985 and i==0 else "寝室" if i==0 else "洋室"),u,v,q,b2)
        if c_: x["ana"].append(c_); continue
def osame(z,a,b,a2,b2,era):
    """寝る部屋に、押し入れかクローゼットを付ける。部屋の出入口（廊下に接する1ます）と南の窓をつぶさず、となりの部屋との境か、つきあたりの壁ぎわに"""
    for y in z.rooms:                                                       # 廊下のあまりの押し入れは、いちばん広く接する南の部屋の物に
        if y.get("of")=="南":
            C=[(w-u,-i) for i,x in enumerate(z.rooms) if x["f"]==y["f"] and x["r"][2]>=2 and x["n"] in("寝室","洋室","和室") for _,_,u,w in sakai(kakera(y),kakera(x))]
            if C: y["oya"]=-max(C)[1]
    for f in(0,1):
        Rm=[x for x in z.rooms if x["f"]==f]; A,B=(a,b) if f==0 else (a2,b2)
        for x in Rm:
            if x["n"] not in("寝室","洋室","和室") or (f==0 and x["n"]=="和室" and not any(y["n"] in("居間","居間台所") for y in Rm)): continue
            K=kakera(x); mine=lambda y: y.get("oya")==z.rooms.index(x) if "oya" in y else y.get("of")==x["n"] or (y.get("of")=="南" and x["r"][2]>=2)
            if any(y["n"] in("押し入れ","物入れ") and mine(y) and any(w-u>=1.4 for _,_,u,w in sakai(kakera(y),K)) for y in Rm): continue
            area=sum((k[1]-k[0])*(k[3]-k[2]) for k in K); O=[]; deru=[y for y in Rm if y["n"] in ROKA] or [y for y in Rm if y["n"] in("居間","居間台所","食堂","台所")]; fure=lambda K_: max((w-u for y in deru for _,_,u,w in sakai(K_,kakera(y))),default=0); had=fure(K)
            for w,d in((3,1),(2,1),(1.5,1),(1,1),(2,.5),(1.5,.5)):
                if area-w*d<(9 if w*d>=3 else 7.4 if w*d>=2 else 5.6 if w*d>=1 else 5): continue
                for k in K:
                    for ww,dd,tate in((w,d,0),(d,w,1)):                                          # tate: 戸が p の向きの壁に付く
                        if k[1]-k[0]<ww-.01 or k[3]-k[2]<dd-.01: continue
                        for p0 in{k[0],k[1]-ww}:
                            for q0 in{k[2],k[3]-dd}:
                                c=[p0,p0+ww,q0,q0+dd]; x["ana"].append(c); K2=kakera(x); x["ana"].pop()
                                if not K2 or (had>=.95 and fure(K2)<.95): continue
                                mae=[t for t in sakai([c],K2) if t[0]==(0 if tate else 1)]                  # 戸の前が、部屋に開いているか
                                if not mae or mae[0][3]-mae[0][2]<max(ww,dd)-.01: continue
                                m=mae[0]; front=.5
                                if min(max(q[1] for q in K2)-min(q[0] for q in K2),max(q[3] for q in K2)-min(q[2] for q in K2))<2: continue
                                cost=-w*d*2+(4 if q0+dd>=B-.01 and not tate else 2.5*(dd if tate else 1) if q0+dd>=B-.01 else 0)+(1 if p0<.01 or p0+ww>A-.01 else 0)-(.6 if any(y is not x and y["n"] in("寝室","洋室","和室","居間") and any(t[3]-t[2]>=1 for t in sakai([c],kakera(y))) for y in Rm) else 0)
                                O.append((cost,p0,q0,c))
            if O: c=min(O)[3]; x["ana"].append(c); z.add(f,"押し入れ" if x["n"]=="和室" or era<1985 else "物入れ",*c,oya=z.rooms.index(x))
def make(am,bm,c,s,era,r,kagami=False):
    """am×bm ます（.5 きざみ）の家。c,s は敷地の向き"""
    S,S2=minami(c,s); W=S
    if S in "FB" and am<6 and bm>=6: W=S2 if S2 in "LR" else "R"            # 細長い家は、部屋を縦に並べる
    if S in "LR" and bm<6 and am>=6: W=S2 if S2 in "FB" else ("F" if c>=0 else "B")
    a,b=(am,bm) if W in "FB" else (bm,am); n=2 if b>=5 and a>=5 and a*b>=30 and r.random()<(.55 if era<1965 else .93) else 1; gk={"F":"S","B":"N"}.get(W,"E")
    if gk=="S" and a<6.5: gk="S"
    m=(r.random()<.5)^kagami if W in "FB" else False; ikidai=(W in "LR" and S=="B") or (W in "LR" and S not in "FB" and r.random()<.4); z=Zu(); qs=ichi(z,a,b,era,gk,n,r,ikidai); a2,b2=a,b
    if n>1:                                                                  # 2階は、1階より小さい。古い家ほど小さい
        k=.9 if era<1975 else .7 if era<1990 else .45 if era<2003 else .14; mn=max(z.stair[1],5.)
        P=[v for x in z.rooms if x["f"]==0 for v in x["r"][:2] if mn<=v<a-.9 and a-v<=3.2 and v==int(v*2)/2]
        if r.random()<k and P: a2=r.choice(P)
        if r.random()<k*.8 and b>=6.5: b2=b-(1. if b<8.5 or r.random()<.6 else 2.)
        if a2<a and b2<b and abs((a-a2)-(b-b2))>.01: b2=b-(a-a2) if b-(a-a2)>=5 and a-a2<=2 else b            # 2方の下の屋根は、同じ幅で角を合わせる
        if a2*b2<25: a2,b2=(a,b2) if a>=6 else (a,b)
        ni(z,a,b,a2,b2,era,r)
    osame(z,a,b,a2,b2,era)
    # ---- (p,q) → 家のます (x 左から, y 奥から)
    X=(lambda p:am-p) if (W=="F" and m) or (W=="B" and not m) else (lambda p:p)
    f={"F":lambda p,q:(X(p),q),"B":lambda p,q:(X(p),bm-q),"R":lambda p,q:(q,bm-p),"L":lambda p,q:(am-q,bm-p)}[W]
    def t(q): u,v=f(q[0],q[2]),f(q[1],q[3]); return [min(u[0],v[0]),max(u[0],v[0]),min(u[1],v[1]),max(u[1],v[1])]
    D=dict(n=n,S=S,W=W,R=[[0,am,0,bm]]+([t([0,a2,0,b2])] if n>1 else []),rooms=[],era=era)
    for x in z.rooms: D["rooms"].append(dict(x,r=t(x["r"]),ana=[t(q) for q in x["ana"]],**({"L":t(x["L"])} if x.get("L") else {})))
    D["stair"]=dict(r=t(z.stair),up=f(*[(z.stair[0]+.5),2.]),dn=f(z.stair[0]+1.5,2.)) if n>1 else None
    g0,g1=z.gk; gg=f((g0+g1)/2,0 if gk!="S" else b); e=t([0,2,0,2]) if gk=="E" else None
    D["gx"]=gg[0] if gk!="E" else (e[0]+e[1])/2
    return D
# ---- 中の戸
ROKA=("廊下","ホール"); OMO=("居間","食堂","台所","居間台所","和室","寝室","洋室","納戸"); MIZU=("便所","洗面","風呂")
def kakera(x):
    """部屋の四角。欠けた所を除いて、いくつかの四角にする"""
    L=[x["r"]]+([x["L"]] if x.get("L") else [])
    for a,b,c,d in x["ana"]: L=[q for p in L for q in((p[0],min(p[1],a),p[2],p[3]),(max(p[0],b),p[1],p[2],p[3]),(max(p[0],a),min(p[1],b),p[2],min(p[3],c)),(max(p[0],a),min(p[1],b),max(p[2],d),p[3])) if q[1]-q[0]>.05 and q[3]-q[2]>.05]
    return L
def sakai(P,Q):
    """2つの部屋がふれている壁: [(向き ax: 0 は x が一定、1 は y が一定, その値, u0, u1)]"""
    out={}
    for a in P:
        for b in Q:
            for ax in(0,1):
                i,j=ax*2,2-ax*2; lo,hi=max(a[j],b[j]),min(a[j+1],b[j+1])
                if hi-lo<.3: continue
                for v,w in((a[i],b[i+1]),(a[i+1],b[i])):
                    if abs(v-w)<.01: out.setdefault((ax,round(v,2)),[]).append((lo,hi))
    L=[]
    for (ax,v),I in out.items():
        I.sort(); c=[list(I[0])]
        for u,w in I[1:]:
            if u<=c[-1][1]+.01: c[-1][1]=max(c[-1][1],w)
            else: c.append([u,w])
        L+=[(ax,v,u,w) for u,w in c]
    return sorted(L,key=lambda t:t[2]-t[3])
def to(D,r):
    """戸を付ける。全部の部屋へ、玄関から行けるようにする"""
    era=D["era"]; old=era<1985; out=[]
    for f in range(D["n"]):
        Rm=[x for x in D["rooms"] if x["f"]==f]; K={id(x):kakera(x) for x in Rm}; W={}; link={id(x):set() for x in Rm}
        for i,x in enumerate(Rm):
            for y in Rm[i+1:]: 
                w=[e for e in sakai(K[id(x)],K[id(y)]) if e[3]-e[2]>=.95]
                if w: W[(id(x),id(y))]=(x,y,w[0])
        def door(x,y,e,k,w,pos=None):
            ax,v,u0,u1=e; w=min(w,(u1-u0)*G-.16); m=(u1-u0)*G; c=m/2 if pos is None else pos; c=min(max(c,w/2+.08),m-w/2-.08); out.append(dict(f=f,ax=ax,at=v*G,u0=u0*G+c-w/2,u1=u0*G+c+w/2,k=k,a=x["n"],b=y["n"])); link[id(x)].add(id(y)); link[id(y)].add(id(x))
        def pair(A,B):
            for x,y,e in list(W.values()):
                if x["n"] in A and y["n"] in B: yield x,y,e
                elif y["n"] in A and x["n"] in B: yield y,x,e
        for x,y,e in pair(("玄関","廊下"),ROKA):
            if id(y) not in link[id(x)]: door(x,y,e,"開口",1.8 if x["n"]!="玄関" else 1.65)
        for x,y,e in pair(("縁側",),OMO): door(x,y,e,"障子" if y["n"]=="和室" else "硝子戸",2.6 if e[3]-e[2]>=3.4 else 1.65)
        for x,y,e in pair(("押し入れ","物入れ"),OMO):
            if "oya" in x and D["rooms"][x["oya"]] is y and not link[id(x)]: door(x,y,e,"ふすま" if y["n"]=="和室" or old else "折れ戸",2.6 if e[3]-e[2]>=3 else 1.72)
        for x,y,e in pair(("押し入れ",),OMO):
            if "oya" in x: continue
            if not link[id(x)] and (x.get("of") in(y["n"],"南") or x.get("of") is None): door(x,y,e,"ふすま" if y["n"]=="和室" or old else "折れ戸",1.72)
        for x,y,e in pair(("居間",),("食堂","台所")): door(x,y,e,"引き戸2" if old else "開口",1.65 if old else 1.9)
        for x,y,e in pair(("和室",),("居間","居間台所","和室","食堂")):
            if f==0: door(x,y,e,"ふすま",2.6 if e[3]-e[2]>=3.4 else 1.65)
        for x,y,e in pair(("風呂",),("洗面",)): door(x,y,e,"折れ戸" if era>=1985 else "硝子戸",.70)
        base=("廊下","ホール")
        for x,y,e in pair(base,OMO+("便所","洗面")):
            if link[id(y)]&{id(z) for z in Rm if z["n"] in base}: continue
            w=.60 if y["n"]=="便所" else .72; k="開き戸" if y["n"]=="便所" or not old else "ふすま" if y["n"]=="和室" else "引き戸"
            if y["n"]=="便所" and y.get("under"): k="開き戸"
            door(x,y,e,k,w,.5 if r.random()<.5 else (e[3]-e[2])*G-.5)
        for x,y,e in pair(("物入れ",),("台所","食堂","居間台所","洗面","廊下","ホール","居間","洋室","寝室","納戸","風呂","玄関")):
            if not link[id(x)] and y["n"]!="風呂" and "oya" not in x: door(x,y,e,"折れ戸",1.5)
        seen=set(); go=[id(x) for x in Rm if x["n"]==("玄関" if f==0 else "廊下")][:1] or [id(x) for x in Rm if x["n"]=="ホール"][:1] or [id(Rm[0])]; go0=go[:]
        def spread():
            seen.update(go0); q=list(seen)
            while q:
                for j in link[q.pop()]: j not in seen and (seen.add(j),q.append(j))
        spread(); RANK={n:i for i,n in enumerate(("廊下","ホール","居間","居間台所","食堂","台所","玄関","洗面","和室","寝室","洋室","納戸"))}
        for _ in range(24):                                                 # まだ行けない部屋へ、いちばん自然な所から戸を付ける
            C=[(RANK.get(a["n"],50)+(20 if b["n"] in MIZU and a["n"] in("和室","寝室") else 0)+(40 if b["n"]=="風呂" else 0),n,a,b,e) for n,(x,y,e) in enumerate(W.values()) for a,b in((x,y),(y,x)) if id(a) in seen and id(b) not in seen and a["n"] not in("押し入れ","物入れ","風呂","便所")]
            if not C: break
            _,_,a,b,e=min(C,key=lambda t:t[:2]); door(a,b,e,"開き戸" if b["n"]=="便所" or not old else "引き戸",.60 if b["n"]=="便所" else .72); spread()
        D.setdefault("nashi",[]).extend((f,x["n"]) for x in Rm if id(x) not in seen)
    if D["n"]>1:                                                             # 階段の口
        t=D["stair"]["r"]
        for f,k in((0,"up"),(1,"dn")): x,y=D["stair"][k]; ax=0 if x in(t[0],t[1]) and y not in(t[2],t[3]) else 1; at,u=(x,y) if ax==0 else (y,x); out.append(dict(f=f,ax=ax,at=at*G,u0=(u-.44)*G,u1=(u+.44)*G,k="階段口",a="階段",b="廊下"))
    return out
def kabe(D):
    """中の壁。部屋と部屋の境（階段のまわりも）。(f, ax, at, u0, u1) m"""
    out=[]
    for f in range(D["n"]):
        C={}; R=D["R"][f]; Q=[(i,k) for i,x in enumerate(D["rooms"]) if x["f"]==f for k in kakera(x)]+([(-1,D["stair"]["r"])] if D["stair"] else [])
        hit=lambda x,y:next((i for i,k in sorted(Q,key=lambda t:-t[0]) if k[0]<x<k[1] and k[2]<y<k[3]),None)
        for ax in(0,1):
            i,j=ax*2,2-ax*2; n=int((R[i+1]-R[i])*2+.5); m=int((R[j+1]-R[j])*2+.5)
            for a in range(1,n):
                v=R[i]+a*.5; run=None
                for b in range(m+1):
                    u=R[j]+b*.5+.25; pq=(lambda e:(e,u) if ax==0 else (u,e)); on=b<m and hit(*pq(v-.1))!=hit(*pq(v+.1))
                    if on and run is None: run=u-.25
                    if not on and run is not None: out.append((f,ax,round(v*G,3),round(run*G,3),round((u-.25)*G,3))); run=None
    return out
# ---- 外の窓
def mado(D,r,clear):
    """部屋ごとの窓。居間と寝る部屋は南に大きく、水回りは小さくすりガラス。clear(面) は、外のあき（m）"""
    era=D["era"]; S=D["S"]; new=era>=2003; out=[]; kita={"F":"B","B":"F","L":"R","R":"L"}[S]; D["bal"]=None; R1=D["R"][0]; am,bm=R1[1],R1[3]
    F=dict(F=lambda R:(3,R[3]),B=lambda R:(2,R[2]),L=lambda R:(0,R[0]),R=lambda R:(1,R[1]))
    if D["n"]>1:
        i,v=F[S](D["R"][1]); same=abs(v-F[S](R1)[1])<.01; q=[x for x in D["rooms"] if x["f"]==1 and x["n"] in("和室","寝室","洋室") and any(abs(k[i]-v)<.01 for k in kakera(x))]; j=0 if S in "FB" else 2; q.sort(key=lambda x:x["r"][j])
        if same and q and clear(S)>1.5 and r.random()<(.45 if era<1965 else .85):
            m=len(q); a=0 if m<2 or r.random()<.5 else r.randint(0,m-1); b=m if a==0 and (m<3 or r.random()<.5) else a+1; D["bal"]=dict(face=S,u0=q[a]["r"][j]*G+.10,u1=q[b-1]["r"][j+1]*G-.10,dep=min(1.05 if era>1985 else .91,clear(S)-.5),rooms=[id(x) for x in q[a:b]])
    for f in range(D["n"]):
        R=D["R"][f]
        for x in D["rooms"]:
            if x["f"]!=f or x["n"] in("押し入れ","物入れ"): continue
            for fc in "FBLR":
                i,v=F[fc](R); j=0 if fc in "FB" else 2; I=sorted((k[j],k[j+1]) for k in kakera(x) if abs(k[i]-v)<.01)
                if not I: continue
                c=[list(I[0])]
                for u,w in I[1:]:
                    if u<=c[-1][1]+.01: c[-1][1]=max(c[-1][1],w)
                    else: c.append([u,w])
                u0,u1=max(c,key=lambda t:t[1]-t[0]); L=(u1-u0)*G; n=x["n"]; gey=f==1 and abs(v-F[fc](R1)[1])>.01; T=None; tight=clear(fc)<.9
                if L<.6: continue
                if n in("居間","居間台所","和室","寝室","洋室","食堂"):
                    main=fc==S or (n in("居間","居間台所") and not any(abs(k[F[S](R)[0]]-F[S](R)[1])<.01 for k in kakera(x)) and fc!=kita)
                    if main and not gey and (f==0 or (D["bal"] and id(x) in D["bal"]["rooms"] and fc==S)): T=("掃き出し",2.56 if L>=3.3 and n!="寝室" else 1.65 if L>=2.1 else 1.2,.03,2.03)
                    elif main: T=("腰窓",1.65 if L>=2.3 else 1.2,.88 if not new else .95,2.03)
                    elif fc==kita: T=("腰窓",1.2 if not new else .60,1.0,1.9) if r.random()<.75 else None
                    else: T=("腰窓",(.75 if tight or new else 1.65 if r.random()<.5 and L>=2.6 else 1.2),1.05,1.98) if r.random()<.85 else None
                    if T and new and not main and r.random()<.45: T=("細窓",.42,.95,2.03)
                elif n=="縁側": T=("掃き出し",min(L-.5,3.6),.03,2.03) if L>1.5 else ("腰窓",.6,1.0,1.9)
                elif n=="台所": T=("腰窓",1.65 if L>=2.6 and not new else 1.2,1.12,1.85)
                elif n=="洗面": T=("すり",.60,1.15,1.9)
                elif n=="風呂": T=("すり",.75 if not new else .60,1.05,1.8)
                elif n=="便所" and not x.get("under"): T=("すり",.42,1.15,1.9)
                elif n=="納戸": T=("腰窓",.75,1.1,1.9)
                elif n in ROKA and L>.8 and r.random()<.6: T=("すり",.42,1.0,1.9)
                elif n=="玄関" and fc!="F" and r.random()<.4: T=("すり",.42,1.1,1.95)
                if n in MIZU and T and any(o["room"]==n and o["f"]==f for o in out): continue
                if not T: continue
                k,w,z0,z1=T; w=min(w,L-.44)
                if w<.36: continue
                c_=(u0+u1)/2*G; free=L/2-w/2-.22
                if free>.25 and k not in("掃き出し",) : c_+=r.choice((-1,0,0,1))*min(free,.45)
                if gey: z0=max(z0,D["gz"](fc)-(YUKA+KAI*f)+.18)
                if z1-z0<.45: continue
                out.append(dict(f=f,face=fc,u0=c_-w/2,u1=c_+w/2,z0=YUKA+KAI*f+z0,z1=YUKA+KAI*f+z1,k=k,room=n))
            if f==0 and x["n"] in("台所","食堂","居間台所") and era<2008 and not D.get("katte") and r.random()<.8:       # 勝手口。道から見えない面に
                for fc in sorted("LRB",key=lambda g:g==S):
                    i,v=F[fc](R); j=0 if fc in "FB" else 2; I=[(k[j],k[j+1]) for k in kakera(x) if abs(k[i]-v)<.01]
                    if not I or clear(fc)<.75: continue
                    u0,u1=max(I,key=lambda t:t[1]-t[0]); W=[(o["u0"],o["u1"]) for o in out if o["f"]==0 and o["face"]==fc]
                    for c_ in(u0*G+.55,u1*G-.55):
                        if all(c_+.5<a or c_-.5>b for a,b in W): D["katte"]=1; out.append(dict(f=0,face=fc,u0=c_-.36,u1=c_+.36,z0=YUKA-.0,z1=YUKA+2.0,k="勝手口",room=x["n"])); break
                    if D.get("katte"): break
    if D["n"]>1:                                                             # 階段の窓は、踊り場の高さ
        k=D["stair"]["r"]
        for fc in(kita,*"LRB"):
            i,v=F[fc](D["R"][1]); j=0 if fc in "FB" else 2
            if abs(k[i]-v)<.01 and fc!=S: c_=(k[j]+k[j+1])/2*G; out.append(dict(f=1,face=fc,u0=c_-.3,u1=c_+.3,z0=YUKA+2.15 if abs(v-F[fc](R1)[1])<.01 else D["gz"](fc)+.18,z1=YUKA+3.15 if abs(v-F[fc](R1)[1])<.01 else D["gz"](fc)+1.0,k="すり",room="階段")); break
    out.insert(0,dict(f=0,face="F",u0=D["gx"]*G-D["hh"],u1=D["gx"]*G+D["hh"],z0=YUKA,z1=YUKA+2.05,k="玄関",room="玄関",hiki=D["hh"]>.5))
    return out
HIKUI=YUKA+TEN+.18; KOUBAI=.36                                                                  # 下の屋根の傾き
def hiku(x0,y1,am,bm,c,s,era,key,clear,kagami=False):
    """家1軒ぶん。x0,y1 は、家の左と、道の側の外の面（敷地の座標）。長さは全部 m"""
    r=RND("間取り",key); D=make(am,bm,c,s,era,r,kagami); X0=x0+OUT; Y0=y1-OUT-bm*G; R1=D["R"][0]
    def gz(fc):
        """下の屋根が、2階の壁に当たる高さ"""
        a,b=R1,D["R"][1]; d=dict(F=a[3]-b[3],B=b[2]-a[2],L=b[0]-a[0],R=a[1]-b[1])[fc]*G; return HIKUI+KOUBAI*d
    g=next(x["r"] for x in D["rooms"] if x["n"]=="玄関"); h=min(.82,min(D["gx"]-g[0],g[1]-D["gx"])*G-.10); D["hh"]=round(h,3) if h>=.62 and RND("玄関の戸",key).random()<(1 if era<1978 else .75 if era<1986 else .2 if era<1994 else .04) else .45      # 昭和の家の玄関は、2枚の引き戸。hh は戸の幅の半分
    D["gz"]=gz; D["mado"]=mado(D,r,clear); D["doors"]=to(D,r); D["walls"]=kabe(D); q=lambda R:[X0+R[0]*G,X0+R[1]*G,Y0+R[2]*G,Y0+R[3]*G]
    for x in D["rooms"]: x["r"]=q(x["r"]); x["ana"]=[q(a) for a in x["ana"]]; x.get("L") and x.update(L=q(x["L"]))
    if D["stair"]: t=D["stair"]; D["stair"]=dict(r=q(t["r"]),up=(X0+t["up"][0]*G,Y0+t["up"][1]*G),dn=(X0+t["dn"][0]*G,Y0+t["dn"][1]*G))
    for o in D["doors"]: a,b=(X0,Y0) if o["ax"]==0 else (Y0,X0); o["at"]+=a; o["u0"]+=b; o["u1"]+=b
    D["walls"]=[(f,ax,at+(X0 if ax==0 else Y0),u+(Y0 if ax==0 else X0),v+(Y0 if ax==0 else X0)) for f,ax,at,u,v in D["walls"]]
    for o in D["mado"]+([D["bal"]] if D["bal"] else []): k=X0 if o["face"] in "FB" else Y0; o["u0"]+=k; o["u1"]+=k
    D["R"]=[[a-OUT,b+OUT,c_-OUT,d+OUT] for a,b,c_,d in map(q,D["R"])]; D["gx"]=X0+D["gx"]*G; D["gz2"]={fc:gz(fc) for fc in "FBLR"} if D["n"]>1 else {}; D.pop("gz"); D["bal"] and D["bal"].pop("rooms"); return D
def masu(x0,x1,y0,y1): return max(4,math.floor((x1-x0-2*OUT)/G*2+.2)/2),max(4.5,math.floor((y1-y0-2*OUT)/G*2+.2)/2)      # 四角に入る、ますの数
def ie(P,x0,x1,y0,y1,w,d,key,kagami=False):
    """kit.house と saka.foot から。家の四角（外の面）と敷地の大きさ"""
    am,bm=masu(x0,x1,y0,y1); return hiku(x0,y1,am,bm,P.c,P.s,getattr(P,"era",1985),key,lambda f:dict(F=d/2-y1,B=y0+d/2,L=x0+w/2,R=w/2-x1)[f],kagami)
def key(P): l=getattr(P,"l",None); return (l.get("g") or l["s"]) if l else f"{P.x:.1f}/{P.y:.1f}"
class Men(kit.Put):
    """家の1つの面を、表の面（+y が外）のように使う。u は、F と B では x、L と R では y のまま"""
    def __init__(s,P,face,R): s.__dict__.update({k:v for k,v in P.__dict__.items() if k!="F"}); s.o=P; s.at=dict(F=R[3],B=R[2],L=R[0],R=R[1])[face]; s.k=face
    def m(s,x,y,z): return (x,s.at+y,z) if s.k=="F" else (x,s.at-y,z) if s.k=="B" else (s.at+y,x,z) if s.k=="R" else (s.at-y,x,z)
    def p(s,x,y,z): return s.o.p(*s.m(x,y,z))
    def poly(s,m,Q): Q=[s.m(*q) for q in Q]; s.o.poly(m,Q[::-1] if s.k in "BR" else Q)
MOJI={"玄関":"玄","ホール":"ホ","廊下":"廊","縁側":"縁","便所":"便","洗面":"洗","風呂":"風","物入れ":"物","押し入れ":"押","風呂の横":"","納戸":"納"}
