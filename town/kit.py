"""街の部品。1 = 遠くから見る大きさと屋根、2 = 窓・玄関・ベランダ・室外機、3 = 塀・電柱・木・車・道の線。
   材質ごとに面をためて、ますごとに1つの物にまとめる"""
import math,random
from city import R,G
class Mesh:
    def __init__(s): s.v={}; s.f={}; s.uv={}; s.b={}      # uv は舗装のわだち用（hosou.py）、b は足もとの高さ（壁の汚れと目地が、坂の上でも足もとから始まるように）
    def quad(s,m,P,base=None):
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
def house(P,w,d,r,L):
    a=min(w-1.6,r.uniform(6,9.5)); b=min(d-2.4,r.uniform(6.5,9.5)); x0=-w/2+.8+r.random()*max(0,w-1.6-a); x1=x0+a; y1=d/2-r.uniform(1.4,2.6); y0=max(-d/2+.7,y1-b); wl,rf=r.choice(WALL),r.choice(ROOF); n=2 if r.random()<.88 else 1; z=.45+2.85*n
    P.box("基礎",x0-.03,x1+.03,y0-.03,y1+.03,0,.45); P.box(wl,x0,x1,y0,y1,.45,z); k=r.random(); fine=L>=3; q=omote.rnd(P,"家"); ri=random.Random(q.random())
    if k<.5: h=r.uniform(1.3,2); gable(P,rf,wl,x0,x1,y0,y1,z,h); ie.roof(P,"切妻",rf,x0,x1,y0,y1,z,h,ri) if fine else 0
    elif k<.88: h=r.uniform(1.4,1.9); hip(P,rf,x0,x1,y0,y1,z,h); ie.roof(P,"寄棟",rf,x0,x1,y0,y1,z,h,ri) if fine else 0
    else: P.box(wl,x0,x1,y0,y1,z,z+.45,"屋上")
    if L>=2:
        for f in range(n):
            z0=.45+2.85*f
            for y,o in((y1,1),(y0,-1)):
                x=x0+.6
                while x<x1-1.4: q=r.choice((.8,1.65,1.65)); (glass(P,x,x+q,z0+(.35 if q>1 and r.random()<.35 else 1),z0+2.05,y,o,L,ri,True,(x0,x1)) if r.random()<.8 and not(f==0 and o==1 and x<x0+1.8) else 0); x+=q+r.uniform(.7,1.3)
            for x,o in((x0,-1),(x1,1)):
                y=y0+1
                while y<y1-1.2:
                    if r.random()<.5: P.side("サッシ",y-.05,y+.85,z0+.95,z0+1.9,x+.02*o,o); P.side("窓",y,y+.8,z0+1,z0+1.85,x+.04*o,o); ie.pane(P,y,y+.8,z0+1,z0+1.85,x,o,ri) if fine else 0
                    y+=r.uniform(1.8,2.8)
        P.front("玄関戸",x0+.55,x0+1.45,.45,2.5,y1+.04,1); P.box("壁_灰",x0+.3,x0+1.9,y1,y1+.9,2.65,2.78); P.box("室外機",x1-1.2,x1-.4,y0-.45,y0-.12,.05,.65)
        if n>1 and r.random()<.6: q=min(3.4,a*.5); P.box(wl,x1-q-.3,x1-.3,y1,y1+.95,2.95,3.05); P.box(wl,x1-q-.3,x1-.3,y1+.88,y1+.95,3.05,4.1); glass(P,x1-q,x1-.7,3.35,5.3,y1,1,L,ri,False); ie.balcony(P,x1-q-.3,x1-.3,y1,y1+.95,3.05,ri) if fine else 0
    if L>=3:
        ie.wall(P,x0,x1,y0,y1,n,ri); ie.door(P,x0+.55,x0+1.45,y1+.04,ri)
        wa=r.choice(("塀_ブロック","塀_ブロック","塀_白","生垣")); h=r.uniform(1.1,1.6); t=.45 if wa=="生垣" else .12; g=x0+.2
        G2=min(w/2,g+2)
        for n_,q in enumerate(((-w/2,g,d/2-t,d/2),(G2,w/2,d/2-t,d/2),(-w/2,-w/2+t,-d/2,d/2-(t if wa=="生垣" else 0)))): ki.hedge(P,*q,h,n_) if wa=="生垣" else P.box(wa,*q,0,h)
        ie.gate(P,wa,g+.28,G2-.28,d/2,h,ri) if G2-g>1.6 and g-.0>-w/2 else 0; [ie.cap(P,wa,u,v,d/2-t,d/2,h,ri) for u,v in((-w/2,g),(G2,w/2))]
        if r.random()<.45: tree(P,r.uniform(-w/2+1,w/2-1),y1+.9 if d/2-y1>1.6 else y0-.5,r.uniform(2,4.2),r,.7)
        if w-a>3.4: car(P,(x1+w/2)/2 if w/2-x1>x0+w/2 else (x0-w/2)/2,d/2-2.6,r)
        omote.sides(P,x0,x1,y0,y1,n,.45,2.85,omote.rnd(P,"横"),False); michi.yard(P,x0,x1,y1,d/2,random.Random(r.random()))
    return (x0+x1)/2,y1+.1,z-.4
