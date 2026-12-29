"""敷地の使い道ごとの建て方。家と店とビルは kit.py と biru.py、空き地と駐車場は akichi.py、梨園と田畑は doboku.py。学校、神社、寺、工場、病院、駅前広場などは、ここで作る
   関数はどれも f(P,l,w,d,r,L)。P は敷地のまん中（+y が道の側）、l は敷地のデータ、w と d は間口と奥行、r は乱数、L は細かさ"""
import math,random,city,kit,michi,akichi,omote,doboku,parts,share,senro,tenpo,yuya
from city import R
C={"浴室タイル":(.60,.66,.66),"浴室床":(.36,.46,.50),"湯":(.20,.46,.44),"板_脱衣":(.30,.175,.085),"空_上":(.13,.32,.55),"空_中":(.24,.46,.64),"空_下":(.45,.62,.70),"山_遠":(.13,.24,.40),"山_近":(.07,.16,.15),"壁画_緑":(.10,.23,.08),"壁画_明":(.20,.32,.10),"板壁":(.115,.078,.050),"鉄板_灰":(.40,.41,.40),"鉄板_青":(.10,.17,.24),"鉄板_緑":(.13,.22,.17),"銅板":(.16,.29,.24),"墓石":(.27,.27,.27),"芝生":(.09,.14,.045),"校庭":(.235,.185,.125),"バス_白":(.62,.60,.52),"バス_緑":(.05,.20,.10),"消防":(.42,.02,.015),"青緑":(.06,.20,.22)}
SIDING={"浴室タイル":.108,"板壁":.18,"鉄板_灰":.34,"鉄板_青":.34,"鉄板_緑":.34}
def at(P,x,y,a=0.): q=kit.Put(P.M,*P.p(x,y,0)[:2],math.atan2(P.s,P.c)+a,P.z); q.era=getattr(P,"era",1990); return q
def ground(P,m,x0,x1,y0,y1,z=.02): P.poly(m,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)])
def trees(P,L,pts,r,h=(4,8),kind=None):
    for x,y in pts: a=P.p(x,y,0); (doboku.far_tree(P.M,*a,r.uniform(*h),r) if L<3 else michi.leafy(P,x,y,r.uniform(*h),r,1,kind))
def fence(M,l,L,r,kind="網",gate=5.,h=1.3):
    """敷地のふちの囲い。道の側に、出入り口を1つあける"""
    if L<2: return
    p=l["p"]; x,y,a,w,d=l["r"]; F=(x-math.sin(a)*d/2,y+math.cos(a)*d/2); z=l["z"]; N=(-math.sin(a),math.cos(a)); E=[]
    for u,v in zip(p,p[1:]+p[:1]):
        n=math.dist(u,v); c,e=((v[0]-u[0])/n,(v[1]-u[1])/n) if n>1e-6 else (1,0); k=c*N[0]+e*N[1]; f=c*N[1]-e*N[0]; o=((u[0]-F[0])*e-(u[1]-F[1])*c)/(N[0]*e-N[1]*c) if abs(k)<.9 and n>1e-6 else 99      # 正面へまっすぐ進んで、ふちに当たるまで
        q=(F[0]+N[0]*o,F[1]+N[1]*o); t=(q[0]-u[0])*c+(q[1]-u[1])*e; E.append((o if -.01<=t<=n+.01 and o>-2 else 99,t,q))
    g=min(E,key=lambda t:t[0])[2]
    for u,v in zip(p,p[1:]+p[:1]):
        n=math.dist(u,v)
        if n<.4: continue
        P=kit.Put(M,*u,math.atan2(v[1]-u[1],v[0]-u[0]),z); t=(g[0]-u[0])*P.c+(g[1]-u[1])*P.s; o=abs(-(g[0]-u[0])*P.s+(g[1]-u[1])*P.c); G=senro.clear(0,n,[(t-gate/2,t+gate/2)]) if o<1.6 and -gate/2<t<n+gate/2 else [(0,n)]
        for c,e in G:
            if kind=="網" and L>=3: akichi.net(P,c,.12,e,.12,h)
            elif kind=="生垣" and L>=3: import ki; ki.hedge(P,c,e,.05,.5,h,round(u[0]*7+u[1]))
            elif kind=="柵": P.box("塀_ブロック",c,e,.05,.17,-.1,.45); doboku.fence(P,c,e,.11,h) if L>=3 else 0
            else: P.box({"生垣":"生垣","網":"塀_ブロック"}.get(kind,kind),c,e,.05,.19,-.1,h if kind!="網" else .4)
def gate(P,y,w=5.,m="塀_ブロック",h=1.7):
    for s in(-1,1): P.box(m,s*w/2-.3,s*w/2+.3,y-.45,y+.05,0,h); P.box("側溝",s*w/2-.36,s*w/2+.36,y-.5,y+.1,h,h+.08,bottom=True)
def gablebox(P,m,rf,x0,x1,y0,y1,h,k,e=.4): P.box(m,x0,x1,y0,y1,0,h); kit.gable(P,rf,m,x0,x1,y0,y1,h,k,e)
def chimney(P,x,y,h,r0,r1,m="煉瓦",top="煉瓦",n=16):
    k=max(4,round(h/3))
    for i in range(k): f=lambda j:r0+(r1-r0)*j/k; michi.drum(P,m if i<k-2 else top,x,y,f(i),f(i+1),h*i/k,h*(i+1)/k,n,i==k-1)
    for i in range(3,k,3): z=h*i/k; q=r0+(r1-r0)*i/k; michi.drum(P,"鉄",x,y,q+.03,q+.03,z-.05,z+.05,n,False)
    [P.box("鉄",x-.2,x+.2,y+r0*1.0+.06-(r0-r1)*z/h,y+r0+.09-(r0-r1)*z/h,z,z+.03) for z in [1.5+.45*i for i in range(int((h-2)/.45))]]
def saw(P,m,x0,x1,y0,y1,h,r,L,step=7.):
    """のこぎり屋根。北の窓から、やわらかい明かりを入れる"""
    n=max(1,round((y1-y0)/step)); s=(y1-y0)/n; k=2.6; P.box(m,x0,x1,y0,y1,0,h,"屋根_灰")
    for i in range(n):
        a,b=y0+s*i,y0+s*(i+1); P.poly("窓",[(x1,a+.02,h+.5),(x0,a+.02,h+.5),(x0,a+.02,h+k-.15),(x1,a+.02,h+k-.15)]); P.poly(m,[(x1,a,h),(x0,a,h),(x0,a,h+.5),(x1,a,h+.5)]); P.poly("屋根_黒",[(x0-.2,a-.15,h+k+.02),(x1+.2,a-.15,h+k+.02),(x1+.2,b,h+.02),(x0-.2,b,h+.02)][::-1]); P.poly("屋根_黒",[(x0-.2,a-.15,h+k),(x1+.2,a-.15,h+k),(x1+.2,b,h),(x0-.2,b,h)]); P.poly("サッシ",[(x1,a+.01,h+k-.15),(x0,a+.01,h+k-.15),(x0,a-.15,h+k+.02),(x1,a-.15,h+k+.02)])
        for x in(x0,x1): T=[(x,a,h),(x,b,h),(x,a,h+k)]; P.poly(m,T); P.poly(m,T[::-1])
        if L>=2:
            q=x0+1.6
            while q<x1: P.box("サッシ",q-.03,q+.03,a-.0,a+.05,h+.5,h+k-.15); q+=1.6
def windows(P,x0,x1,y0,y1,z,h,step,L,side=True,m="窓_昼"):
    """四角い建物のまわりの窓。窓_昼 は、夜に人がいない建物（学校、園、工場）の窓。見た目は同じで、夜の写真で灯らない"""
    if L<2: return
    for y,o in((y1,1),(y0,-1)):
        q=x0+.7
        while q+step*.6<x1-.4: P.front("サッシ",q-.06,q+step*.6+.06,z-.06,z+h+.06,y+.02*o,o); P.front(m,q,q+step*.6,z,z+h,y+.035*o,o); P.front("サッシ",q+step*.3-.03,q+step*.3+.03,z,z+h,y+.05*o,o); q+=step
    if side:
        for x,o in((x0,-1),(x1,1)):
            q=y0+.9
            while q+step*.6<y1-.4: P.side("サッシ",q-.06,q+step*.6+.06,z-.06,z+h+.06,x+.02*o,o); P.side(m,q,q+step*.6,z,z+h,x+.035*o,o); q+=step
def cross_sign(P,x,y,z,m,k=.5): P.front(m,x-k*.18,x+k*.18,z-k*.55,z+k*.55,y); P.front(m,x-k*.55,x+k*.55,z-k*.18,z+k*.18,y+.002)
def cars(P,x0,x1,y0,y1,r,L,fill=.45):
    """区切り線のある駐車場。車は一部だけ"""
    ground(P,"道_古い",x0,x1,y0,y1,.015); n=int((x1-x0)/2.5); y=y0+.6; 
    while y+5<y1:
        for i in range(n+1):
            x=x0+2.5*i
            if L>=2: P.poly("線",[(x-.05,y,.022),(x+.05,y,.022),(x+.05,y+4.8,.022),(x-.05,y+4.8,.022)])
            if i<n and L>=2 and r.random()<fill: kit.car(P,x+1.25,y+2.5+r.uniform(-.15,.15),random.Random(r.random()))
        y+=10.6 if (y-y0)%21<10.6 else 16
def pole_sign(P,x,y,r,s,h=8.,w=1.9,m=None):
    m=m or r.choice(("看板_白","看板_青","看板_黄","看板_緑")); [P.box("鉄_灰",x+u-.09,x+u+.09,y-.09,y+.09,0,h) for u in(-w*.35,w*.35)]; P.box(m,x-w,x+w,y-.18,y+.18,h-2.3,h,bottom=True); i=r.choice(omote.INK[m]); k=min(.8,(2*w-.4)/(len(s)*.98))
    for o in(1,-1): Q=at(P,x,y,0 if o>0 else math.pi); omote.text(Q,i,s,omote.width(s,k)/2,h-.75,k,.185)
def bus(P,x,y,a=0.):
    def make(Q):
        Q.box("バス_白",-1.2,1.2,-4.6,4.6,.42,1.25); Q.box("バス_緑",-1.21,1.21,-4.61,4.61,.95,1.2); Q.box("バス_白",-1.2,1.2,-4.6,4.6,2.3,2.95); Q.box("窓",-1.17,1.17,-4.57,4.57,1.25,2.3); [Q.box("バス_白",*sorted((s*1.15,s*1.2)),y_-.06,y_+.06,1.25,2.3) for s in(-1,1) for y_ in(-4.5,-3,-1.5,0,1.5,3,4.5)]; Q.front("看板_白",-.7,.7,2.42,2.8,4.61,1)
        for u in(-1.05,1.05):
            for v in(-2.6,2.9): [Q.poly("タイヤ",[(u*1.155,v+.48*math.cos(.524*i),.48+.48*math.sin(.524*i)) for i in range(12)][::k]) for k in(1,-1)]
        Q.box("タイヤ",-1.1,1.1,-3.9,3.9,.3,.42)
    share.put(P,"バス",make,x,y,0,a)
# ---- 毎日の暮らしの建物
def ie_(P,l,w,d,r,L):
    P.dz=0; e=kit.house(P,min(w,17),d,r,L)
    if L>=3 and l.get("st")=="空き家": akichi.weeds(P,-w/2+.4,w/2-.4,-d/2+.3,d/2-.3,int(w*d*.35),R("荒れ",l["s"]),1)
    return e
