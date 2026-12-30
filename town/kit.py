"""街の部品。1 = 遠くから見る大きさと屋根、2 = 窓・玄関・ベランダ・室外機、3 = 塀・電柱・木・車・道の線。
   材質ごとに面をためて、ますごとに1つの物にまとめる"""
import math,random
from city import R,G
class Mesh:
    def __init__(s): s.v={}; s.f={}; s.uv={}; s.b={}      # uv は舗装のわだち用（hosou.py）、b は足もとの高さ（壁の汚れと目地が、坂の上でも足もとから始まるように）
    def quad(s,m,P,base=None):
        if len(P)>6: P=[p for p,q in zip(P,P[1:]+P[:1]) if abs(p[0]-q[0])+abs(p[1]-q[1])+abs(p[2]-q[2])>.004]      # 重なった点があると、面の三角の割り方がこわれて黒くなる
        if len(P)<3: return
        v=s.v.setdefault(m,[]); a=len(v); v+=P; s.f.setdefault(m,[]).append(tuple(range(a,a+len(P)))); s.b.setdefault(m,[]).extend([min(p[2] for p in P) if base is None else base]*len(P))
class Put:
    """敷地の座標（中心が 0、+y が道の側、z は敷地の地面から）で置く。x,y は街の座標、a は +x の向き、z は敷地の標高"""
    def __init__(s,M,x,y,a=0.,z=0.): s.M=M; s.x,s.y,s.z=x,y,z; s.c,s.s=math.cos(a),math.sin(a)
    def p(s,x,y,z): return (s.x+x*s.c-y*s.s,s.y+x*s.s+y*s.c,s.z+z)
    def poly(s,m,P): s.M.quad(m,[s.p(*q) for q in P],s.z)
    def box(s,m,x0,x1,y0,y1,z0,z1,top=None,bottom=False):
        a,b,c,d=(x0,y0),(x1,y0),(x1,y1),(x0,y1)
        for p,q in((a,b),(b,c),(c,d),(d,a)): s.poly(m,[(*p,z0),(*q,z0),(*q,z1),(*p,z1)])
        s.poly(top or m,[(*a,z1),(*b,z1),(*c,z1),(*d,z1)])
        if bottom: s.poly(m,[(*d,z0),(*c,z0),(*b,z0),(*a,z0)])
    def front(s,m,x0,x1,z0,z1,y,out=1): P=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]; s.poly(m,P[::-1] if out>0 else P)
    def side(s,m,y0,y1,z0,z1,x,out=1): P=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]; s.poly(m,P if out>0 else P[::-1])
WALL=["壁_白","壁_クリーム","壁_灰","壁_茶","壁_ベージュ","壁_薄緑"]; ROOF=["屋根_黒","屋根_灰","屋根_茶","屋根_青"]
def window(P,x0,x1,z0,z1,y,out,L):
    k=.05*out; P.front("サッシ",x0-.05,x1+.05,z0-.05,z1+.05,y+k*.5,out); P.front("窓",x0,x1,z0,z1,y+k,out); omote.curtain(P,x0,x1,z0,z1,y+k*1.2,out)
    if L>1: m=(x0+x1)/2; P.front("サッシ",m-.025,m+.025,z0,z1,y+k*1.4,out)
def gable(P,m,w,x0,x1,y0,y1,z,h,e=.45):
    """切妻。棟は長い方に沿う"""
    if x1-x0>=y1-y0:
        c=(y0+y1)/2; q=e*h/((y1-y0)/2); P.poly(m,[(x0-e,y0-e,z-q),(x1+e,y0-e,z-q),(x1+e,c,z+h),(x0-e,c,z+h)]); P.poly(m,[(x1+e,y1+e,z-q),(x0-e,y1+e,z-q),(x0-e,c,z+h),(x1+e,c,z+h)])
        P.poly(w,[(x0,y1,z),(x0,y0,z),(x0,c,z+h)]); P.poly(w,[(x1,y0,z),(x1,y1,z),(x1,c,z+h)])
    else:
        c=(x0+x1)/2; q=e*h/((x1-x0)/2); P.poly(m,[(x0-e,y1+e,z-q),(x0-e,y0-e,z-q),(c,y0-e,z+h),(c,y1+e,z+h)]); P.poly(m,[(x1+e,y0-e,z-q),(x1+e,y1+e,z-q),(c,y1+e,z+h),(c,y0-e,z+h)])
        P.poly(w,[(x0,y0,z),(x1,y0,z),(c,y0,z+h)]); P.poly(w,[(x1,y1,z),(x0,y1,z),(c,y1,z+h)])