def block(P,w,d,r,L,floors,shop=False):
    """アパート、マンション、店の入ったビル"""
    x0,x1,y0,y1=-w/2+r.uniform(.3,1.2),w/2-r.uniform(.3,1.2),-d/2+r.uniform(.6,2),d/2-r.uniform(.4,1.4); wl=r.choice(WALL[:5]+["タイル_茶","タイル_灰"]); H=.2+3.05*floors; nb=max(1,int((x1-x0)/3.4)); inside=shop and L>=3; fine=L>=3
    if inside: omote.shops(P,x0,x1,y0,y1,wl,H,nb,omote.rnd(P,"店")); P.poly("屋上",[(x0,y0,H),(x1,y0,H),(x1,y1,H),(x0,y1,H)])
    elif fine: P.side(wl,y0,y1,0,H,x0,-1); P.side(wl,y0,y1,0,H,x1,1); P.front(wl,x0,x1,0,H,y0,-1); P.poly("屋上",[(x0,y0,H),(x1,y0,H),(x1,y1,H),(x0,y1,H)])      # 表の壁は biru.front
    else: P.box(wl,x0,x1,y0,y1,0,H,"屋上")
    for a in((x0,x1,y0,y0+.18),(x0,x1,y1-.18,y1),(x0,x0+.18,y0+.18,y1-.18),(x1-.18,x1,y0+.18,y1-.18)): P.box(wl,*a,H,H+.9)
    if floors>3: q=r.uniform(2.4,3.6); u=r.uniform(x0+2,x1-2-q) if x1-x0>q+4 else x0; P.box(wl,u,u+q,y0+1,y0+1+q,H,H+2.7,"屋上")
    if L>=2:
        s=(x1-x0)/nb; bal=not shop or r.random()<.35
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
                if not(fine and bal): P.front("玄関戸" if bal else "窓",a+.4,a+1.25,z+(.05 if bal else 1),z+2.05,y0-.03,-1)
                if fine and not bal and f<3: ie.ring(lambda m,L: P.poly(m,[(u,y0-k,v) for u,v,k in L]),a+.4,a+1.25,z+1,z+2.05,.075) if not shop or f else 0      # 裏の小窓の枠
            if fine: continue
            if bal and f: P.box("壁_白",x0,x1,y1,y1+1.15,z-.12,z,bottom=True); P.box(wl,x0,x1,y1+1.05,y1+1.15,z,z+1.05)
            if bal: P.box("壁_灰",x0,x1,y0-1.2,y0,z-.12,z,bottom=True) if f else 0
        if shop and floors>3: q=r.uniform(3,min(9,H*.6)); omote.tower(P,x1,x1+.7,y1-.3,y1-.05,H-q-1,H-1,omote.rnd(P,"縦")); r.choice(range(4))
    if L>=3:
        for i in range(max(1,int((x1-x0)/4))): P.box("室外機",x0+1+i*3.6,x0+1.9+i*3.6,y0+.6,y0+1,H,H+.8)
        omote.sides(P,x0,x1,y0,y1,floors,.2,3.05,omote.rnd(P,"横")); michi.shopfront(P,x0,x1,y1,d/2,random.Random(r.random()),shop)
        if inside and ura.some(P): ura.back(P,x0,x1,y0,d,nb,99 if bal else floors,H,omote.rnd(P,"裏"))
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
    if getattr(P.M,"L",3)>=3 and parts.has("TOWN_車"):      # dotsくんの軽。色は箱の車と同じ割合で、向きは半分ずつ
        q=omote.rnd(P,"車")
        N=parts.colors("TOWN_車","TOWN_車_塗装",CARS); n={"車_白":q.choice((0,0,5)),"車_銀":1,"車_黒":2,"車_青":3,"車_赤":4}[m]; parts.on(P,N[n],x,y,turn=q.choice((0,math.pi))+q.uniform(-.03,.03)); return
    P.box(m,x-.8,x+.8,y-l,y+l,.32,.85); P.box("窓",x-.7,x+.7,y-l*.55,y+l*.75,.85,1.38,m)
    for u in(-.72,.72):
        for v in(-l*.62,l*.62): P.box("タイヤ",x+u-.1,x+u+.1,y+v-.3,y+v+.3,0,.6)