def nouka(P,l,w,d,r,L):
    """農家。大きな母屋、白壁の蔵、納屋、広い前庭と柿の木"""
    if w*d<420 or min(w,d)<15: return kit.house(P,min(w,16),d,r,L)
    P.era=1920; s=r.choice((-1,1)); H=at(P,s*(w/2-9.5),-d/2+8.5+max(0,(d-26)*.25)); a,b=7.2,4.4; ground(P,"土",-w/2+.6,w/2-.6,-d/2+.6,d/2-.2,.005)
    H.box("基礎",-a-.05,a+.05,-b-.05,b+.05,0,.4); H.box("板壁",-a,a,-b,b,.4,1.5); H.box("壁_クリーム",-a+.01,a-.01,-b+.01,b-.01,1.5,3.4); windows(H,-a+.2,a-.2,-b,b,.6,1.9,2.7,L); [H.poly("屋根_灰",q) for q in([(-a-.9,b+1.3,2.75),(a+.9,b+1.3,2.75),(a+.9,b-.1,3.35),(-a-.9,b-.1,3.35)],[(a+.9,-b-1.3,2.75),(-a-.9,-b-1.3,2.75),(-a-.9,-b+.1,3.35),(a+.9,-b+.1,3.35)])]
    H.box("壁_白",-a+1.2,a-1.2,-b+1,b-1,3.3,4.7); kit.gable(H,"屋根_灰","壁_白",-a+1.2,a-1.2,-b+1,b-1,4.7,2.3,.8)
    if L>=3: import ie; ie.roof(H,"切妻","屋根_灰",-a+1.2,a-1.2,-b+1,b-1,4.7,2.3,R("農家",l["s"]),.8); michi.pots(H,-a+1,a-4,b+.7,r)
    K=at(P,-s*(w/2-4.2),-d/2+5.2); K.box("板壁",-2.4,2.4,-3.2,3.2,0,1.3); K.box("壁_白",-2.38,2.38,-3.18,3.18,1.3,4.8); kit.gable(K,"屋根_黒","壁_白",-2.38,2.38,-3.18,3.18,4.8,1.5,.55); K.front("玄関戸",-.8,.8,.2,2.2,3.21); K.box("屋根_黒",-1.2,1.2,3.2,4.0,2.4,2.5,bottom=True); K.front("玄関戸",-.4,.4,3.3,4.1,3.2)
    if d>24: N=at(P,-s*(w/2-4.5),d/2-6.5); N.box("板壁",-3.6,3.6,-2.8,2.8,0,2.9); kit.gable(N,"屋根_茶","板壁",-3.6,3.6,-2.8,2.8,2.9,1.3,.5); N.front("鉄",-2.4,1.2,.05,2.4,2.82); kit.car(P,s*(w/2-9),d/2-5,r)
    trees(P,L,[(r.uniform(-w/2+1.5,w/2-1.5),r.choice((-d/2+1.3,d/2-2.2))) for _ in range(int(w/6))],r,(3.5,7)); fence(P.M,l,L,r,r.choice(("生垣","生垣","塀_白","塀_ブロック")),4.6,1.5)
def biru(P,l,w,d,r,L,fl,shop):
    """道の側に寄せて建て、余った奥は駐車場"""
    W,D=min(w,38),min(d,17+r.uniform(0,3)); Q=at(P,(w-W)/2*r.choice((-1,1)),(d-D)/2); Q.d=D
    if w>W+4 or d>D+7: ground(P,"道_古い",-w/2+.2,w/2-.2,-d/2+.2,d/2-.2,.004); cars(P,-w/2+.6,w/2-.6,-d/2+.4,d/2-D-1,r,L,.4) if d>D+7 else cars(P,*((-w/2+.4,w/2-W-.6) if Q.p(0,0,0)!=P.p(0,(d-D)/2,0) and (Q.x-P.x)*P.c+(Q.y-P.y)*P.s>0 else (-w/2+W+.6,w/2-.4)),-d/2+.4,d/2-1,r,L,.4)
    if l.get("st")=="閉店": Q.shut=True
    return kit.block(Q,W,D,r,L,max(1,fl),shop)
def koba(P,l,w,d,r,L):
    """町工場。古いのは、のこぎり屋根"""
    W,D=min(w-1.6,34),min(d-5,40); y1=d/2-4.2; y0=y1-D; m=r.choice(("鉄板_灰","鉄板_青","鉄板_緑","鉄板_灰")); h=r.uniform(4.6,6.2); ground(P,"道_古い",-w/2+.2,w/2-.2,-d/2+.2,d/2,.005)
    if W<4 or D<4: return biru(P,l,w,d,r,L,2,True)
    if l.get("y",1990)<1978 and D>10: saw(P,r.choice(("板壁","鉄板_灰","壁_灰")),-W/2,W/2,y0,y1,4.4,r,L,6.5)
    else: gablebox(P,m,r.choice(("屋根_灰","屋根_青","屋根_茶")),-W/2,W/2,y0,y1,h,W*.09 if W<D else D*.09,.3)
    k=min(4.4,W*.45); s=r.choice((-1,1)); c=s*(W/2-k/2-.7); P.front(r.choice(("シャッター","シャッター_緑","鉄")),c-k/2,c+k/2,.03,3.9,y1+.03) if r.random()<.7 else P.front("電線",c-k/2,c+k/2,.03,3.9,y1+.03); P.front("玄関戸",-s*(W/2-1.2)-.45,-s*(W/2-1.2)+.45,.05,2.1,y1+.03)
    windows(P,-W/2+.3,W/2-.3,y0,y1,h-1.6 if h>5 else 2.9,1.0,2.4,L) if L>=2 else 0
    if L>=3: [michi.drum(P,r.choice(("看板_青","橙","鉄")),x,y1+.6,.29,.29,0,.88,12) for x in [-s*(W/2-2.6)+.65*i for i in range(r.randint(0,4))]]; kit.car(P,-s*(W/2-3.2),d/2-2.4,r); akichi.weeds(P,-w/2+.2,w/2-.2,-d/2+.2,y0-.1,int(w*1.5),r)
def souko(P,l,w,d,r,L):
    W,D=min(w*.72,70),min(d*.62,60); y0=-d/2+3; h=r.uniform(8,11); m=r.choice(("鉄板_灰","鉄板_青","壁_白","鉄板_灰")); ground(P,"道_古い",-w/2+.2,w/2-.2,-d/2+.2,d/2,.005); gablebox(P,m,"屋根_灰",-W/2,W/2,y0,y0+D,h,2.2,.3); y1=y0+D; n=int(W/6.5); P.box("側溝",-W/2+1,W/2-1,y1,y1+2.2,0,1.1); P.box("屋根_灰",-W/2,W/2,y1,y1+4.6,5.2,5.4,bottom=True)
    for i in range(n): x=-W/2+W*(i+.5)/n; P.front(r.choice(("シャッター","シャッター","電線")),x-1.9,x+1.9,1.15,4.7,y1+.04)
    for i in range(int(n*.7)): x=-W/2+W*(r.randrange(n)+.5)/n; P.box(r.choice(("鉄板_青","車_白","鉄板_灰")),x-1.2,x+1.2,y1+2.3,y1+8.5,1.05,3.5,bottom=True); P.box(r.choice(("車_白","車_青")),x-1.1,x+1.1,y1+8.6,y1+10.4,.5,2.7); [P.box("タイヤ",x+u-.2,x+u+.2,y-.45,y+.45,0,.9) for u in(-.95,.95) for y in(y1+3.4,y1+9.4)]
    if d-D>34: cars(P,-w/2+2,-w/2+2+2.5*int(w*.4/2.5),d/2-8,d/2-1.5,r,L)
    fence(P.M,l,L,r,"柵",9); trees(P,L,[(x,d/2-1) for x in range(int(w*.12),int(w/2-2),7)],r,(4,7))
def okiba(P,l,w,d,r,L):
    ground(P,"砕石",-w/2+.3,w/2-.3,-d/2+.3,d/2-.3,.01)
    for _ in range(int(w*d/60)):
        x,y=r.uniform(-w/2+3,w/2-3),r.uniform(-d/2+3,d/2-6); k=r.random()
        if k<.4: [P.box("側溝",x-1.2,x+1.2,y-.5+.0,y+.5,.02+.3*i,.27+.3*i,bottom=True) for i in range(r.randint(1,4))]
        elif k<.7: [michi.bar(P,"橙" if r.random()<.2 else "鉄_灰",(x-2,y+.12*i-.4,.06+.1*j),(x+2,y+.12*i-.4,.06+.1*j),.045,6) for i in range(7) for j in range(3)]
        elif k<.9: michi.drum(P,"土",x,y,2.2,.3,0,1.4,10)
        else: P.box(r.choice(("鉄板_青","鉄板_緑","車_白")),x-3,x+3,y-1.2,y+1.2,.1,2.6)
    P.box("壁_クリーム",-w/2+1,-w/2+6.4,-d/2+1,-d/2+3.4,.3,2.8,"屋根_灰"); fence(P.M,l,L,r,"網",6,1.6)
def shell(P,m,x0,x1,y0,y1,h):
    """正面のあいた箱"""
    P.side(m,y0,y1,0,h,x0,-1); P.side(m,y0,y1,0,h,x1,1); P.front(m,x0,x1,0,h,y0,-1); P.poly("屋上",[(x0,y0,h),(x1,y0,h),(x1,y1,h),(x0,y1,h)]); P.front(m,x0,x1,2.75,h,y1); P.front(m,x0,x1,0,.12,y1)
def mise(P,x0,x1,y0,y1,z,r):
    """明かりのついた店の中。正面は硝子。床、天井の灯、棚と品物、奥の冷蔵ケース、レジ"""
    P.poly("鼻_白",[(x0,y0,.12),(x1,y0,.12),(x1,y1,.12),(x0,y1,.12)]); P.poly("布_白",[(x0,y1,z),(x1,y1,z),(x1,y0,z),(x0,y0,z)]); P.front("布_白",x0,x1,.12,z,y0+.01); P.side("布_白",y0,y1,.12,z,x0+.01,1); P.side("布_白",y0,y1,.12,z,x1-.01,-1)
    n=max(2,int((x1-x0)/2.4)); [P.poly("店の灯_夜通し",[(x-.12,y1-.8,z-.03),(x+.12,y1-.8,z-.03),(x+.12,y0+.6,z-.03),(x-.12,y0+.6,z-.03)]) for x in [x0+(x1-x0)*(i+.5)/n for i in range(n)]]
    def goods(a,b,y,zs,d,o=1):
        for q in zs:
            u=a
            while u<b-.1: w=r.uniform(.09,.26); h=r.uniform(.12,.27); m=r.choice(omote.GOODS); v=min(b,u+w); P.front(m,u,v-.012,q,q+h,y+o*d,o); P.poly(m,[(u,y,q+h),(v-.012,y,q+h),(v-.012,y+o*d,q+h),(u,y+o*d,q+h)] if o>0 else [(u,y+o*d,q+h),(v-.012,y+o*d,q+h),(v-.012,y,q+h),(u,y,q+h)]); u=v
    P.box("壁_灰",x0+.1,x1-.1,y0+.02,y0+.8,.12,2.3); P.front("店の灯_夜通し",x0+.2,x1-.2,2.05,2.25,y0+.81); goods(x0+.2,x1-3,y0+.8,(.5,.9,1.3,1.7),.05)                               # 冷蔵ケース
    y=y0+2.6; a,b=x0+1.4,x1-3.4
    while y<y1-2.2 and b-a>1.5: P.box("布_白",a,b,y-.42,y+.42,.12,.3); P.box("布_白",a,b,y-.03,y+.03,.3,1.5); [(P.box("サッシ",a,b,y-.4,y+.4,q-.03,q),[P.front("看板_白",a+.1+.55*k_,a+.42+.55*k_,q-.028,q-.002,y+g*.402,g) for k_ in range(int((b-a-.4)/.55)) for g in(1,-1)]) for q in(.32,.72,1.1)]; goods(a,b,y+.05,(.33,.73,1.11),.33,1); goods(a,b,y-.05,(.33,.73,1.11),.33,-1); y+=2.1
    P.box("壁_クリーム",x1-2.6,x1-1.9,y0+2,y1-1.4,.12,1.05,"布_白"); P.box("鉄",x1-2.5,x1-2.1,y1-3,y1-2.6,1.05,1.4); [P.box("布_白",u,u+.8,y1-.65,y1-.2,.12,1.15) for u in [x0+.6+.95*i for i in range(int((x1-x0)*.4))] if u<x1-4]; goods(x0+.6,min(x1-4,x0+.6+.95*int((x1-x0)*.4)),y1-.2,(.5,.8),.03)      # レジと、窓ぎわの雑誌の棚
    # 正面の硝子。5つめと6つめの柱の間が入口（引き分けの自動ドア。開いた形で、レジと棚の前の通路へまっすぐ入れる）
    U=[x0+(x1-x0)*k/8 for k in range(9)]; da,db=U[5],U[6]; [P.front("硝子",u,v,.12,z,y1) for u,v in((x0,da),(db,x1))]; P.front("硝子",da,db,2.32,z,y1); [P.box("サッシ",u-.03,u+.03,y1-.02,y1+.05,.12,z) for u in U]; P.box("サッシ",x0,x1,y1-.02,y1+.05,z-.08,z,bottom=True); [P.box("サッシ",u,v,y1-.02,y1+.05,.12,.2) for u,v in((x0,da),(db,x1))]
    P.box("サッシ",da,db,y1-.09,y1+.07,2.2,2.34,bottom=True); P.box("鉄",(da+db)/2-.11,(da+db)/2+.11,y1+.07,y1+.12,2.23,2.30,bottom=True); P.box("サッシ",da+.02,db-.02,y1-.09,y1+.05,.105,.124); P.poly("鉄",[(da+.1,y1-1.25,.124),(db-.1,y1-1.25,.124),(db-.1,y1-.15,.124),(da+.1,y1-.15,.124)])
    for u,v in((da-(db-da)/2+.05,da+.05),(db-.05,db+(db-da)/2-.05)):                                                                                                   # 横へ開いた戸
        [P.front("硝子",u+.04,v-.04,.18,2.2,y1-.065,g) for g in(1,-1)]; [P.box("サッシ",*q,y1-.085,y1-.045,*e,bottom=True) for q,e in(((u,u+.04),(.125,2.2)),((v-.04,v),(.125,2.2)),((u,v),(2.15,2.2)),((u,v),(.125,.18)))]; P.front("看板_緑",(u+v)/2-.12,(u+v)/2+.12,1.28,1.42,y1-.040)
