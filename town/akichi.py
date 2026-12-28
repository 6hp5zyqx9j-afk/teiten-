"""建物の無い敷地。月ぎめの駐車場、土管のある空き地、家のあいだの小さな畑。並びすぎた家と店に、すき間と空を作る"""
import math,random
import michi,omote,senro
def width(P,face_y,x,y,face):
    """敷地の前の道の幅"""
    import city
    return min(((abs(q-(y+face*face_y)),w) for q,w in city.lines("y")))[1]
def pick(P,w,d,z):
    r=omote.rnd(P,"空き"); q=r.random()
    if not 8<=w<=34 or d<9: return None,r
    a,b,c={"住宅":(.040,.028,.014),"商店街":(.060,.022,0),"繁華街":(.040,.008,0)}.get(z,(0,0,0))
    return ("駐車場" if q<a else "空き地" if q<a+b else "畑" if q<a+b+c else None),r
def net(P,x0,y0,x1,y1,h=1.25):
    """金網のフェンス。ブロック2段の上に立つ"""
    l=math.hypot(x1-x0,y1-y0); n=max(1,round(l/2)); f=lambda k,z:(x0+(x1-x0)*k,y0+(y1-y0)*k,z); a,b=min(x0,x1)-.06,max(x0,x1)+.06; c,e=min(y0,y1)-.06,max(y0,y1)+.06; P.box("塀_ブロック",a,b,c,e,0,.4)
    for i in range(n+1): michi.bar(P,"柵",f(i/n,.4),f(i/n,.4+h),.022,5)
    for z in(.46,.4+h-.03): michi.bar(P,"柵",f(0,z),f(1,z),.015,4)
    s=.27; m=int(l/s); k=h/l
    for i in range(-int(h/s),m):
        for g in(0,1):
            a0,b0=i*s/l,i*s/l+k; t0,t1=max(0,-a0/k),min(1,(1-a0)/k)
            if t1>t0: u,v=a0+k*t0,a0+k*t1; michi.bar(P,"柵",f(1-u if g else u,.4+h*t0),f(1-v if g else v,.4+h*t1),.003,3)
def weeds(P,x0,x1,y0,y1,n,r,k=1):
    for _ in range(n): senro.tuft(P,r.uniform(x0,x1),r.uniform(y0,y1),r,k)
def edges(P,a,b,c,r,n):
    """塀の足もとに、線のように生える草"""
    for _ in range(n):
        q=r.random(); x,y=(r.choice((a+.2,b-.2)),r.uniform(c,-c)) if q<.6 else (r.uniform(a,b),c+.2); senro.tuft(P,x+r.gauss(0,.06),y+r.gauss(0,.06),r,.8)