def hip(P,m,x0,x1,y0,y1,z,h,e=.45):
    x0-=e;x1+=e;y0-=e;y1+=e; i=min(x1-x0,y1-y0)/2; a,b=((x0+i,(y0+y1)/2),(x1-i,(y0+y1)/2)) if x1-x0>=y1-y0 else (((x0+x1)/2,y0+i),((x0+x1)/2,y1-i)); z-=.12; t=z+h
    if x1-x0>=y1-y0: F=[[(x0,y0),(x1,y0),b,a],[(x1,y1),(x0,y1),a,b],[(x0,y1),(x0,y0),a],[(x1,y0),(x1,y1),b]]
    else: F=[[(x0,y0),(x1,y0),a],[(x1,y1),(x0,y1),b],[(x0,y1),(x0,y0),a,b],[(x1,y0),(x1,y1),b,a]]
    for f in F: P.poly(m,[(*q,z if n<2 else t) for n,q in enumerate(f)])
def glass(P,x0,x1,z0,z1,y,out,L,ri,box=True,lim=(0,0)):
    """家の窓。近くでは、枠と雨戸も付ける"""
    window(P,x0,x1,z0,z1,y,out,L); ie.frame(P,x0,x1,z0,z1,y,out,ri,box and x1-x0>1,lim) if L>=3 else 0
def tane(l): return R(l.get("g") or l["s"])                              # 家の形の乱数。同じ会社が同じ年に建てた並びの家（g）は、同じ形になる
def age(P,wl,rf):
    """建った年ごとの、壁と屋根。古い家は板と土の壁に瓦、新しい家は白や灰の壁"""
    y=getattr(P,"era",1985); q=omote.rnd(P,"時代"); wl=kabe.erabu(y,omote.rnd(P,"外壁")) or wl; hari=wl in kabe.C
    if y<1965: return q.choice(("板壁","板壁","壁_クリーム","壁_茶")),q.choice(("屋根_灰","屋根_灰","屋根_黒"))
    if y>=2003: k=q.choice(("壁_白","壁_白","壁_灰","壁_ベージュ","壁_茶")); return wl if hari else k,q.choice(("屋根_黒","屋根_黒","屋根_灰","屋根_茶"))
    return wl,rf
def split(P,wl):
    """1階だけ壁を張り分ける家。古い家は下が板で上が塗り壁、中ごろはタイル、新しい家は濃い色。違う材質を返す"""
    y=getattr(P,"era",1985); q=omote.rnd(P,"張り分け")
    if q.random()>.40: return wl
    if wl in kabe.C: return kabe.shita(y,q,wl)                             # 張り物どうしの張り分け
    return "板壁" if y<1972 and wl!="板壁" else q.choice([m for m in(("タイル_茶","壁_茶","タイル_灰") if y<2003 else ("壁_茶","タイル_灰","壁_灰")) if m!=wl])
def plan(f,w,d,r):
    """家の場所。f は saka.foot（gap 横にあける車庫のはば、mae 表にあける段の長さ）"""
    a=min(w-1.6,r.uniform(6,9.5)); b=min(d-2.4,r.uniform(6.5,9.5)); gap=f["gap"] if f else 0; mae=f["mae"] if f else 0; a=min(a,w-.9-gap) if gap else a; q=r.random(); q=f["q"] if f and "q" in f else q; x0=-w/2+.8+(0 if gap else q*max(0,w-1.6-a)); x1=x0+a; y1=d/2-max(mae,r.uniform(1.4,2.6)); y0=max(-d/2+.7,y1-b)
    if y1-y0<4.6: y1=min(y1,d/2-.75) if d>6.2 else d/2-.6; y1=max(y1,min(d/2-.6,-d/2+.45+4.6)); y0=max(-d/2+.45,min(y0,y1-4.6))      # 奥行の浅い敷地では、前と裏のあきをつめる
    if x1-x0<4.4: k=min(4.4,w-.9); x0=max(-w/2+.45,min((x0+x1-k)/2,w/2-.45-k)); x1=x0+k
    am,bm=madori.masu(x0,x1,y0,y1); return x0,x0+am*madori.G+.15,y1-bm*madori.G-.15,y1                 # 尺貫のますに合わせる