def konbini(P,l,w,d,r,L,name="ナシノストア"):
    """コンビニ。平屋で、前は駐車場。屋号は架空"""
    if d<13 or w<9: return biru(P,l,w,d,r,L,2,True)
    W,D=min(w-1.6,20),min(d*.55,12); y0=-d/2+1; y1=y0+D; h=3.9; ground(P,"道_古い",-w/2+.1,w/2-.1,-d/2+.1,d/2,.008); (shell(P,"壁_白",-W/2,W/2,y0,y1-.02,h) if L>=3 else P.box("壁_白",-W/2,W/2,y0,y1-.02,0,h,"屋上")); m,i=r.choice((("看板_緑","看板_白"),("看板_青","看板_白"),("看板_黄","看板_赤")))
    P.box(m,-W/2-.1,W/2+.1,y1-.05,y1+.35,2.9,3.95,bottom=True); P.front("看板_白",-W/2-.1,W/2+.1,3.3,3.42,y1+.36); omote.text(P,i,name,omote.width(name,.5)/2,3.72,.5,y1+.37) if L>=2 else 0
    if L>=3: mise(P,-W/2+.25,W/2-.25,max(y0+.3,y1-9),y1-.02,2.75,R("コンビニ",l["s"])); michi.vending(P,W/2-1,y1+.45,r); [michi.drum(P,"側溝",-W/2+1+.6*k,y1+.7,.2,.2,0,.8,10) for k in range(3)]
    else: P.front("店の窓",-W/2+.4,W/2-.4,.3,2.7,y1+.01)
    cars(P,-w/2+.6,w/2-3,y1+1.6,min(d/2-.3,y1+7.2),r,L,.4) if d/2-y1>7 else 0; pole_sign(P,w/2-2,d/2-1.3,r,"ナシノ" if name=="ナシノストア" else name[:5],6.5,1.5,m)
def waki(P,W,y0,y1,h,r,L,m="壁_灰"):
    """大きな店の横と裏。柱の出っぱり、腰の汚れ止め、高い小窓、搬入口、非常口、太い配管。長いだけの壁にしない"""
    if L<2: return
    X=W/2; n=max(2,round((y1-y0)/5.5)); k=max(3,round(W/6))
    for s in(-1,1):
        f=lambda y,q,a,b,t,mt: P.box(mt,min(s*X,s*(X+t)),max(s*X,s*(X+t)),y,q,a,b)
        f(y0,y1,0,.7,.03,m); f(y0,y1,h-.35,h+.02,.1,m); [f(y0+(y1-y0)*i/n-.2,y0+(y1-y0)*i/n+.2,0,h-.35,.16,m) for i in range(n+1)]
        for i in range(n):
            a,b=y0+(y1-y0)*i/n+.7,y0+(y1-y0)*(i+1)/n-.7; q=r.random(); c=(a+b)/2
            if i==0: P.side("シャッター",a,b,.05,3.1,s*(X+.05),s); f(a-.3,b+.3,3.25,3.4,1.5,"屋根_灰")                                   # 搬入口とひさし
            elif i==n-1: P.side("玄関戸",c-.45,c+.45,.1,2.1,s*(X+.05),s); f(c-.8,c+.8,2.3,2.4,.9,"屋根_灰"); f(c-.15,c+.15,2.5,2.7,.12,"灯具")   # 非常口
            for z in [2.6 if i not in(0,n-1) else 4.6]+([5.4] if h>9 and i not in(0,n-1) else []):
                if z+.9<h-.5: P.side("サッシ",a-.06,b+.06,z-.06,z+.86,s*(X+.03),s); P.side("すりガラス",a,b,z,z+.8,s*(X+.045),s); [f(a+(b-a)*j/3-.02,a+(b-a)*j/3+.02,z,z+.8,.07,"サッシ") for j in(1,2)]
            if L>=3 and .45<q: f(b+.05,b+.2,.3,h+.3,.2,"雨どい"); f(a,a+.5,1.1,1.8,.2,"変圧器") if q>.75 and 0<i<n-1 else 0
    P.box(m,-X,X,y0-.03,y0,0,.7); P.box(m,-X,X,y0-.1,y0,h-.35,h+.02)
    for i in range(k+1): x=-X+W*i/k; P.box(m,x-.2,x+.2,y0-.16,y0,0,h-.35)
    for i in range(k):
        a,b=-X+W*i/k+.7,-X+W*(i+1)/k-.7
        if i%4==1: P.front("シャッター",a,b,.05,3.1,y0-.05,-1); P.box("屋根_灰",a-.3,b+.3,y0-1.4,y0,3.25,3.4)
        elif L>=3 and i%4==3: P.box("変圧器",a,a+1.6,y0-.8,y0-.05,0,1.7); P.box("雨どい",b-.3,b,y0-.35,y0,.2,h+.5)
        P.front("サッシ",a-.06,b+.06,4.54,5.46,y0-.03,-1); P.front("すりガラス",a,b,4.6,5.4,y0-.045,-1)
def ooki(P,l,w,d,r,L,fl=1,name=None):
    """大きな駐車場のある店"""
    if w<16 or d<20: return konbini(P,l,w,d,r,L,name or r.choice(("クスリ","サイクル","カメラ","フルーツ")))
    name=name or r.choice(("ナシノストア","レストラン","クスリ","サイクル","カメラ","キッチン")); W,D=min(w-3,95),min(d*.5,62); y0=-d/2+2; y1=y0+D; h=3.2+3.8*fl+1; m=r.choice(("壁_白","壁_クリーム","壁_ベージュ")); b=r.choice(("看板_赤","看板_青","看板_緑","看板_黄")); ground(P,"道_古い",-w/2+.1,w/2-.1,-d/2+.1,d/2,.006)
    P.box(m,-W/2,W/2,y0,y1,0,h,"屋上"); P.box(b,-W/2-.05,W/2+.05,y1,y1+.25,h-1.3,h-.5,bottom=True); c=min(W*.4,24); P.box(m,-c/2,c/2,y1,y1+1.2,0,h+1.6); P.front("店の窓",-c/2+.5,c/2-.5,.2,3,y1+1.22); k=min(1.7,(c-1)/(len(name)*.98)); P.box(b,-c/2+.3,c/2-.3,y1+1.2,y1+1.4,h-1.5,h+1.1,bottom=True); omote.text(P,r.choice(omote.INK[b]),name,omote.width(name,k)/2,h-.2+k/2,k,y1+1.41) if L>=2 else 0
    waki(P,W,y0,y1,h,r,L,"壁_灰" if m!="壁_ベージュ" else "壁_茶"); P.box("屋根_灰",-W/2,W/2,y1,y1+3,3.3,3.5,bottom=True); [P.box("室外機",x,x+2.4,y0+4,y0+7,h,h+1.6) for x in range(int(-W/2+4),int(W/2-5),9)]
    if d/2-y1>9: cars(P,-w/2+1.2,-w/2+1.2+2.5*int((w-9)/2.5),y1+4.2,d/2-2,r,L,.42)
    pole_sign(P,w/2-3.4,d/2-2,r,name if len(name)<6 else "ナシノ",10,2.4,b); trees(P,L,[(x,d/2-1.1) for x in range(int(-w/2+3),int(w/2-9),8)],r,(3.5,5.5))
def gs(P,l,w,d,r,L):
    ground(P,"側溝",-w/2+.1,w/2-.1,-d/2+.1,d/2,.012); m=r.choice(("看板_青","看板_緑","橙")); W=min(20,w-3); P.box("看板_白",-W/2,W/2,-2,9,5,5.7,bottom=True); P.box(m,-W/2-.02,W/2+.02,-2.02,9.02,5.2,5.45); [P.box("看板_白",x-.2,x+.2,y-.2,y+.2,0,5) for x in(-W*.3,W*.3) for y in(1,6)]
    for x in(-W*.3,W*.3):
        for y in(1,6): P.box("歩道",x-1,x+1,y-2,y+2,0,.16); P.box("看板_白",x-.4,x+.4,y-1.4,y-.6,.16,1.9); P.box(m,x-.41,x+.41,y-1.41,y-.59,1.4,1.7)
    P.box("壁_白",-6,6,-12,-6,0,3.6,"屋上"); P.front("店の窓",-5.5,1,.3,2.8,-5.98); P.front("シャッター",1.6,5.6,.05,3,-5.97); P.box("塀_ブロック",-w/2+.1,w/2-.1,-d/2+.1,-d/2+.3,0,2.2); pole_sign(P,w/2-2.4,d/2-1.8,r,"オイル" if all(c in omote.K for c in "オイル") else "カー",9,1.8,m if m in omote.INK else "看板_白"); kit.car(P,-W*.3+2.3,2,r)
def apaato(P,l,w,d,r,L):
    """梨くんのアパート。木造2階、1階に2部屋と大家の家、2階に3部屋。北に外階段と外廊下、南の窓の先は線路。2階は東から202、201、大家の2階。201号室は真ん中"""
    ground(P,"土",-w/2+.1,w/2-.1,-d/2+.1,d/2,.01); W,y0,y1=min(w-1.8,10.8)/2,-d/2+2.6,-d/2+9.4; h=6.0; s=2*W/3; o=(-w/2+.7+W) if w>12 else 0; H=at(P,o,0); c=y1+1.25
    H.box("基礎",-W-.02,W+.02,y0-.02,y1+.02,0,.4); H.box("板壁",-W,W,y0,y1,.4,1.35); H.box("壁_クリーム",-W+.01,W-.01,y0+.01,y1-.01,1.35,h); kit.gable(H,"屋根_青","壁_クリーム",-W,W,y0,y1+1.1,h,1.5,.55)
    if L>=3: import ie; ie.roof(H,"切妻","屋根_青",-W,W,y0,y1+1.1,h,1.5,R("アパートの屋根"),.55)
    H.box("木",-W,W,y1,c,2.85,3.0,bottom=True); [H.box("木",x-.05,x+.05,c-.12,c-.02,0,h) for x in [-W+.05+(2*W-.1)*i/3 for i in range(4)]]; [michi.bar(H,"鉄",(-W,c-.05,3+z),(W-1,c-.05,3+z),.02,5) for z in(.35,.7,1.05)]; [michi.bar(H,"鉄",(-W+.13*i,c-.05,3.05),(-W+.13*i,c-.05,4.05),.008,3) for i in range(int((2*W-1)/.13))] if L>=3 else 0
    for f in(0,1):
        z=.4+2.6*f if f else .4
        for i in range(3):
            x=-W+s*i; H.front("玄関戸",x+.5,x+1.35,z,z+1.95,y1+.03); H.front("サッシ",x+1.75,x+2.75,z+.95,z+1.75,y1+.02); H.front("すりガラス",x+1.8,x+2.7,z+1,z+1.7,y1+.035); H.box("変圧器",x+.1,x+.35,y1,y1+.14,z+1.3,z+1.7); H.box("灯具",x+1.45,x+1.6,y1,y1+.12,z+1.9,z+2.05)
            kit.glass(H,x+.45,x+s-.45,z+(.05 if f==0 else .35),z+1.95,y0,-1,L,R("アパートの窓",i,f)); H.box("室外機",x+s-1.1,x+s-.35,y0-.42,y0-.1,z-.35 if f==0 else z+.1-3,z+.25 if f==0 else z+.7-3) if f==0 else (H.box("木",x+.35,x+s-.35,y0-.5,y0,z+.18,z+.24,bottom=True),[michi.bar(H,"鉄",(x+.38,y0-.47,z+q),(x+s-.38,y0-.47,z+q),.014,4) for q in(.45,.7,.95)])
    n=16; X=W+.15; k=.235                                                                    # 外階段。鉄の板
    for i in range(n): x=W-1.0+.0-.0-k*i; H.box("鉄",x-.13,x+.13,c+.02,c+.92,3.0-3.0*(i+1)/(n+1)-.03,3.0-3.0*(i+1)/(n+1),bottom=True)
    x1=W-1.0-k*(n-1); [michi.bar(H,"鉄",(W-.9,y,2.95+q),(x1-.1,y,.1+q),.035,6) for y in(c+.03,c+.93) for q in(0,)]; [michi.bar(H,"鉄",(W-.9,c+.93,3+q),(x1-.1,c+.93,.15+q),.02,5) for q in(.45,.9)]; H.box("鉄",W-.95,W,c-.1,c+.95,2.94,3.0,bottom=True); [michi.bar(H,"鉄",(W-.03,c+.92,0),(W-.03,c+.92,3.95),.035,6)]; michi.bar(H,"鉄",(W-.95,c+.92,3.95),(W-.03,c+.92,3.95),.02,5); michi.bar(H,"鉄",(W-.03,c,3.95),(W-.03,c+.92,3.95),.02,5)
    if L>=3: [michi.bike(H,-W+.6+.62*i,c+1.3,1.57,r) for i in range(3)]; michi.pots(H,-W+.4,-W+2.6,y0-1.2,r); akichi.weeds(P,-w/2+.2,w/2-.2,-d/2+.2,y0-.2,46,r,.9); [michi.drum(H,"雨どい",x,y0-.09,.035,.035,.1,h,8) for x in(-W+.1,W-.1)]; P.box("塀_ブロック",-w/2+.05,-w/2+.17,-d/2,d/2-.3,0,1.2); P.box("塀_ブロック",w/2-.17,w/2-.05,-d/2,d/2-.3,0,1.2); doboku.fence(P,-w/2+.2,w/2-.2,-d/2+.15,1.1)