def parking(P,w,d,r,L,car):
    a,b,c,e=-w/2+.1,w/2-.1,-d/2+.1,d/2; P.box("道_古い",a,b,c,e,-.04,.012); y0,y1=c+.5,c+5.3; n=max(2,int((b-a-.8)/2.5)); s=(b-a-.8)/n
    for i in range(n+1): x=a+.4+s*i; P.poly("線",[(x-.05,y0,.019),(x+.05,y0,.019),(x+.05,y1,.019),(x-.05,y1,.019)])
    for i in range(n):
        x=a+.4+s*(i+.5)
        if L>=3: [P.box("側溝",x+u-.28,x+u+.28,y0+.62,y0+.76,0,.13) for u in(-.5,.5)]
        if r.random()<.58: car(P,x+r.uniform(-.12,.12),y0+2.75+r.uniform(-.1,.2),random.Random(r.random()))
    if e-y1>7.6:                                                          # 奥行きがあれば、片側にも縦に止める
        for k in range(int((e-y1-2.4)/5.2)):
            y=y1+3.2+k*5.2
            if r.random()<.6: car(P,a+1.5,y,random.Random(r.random()))
    if L<3: return
    for i in range(r.randint(2,4)): x=r.uniform(a+1,b-3); g=.0147+.0004*i; y=r.uniform(c+1,e-2); q=r.uniform(.8,2.4); P.poly("道_継ぎ",[(x,y,g),(x+q,y+.1,g),(x+q,y+1,g),(x,y+.9,g)])      # つぎはぎ
    net(P,a,c,b,c); net(P,a,c,a,e-.3); net(P,b,c,b,e-.3); edges(P,a,b,c,r,int(w+d)*2)
    x=b-.55; [michi.bar(P,"鉄_灰",(x+u,e-.5,0),(x+u,e-.5,2.75),.03,6) for u in(-.42,.42)]; m=r.choice(("看板_白","看板_青","看板_黄")); P.box(m,x-.55,x+.55,e-.54,e-.46,1.45,2.75,bottom=True); i=r.choice(omote.INK[m]); h=.20; t="パーキング"; omote.text(P,i,t,x+omote.width(t,h)/2,2.62,h,e-.455); [P.front(i,x-.42,x+.42,z,z+.02,e-.455) for z in(2.25,2.05,1.85)]; P.front("看板_赤",x-.42,x+.42,1.55,1.72,e-.455)      # 看板。細かい字は線だけ
    for u in(a+.35,a+.35+min(3.4,w*.3)): senro.stripe(P,u,e-.45,.045,0,.75,.19,8)       # 入口の杭と、たるんだ鎖
    p,q=a+.35,a+.35+min(3.4,w*.3); C=[(p+(q-p)*k/8,e-.45,.66-.18*4*(k/8)*(1-k/8)) for k in range(9)]; [michi.bar(P,"車_銀",u,v,.009,4) for u,v in zip(C,C[1:])]
    michi.drum(P,"鉄_灰",a+.5,c+.5,.06,.045,0,4.4,8); michi.bar(P,"鉄_灰",(a+.5,c+.5,4.35),(a+1.2,c+1.2,4.6),.025,5); P.box("看板_白",a+1.0,a+1.4,c+1.0,c+1.4,4.55,4.63,bottom=True)
def pipe(P,x,y,z,ang,l,r1,m="側溝",n=20):
    """土管。中が空いていて、向こうが見える"""
    c,s=math.cos(ang),math.sin(ang); r0=r1*.82; f=lambda u,k,R:(x+u*c-R*math.cos(k)*s,y+u*s+R*math.cos(k)*c,z+r1+R*math.sin(k))
    for i in range(n):
        k0,k1=2*math.pi*i/n,2*math.pi*(i+1)/n
        for R,g in((r1,1),(r0,-1)): P.poly(m if g>0 else "壁_灰",[f(-l/2,k0,R),f(l/2,k0,R),f(l/2,k1,R),f(-l/2,k1,R)][::-g])
        for u,g in((-l/2,1),(l/2,-1)): P.poly(m,[f(u,k0,r0),f(u,k0,r1),f(u,k1,r1),f(u,k1,r0)][::g])