def house(P,w,d,r,L):
    P._gas_move=None; P._ac_reservations=[]; P._equipment_face_start=(("mesh",{m:len(F) for m,F in P.M.f.items()}) if hasattr(P.M,"f") else ("rec",len(P.F)) if hasattr(P,"F") else None) if L>=3 else None
    k_=getattr(P,"saka",None); x0,x1,y0,y1=plan(k_,w,d,r); a_=x1-x0
    wl,rf=r.choice(WALL),r.choice(ROOF); D=madori.ie(P,x0,x1,y0,y1,w,d,madori.key(P),bool(k_ and k_.get("kagami"))); P.D=D; n=D["n"]; z=.45+2.85*n; wl,rf=age(P,wl,rf); R1,R2=D["R"][0],D["R"][-1]; sou=all(abs(u-v)<.01 for u,v in zip(R1,R2)); gx=P.gx=D["gx"]; era=getattr(P,"era",1985)      # 間取りは madori.py
    P.box("基礎",x0-.03,x1+.03,y0-.03,y1+.03,0,.45); lw=split(P,wl) if n>1 else wl; h1=(3.24 if sou else madori.HIKUI) if n>1 else z; K=[(lw,R1,.45,h1)]+([(wl,R2,h1,z)] if n>1 else []); fine=L>=3; q=omote.rnd(P,"家"); ri=random.Random(q.random()); k=r.random(); P.kabe=K if getattr(P,"open",0) else None
    ex=(R2[0]-R1[0],R1[1]-R2[1],R2[2]-R1[2],R1[3]-R2[3]); P.low=None if sou else lambda x,y: next((madori.HIKUI+madori.KOUBAI*e-.02 for e,t in zip(ex,(x<R2[0],x>R2[1],y<R2[2],y>R2[3])) if t and e>.05),.08)      # 2階の雨どいは、下の屋根まで
    import geya_drain; geya_drain.begin(P,L,R1,R2)
    if not P.kabe: [P.box(m,*R,u,v) for m,R,u,v in K]
    if sou and lw!=wl: P.box("鼻_茶" if era<1990 else "サッシ",x0-.03,x1+.03,y0-.03,y1+.03,3.19,3.30,bottom=True)
    if k<.5 or (k>=.88 and era<1996 and R2[1]-R2[0]<9): h=r.uniform(1.3,2); gable(P,rf,wl,*R2,z,h); (ie.roof(P,"切妻",rf,*R2,z,h,ri),ie.tsuma(P,wl,*R2,z,h,omote.rnd(P,"妻"))) if fine else 0
    elif k<.88 or era<1996: h=r.uniform(1.4,1.9); hip(P,rf,*R2,z,h); ie.roof(P,"寄棟",rf,*R2,z,h,ri) if fine else 0
    else: P.box(wl,*R2,z,z+.45,"屋上")
    if not sou: ie.geya(P,rf,lw,R1,R2,madori.HIKUI,madori.KOUBAI,ri,L)                               # 2階より広い1階の、下の屋根
    if L>=2:
        for o in D["mado"]: ie.mado(madori.Men(P,o["face"],D["R"][o["f"]]),o,D["R"][o["f"]],L,ri)
        hh=P.hh=D["hh"]; P.box("壁_灰",gx-hh-.25,gx+hh+.45,y1,y1+.9,2.65,2.78); b=D["bal"]; F1=lambda fc:[(o["u0"],o["u1"]) for o in D["mado"] if o["f"]==0 and o["face"]==fc]
        ac=next((u for fc,e0,e1 in(("B",x0,x1),("R",y0,y1),("L",y0,y1)) for u in(e1-1.35,e0+.45,(e0+e1)/2-.4) if dict(B=y0+d/2,R=w/2-x1,L=x0+w/2)[fc]>.55 and all(u+.95<a or u-.1>c for a,c in F1(fc)) for P.shitsu in((fc,),)),None)      # 室外機は、窓も戸も無い所へ
        if ac is not None:
            Q=madori.Men(P,P.shitsu[0],R1); ie.soto(Q,ac,ac+.8,.12,.45,0,1,2.2,fine)
            A,B=Q.m(ac,.12,.07),Q.m(ac+.8,.45,.62); P._ac_reservations.append(tuple(sorted((a,b)) for a,b in zip(A,B)))
        if b: B=madori.Men(P,b["face"],R2); u,v,e=b["u0"],b["u1"],b["dep"]; B.box(wl,u,v,0,e,2.95,3.05); B.box(wl,u,v,e-.07,e,3.05,4.1); ie.balcony(B,u,v,0,e,3.05,ri) if fine else 0
        k=r.random() if n>1 else 0
    if L>=3:
        fumi=k_["dep"] if k_ and k_.get("mono") and not k_["hata"] else 0; P.fumi=fumi
        ie.wall(P,x0,x1,y0,y1,n if sou else 1,ri); P.hr=k_["h"] if k_ and not k_.get("mono") else 0; ie.door(P,gx-hh,gx+hh,y1+.04,ri,d/2-fumi-y1+(.12 if not fumi else -.1))
        if getattr(P,"g",None): r=omote.rnd(P,"庭先")                                  # 並びの家も、塀の中の暮らしは家ごとにちがう
        wa=r.choice(("塀_ブロック","塀_ブロック","塀_白","生垣")); h=r.uniform(1.1,1.6); E=getattr(P,"era",1985); qs=omote.rnd(P,"囲い"); u=qs.random(); ake=E>=2000 and u<.62 and not(k_ and k_.get("mono")=="下り" and k_["h"]<-.5)      # 平成の終わりからは、表に塀の無い家が多い
        if E<1972 and u<.42: wa=qs.choice(("板壁","板壁","鉄板_灰","石垣"))                      # 古い家の板塀、トタン塀、大谷石
        elif E>=1990 and wa=="塀_ブロック" and u<.75: h=.62
        t=.45 if wa=="生垣" else .12; g=max(-w/2,gx-.8)
        G2=min(w/2,g+2)
        if k_ and k_["hata"]: g,G2=max(-w/2,k_["g"][0]),min(w/2,k_["g"][1])
        c=k_["car"] if k_ else None; dz=-k_["h"] if k_ and k_.get("mono") and not k_["hata"] else 0; dy=k_["yf"]-d/2 if dz else 0; hf=h+max(0,dz); V=[(-w/2,g),(G2,w/2)]      # 表の塀は、門と、車の口をあける
        if c and c["k"]!="掘りこみ": V=[(p,q) for u,v in V for p,q in((u,min(v,c["x"][0]-.1)),(max(u,c["x"][1]+.1),v)) if q-p>.15]
        V=[(max(u,-w/2),v) for u,v in V if v-max(u,-w/2)>.1]; yoko=not(k_ and k_["hata"] and sum(k_["g"])/2<-w/2+1)      # 旗竿地の通路がわには、塀を立てない
        if ake: V=[]; ie.monchu(P if not dz else saka.Shift(P,dz,dy),g+.02,d/2,qs)
        for n_,q in enumerate([(u,v,d/2-t,d/2) for u,v in V]+[(-w/2,-w/2+t,-d/2,d/2-(t if wa=="生垣" else 0))][:yoko]): u=hf if q[1]-q[0]>t+.01 or q[2]>0 else h; ki.hedge(P,*q,u,n_) if wa=="生垣" else P.box(wa,*q,0,u)
        if V and wa not in("生垣","石垣") and not dz and h>=1.1 and getattr(P,"l",None):               # 町名と番地の札
            fu=omote.rnd(P,"町名"); u,v=max(V,key=lambda q:q[1]-q[0]); import hashira; v-u>1.2 and fu.random()<.3 and hashira.machifuda(P,fu.choice((u+.35,v-.35)),d/2+.001,h-1.02 if h>1.25 else .12,P.l.get("m",""),P.x,P.y)
        ie.gate(saka.Shift(P,dz,dy) if dz else P,wa,g+.28,G2-.28,d/2,h,ri) if not ake and G2-g>1.6 and g>-w/2-.01 and d/2-y1>2.0 else 0; [ie.cap(P,wa,u,v,d/2-t,d/2,hf,ri) for u,v in V]
        ie.tsuchi(P,x0,x1,y0,y1,w,d,[(*q[:2],q[2]) for q in k_["ana"]]+([(*c["x"],c["y"]-c["dep"])] if c else []) if k_ else [(x1,w/2,d/2-5)] if w-a_>3.4 else [],omote.rnd(P,"庭の土"))
        if n<3 and E<1988: P.masu=ie.masu(P,wl,x0,x1,y0,y1,w,d,omote.rnd(P,"建て増し"))
        if k_: saka.ashi(P,P.l,k_,L,omote.rnd(P,"足もと"))
        if not dz and not fumi and L>=3: niwaki.oku(P,w,d,y1,t,E,ake,[(g-.35,G2+.35)]+([(c["x"][0]-.3,c["x"][1]+.3)] if c else [])+([(u-.4,v+.4) for u,v,_ in k_["ana"]] if k_ else [])+([(x1-.2,w/2)] if w-a_>3.4 and w/2-x1>x0+w/2 else [(-w/2,x0+.2)] if w-a_>3.4 else []),omote.rnd(P,"庭木"))
        if r.random()<.45: q=(r.uniform(-w/2+1,w/2-1),y1+.9 if d/2-y1>1.6 else y0-.5); e=r.uniform(2,4.2); tree(P,*q,e,r,.7) if not k_ or not any(u-.5<q[0]<v+.5 and q[1]>y_-.5 for u,v,y_ in k_["ana"]+[(*k_["g"],d/2-k_["mae"])]) else 0
        if w-a_>3.4 and (not c or c["k"] in("すりつけ","下りすりつけ","平ら")) and not(k_ and not c and abs(k_["h"])>.36): car(P,(x1+w/2)/2 if w/2-x1>x0+w/2 else (x0-w/2)/2,d/2-(2.6 if not c else max(2.6,min(c["dep"]+1.9,d-3.2))),r)
        omote.sides(P,x0,x1,y0,y1,n,.45,2.85,omote.rnd(P,"横"),False,D=D); michi.yard(P,x0,x1,y1,d/2-fumi,random.Random(r.random())); ie.niwa(P,x0,x1,y0,y1,w,d,n,omote.rnd(P,"庭"))
        geya_drain.finish(P)
    elif k_ and L>=2: saka.ashi(P,P.l,k_,L,omote.rnd(P,"足もと"))
    return (x0+x1)/2,y1+.1,z-.4