# ---- 学校、役所、病院など
def school(P,l,w,d,r,L):
    """校舎、体育館、プール、校庭、桜、時計"""
    fl=l.get("fl",3); s=r.choice((-1,1)); ground(P,"校庭",-w/2+1.5,w/2-1.5,-d/2+1.5,d/2-1,.01); W=min(w-34 if w>90 else w-6,88); H=at(P,s*(w/2-W/2-3),-d/2+10); wl="壁_クリーム" if r.random()<.6 else "壁_白"; h=.4+3.7*fl
    for Q,a in((H,W),(at(P,s*(w/2-11),-d/2+17+min(26,d*.22),math.pi/2),min(48,d*.42)) if d>85 else (None,0)):
        if not Q: continue
        Q.box(wl,-a/2,a/2,-5,5,0,h,"屋上"); Q.box(wl,-a/2,a/2,-5,-4.8,h,h+1.1); Q.box(wl,-a/2,a/2,4.8,5,h,h+1.1); [Q.box(wl,x-.18,x+.18,5,5.35,0,h) for x in [-a/2+a*i/round(a/9) for i in range(round(a/9)+1)]]
        for f in range(fl): Q.box("壁_灰",-a/2,a/2,5,5.5,.4+3.7*f+3.35,.4+3.7*f+3.7,bottom=True); windows(Q,-a/2,a/2,-5,5,1.3+3.7*f,1.95,3.0,L)
    H.box(wl,-3,3,5,6.6,0,h+3.6,"屋上"); c=[(1.05*math.cos(.2618*i),6.62,h+1.9+1.05*math.sin(.2618*i)) for i in range(24)][::-1]; H.poly("看板_白",c); michi.bar(H,"鉄",(0,6.66,h+1.9),(-.35,6.66,h+2.4),.05,4); michi.bar(H,"鉄",(0,6.66,h+1.9),(.75,6.66,h+2.1),.04,4); H.box("屋根_灰",-4.5,4.5,6.6,10,3,3.25,bottom=True); [H.box("壁_灰",x-.15,x+.15,9.5,9.8,0,3) for x in(-4,4)]; H.front("店の窓",-2.6,2.6,.2,2.8,6.63)
    G=at(P,-s*(w/2-14),-d/2+19); G.box(wl,-11,11,-16,16,0,7.5); windows(G,-11,11,-16,16,4.6,1.7,3.4,L); n=10
    for i in range(n): a,b=math.pi*i/n,math.pi*(i+1)/n; f=lambda t,y:(-11.4*math.cos(t),y,7.4+3.4*math.sin(t)); G.poly("屋根_緑" if False else "銅板",[f(b,-16.4),f(a,-16.4),f(a,16.4),f(b,16.4)][::-1]); [G.poly(wl,[f(a,y),f(b,y),(0,y,7.4)][::k]) for y in(-16,16) for k in(1,-1)]
    G.box("屋根_灰",-3,3,16,19,3,3.2,bottom=True); G.front("玄関戸",-2,2,.1,2.6,16.03)
    if d>95:
        B=at(P,-s*(w/2-13),d/2-24); B.box("壁_灰",-8.5,8.5,-15,15,0,1.2); B.poly("青緑",[(-6.5,-12.5,1.21),(6.5,-12.5,1.21),(6.5,12.5,1.21),(-6.5,12.5,1.21)]); [B.poly("線",[(x-.12,-12.5,1.215),(x+.12,-12.5,1.215),(x+.12,12.5,1.215),(x-.12,12.5,1.215)]) for x in(-4.3,-2.1,0,2.1,4.3)] if L>=2 else 0; doboku.fence(at(B,0,0),-8.4,8.4,15,2.9)
    if L>=2:                                                                              # 走る線、鉄棒、のぼり棒、防球の網
        cx,cy=s*(w*.12),d*.16; a,b=min(26,w*.2),min(15,d*.13); A=[]
        for k in range(48): t=math.tau*k/48; A.append((cx+a*math.copysign(abs(math.cos(t))**.8,math.cos(t)),cy+b*math.copysign(abs(math.sin(t))**.8,math.sin(t))))
        for q in(1,1.12,1.24): F=[(cx+(x-cx)*q,cy+(y-cy)*q) for x,y in A]; [P.poly("線",[(*u,.02),(*v,.02),(v[0]+(v[0]-cx)*.004,v[1]+(v[1]-cy)*.007,.02),(u[0]+(u[0]-cx)*.004,u[1]+(u[1]-cy)*.007,.02)]) for u,v in zip(F,F[1:]+F[:1])]
        for i,z in enumerate((1.0,1.0,1.3,1.6)): x=-s*(w/2-30)+i*1.8; [michi.bar(P,"車_銀",(x,d/2-4,0),(x,d/2-4,z),.04,6)]+[michi.bar(P,"車_銀",(x,d/2-4,z),(x+1.8,d/2-4,z),.017,6)]
    q=-w/2+3; T=[]
    while q<w/2-3: T+=[(q,d/2-2)] if abs(q)>6 else []; q+=r.uniform(7,9)
    trees(P,L,T,r,(5.5,8),2); gate(P,d/2-.6,6,"塀_ブロック",1.9); fence(P.M,l,L,r,"網",6.6,1.8)
def shed(Q,x):
    """自転車置き場。コンクリートの床、鉄の柱4本、波板の屋根"""
    Q.box("屋根_灰",x-2.6,x+2.6,-9.6,-7.8,2.1,2.18,bottom=True); Q.box("側溝",x-2.6,x+2.6,-9.75,-7.65,-.05,.014)
    for u in(x-2.5,x+2.5):
        for v in(-9.5,-7.9): Q.box("鉄_灰",u-.03,u+.03,v-.03,v+.03,0,2.1)
def danchi(P,l,w,d,r,L):
    """団地。同じ向きの5階建てが、芝生をはさんで並ぶ"""
    ground(P,"芝生",-w/2+.6,w/2-.6,-d/2+.6,d/2-.6,.008); a=w>=d*.8; A,B=(w,d) if a else (d,w); n=max(1,int((B-6)/25)); s=B/n; W=min(A-8,64)
    for i in range(n):
        o=-B/2+s*(i+.5); Q=at(P,0,o) if a else at(P,o,0,math.pi/2); Q.shut=False; kit.block(Q,W,12.5,random.Random(f"団地{l['s']}"),L,5); k=s/2-1.5
        if s>17: q=at(P,0,o+s/2-3) if a else at(P,o-s/2+3,0,math.pi/2); ground(q,"道_古い",-A/2+1,A/2-1,-1.7,1.7,.014)
        if L>=2: trees(Q,L,[(x+r.uniform(-1,1),r.uniform(8.2,9.4)) for x in range(int(-W/2+3),int(W/2),9)],r,(5,9)); [shed(Q,x) or [michi.bike(Q,x-2+.6*j,-8.7,1.57,r) for j in range(6) if L>=3 and r.random()<.7 and not(j>4 and omote.rnd(Q,f"置き場{x:.0f}").random()<.45)] for x in(-W/4,W/4)] if s>20 else 0
        if L>=3 and s>20: [omote.rnd(Q,f"置き場{x:.0f}").random()<.45 and michi.scooter(Q,x+1.6,-8.7,0,f"団地{x:.0f}",.014) for x in(-W/4,W/4)]      # 自転車置き場の、屋根の下のはし
def hospital(P,l,w,d,r,L):
    fl=l.get("fl",4); W=min(w*.72,90); ground(P,"道_古い",-w/2+.5,w/2-.5,-d/2+.5,d/2,.006); H=at(P,0,-d/2+22); H.shut=False; kit.block(H,W,18,r,L,fl,False,True); V=at(P,-W/2+9,-d/2+22+20,math.pi/2); kit.block(V,min(38,d*.3),16,r,L,max(2,fl-1),False,True)
    H.box("壁_白",-9,9,8,17,0,4.2,"屋上"); H.front("店の窓",-8,8,.2,3.2,17.03); H.box("屋根_灰",-7,7,17,24,4,4.3,bottom=True); [H.box("壁_白",x-.25,x+.25,23,23.5,0,4) for x in(-6,6)]; cross_sign(H,0,8.4,.4+3.05*fl-1.2,"看板_緑",2.2)
    cars(P,-w/2+4,-w/2+4+2.5*int((w-22)/2.5),d/2-46 if d>110 else d/2-28,d/2-7,r,L,.55); trees(P,L,[(x,d/2-2) for x in range(int(-w/2+3),int(w/2-3),8) if abs(x)>7]+[(r.uniform(-w/2+3,w/2-3),-d/2+4+r.uniform(-2,3)) for _ in range(22)],r,(7,12),1); gate(P,d/2-.4,9)
def office(P,l,w,d,r,L):
    fl=l.get("fl",3); W=min(w-6,40); D=min(d*.45,16); ground(P,"歩道",-w/2+.2,w/2-.2,-d/2+.2,d/2,.012); H=at(P,0,-d/2+D/2+1.5); kit.block(H,W,D,r,L,fl,False,True); H.box("屋根_灰",-5,5,D/2-1,D/2+4,3.2,3.5,bottom=True); [H.box("壁_灰",x-.2,x+.2,D/2+3.4,D/2+3.8,0,3.2) for x in(-4.4,4.4)]; [michi.bar(P,"車_銀",(x,d/2-3,0),(x,d/2-3,9),.05,8) for x in(w/2-9,w/2-7.4,w/2-5.8)]; trees(P,L,[(x,d/2-2) for x in range(int(-w/2+3),int(w/2-11),7) if abs(x)>5],r,(4,7)); d/2-(-d/2+D+6)>9 and cars(P,-w/2+2,-6,d/2-11,d/2-4.5,r,L,.6)
def koban(P,l,w,d,r,L):
    W=min(w-1,6.5); y1=d/2-1.6; P.box("壁_クリーム",-W/2,W/2,y1-6.5,y1,0,6.2,"屋上"); P.front("店の窓",-W/2+.5,W/2-.5,.1,2.4,y1+.03); P.box("看板_青",-W/2,W/2,y1,y1+.8,2.6,2.9,bottom=True); windows(P,-W/2+.3,W/2-.3,y1-6.5,y1,4,1.1,2.2,L); michi.drum(P,"信号_赤",0,y1+.55,.14,.14,2.95,3.25,12); michi.bike(P,W/2+.4 if w>8 else 0,y1+.8,1.57,r); ground(P,"側溝",-w/2+.2,w/2-.2,-d/2+.2,d/2,.012)
def post(P,l,w,d,r,L):
    e=biru(P,l,w,d,r,L,l.get("fl",2),False); y=d/2-.5; x=min(w/2-.8,2.2); michi.drum(P,"看板_赤",x,y,.2,.2,0,1.25,14); michi.drum(P,"看板_赤",x,y,.25,.12,1.25,1.42,14); P.front("電線",x-.13,x+.13,1.05,1.1,y+.205); z=5.2
    for a in((-.55,.55,z+.5,z+.64),(-.55,.55,z+.2,z+.34),(-.07,.07,z-.6,z+.2)): P.front("看板_赤",*a,d/2-.35)
    P.box("看板_白",-.9,.9,d/2-.55,d/2-.36,z-.8,z+.9,bottom=True); return e