def vacant(P,w,d,r,L):
    a,b,c,e=-w/2+.1,w/2-.1,-d/2+.1,d/2; P.box("土",a,b,c,e-.1,-.04,.02)
    if L<3: P.poly("芝",[(a+1,c+1,.03),(b-1,c+1,.03),(b-1,e-2,.03),(a+1,e-2,.03)]); return
    n=11; m=9; H=lambda x,y: .03+.10*(math.sin(x*.9+P.x)*math.cos(y*.7+P.y)+.6)*min(1,(x-a)/1.5,(b-x)/1.5,(y-c)/1.5,(e-y)/1.5); X=[a+(b-a)*i/n for i in range(n+1)]; Y=[c+(e-.2-c)*j/m for j in range(m+1)]
    for i in range(n):
        for j in range(m): P.poly("土",[(x,y,H(x,y)) for x,y in((X[i],Y[j]),(X[i+1],Y[j]),(X[i+1],Y[j+1]),(X[i],Y[j+1]))])
    for _ in range(min(380,int(w*d*2.2))):
        x,y=r.uniform(a,b),r.uniform(c,e-.3); path=abs(x-(.25*w*math.sin(y*.35)))
        if path>.55 or r.random()<.12: senro.tuft(P,x,y,r,r.choice((.8,1,1.2,1.9 if path>2 else 1)))
    if w>9 and r.random()<.7:                                            # 積まれた土管
        t=r.uniform(-.3,.3); x,y=r.uniform(-w*.18,w*.18),c+min(4.2,d*.36); R=r.uniform(.42,.52); D=2*R+.02; [pipe(P,x-u*math.sin(t),y+u*math.cos(t),z,t,2.3,R) for u,z in((-D/2,.03),(D/2,.03),(0,.03+D*.866))]
    else: P.box("側溝",-w*.2,w*.12,c+1.5,c+4.5,0,.16); P.box("塀_ブロック",-w*.2,-w*.2+.15,c+1.5,c+3.8,0,.55)      # 家のあとの基礎
    if r.random()<.5: michi.leafy(P,r.choice((a+1.3,b-1.3)),c+1.4,r.uniform(3.2,5),r,.45)
    k=max(3,round(w/2.1)); Q=[a+.1+(b-a-.2)*i/k for i in range(k+1)]      # 表の杭と針金。1か所だけ抜けている
    gap=r.randrange(k)
    for i,x in enumerate(Q): t=r.uniform(-.05,.05); michi.bar(P,"枕木",(x,e-.35,0),(x+t,e-.35+t*.5,r.uniform(.85,1.05)),.045,6)
    for i in range(k):
        if i!=gap: [michi.bar(P,"鉄",(Q[i],e-.35,z),(Q[i+1],e-.35,z-r.uniform(0,.06)),.005,3) for z in(.4,.78)]
    x=Q[1 if gap!=1 else 2]+.7; P.box("木",x-.04,x+.04,e-.6,e-.53,0,1.7); P.box("看板_白",x-.45,x+.45,e-.53,e-.50,1.05,1.65,bottom=True); [P.front(m,x-.36,x+q,z,z+.03,e-.495) for m,z,q in(("看板_赤",1.5,.36),("鉄",1.36,.30),("鉄",1.24,.34),("鉄",1.13,.1))]
def field(P,w,d,r,L):
    """畑。畝ごとに違う菜っぱ"""
    a,b,c,e=-w/2+.3,w/2-.3,-d/2+.3,d/2-.5; P.box("土",a-.2,b+.2,c-.2,e+.4,-.04,.02); n=max(3,int((b-a)/1.15)); s=(b-a)/n
    for i in range(n):
        x=a+s*(i+.5); T=[(x-.38,0),(x-.22,.17),(x+.22,.17),(x+.38,0)]
        for (u,p),(v,q) in zip(T,T[1:]): P.poly("土",[(u,c,p),(v,c,q),(v,e,q),(u,e,p)][::-1])
        if L<3: continue
        k=r.choice((0,0,1,1,2,3)); y=c+.3
        while y<e-.2:
            if k==0: michi.bush(P,x,y,.16,r.uniform(.15,.21),r,6,r.choice(("葉","葉_明"))); y+=.55
            elif k==1: michi.bush(P,x+r.uniform(-.04,.04),y,.14,r.uniform(.10,.14),r,6,"葉_明"); y+=.38
            elif k==2: [michi.bar(P,"葉",(x+u,y+r.uniform(-.03,.03),.15),(x+u+r.uniform(-.06,.06),y+r.uniform(-.06,.06),r.uniform(.42,.6)),.009,3) for u in(-.05,0,.05)]; y+=.17      # ネギ
            else: y+=9                                                    # 何も植えていない畝
    if L<3: return
    weeds(P,a,b,c,e,int(w*d*.2),r,.7); x=r.choice((a+.7,b-.7)); P.box("壁_灰",x-.6,x+.6,c,c+1.2,.05,1.9); P.poly("屋根_灰",[(x-.7,c-.1,1.9),(x+.7,c-.1,1.9),(x+.7,c+1.35,2.08),(x-.7,c+1.35,2.08)]); P.front("シャッター",x-.45,x+.45,.1,1.75,c+1.205)
    michi.drum(P,"看板_青",x+(1.0 if x<0 else -1.0),c+.6,.29,.29,0,.88,14); [P.box("側溝",u,u+.4,e+.15,e+.3,0,.12) for u in [a+.42*i for i in range(int((b-a)/.42))] if abs(u)>.7]