def ura_(P): import uramichi; return uramichi.on(P)
def block(P,w,d,r,L,floors,shop=False,office=False):
    """アパート、マンション、店の入ったビル"""
    x0,x1,y0,y1=-w/2+r.uniform(.3,1.2),w/2-r.uniform(.3,1.2),-d/2+r.uniform(.6,2),d/2-r.uniform(.4,1.4); wl=r.choice(WALL[:5]+["タイル_茶","タイル_灰"]); H=.2+3.05*floors; st=0
    if getattr(P,"apt",0):                                                      # アパート: 裏の外廊下と、横の外階段（2階建て）と、反対の横の通り道の分をあける
        st=(1 if omote.rnd(P,"階段の側").random()<.5 else -1) if floors==2 and w>6.6 and d>7 else 0
        if d>7: y0=max(y0,-d/2+1.45)
        if st: x0,x1=(max(x0,-w/2+.95),min(x1,w/2-1.5)) if st>0 else (max(x0,-w/2+1.5),min(x1,w/2-.95))
    nb=max(1,int((x1-x0)/3.3)); inside=shop and L>=3; fine=L>=3
    if inside: omote.shops(P,x0,x1,y0,y1,wl,H,nb,omote.rnd(P,"店")); P.poly("屋上",[(x0,y0,H),(x1,y0,H),(x1,y1,H),(x0,y1,H)])
    elif fine: P.side(wl,y0,y1,0,H,x0,-1); P.side(wl,y0,y1,0,H,x1,1); P.front(wl,x0,x1,0,H,y0,-1); P.poly("屋上",[(x0,y0,H),(x1,y0,H),(x1,y1,H),(x0,y1,H)])      # 表の壁は biru.front
    else: P.box(wl,x0,x1,y0,y1,0,H,"屋上")
    for a in((x0,x1,y0,y0+.18),(x0,x1,y1-.18,y1),(x0,x0+.18,y0+.18,y1-.18),(x1-.18,x1,y0+.18,y1-.18)): P.box(wl,*a,H,H+.9)
    if floors>3: q=r.uniform(2.4,3.6); u=r.uniform(x0+2,x1-2-q) if x1-x0>q+4 else x0; P.box(wl,u,u+q,y0+1,y0+1+q,H,H+2.7,"屋上")
    if L>=2:
        s=(x1-x0)/nb; bal=not office and(not shop or r.random()<.35)
        if fine: q=omote.rnd(P,"ビル"); biru.front(P,x0,x1,y1,wl,H,nb,floors,shop,bal); biru.top(P,x0,x1,y0,y1,H,floors,q); (biru.balconies(P,x0,x1,y1,wl,nb,floors,shop,q),biru.corridor(P,x0,x1,y0,wl,nb,floors,q)) if bal else 0
        for f in range(floors):
            z=.2+3.05*f
            for i in range(nb):
                a,b=x0+s*i,x0+s*(i+1)
                if f==0 and inside: r.choice(range(5))
                elif f==0 and shop: P.front("店の窓",a+.15,b-.15,.25,2.5,y1+.03,1); P.front(r.choice(("看板_赤","看板_青","看板_緑","看板_白","看板_黄")),a+.1,b-.1,2.55,3.1,y1+.12,1)
                elif fine: pass
                elif bal: window(P,a+.5,b-.7,z+.1,z+2.1,y1,1,L)
                else: window(P,a+.3,b-.3,z+.9,z+2.3,y1,1,L)
                if not(fine and bal) and not(fine and shop and f==0 and ura_(P)): P.front("玄関戸" if bal else "窓",a+.4,a+1.25,z+(.05 if bal else 1),z+2.05,y0-.03,-1)
                if fine and not bal and f<3: ie.ring(lambda m,L: P.poly(m,[(u,y0-k,v) for u,v,k in L]),a+.4,a+1.25,z+1,z+2.05,.075) if not(shop and f==0 and ura_(P)) else 0      # 裏の小窓の枠
            if fine: continue
            if bal and f: P.box("壁_白",x0,x1,y1,y1+1.15,z-.12,z,bottom=True); P.box(wl,x0,x1,y1+1.05,y1+1.15,z,z+1.05)
            if bal: P.box("壁_灰",x0,x1,y0-1.2,y0,z-.12,z,bottom=True) if f else 0
        if shop and floors>3: q=r.uniform(3,min(9,H*.6)); omote.tower(P,x1,x1+.7,y1-.3,y1-.05,H-q-1,H-1,omote.rnd(P,"縦")); r.choice(range(4))
    if L>=3:
        for i in range(max(1,int((x1-x0)/4))): P.box("室外機",x0+1+i*3.6,x0+1.9+i*3.6,y0+.6,y0+1,H,H+.8)
        omote.sides(P,x0,x1,y0,y1,floors,.2,3.05,omote.rnd(P,"横"),True,st); michi.shopfront(P,x0,x1,y1,d/2,random.Random(r.random()),shop); biru.ashi(P,x0,x1,y0,y1,wl,nb,floors,omote.rnd(P,"足もと"),st) if not shop and not office else 0; biru.kaidan(P,x0,x1,y0,y1,d,st,omote.rnd(P,"外階段")) if st else 0
        import uramichi; ro=inside and uramichi.on(P)
        if ro: uramichi.ushiro(P,x0,x1,y0,w,d,nb,floors,H,bal,omote.rnd(P,"裏路地"))
        if inside and not ro and ura.some(P): ura.back(P,x0,x1,y0,d,nb,99 if bal else floors,H,omote.rnd(P,"裏"))
    return x0+.8,y1+.1,min(H-.4,6.2)