def fire(P,l,w,d,r,L):
    ground(P,"側溝",-w/2+.2,w/2-.2,-d/2+.2,d/2,.012); W=min(w-10,30); y1=d/2-9; H=at(P,-3,y1-7); kit.block(H,W,14,r,L,3,False,True); [H.front("シャッター",x-1.9,x+1.9,.05,3.7,7.0) or H.front("消防",x-1.9,x+1.9,3.75,3.95,7.0) for x in(-W/2+3.6,-W/2+8.2,-W/2+12.8)]; T=at(P,W/2+1.5,y1-6); T.box("壁_クリーム",-2,2,-2,2,0,16,"屋上"); windows(T,-2,2,-2,2,13,1.6,3,L); X=-W/2+3.6-3; P.box("消防",X-1.2,X+1.2,d/2-7.6,d/2-1.2,.6,2.7); P.box("窓",X-1.21,X+1.21,d/2-2.8,d/2-1.6,1.6,2.4); [P.box("タイヤ",X+u-.15,X+u+.15,y-.5,y+.5,0,1) for u in(-1.05,1.05) for y in(d/2-6.4,d/2-2.6)]
def youchien(P,l,w,d,r,L):
    ground(P,"校庭",-w/2+.5,w/2-.5,-d/2+.5,d/2-.4,.01); W=min(w-3,30); D=min(9,d*.45); H=at(P,0,-d/2+D/2+1); H.box("壁_クリーム",-W/2,W/2,-D/2,D/2,0,6.6); kit.hip(H,"屋根_茶",-W/2,W/2,-D/2,D/2,6.6,1.8,.6); [windows(H,-W/2,W/2,-D/2,D/2,z,1.7,2.6,L) for z in(.7,4)]; [H.box(m,x-.5,x+.5,D/2,D/2+.12,3.0,3.5) for x,m in zip(range(int(-W/2+2),int(W/2),3),("看板_赤","看板_黄","看板_青","看板_緑")*4)]; d>16 and play(P,w*.22,d/2-4.5,r,L); trees(P,L,[(x,d/2-1.4) for x in range(int(-w/2+3),int(w/2-2),7) if abs(x)>3.5],r,(3.5,5.5)); fence(P.M,l,L,r,"柵",4,1.1)
def kouminkan(P,l,w,d,r,L):
    ground(P,"土",-w/2+.3,w/2-.3,-d/2+.3,d/2,.01); W,D=min(w-3,15),min(d*.55,9); H=at(P,0,-d/2+D/2+1.5); H.box("基礎",-W/2,W/2,-D/2,D/2,0,.45); H.box("壁_クリーム",-W/2,W/2,-D/2,D/2,.45,3.6); kit.hip(H,"屋根_灰",-W/2,W/2,-D/2,D/2,3.6,2.2,.8); windows(H,-W/2+3,W/2,-D/2,D/2,1,1.5,2.6,L); H.front("玄関戸",-W/2+.7,-W/2+2.5,.45,2.5,D/2+.03); kit.gable(H,"屋根_灰","壁_クリーム",-W/2+.3,-W/2+2.9,D/2,D/2+1.8,2.9,.8,.3); P.box("木",w/2-3.6,w/2-1.2,d/2-1.2,d/2-1.1,.8,2); P.front("看板_白",w/2-3.5,w/2-1.3,.9,1.9,d/2-1.09); trees(P,L,[(-w/2+1.6,d/2-2),(w/2-1.8,-d/2+2)],r,(4,7))
def sento(P,l,w,d,r,L):
    """銭湯。瓦屋根と、街のどこからでも見える煙突"""
    if l.get("name")=="梨野湯" and parts.has("TOWN_銭湯"):                      # dotsくんの形（12.6×18.5m）。敷地は奥が広いので、道から1.5m下げて置く
        P.M.quad("土",[(q[0],q[1],l["z"]+.004) for q in l["p"]]); parts.on(P,"TOWN_銭湯",-2,-.9); P.box("歩道",-4.4,.4,8.3,9.85,-.05,.03); chimney(P,4.5,-11.5,22,.95,.52,"壁_灰","壁_白")
        P.poly("店の灯",[(-2.75,4.6,2.27),(-1.25,4.6,2.27),(-1.25,5.0,2.27),(-2.75,5.0,2.27)][::-1])                       # 番台の上の灯り
        [(P.box("布_紺",-2.8+.405*i,-2.42+.405*i,7.93,7.945,1.62,2.04,bottom=True)) for i in range(4)]; michi.bar(P,"木",(-2.86,7.935,2.05),(-1.14,7.935,2.05),.016,6)      # 入口ののれん
        P.box("板壁",5.4,10.4,-7.6,-3.4,0,2.5); kit.gable(P,"屋根_茶","板壁",5.4,10.4,-7.6,-3.4,2.5,.9,.3); [P.box("木",5.6+.42*i,5.95+.42*i,-3.3,-2.3,0,1.3) for i in range(10)]; [michi.bike(P,5.2+.62*i,8.4,1.57,r) for i in range(8) if r.random()<.7] if L>=3 else 0; trees(P,L,[(-11.5,7.6),(-12.5,1),(10.4,3.5)],r,(4,6.5)); fence(P.M,l,L,r,"塀_ブロック",19,1.5); return
    if l.get("name")=="梨野湯":
        P.M.quad("土",[(q[0],q[1],l["z"]+.004) for q in l["p"]]); P.box("歩道",-4.4,.4,7.2,9.85,-.05,.045); yuya.build(P,l,L); chimney(P,4.5,-11.5,22,.95,.52,"壁_灰","壁_白"); P.box("板壁",5.4,10.4,-7.6,-3.4,0,2.5); kit.gable(P,"屋根_茶","板壁",5.4,10.4,-7.6,-3.4,2.5,.9,.3); [P.box("木",5.6+.42*i,5.95+.42*i,-3.3,-2.3,0,1.3) for i in range(10)]
        if L>=3: [michi.bike(P,5.2+.62*i,8.4,1.57,r) for i in range(8) if r.random()<.7]
        trees(P,L,[(-11.5,7.6),(-12.5,1),(10.4,3.5)],r,(4,6.5)); fence(P.M,l,L,r,"塀_ブロック",19,1.5); return
    k=min(1,(w-2)/19,(d-3)/27); f=.62 if k<.62 else k; W,D=9*f,9.5*f; y1=d/2-min(5,d*.18); c=y1-D; ground(P,"土",-w/2+.3,w/2-.3,-d/2+.3,d/2,.01)
    P.box("基礎",-W-.1,W+.1,c-D-.1,c+D+.1,0,.4); P.box("壁_クリーム",-W,W,c-D,c+D,.4,4.6); kit.hip(P,"屋根_黒",-W,W,c-D,c+D,4.6,4.2*f+.6,.9); t=W*.36; P.box("壁_白",-t,t,c-D*.42,c+D*.42,5.4+2*f,8.2); kit.gable(P,"屋根_黒","壁_白",-t,t,c-D*.42,c+D*.42,8.2,1.4,.6); [kit.window(P,x,x+t*.5,6.9+f*.4,7.9,c+D*.42,1,2) for x in(-t*.85,-t*.25,t*.35)]
    P.box("木",-3,3,y1,y1+2.2,0,.35); [P.box("木",x-.11,x+.11,y1+1.9,y1+2.1,.35,3) for x in(-2.7,2.7)]; kit.gable(P,"屋根_黒","壁_白",-3.2,3.2,y1-.3,y1+2.5,3,1.6,.5); P.front("玄関戸",-2.1,2.1,.35,2.4,y1+.04); P.front("看板_青",-2,2,1.65,2.35,y1+.12); omote.text(P,"看板_白","ユ",.3,2.28,.5,y1+.13) if "ユ" in omote.K else 0
    s=r.choice((-1,1)); chimney(P,s*(w/2-1.6),-d/2+2,22,.95,.52,"壁_灰","壁_白"); P.box("板壁",*sorted((-s*(w/2-.6),-s*(w/2-4))),-d/2+.6,-d/2+3.4,0,2.5,"屋根_茶"); [michi.bike(P,-w/2+1+i*.7,d/2-1.3,1.57,r) for i in range(5) if r.random()<.6] if L>=3 else 0; trees(P,L,[(s*(w/2-1.4),d/2-1.6)],r,(4,6))
# ---- 神社と寺
def torii(P,y,k=1.,m="朱"):
    for u in(-1.6*k,1.6*k): michi.drum(P,m,u,y,.16*k,.14*k,0,3.4*k,12); michi.drum(P,"側溝",u,y,.24*k,.22*k,-.1,.25*k,12)
    P.box(m,-2.5*k,2.5*k,y-.15*k,y+.15*k,3.4*k,3.68*k,bottom=True); P.box("鉄" if m=="朱" else m,-2.65*k,2.65*k,y-.19*k,y+.19*k,3.68*k,3.78*k,bottom=True); P.box(m,-1.9*k,1.9*k,y-.08*k,y+.08*k,2.72*k,2.92*k,bottom=True); P.box("木",-.22*k,.22*k,y-.06*k,y+.1*k,2.92*k,3.4*k)
def yashiro(P,x,y,k,rf="銅板"):
    """社。床を上げた木の建物に、反った大きな屋根"""
    Q=at(P,x,y); a,b=2.9*k,2.3*k; Q.box("側溝",-a-.8,a+.8,-b-.8,b+1.2,0,.35); [Q.box("木",u-.1*k,u+.1*k,v-.1*k,v+.1*k,.35,3.2*k) for u in(-a,-a/3,a/3,a) for v in(-b,b,b+1.3*k)]; Q.box("木",-a-.5,a+.5,-b-.4,b+.6,.75*k,.9*k,bottom=True); Q.box("板壁",-a,a,-b,b,.9*k,3.1*k); Q.front("壁_白",-a*.95,a*.95,2.5*k,3.05*k,b+.02); Q.front("木",-a*.6,a*.6,.95*k,2.4*k,b+.03); [Q.box("木",-.9*k,.9*k,b+.6+.28*i,b+.9+.28*i,0,.75*k-.2*k*(i+.5)) for i in range(3)]
    n=6; z=lambda t:3.1*k+2.7*k*(1-t)**1.55; X=a+1.1*k                                                    # 反りのある屋根
    for s,e in((1,b+2.3*k),(-1,b+1.2*k)):
        for i in range(n): t,u=i/n,(i+1)/n; q=[(-X,s*e*t,z(t)),(X,s*e*t,z(t)),(X,s*e*u,z(u)),(-X,s*e*u,z(u))]; Q.poly(rf,q if s<0 else q[::-1]); Q.poly("木",[(c,d,h-.13*k) for c,d,h in(q[::-1] if s<0 else q)])
        [Q.poly("木",[(x,s*e*i/n,z(i/n)),(x,s*e*(i+1)/n,z((i+1)/n)),(x,s*e*(i+1)/n,z((i+1)/n)-.2*k),(x,s*e*i/n,z(i/n)-.2*k)][::g]) for x in(-X,X) for i in range(n) for g in(1,-1)]
    for x in(-a,a): Q.poly("壁_白",[(x,-b,3.1*k),(x,b,3.1*k),(x,0,z(0)-.3)]); Q.poly("壁_白",[(x,b,3.1*k),(x,-b,3.1*k),(x,0,z(0)-.3)])
    Q.box(rf,-X-.1,X+.1,-.22*k,.22*k,z(0)-.1,z(0)+.28*k); [michi.bar(Q,"木",(x,s*.0,z(0)+.2*k),(x,s*.9*k,z(0)+1.25*k),.07*k,4) for x in(-X+.2,X-.2) for s in(-1,1)]; [michi.bar(Q,"木",(x,-.32*k,z(0)+.4*k),(x,.32*k,z(0)+.4*k),.13*k,8) for x in(-a*.6,-a*.2,a*.2,a*.6)]
def koma(P,x,y,s):
    P.box("側溝",x-.45,x+.45,y-.65,y+.65,0,1.0); P.box("墓石",x-.2,x+.2,y-.45,y+.25,1,1.5,bottom=True); P.box("墓石",x-.18,x+.18,y+.05,y+.38,1.4,2.0,bottom=True); P.box("墓石",x-.21,x+.21,y+.08,y+.52,1.75,2.15,bottom=True)
def toro(P,x,y): P.box("側溝",x-.3,x+.3,y-.3,y+.3,0,.25); michi.drum(P,"側溝",x,y,.14,.13,.25,1.2,8); P.box("側溝",x-.28,x+.28,y-.28,y+.28,1.2,1.32,bottom=True); P.box("側溝",x-.2,x+.2,y-.2,y+.2,1.32,1.68); michi.drum(P,"側溝",x,y,.48,.08,1.68,1.95,6)
def grove(P,l,L,r,dens,keep,h=(8,14)):
    """敷地の残りを埋める森"""
    x,y,a,w,d=l["r"]
    for u,v in doboku.scatter([tuple(q) for q in l["p"]],int(doboku.area(l["p"])/dens),r):
        a_,b_=(u-x)*P.c+(v-y)*P.s,-(u-x)*P.s+(v-y)*P.c
        if doboku.rim(l["p"],u,v)>1.2 and not keep(a_,b_): trees(P,L,[(a_,b_)],r,h)