def lot(M,l,L,ps=()):
    x,y,w,d,_,z,seed,face=l; r=R(seed); P=Put(M,x,y,face); e=None
    if z=="公園":
        P.box("芝",-w/2,w/2,-d/2,d/2,0,.05); [tree(P,r.uniform(-w/2+2,w/2-2),r.uniform(-d/2+2,d/2-2),r.uniform(5,10),r,.25) for _ in range(int(w*d/(60 if L>1 else 110)))]
        if L>1: P.box("土",-w*.22,w*.22,-d*.2,d*.2,.05,.07); P.box("看板_青",-1.2,1.2,-.4,.4,1.6,1.7); P.box("鉄",-1.1,-1,-.3,-.2,0,1.6); P.box("鉄",1,1.1,.2,.3,0,1.6)
    elif z=="学校": P.box("土",-w/2,w/2,-d/2,d/2,0,.04); block(Put(M,x,y-d*.28*face,face),w*.85,min(14,d*.4),r,L,3)
    elif z=="神社":
        P.box("土",-w/2,w/2,-d/2,d/2,0,.04); [tree(P,r.uniform(-w/2+2,w/2-2),r.uniform(-d/2+2,d*.1),r.uniform(7,13),r,.25) for _ in range(int(w*d/70))]; P.box("木",-3,3,-4,2,.5,3.4); hip(P,"屋根_青",-3,3,-4,2,3.4,2.4,1)
        for u in(-1.6,1.6): P.box("朱",u-.13,u+.13,d/2-2.1,d/2-1.8,0,3.4)
        P.box("朱",-2.3,2.3,d/2-2.1,d/2-1.8,3.3,3.55); P.box("朱",-1.7,1.7,d/2-2.05,d/2-1.85,2.7,2.85)
    elif z=="団地": block(P,w,d,r,L,r.choice((4,5,5)))
    else:
        h=tall(x,y); q=r.random(); k,o=akichi.pick(P,w,d,z)
        if k: (akichi.parking(P,w,d,o,L,car) if k=="駐車場" else akichi.vacant(P,w,d,o,L) if k=="空き地" else akichi.field(P,w,d,o,L)); return
        v=akichi.width(P,d/2,x,y,face); top=3 if v<5 else 5 if v<7 else 8 if v<10 else 99      # 高い建物は広い道に面する
        if z=="住宅": e=house(P,w,d,r,L) if q<.8 or w<9 else block(P,w,d,r,L,2 if q<.93 else 3)
        elif z=="商店街": e=block(P,w,d,r,L,max(2,min(7,top,round(h/3.05*r.uniform(1,2.1)))),q<.75) if q<.82 else house(P,w,d,r,L)
        else: block(P,w,d,r,L,max(3,min(top+omote.rnd(P,"高さ").choice((-1,0,0,1)),round(h/3.05*r.uniform(.7,1.7)))),True)
    if e and L>=3 and ps: michi.drop(M,P,*e,ps)
import michi,omote,parts,akichi,ura,ie,ki,biru      # michi も kit を使うので、最後に読む