def tree(P,x,y,h,r,n=1):
    if getattr(P.M,"L",3)>=3: return michi.leafy(P,x,y,h,r,n)
    P.box("幹",x-.07,x+.07,y-.07,y+.07,0,h*.55)
    for _ in range(9):
        a=r.uniform(.25,.42)*h; u,v,z=x+r.uniform(-.24,.24)*h,y+r.uniform(-.24,.24)*h,h*r.uniform(.5,.92); q=[(u+a*math.cos(t+.3)*.62,v+a*math.sin(t+.3)*.62) for t in(0,1.26,2.51,3.77,5.03)]
        for i in range(5): P.poly("葉",[(*q[i],z),(*q[(i+1)%5],z),(u,v,z+a*.62)]); P.poly("葉",[(*q[(i+1)%5],z),(*q[i],z),(u,v,z-a*.5)])
CARS={"白":(.70,.70,.67),"銀":(.40,.41,.42),"黒":(.028,.028,.032),"青灰":(.13,.18,.24),"赤":(.26,.03,.03),"ベージュ":(.44,.39,.29)}
TRUCKS={"白":(.66,.66,.62),"銀":(.42,.43,.43),"紺":(.05,.075,.13)}
def car(P,x,y,r):
    m=r.choice(("車_白","車_白","車_銀","車_黒","車_青","車_赤")); l=r.uniform(3.4,4.5)/2
    if getattr(P.M,"L",3)>=3 and parts.has("TOWN_軽トラック"):      # 10台に1台ほどは、dotsくんの軽トラック。たいてい白
        k=omote.rnd(P,f"軽トラ{x:.1f}/{y:.1f}")
        if k.random()<.12: N=parts.colors("TOWN_軽トラック","TOWN_軽トラック_塗装",TRUCKS); parts.on(P,N[k.choice((0,0,0,0,1,2))],x,y,turn=k.choice((0,math.pi))+k.uniform(-.04,.04)); return
    if getattr(P.M,"L",3)>=3:                                              # 7種類の車（kuruma.py）。軽の半分は、dotsくんの軽
        q=omote.rnd(P,f"車種{x:.1f}/{y:.1f}"); n,c=kuruma.erabu(q,m)
        if n!="軽" or q.random()<.5 or not parts.has("TOWN_車"): return kuruma.put(P,n,c,x,y,(0 if q.random()<.72 else math.pi)+q.uniform(-.025,.025),q)
    if getattr(P.M,"L",3)>=3 and parts.has("TOWN_車"):      # dotsくんの軽。色は箱の車と同じ割合で、向きは半分ずつ
        q=omote.rnd(P,"車")
        N=parts.colors("TOWN_車","TOWN_車_塗装",CARS); n={"車_白":q.choice((0,0,5)),"車_銀":1,"車_黒":2,"車_青":3,"車_赤":4}[m]; parts.on(P,N[n],x,y,turn=q.choice((0,math.pi))+q.uniform(-.03,.03)); return
    P.box(m,x-.8,x+.8,y-l,y+l,.32,.85); P.box("窓_昼",x-.7,x+.7,y-l*.55,y+l*.75,.85,1.38,m)
    for u in(-.72,.72):
        for v in(-l*.62,l*.62): P.box("タイヤ",x+u-.1,x+u+.1,y+v-.3,y+v+.3,0,.6)
def lot(M,l,L,ps=()):
    """1つの敷地。使い道ごとの建て方は shisetsu.py"""
    shisetsu.lot(M,l,L,ps)
import madori,michi,omote,parts,akichi,ura,ie,ki,biru,shisetsu,saka,kuruma,kabe,niwaki      # michi も kit を使うので、最後に読む