def jinja(P,l,w,d,r,L):
    k=1.45 if min(w,d)>15 else 1.1; y=-d/2+5.4*k*.8; P.M.quad("土",[(q[0],q[1],l["z"]+.004) for q in l["p"]]); yashiro(P,0,y,k); P.box("歩道",-1.3,1.3,y+4.8*k,d/2,0,.05); torii(P,d/2-1.6,1.25); [koma(P,x,d/2-3.4 if d>14 else d/2-1.2,1) for x in(-2.9,2.9)]; [toro(P,s*2.6,y+5.2*k+2.2*i) for s in(-1,1) for i in range(int(max(0,d/2-3.8-(y+5.2*k))/2.2)+1)] if L>=2 else 0
    if w>24: yashiro(P,w*.33,-d/2+3,.55,"屋根_黒"); torii(at(P,w*.33,0),-d/2+7,.6); Q=at(P,-w*.3,-d/2+4); Q.box("木",-1.3,1.3,-.9,.9,2.4,2.5); kit.gable(Q,"銅板","木",-1.4,1.4,-1,1,2.5,.7,.3); [Q.box("木",x-.07,x+.07,y_-.07,y_+.07,0,2.4) for x in(-1.2,1.2) for y_ in(-.8,.8)]; Q.box("側溝",-.9,.9,-.45,.45,0,.75); P.box("板壁",-w*.45,-w*.45+7,-d/2+1.2,-d/2+6,0,2.8); kit.hip(P,"屋根_灰",-w*.45,-w*.45+7,-d/2+1.2,-d/2+6,2.8,1.5,.5)
    grove(P,l,L,r,34,lambda a,b:abs(a)<5.4*k and b>-d/2-.5 or abs(a)<w/2-1 and abs(b)<d/2-1 and (abs(a-w*.33)<3 or abs(a+w*.33)<5.5))
def hokora(P,l,w,d,r,L):
    P.M.quad("土",[(q[0],q[1],l["z"]+.004) for q in l["p"]]); k=.62; yashiro(P,0,-d/2+2.6,k,"屋根_黒"); torii(P,d/2-1.2,.8); P.box("歩道",-.6,.6,-d/2+5.4,d/2,0,.04); grove(P,l,L,r,30,lambda a,b:abs(a)<2.7,(6,12))
def tera(P,l,w,d,r,L):
    """寺。本堂、山門、鐘つき堂、墓地、大いちょう"""
    P.M.quad("土",[(q[0],q[1],l["z"]+.004) for q in l["p"]]); a,b,y=8.4,7.2,-d/2+13; H=at(P,-w*.06,y); H.box("側溝",-a-1.2,a+1.2,-b-1.2,b+1.6,0,.5); H.box("木",-a-.9,a+.9,-b-.9,b+.9,1.0,1.15,bottom=True); H.box("壁_白",-a,a,-b,b,1.15,4.6); [H.box("木",u-.15,u+.15,v-.15,v+.15,.5,4.7) for u in [-a+2*a*i/6 for i in range(7)] for v in(-b,b,b+1.6)]; [H.front("木",u+.3,u+2.5,1.2,3.6,b+.03) for u in [-a+2*a*i/6 for i in range(6)]]; [H.box("木",-2,2,b+.9+.3*i,b+1.2+.3*i,0,1-.2*i) for i in range(5)]
    n=7; X,Y=a+2.4,b+2.6; f=lambda t:(X-(X-3.6)*t**.9,Y-(Y-.05)*t,4.6+6.2*t**1.45)                      # 反った寄棟の大屋根
    for i in range(n):
        (x0,y0,z0),(x1,y1,z1)=f(i/n),f((i+1)/n)
        for q in([(-x0,y0),(x0,y0),(x1,y1),(-x1,y1)],[(x0,-y0),(-x0,-y0),(-x1,-y1),(x1,-y1)],[(x0,y0),(x0,-y0),(x1,-y1),(x1,y1)],[(-x0,-y0),(-x0,y0),(-x1,y1),(-x1,-y1)]): H.poly("屋根_灰",[(*q[0],z0),(*q[1],z0),(*q[2],z1),(*q[3],z1)][::-1])
    H.poly("木",[(-X,-Y,4.55),(X,-Y,4.55),(X,Y,4.55),(-X,Y,4.55)][::-1]); H.box("屋根_灰",-3.9,3.9,-.3,.3,10.7,11.3)
    G=at(P,0,d/2-4); [G.box("木",x-.2,x+.2,v-.2,v+.2,0,3.6) for x in(-2.4,2.4) for v in(-1.4,1.4)]; kit.gable(G,"屋根_灰","木",-2.6,2.6,-1.3,1.3,3.6,1.3,.7); G.box("木",-2.4,2.4,-.1,.1,3,3.4,bottom=True); P.box("歩道",-1.5,1.5,y+b+3,d/2,0,.05)                                                                                      # 山門
    if w>40:
        K=at(P,w*.32,d/2-12); K.box("側溝",-2.3,2.3,-2.3,2.3,0,1.2); [K.box("木",x-.14,x+.14,v-.14,v+.14,1.2,4.4) for x in(-1.7,1.7) for v in(-1.7,1.7)]; kit.hip(K,"屋根_灰",-1.9,1.9,-1.9,1.9,4.4,2,1); michi.drum(K,"銅板",0,0,.5,.42,2.5,3.9,14)      # 鐘
        graves(P,w*.2,w/2-2,-d/2+2,d/2-19,r,L)
    fence(P.M,l,L,r,"塀_白",6,1.7); trees(P,L,[(-w*.33,d/2-10)],r,(12.5,13.4),1); trees(P,L,[(r.uniform(-w/2+2,-w*.3),r.uniform(-d/2+2,d/2-14)) for _ in range(9)]+[(r.uniform(-w*.2,w*.15),-d/2+2.2) for _ in range(6)],r,(5,10))
def graves(P,x0,x1,y0,y1,r,L):
    ground(P,"砕石",x0,x1,y0,y1,.012); y=y0+1
    while y+1<y1:
        x=x0+.9
        while x<x1-.8:
            if L>=2 and r.random()<.9: k=r.randrange(4); share.put(P,f"墓{k}",lambda Q,k=k:grave(Q,R("墓",k)),x,y,0,0) if L>=3 else P.box("墓石",x-.15,x+.15,y-.15,y+.15,0,1.5)
            x+=1.55
        y+=2.5
def grave(P,r):
    h=r.uniform(.6,.85); m="墓石"; P.box("側溝",-.65,.65,-.75,.75,0,.22); P.box(m,-.42,.42,-.45,.25,.22,.5); P.box(m,-.3,.3,-.38,.15,.5,.75); P.box(m,-.17,.17,-.27,.05,.75,.75+h); [michi.drum(P,"側溝",x,.35,.05,.05,.22,.42,6) for x in(-.25,.25)]
    if r.random()<.6:
        for x in(-.25,.25): michi.bush(P,x,.35,.42,.1,r,8,r.choice(("葉","葉_明","看板_黄")))
    [P.box("木",-.4+.1*i,-.33+.1*i,-.62,-.6,.22,1.7+.1*(i%2)) for i in range(r.randint(0,4))]
def reien(M,l,L):
    """霊園。坂の上の、区切られた墓の列"""
    x,y,a,w,d=l["r"]; P=doboku.Slant(M,x,y,a); r=R("霊園",l["s"])
    for i in range(int(w/1.7)):
        for j in range(int(d/2.8)):
            u,v=-w/2+1+1.7*i,-d/2+1.4+2.8*j; q=(x+u*P.c-v*P.s,y+u*P.s+v*P.c)
            if i%16 in(0,15) or j%12 in(0,11) or r.random()<.16 or not doboku.inside(l["p"],*q): continue
            if L>=3: share.put(P,f"墓{(i*3+j)%4}",lambda Q,k=(i*3+j)%4:grave(Q,R("墓",k)),u,v,0,0)
            elif L==2: P.box("墓石",u-.17,u+.17,v-.27,v+.05,0,1.5)
            else: P.poly("墓石",[(u-.5,v-.6,.6),(u+.5,v-.6,.6),(u+.5,v+.6,.6),(u-.5,v+.6,.6)]) if (i+j)%2 else 0
    for u,v in doboku.scatter([tuple(q) for q in l["p"]],int(w*d/420),r): doboku.tree(M,u,v,r.uniform(5,10),r,L)
# ---- 産業
def kanzume(P,l,w,d,r,L):
    """日之梨罐詰。煉瓦の、のこぎり屋根の棟が3つと、高い煙突。台地の梨を詰めてきた工場"""
    ground(P,"道_古い",-w/2+.6,w/2-.6,-d/2+.6,d/2-.4,.006); W=min(w*.27,38); y0=-d/2+6; D=min(d*.62,96)
    for i in range(3): x=-w/2+6+i*(W+5); saw(P,"煉瓦",x,x+W,y0,y0+D,5.6,r,L,8); windows(P,x,x+W,y0,y0+D,1.6,2.2,3.1,L); [P.box("側溝",x-.1,x+W+.1,y0-.1,y0+D+.1,z,z+.18) for z in(.0,4.9)]; P.front("鉄",x+W/2-2,x+W/2+2,.05,3.6,y0+D+.12)
    chimney(P,w/2-11,y0+12,36,1.9,1.15); P.box("煉瓦",w/2-20,w/2-5,y0+18,y0+30,0,7.5); kit.gable(P,"屋根_黒","煉瓦",w/2-20,w/2-5,y0+18,y0+30,7.5,3,.4); windows(P,w/2-20,w/2-5,y0+18,y0+30,2,3.5,3.4,L)                                                # 煙突と、かまの建物
    T=at(P,w/2-13,y0+44); [michi.bar(T,"鉄",(a*2.6,b*2.6,0),(a*1.8,b*1.8,13),.12,6) for a in(-1,1) for b in(-1,1)]; michi.drum(T,"鉄板_灰",0,0,2.7,2.7,13,17.5,18); michi.drum(T,"屋根_灰",0,0,2.9,.1,17.5,19,18)                                         # 水のタンク
    O=at(P,-w*.18,d/2-12); O.box("基礎",-13,13,-5,5,0,.6); O.box("壁_薄緑",-13,13,-5,5,.6,7.4); kit.hip(O,"屋根_茶",-13,13,-5,5,7.4,3,.8); [windows(O,-13,13,-5,5,z,1.7,2.2,L) for z in(1.5,4.9)]; O.box("壁_薄緑",-2.2,2.2,5,7,.6,4); O.front("玄関戸",-1.2,1.2,.6,3,7.03); kit.gable(O,"屋根_茶","壁_薄緑",-2.2,2.2,4.8,7.2,4,1.2,.4)      # 木造の事務所
    for i in range(26): x,y=w*.12+r.uniform(0,w*.3),d/2-20-r.uniform(0,18); [P.box("木",x-.6,x+.6,y-.4,y+.4,.32*k,.32*k+.3) for k in range(r.randint(1,5))]                 # 梨の木箱
    gate(P,d/2-.5,8,"煉瓦",2.6); fence(P.M,l,L,r,"煉瓦",8.6,2.2); trees(P,L,[(x,d/2-3) for x in range(int(-w/2+4),int(w/2-4),9) if abs(x)>8],r,(7,11),1); cars(P,w*.12,w*.12+20,d/2-14,d/2-7,r,L,.5)
def depato(P,l,w,d,r,L):
    """閉まったデパート。屋上に、動かない観覧車だけが残る"""
    fl=8; W,D=min(w-2,46),min(d-2,36); h=.3+3.9*fl; P.box("タイル_灰",-W/2,W/2,-D/2,D/2,3.6,h,"屋上"); P.box("壁_灰",-W/2+.4,W/2-.4,-D/2+.4,D/2-.4,0,3.6); n=int(W/4.2)
    for i in range(n): x=-W/2+W*(i+.5)/n; P.box("タイル_灰",x-W/n/2-.35,x-W/n/2+.35,D/2-.7,D/2,0,3.6); P.front("シャッター",x-1.6,x+1.6,.05,3.1,D/2-.38)
    for i in range(1,int(W/2.1)): x=-W/2+2.1*i; [P.box("壁_白",x-.12,x+.12,*sorted((s*D/2,s*(D/2+.35))),4.4,h-2.4,bottom=True) for s in(-1,1)]                                    # たてのひれ
    P.box("壁_白",-W/2-.3,W/2+.3,-D/2-.3,D/2+.3,3.5,4.1); P.box("壁_白",-W/2-.2,W/2+.2,-D/2-.2,D/2+.2,h-.2,h+1.2,"屋上"); [P.front("窓",x-1,x+1,h-2.0,h-.7,D/2+.02) for x in [-W/2+W*(i+.5)/n for i in range(n)]]; P.box("看板_白",W/2-.1,W/2+.9,D/2-3.4,D/2-.4,9,24,bottom=True); P.box("壁_白",-W/2+3,-W/2+11,-D/2+3,-D/2+10,h+1,h+6,"屋上")
    G=at(P,W*.14,0); c,q=h+9.6,7.6; m=("看板_赤","看板_黄","看板_青","看板_緑","橙","壁_クリーム")                                                                                # 観覧車
    for s in(-1.2,1.2):
        [michi.bar(G,"壁_白",(x,s*1.6,h+1),(0,s,c),.16,6) for x in(-4,4)]; A=[(q*math.cos(math.tau*i/24),s*.75,c+q*math.sin(math.tau*i/24)) for i in range(24)]; [michi.bar(G,"看板_赤",u,v,.07,5) for u,v in zip(A,A[1:]+A[:1])]; [michi.bar(G,"壁_白",(0,s*.75,c),A[i],.045,4) for i in range(0,24,2)]
    michi.bar(G,"鉄",(0,-1.5,c),(0,1.5,c),.3,10)
    for i in range(12): a=math.tau*i/12; x,z=q*math.cos(a),c+q*math.sin(a); michi.bar(G,"鉄",(x,-.95,z),(x,.95,z),.05,5); G.box(m[i%6],x-.62,x+.62,-.62,.62,z-1.75,z-1.05,bottom=True); G.box("窓",x-.56,x+.56,-.56,.56,z-1.05,z-.5); G.box(m[i%6],x-.68,x+.68,-.68,.68,z-.5,z-.35,bottom=True)
def tank(P,l,w,d,r,L):
    """配水場。いちばん高い所の給水塔"""
    ground(P,"芝生",-w/2+.6,w/2-.6,-d/2+.6,d/2-.6,.01); T="TOWN_給水塔"
    if parts.has(T): parts.on(P,T,0,-d*.1)
    else: michi.drum(P,"壁_灰",0,-d*.1,3,2.4,0,19,24); michi.drum(P,"壁_白",0,-d*.1,2.6,7,19,22,28); michi.drum(P,"壁_白",0,-d*.1,7,7,22,28,28); michi.drum(P,"壁_白",0,-d*.1,7.3,.6,28,30,28)
    for x in(-w*.3,w*.3): P.box("壁_灰",x-9,x+9,-d*.38,-d*.12,0,1.6,"芝生")
    P.box("壁_クリーム",w*.2,w*.2+8,d/2-12,d/2-6,0,3.4,"屋上"); ground(P,"道_古い",-3,3,-2,d/2,.02); trees(P,L,[(x,s*(d/2-2.2)) for s in(-1,1) for x in range(int(-w/2+4),int(w/2-3),7) if s<0 or abs(x)>6],r,(6,10)); fence(P.M,l,L,r,"網",6,1.8)
def shori(P,l,w,d,r,L):
    ground(P,"芝生",-w/2+.6,w/2-.6,-d/2+.6,d/2-.6,.01); ground(P,"道_古い",-w/2+4,w/2-4,d/2-24,d/2-16,.02); n=int((w-60)/22)
    for i in range(n): x=-w/2+16+22*i; [(michi.drum(P,"壁_灰",x,y,9,9,0,1.4,28,False),michi.drum(P,"壁_灰",x,y,8.7,8.7,0,1.4,28,False),P.poly("川",[(x+8.7*math.cos(math.tau*k/28),y+8.7*math.sin(math.tau*k/28),.9) for k in range(28)]),P.box("鉄_灰",x-.5,x+.5,y-9,y+9,1.5,1.65,bottom=True)) for y in(-d/2+16,-d/2+37)]
    for i in range(4): x=-w/2+20+16*i; P.box("壁_灰",x-7,x+7,-d/2+50,d/2-28,0,1.5,"川")
    H=at(P,w/2-24,-d/2+22); kit.block(H,34,20,r,L,3,False,True); michi.drum(P,"壁_白",w/2-16,d/2-40,7,7,0,13,24); michi.drum(P,"壁_白",w/2-16,d/2-40,7,.5,13,16,24); trees(P,L,[(x,d/2-3) for x in range(int(-w/2+4),int(w/2-4),7) if abs(x)>8],r,(5,9)); fence(P.M,l,L,r,"網",8,1.8)
def pump(P,l,w,d,r,L):
    ground(P,"側溝",-w/2+.5,w/2-.5,-d/2+.5,d/2-.5,.01); P.box("壁_クリーム",-13,13,-d/2+6,-d/2+20,0,11,"屋上"); windows(P,-13,13,-d/2+6,-d/2+20,6,3,3.4,L); P.front("シャッター",-3,3,.05,5,-d/2+20.03); P.box("壁_灰",-16,16,-d/2+2,-d/2+6,0,5); [P.box("鉄_灰",x-2.2,x+2.2,-d/2+1.6,-d/2+2,0,6.4) for x in(-9,-3,3,9)]; fence(P.M,l,L,r,"網",6,1.8)
def henden(P,l,w,d,r,L):
    ground(P,"砕石",-w/2+.5,w/2-.5,-d/2+.5,d/2-.5,.01); H=9
    for x in range(int(-w/2+6),int(w/2-4),9):
        for y in(-d/2+5,d/2-7): [michi.bar(P,"鉄_灰",(x+a*.5,y+b*.5,0),(x+a*.25,y+b*.25,H),.05,4) for a in(-1,1) for b in(-1,1)]
        P.box("鉄_灰",x-.2,x+.2,-d/2+5,d/2-7,H-.4,H,bottom=True); [michi.drum(P,"碍子",x,y,.1,.1,H-1.5,H-.4,8) for y in(-3,0,3)]
        if x%2: P.box("変圧器",x-2,x+2,-1.6,1.6,.4,3.6); [michi.drum(P,"碍子",x+u,0,.16,.08,3.6,5,8) for u in(-1,0,1)]; [P.box("鉄_灰",x-2.4,x-2.05,-1.4+.4*i,-1.2+.4*i,.6,3.2) for i in range(7)]
    michi.wire(P.M,P.p(-w/2+6,0,H-1.5),P.p(w/2-6,0,H-1.5),.4,.02); P.box("壁_灰",w/2-12,w/2-3,-d/2+2,-d/2+8,0,4,"屋上"); fence(P.M,l,L,r,"網",5,2.2)
def shako(P,l,w,d,r,L):
    ground(P,"道_古い",-w/2+.4,w/2-.4,-d/2+.4,d/2-.2,.008); P.box("鉄板_灰",-w/2+4,-w/2+34,-d/2+3,-d/2+17,0,6.5); kit.gable(P,"屋根_青","鉄板_灰",-w/2+4,-w/2+34,-d/2+3,-d/2+17,6.5,2,.3); [P.front("シャッター",x,x+6,.05,5,-d/2+17.03) for x in(-w/2+6,-w/2+15,-w/2+24)]; [bus(P,x,-d/2+10+r.uniform(-.3,.3)) for x in [-w/2+42+4*i for i in range(int((w-50)/4))] if r.random()<.6] if L>=2 else 0; fence(P.M,l,L,r,"網",10,1.6)
# ---- ひろばと公園
def hiroba(P,l,w,d,r,L):
    """駅前広場。バスとタクシーが回る。まん中の島に噴水"""
    P.M.quad("道",[(q[0],q[1],l["z"]+.0) for q in l["p"]]); a=w>=d; W,D=(w,d) if a else (d,w); Q=P if a else at(P,0,0,math.pi/2); F="TOWN_駅前の噴水"; n=20; e=[(W*.27*math.cos(math.tau*i/n),D*.2*math.sin(math.tau*i/n)) for i in range(n)]
    Q.poly("歩道",[(*q,.15) for q in e]); [Q.poly("側溝",[(*u,0),(*v,0),(*v,.15),(*u,.15)]) for u,v in zip(e,e[1:]+e[:1])]; parts.has(F) and (parts.rust(F,"石"),parts.on(Q,F,0,0,.15)); p=[tuple(q) for q in l["p"]]; z=l["z"]; c=(sum(q[0] for q in p)/len(p),sum(q[1] for q in p)/len(p)); s=lambda q,k:(q[0]+(c[0]-q[0])*k,q[1]+(c[1]-q[1])*k)
    for u,v in zip(p,p[1:]+p[:1]):                                                      # まわりの歩道
        if math.dist(u,v)<.3: continue
        k=.13; A,B=s(v,k),s(u,k); P.M.quad("歩道",[(*u,z+.14),(*v,z+.14),(*A,z+.14),(*B,z+.14)]); P.M.quad("側溝",[(*B,z),(*A,z),(*A,z+.14),(*B,z+.14)][::-1])
    trees(Q,L,[(x,y) for x in(-W*.2,W*.2) for y in(-1.2,1.2)],r,(5,7),1); [bus(Q,x,-D*.29,math.pi/2) for x in(-W*.2,W*.06)] if L>=2 else 0; [parts.on(Q,"TOWN_車",x,D*.29,turn=math.pi/2) if parts.has("TOWN_車") and L>=3 else kit.car(at(Q,x,D*.29,math.pi/2),0,0,r) for x in(-W*.24,-W*.12,0)]
    michi.drum(Q,"鉄_灰",W*.3,0,.1,.08,0,4.6,10); Q.box("鉄_灰",W*.3-.5,W*.3+.5,-.14,.14,3.7,4.7,bottom=True); [Q.poly("看板_白",[(W*.3+.42*math.cos(.4488*i),g*.145,4.2+.42*math.sin(.4488*i)) for i in range(14)][::-g]) for g in(-1,1)]
def play(P,x,y,r,L):
    """すべり台、ぶらんこ、砂場"""
    Q=at(P,x,y); m=r.choice(("看板_青","看板_赤","看板_黄")); Q.box("歩道",-6.6,-3.4,-1.6,1.6,0,.22); Q.box("校庭",-6.4,-3.6,-1.4,1.4,.1,.17)
    for a in(-1.6,1.6): [michi.bar(Q,m,(a,s*.9,0),(a,0,2.4),.045,6) for s in(-1,1)]
    michi.bar(Q,m,(-1.6,0,2.4),(1.6,0,2.4),.05,6); [(michi.bar(Q,"鉄",(b+g,0,2.4),(b+g,0,.45),.012,3),Q.box("木",b-.25,b+.25,-.1,.1,.42,.46)) for b in(-.75,.75) for g in(-.22,.22)]
    S=at(Q,5,0); S.box(m,-.5,.5,-.5,.5,1.75,1.82,bottom=True); [michi.bar(S,"鉄_灰",(a*.45,b*.45,0),(a*.45,b*.45,2.5),.035,6) for a in(-1,1) for b in(-1,1)]; S.poly("車_銀",[(-.35,.5,1.8),(.35,.5,1.8),(.35,3.4,.3),(-.35,3.4,.3)]); S.poly("車_銀",[(.35,.5,1.78),(-.35,.5,1.78),(-.35,3.4,.28),(.35,3.4,.28)]); [S.poly(m,[(a,.5,1.75),(a,3.4,.25),(a,3.4,.45),(a,.5,2.0)][::g]) for a in(-.36,.36) for g in(1,-1)]; [S.box("鉄_灰",-.4,.4,-.6-.18*i,-.45-.18*i,1.6-.28*i,1.65-.28*i,bottom=True) for i in range(6)]
def kouen(M,l,L):
    """公園。地面の傾きのまま。木かげ、遊具、ベンチ、藤棚"""
    p=[tuple(q) for q in l["p"]]; x,y,a,w,d=l["r"]; r=R("公園",l["s"]); P=doboku.Slant(M,x,y,a); A=doboku.area(p); wood=l.get("name") or A>3200
    if L<2: [doboku.far_tree(M,*q,city.ground(*q),r.uniform(5,11),r) for q in doboku.scatter(p,int(A/110),r)]; return
    for q in doboku.scatter(p,int(A/(70 if wood else 48)),r):
        e=doboku.rim(p,*q)
        if .8<e and (e<4.5 or wood and r.random()<.7): doboku.tree(M,*q,r.uniform(5,11),r,L)
    if "塚山" not in l.get("name","") and w>16 and d>14: play(P if False else kit.Put(M,*P.p(0,0,0)[:2],a,city.ground(x,y)),0,0,r,L)
    if L>=3:
        for _ in range(int(A/240)+1): u,v=r.uniform(-w/2+2,w/2-2),r.choice((-1,1))*(d/2-2.4); share.put(P,"ベンチ",lambda Q:bench(Q),u,v,0,0 if v<0 else math.pi)
        for q in doboku.scatter(p,int(A/5),r):
            if doboku.rim(p,*q)<3+2*r.random() or r.random()<.12: doboku.grass(M,*q,r,1)
        if w>16 and d>14 and "塚山" not in l.get("name",""): kouen_mono(M,l,p,P,w,d,a,r)
        if d>18: Q=at(P,-w/2+5,-d/2+4.5); Q.z=city.ground(Q.x,Q.y); [Q.box("木",u-.09,u+.09,v-.09,v+.09,-.2,2.5) for u in(-2.4,0,2.4) for v in(-1.4,1.4)]; [Q.box("木",-3,3,v-.06,v+.06,2.5,2.62,bottom=True) for v in(-1.4,-.7,0,.7,1.4)]; [michi.bush(Q,r.uniform(-2.8,2.8),r.uniform(-1.5,1.5),2.5,r.uniform(.25,.45),r,16) for _ in range(26)]
def kouen_mono(M,l,p,P,w,d,a,r):
    """公園のふちの低い柵と入口の車止め、水飲み、時計、鉄棒、掲示板、便所、くずかご。どれも足もとの地面の高さに立てる"""
    g=city.ground; T=lambda x,y,t=0.: kit.Put(M,x,y,t,g(x,y)); m=r.choice(("柵","鉄_灰","看板_緑")); n=len(p); A=sum(u[0]*v[1]-v[0]*u[1] for u,v in zip(p,p[1:]+p[:1])); o=1 if A>0 else -1; far=20.
    for (x0,y0),(x1,y1) in zip(p,p[1:]+p[:1]):
        e=math.dist((x0,y0),(x1,y1))
        if e<1.2: continue
        c,q=(x1-x0)/e,(y1-y0)/e; f=lambda t:(x0+c*t-q*.45*o,y0+q*t+c*.45*o); G=[]; v=22-far                                             # 入口は、ふちにそって22mごと
        while v<e-1.7: G+=[max(1.7,v)] if e>4 else []; v=(G[-1] if G else e)+22
        far=e-G[-1] if G else far+e; t=.25; prev=None
        while t<e-.1:
            if any(abs(t-v)<1.5 for v in G): prev=None; t+=.1; continue
            x,y=f(t); h=g(x,y); michi.drum(T(x,y),"側溝",0,0,.055,.055,-.1,.72,6)
            if prev: [michi.bar(michi.World(M),m,(*prev[:2],prev[2]+z),(x,y,h+z),.021,6) for z in(.32,.62)]
            prev=(x,y,h); t+=1.6 if not any(0<v-1.5-t<1.6 for v in G) else max(.3,next(v-1.5-t for v in G if 0<v-1.5-t<1.6)-.02)
        for v in G:                                                       # 入口の車止め
            for k in(-.75,.75): x,y=f(v+k); Q=T(x,y); michi.drum(Q,"車_銀",0,0,.06,.06,-.1,.8,10); michi.drum(Q,"黄",0,0,.062,.062,.62,.70,10,False)
    ins=lambda u,v:(lambda z:z[:2] if doboku.rim(p,*z[:2])>1.2 else None)(P.p(u,v,0)); ang=a
    def on(u,v,make,t=0.):
        z=ins(u,v)
        if z: make(T(*z,ang+t))
    on(-2,-d*.28,lambda Q:(Q.box("側溝",-.45,.45,-.45,.45,-.1,.05),michi.drum(Q,"歩道",0,0,.16,.16,.05,.72,12),michi.drum(Q,"歩道",0,0,.27,.27,.72,.80,14),michi.drum(Q,"浴室タイル",0,0,.22,.22,.80,.803,14),michi.bar(Q,"車_銀",(0,0,.80),(0,.02,.90),.012,6),michi.bar(Q,"車_銀",(0,.16,.45),(0,.27,.43),.014,6)))          # 水飲み
    def clock(Q):
        michi.drum(Q,"鉄_灰",0,0,.07,.055,-.1,3.5,10); n_=20
        for s in(1,-1): F=lambda k,y:[(k*math.cos(math.tau*i/n_),y*s,3.78+k*math.sin(math.tau*i/n_)) for i in range(n_)][::-s]; Q.poly("壁_灰",F(.32,.06)); Q.poly("看板_白",F(.28,.064)); [Q.poly("鉄",[(u*k*s,.068*s,3.78+v*k) for u,v in((-.02*b,.02*c_),(.02*b,-.02*c_),(c_,b),(c_,b))][:3][::s]) for k,(c_,b) in((.15,(.8,.6)),(.23,(-.2,.98)))]
        michi.drum(Q,"壁_灰",0,0,.0,.0,3.4,3.41,3,False); [Q.poly("壁_灰",[(.32*math.cos(math.tau*i/n_),-.06,3.78+.32*math.sin(math.tau*i/n_)),(.32*math.cos(math.tau*(i+1)/n_),-.06,3.78+.32*math.sin(math.tau*(i+1)/n_)),(.32*math.cos(math.tau*(i+1)/n_),.06,3.78+.32*math.sin(math.tau*(i+1)/n_)),(.32*math.cos(math.tau*i/n_),.06,3.78+.32*math.sin(math.tau*i/n_))]) for i in range(n_)]
    on(9.5,d*.22,clock)
    def tetsubo(Q):
        for i,h in enumerate((.9,1.15,1.4)): x=-2.4+1.6*i; [michi.drum(Q,"看板_青",x+k,0,.035,.035,-.2,h+.02,8) for k in((0,1.6) if i==2 else (0,))]; michi.bar(Q,"車_銀",(x,0,h),(x+1.6,0,h),.015,8)
        michi.drum(Q,"看板_青",-2.4+1.6,0,.035,.035,-.2,1.17,8)
    on(w*.30,-d*.22,tetsubo,.2)
    def board(Q):
        [Q.box("鉄_灰",x-.03,x+.03,-.03,.03,-.1,1.95) for x in(-.75,.75)]; Q.box("壁_薄緑",-.8,.8,-.04,.03,.95,1.9,bottom=True); Q.box("屋根_灰",-.9,.9,-.16,.2,1.95,2.0,bottom=True)
        for i in range(5): u=-.68+.28*i; h=r.uniform(.28,.42); Q.front(r.choice(("看板_白","看板_白","布_黄","布_桃","布_青")),u,u+.24,1.75-h,1.78,.034); [Q.front("鉄",u+.03,u+.03+r.uniform(.08,.17),1.70-.05*k,1.713-.05*k,.036) for k in range(4)]
    on(-w*.34,d/2-2.2,board)
    def wc(Q):
        Q.box("側溝",-1.8,1.8,-1.4,1.7,-.15,.08); Q.box("壁_クリーム",-1.6,1.6,-1.2,1.2,.08,2.45); Q.box("屋上",-1.85,1.85,-1.45,1.6,2.45,2.6,bottom=True); Q.box("タイル_茶",-1.615,1.615,-1.215,1.215,.08,1.0); [(Q.front("鉄",x-.42,x+.42,.1,2.1,1.22),Q.box("壁_クリーム",x-.6,x+.6,1.95,2.05,.08,1.9),Q.box(c,x-.13,x+.13,1.22,1.235,2.14,2.36,bottom=True)) for x,c in((-.85,"看板_青"),(.85,"看板_赤"))]; [Q.front("すりガラス",x-.3,x+.3,1.75,2.15,-1.22,-1) for x in(-.85,.85)]
    if w*d>900: on(w*.36,-d/2+3.4,wc)
    on(4.4,d*.30,lambda Q:(michi.drum(Q,"看板_緑",0,0,.2,.24,0,.62,12,False),michi.drum(Q,"看板_緑",0,0,.23,.19,.60,.02,12)))
def bench(P): [P.box("側溝",x-.06,x+.06,-.2,.2,0,.4) for x in(-.65,.65)]; [P.box("木",-.85,.85,y-.065,y+.065,.4,.445,bottom=True) for y in(-.15,0,.15)]; [P.box("木",-.85,.85,-.28,-.24,z,z+.1,bottom=True) for z in(.6,.76)]
def busstop(M,p,L):
    """停留所。丸い札の標識とベンチ"""
    if L<2: return
    _,x,y,z,a,s,name=p; P=kit.Put(M,x,y,a,z+(.13)); o=1 if s<0 else -1; P=at(P,0,0,0 if o>0 else math.pi); michi.drum(P,"側溝",0,-.55,.22,.2,0,.12,10); michi.drum(P,"鉄_灰",0,-.55,.03,.03,.1,2.6,8); [P.poly("看板_白",[(.3*math.cos(.4488*i),-.55+g*.02,2.35+.3*math.sin(.4488*i)) for i in range(14)][::-g]) for g in(-1,1)]; [P.poly("看板_緑",[(.3*math.cos(.4488*i),-.55+g*.024,2.35+.3*math.sin(.4488*i)) for i in range(8)][::-g]) for g in(-1,1)]; P.box("看板_白",-.24,.24,-.57,-.53,1.2,1.85,bottom=True); share.put(P,"ベンチ",bench,1.6,-.7,0,0) if L>=3 else 0
# ---- 使い道から建て方へ
MINKA="-725.110"                                                            # 手作りの民家を建てる敷地。根岸の道から入る路地の、昭和35年の家（間口8.3m、奥行14m）
F={"梨くんのアパート":apaato,"農家":nouka,"町工場":koba,"倉庫":souko,"資材置き場":okiba,"コンビニ":konbini,"給油所":gs,"学校":school,"団地":danchi,"病院":hospital,"役所":office,"交番":koban,"郵便局":post,"消防署":fire,"幼稚園":youchien,"公民館":kouminkan,"銭湯":sento,"神社":jinja,"小さな社":hokora,"寺":tera,"工場":kanzume,"百貨店":depato,"配水場":tank,"処理場":shori,"ポンプ場":pump,"変電所":henden,"車庫":shako,"広場":hiroba}
def lot(M,l,L,ps=()):
    u=l["use"]
    if "r" not in l: doboku.pad(M,l,L) if u not in("池",) else 0; return
    x,y,a,w,d=l["r"]; r=R(l["s"])
    if u=="梨園": return doboku.orchard(M,l,L)
    if u in("畑","農地"): return doboku.rows(M,l,L)
    if u in("公園","池"): return kouen(M,l,L) if u=="公園" else None
    if u=="墓地": return reien(M,l,L)
    if u=="田": doboku.pad(M,l,L,"草地") if L<2 else [doboku.retain(M,(q[0],q[1]),(q[2],q[3]),q[4],q[5],l["z"],l["z"],"草地" if False else "側溝") for q in l.get("h",[])]; return doboku.paddy(M,l,L)
    P=kit.Put(M,x,y,a,l["z"]); P.era=l.get("y",1990); P.d=d; big=u in("学校","病院","寺","神社","工場","配水場"); doboku.pad(M,l,L,"地面" if u!="すき間" else "土"); e=None
    if u=="すき間" or w<4.2 or d<4.5: (L>=3 and akichi.weeds(P,-w/2+.2,w/2-.2,-d/2+.2,d/2-.2,int(w*d*.6),r)); return
    fl=l.get("fl",2)
    if l["s"]==MINKA and parts.has("TOWN_民家"):                                                    # dotsくんの手作りの平屋（中まで歩ける）。奥の3mは庭
        parts.on(P,"TOWN_民家",0,(d-11)/2); trees(P,L,[(-w/2+1.6,-d/2+1.6),(w/2-1.8,-d/2+1.9)],r,(3.5,5)); fence(M,l,L,r,"塀_ブロック",3,1.2)
    elif u=="家": e=ie_(P,l,w,d,r,L)
    elif u=="アパート": Q=at(P,0,max(0,(d-16)/2)); Q.d=min(d,16); Q.apt=1; e=kit.block(Q,min(w,30),min(d,16),r,L,fl)
    elif u=="マンション": e=biru(P,l,w,d,r,L,fl,r.random()<.3)
    elif tenpo.is_(l): e=tenpo.build(P,l,L)
    elif u in("店","ビル","診療所"): e=biru(P,l,w,d,r,L,fl,u!="診療所") if u!="店" or r.random()<.72 or w<5 else kit.house(P,min(w,15),d,r,L)
    elif u in("沿道店","スーパー"): ooki(P,l,w,d,r,L,1 if u!="スーパー" or w*d<1500 else 2,"ナシノストア" if u=="スーパー" else None)
    elif u=="大型店": ooki(P,l,w,d,r,L,3,"ナシノ")
    elif u=="駐車場": akichi.parking(P,w,d,r,L,kit.car)
    elif u=="空き地": akichi.vacant(P,w,d,r,L)
    elif u in F: e=F[u](P,l,w,d,r,L)
    if e and L>=3 and ps and isinstance(e,tuple): michi.drop(M,P,*e,ps)
