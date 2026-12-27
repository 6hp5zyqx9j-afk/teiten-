"""線路ぎわ。踏切（渡り板、停止線、警報機と遮断機）、細い道の行き止まり、線路ぞいの柵、草、ケーブルのふた。
   座標は線路の中心から: x は線路に沿って西へ、y は南へ。高さは地面から"""
import math,city,kit,michi,parts
KEI,SHA="TOWN_踏切警報機","TOWN_踏切遮断機"                               # dotsくんの形。届いていれば、簡単な形の代わりに置く
from city import R,lines
Y=6.55; HALF=1.62; RISE=3.2; FENCE=4.5; TOP=.158      # 渡り板の半分の幅、坂の始まり、柵の位置、板の高さ（レールの頭は .1735）
def kind(p,w):
    if city.HOME[0]-1<p<city.HOME[1]+1: return None                         # アパートの前は、部屋のモデルに作ってある
    if abs(p-city.STATION[0])<66 and w<8: return "止"                       # ホームの所は渡れない
    if p==38: return "人"
    return "踏切" if w>=4.6 else "止"
def gaps(a,b):
    """柵を立てる区間。踏切とホームとアパートの前を除く"""
    H=city.HOME; S=city.STATION[0]; X=[(H[0]-.3,H[1]+.3),(S-62,S+62)]+[(p-w/2-1.1,p+w/2+1.1) for p,w in lines("x") if kind(p,w) in("踏切","人")]
    out=[(a,b)]
    for u,v in X: out=[q for c,d in out for q in((c,min(d,u)),(max(c,v),d)) if q[1]-q[0]>.4]
    return out
def along(x0,x1,n0=2.0):
    n=max(1,round((x1-x0)/n0)); return [x0+(x1-x0)*i/n for i in range(n+1)]
def deck(P,w,r):
    """レールの間と外の板。車輪の通るすき間を空ける"""
    a,b=-w/2-.35,w/2+.35; n=max(3,round((b-a)/1.15))
    for y0,y1,m in((-HALF,-.55-.055,"側溝"),(-.55+.10,.55-.10,"側溝"),(.55+.055,HALF,"側溝")):
        for i in range(n):
            u,v=a+(b-a)*i/n+.008,a+(b-a)*(i+1)/n-.008; z=TOP+r.uniform(-.004,.003); P.box(m if r.random()<.86 else "歩道",u,v,y0+.006,y1-.006,.04,z)
        P.box("鉄",a,b,y0+.02,y1-.02,.03,TOP-.03)
    for s in(-1,1):                                                          # 道からの、ゆるい坂。継ぎ足した黒い舗装
        y0,y1=s*RISE,s*HALF; Q=[(a+.2,y0,.004),(b-.2,y0,.004),(b,y1,TOP-.006),(a,y1,TOP-.006)]; P.poly("道_古い",Q if s<0 else Q[::-1])
        for x,x0 in((a,a+.2),(b,b-.2)): T=[(x0,y0,0),(x,y1,0),(x,y1,TOP-.006)]; P.poly("道_古い",T); P.poly("道_古い",T[::-1])
def stripe(P,x,y,r0,z0,z1,step=.32,n=10):
    z=z0; k=0
    while z<z1-.01: michi.drum(P,"黄" if k%2==0 else "鉄",x,y,r0,r0,z,min(z1,z+step),n,False); z+=step; k+=1
    michi.drum(P,"鉄",x,y,r0,r0*.6,z1,z1+.03,n)
def disc(P,m,x,y,z,r,s,n=14):
    q=[(x+r*math.cos(6.2832*i/n),y,z+r*math.sin(6.2832*i/n)) for i in range(n)]; P.poly(m,q if s<0 else q[::-1])
def beam(P,m,a,b,h,y0,y1):
    """斜めの板。a,b は (x,z)、y0〜y1 が厚み"""
    d=math.hypot(b[0]-a[0],b[1]-a[1]); u,v=-(b[1]-a[1])/d*h/2,(b[0]-a[0])/d*h/2; q=[(a[0]-u,a[1]-v),(b[0]-u,b[1]-v),(b[0]+u,b[1]+v),(a[0]+u,a[1]+v)]
    P.poly(m,[(x,y0,z) for x,z in q]); P.poly(m,[(x,y1,z) for x,z in q][::-1])
    for (x,z),(c,e) in zip(q,q[1:]+q[:1]): P.poly(m,[(x,y0,z),(x,y1,z),(c,y1,e),(c,y0,e)])
def warn(P,x,s,r):
    """警報機。s の向き（-1=北、1=南）から来る人に見せる"""
    if parts.has(KEI): parts.on(P,KEI,x,s*2.95,turn=0 if s>0 else math.pi); return
    y=s*2.95; P.box("側溝",x-.24,x+.24,y-.24,y+.24,-.05,.10); stripe(P,x,y,.055,.1,3.35)
    for g in(-1,1):                                                          # ばってん。黄と黒
        for i in range(6): t=lambda k:(x+g*(-.5+k/6),2.72+(k/6)*.62); beam(P,"黄" if i%2 else "鉄",t(i),t(i+1),.13,y+s*(.075+.012*g)-.008,y+s*(.075+.012*g)+.008)
    P.box("鉄",x-.46,x+.46,y-.03,y+.03,2.26,2.31)
    for g in(-1,1):                                                          # 赤い灯と、ひさしと、丸い黒板。両面
        for f in(s,-s): disc(P,"鉄",x+g*.33,y+f*.055,2.28,.19,f); disc(P,"信号_赤",x+g*.33,y+f*.075,2.28,.088,f); q=[(x+g*.33+.105*math.cos(.35+.408*i),2.28+.105*math.sin(.35+.408*i)) for i in range(7)]; [P.poly("鉄",[(a[0],y+f*.06,a[1]),(b[0],y+f*.06,b[1]),(b[0],y+f*.24,b[1]),(a[0],y+f*.24,a[1])][::k]) for a,b in zip(q,q[1:]) for k in(1,-1)]
    michi.drum(P,"鉄_灰",x,y,.11,.15,3.38,3.56,10); P.box("看板_黄",x-.2,x+.2,y+s*.06-.006,y+s*.06+.006,1.35,1.75); P.box("鉄_灰",x-.13,x+.13,y-s*.06-.1,y-s*.06+.1,.75,1.2)      # 鐘、注意の札、非常ボタンの箱
def gate(P,x,s,out,l):
    """遮断機。竿は上がっている。out は竿の倒れる向き"""
    if parts.has(SHA): parts.on(P,SHA,x,s*2.75,turn=0 if s>0 else math.pi,flip=out*s<0); return      # 竿は道の側へ倒れる向き
    y=s*2.75; P.box("側溝",x-.26,x+.26,y-.26,y+.26,-.05,.12); P.box("看板_黄",x-.17,x+.17,y-.15,y+.15,.12,1.02); P.box("鉄",x-.175,x+.175,y-.155,y+.155,.62,.72); P.box("鉄",x-.10,x+.10,y+s*.151-.02,y+s*.151+.02,.8,1.0)
    a=math.radians(83); n=max(4,round(l/.45)); t=lambda k:(x+out*l*k/n*math.cos(a),y+s*.2,.92+l*k/n*math.sin(a))
    for i in range(n): michi.bar(P,"黄" if i%2 else "鉄",t(i),t(i+1),.026-.010*i/n,6)
    b=(x-out*.55*math.cos(a),y+s*.2,.92-.55*math.sin(a)); michi.bar(P,"鉄",t(0),b,.022,5); P.box("鉄_灰",b[0]-.08,b[0]+.08,b[1]-.05,b[1]+.05,b[2]-.05,b[2]+.13)
def cross(M,p,w,L,foot=False):
    r=R("踏切",round(p)); P=kit.Put(M,p,Y); W=1.9 if foot else w; deck(P,W,r); lane=w>=5
    if L<3: return
    if foot:
        for s in(-1,1):
            [stripe(P,x,s*2.9,.045,0,.85,.2,8) for x in(-W/2-.1,W/2+.1)]; _shut(P,-w/2-.5,-W/2-.25,s,r); _shut(P,W/2+.25,w/2+.5,s,r)
        return
    for s in(-1,1):                                                          # 左側通行: 北から来る人の左は東（-x）…南から来る人の左は西
        l=s*1; x=l*(w/2+.42); warn(P,x,s,r); gate(P,x+l*.0,s*1.32,-l,min(4.6,w*.5+.3) if w>=8 else w*.92)
        if w>=8: gate(P,-x,s*1.32,l,min(4.6,w*.5+.3))
        q=s*4.55; e=w/2-(michi.WALK if w>=14 else 0)-.55; a,b=(.1*l,l*e) if lane else (-e,e); a,b=min(a,b),max(a,b); Q=[(a,q-.22,.0128),(b,q-.22,.0128),(b,q+.22,.0128),(a,q+.22,.0128)]; P.poly("線",Q)      # 停止線
        for x in(-w/2-.62,w/2+.62):                                          # 板の端に落ちないための杭
            stripe(P,x,s*1.75,.04,0,.8,.2,8)
    P.box("鉄_灰",w/2+1.3,w/2+1.95,-3.35,-2.95,0,1.45); P.box("鉄_灰",w/2+1.25,w/2+2.0,-3.4,-2.9,1.45,1.5); P.front("サッシ",w/2+1.36,w/2+1.89,.15,1.38,-2.945)      # 器具箱
def _shut(P,a,b,s,r):
    y=s*(FENCE+.32)
    for x in along(a,b,1.7): P.box("柵",x-.05,x+.05,y-.05,y+.05,0,.82)
    P.box("サッシ",a,b,y+s*.06-.015,y+s*.06+.015,.42,.74); P.box("サッシ",a,b,y+s*.085-.012,y+s*.085+.012,.49,.55); P.box("サッシ",a,b,y+s*.085-.012,y+s*.085+.012,.62,.68)
def shut(M,p,w,L):
    """行き止まり。線路ぎわで舗装が切れて、草とガードレール"""
    r=R("行き止まり",round(p)); P=kit.Put(M,p,Y)
    for s in(-1,1):
        a,b=-w/2-.45,w/2+.45; y0,y1=s*1.47,s*(FENCE-.25); Q=[(a,y0,.02),(b,y0,.02),(b,y1,.02),(a,y1,.02)]; P.poly("土",Q if s>0 else Q[::-1])
        if L<3: continue
        if abs(p-city.STATION[0])<62: continue
        _shut(P,a,b,s,r); m=r.choice(("看板_赤","橙")); [disc(P,m,x,s*(FENCE+.42),.58,.05,s,8) for x in(a+.3,0,b-.3)]
        for _ in range(int(w*5)): tuft(P,r.uniform(a,b),s*r.uniform(2.0,FENCE+.45),r)
def tuft(P,x,y,r,k=1):
    """草のひと株"""
    m=r.choice(("葉","葉_明","葉_明","芝","生垣")); h=r.choice((.12,.18,.25,.4))*r.uniform(.8,1.3)*k
    for i in range(r.randint(4,7)):
        a=r.uniform(0,6.283); l=h*r.uniform(.25,.7); c,s=math.cos(a),math.sin(a); t=.005+h*.019; z=h*r.uniform(.7,1.1); P.poly(m,[(x-s*t,y+c*t,0),(x+s*t,y-c*t,0),(x+c*l*.5,y+s*l*.5,z*.75),(x+c*l,y+s*l,z)])
def fence(M,a,b,s,r):
    """古い枕木に針金 / コンクリートの柱に鉄の管 / 金網"""
    y=s*FENCE; q=r.random(); W=michi.World(M); Q=along(a,b); pt=lambda x,z:(*city.warp(x,Y+y),city.G+z)
    for i,x in enumerate(Q):
        P=kit.Put(M,x,Y+y)
        if q<.45: h=r.uniform(.98,1.16); t=r.uniform(-.03,.03); P.box("枕木",-.10,.10,-.07+t,.07+t,0,h)
        elif q<.75: P.box("側溝",-.06,.06,-.06,.06,0,1.12)
        else: michi.drum(P,"柵",0,0,.03,.03,0,1.5,6)
        if i==len(Q)-1: break
        u=Q[i+1]
        if q<.45: [michi.bar(W,"鉄",pt(x,z-.0),pt(u,z+r.uniform(-.03,.03)),.006,3) for z in(.3,.6,.88)]
        elif q<.75: [michi.bar(W,"鉄_灰",pt(x,z),pt(u,z),.024,6) for z in(.5,.98)]
        else:
            [michi.bar(W,"柵",pt(x,z),pt(u,z),.017,4) for z in(.1,1.47)]; f=lambda k,z:pt(x+(u-x)*k,z)
            for k in range(-6,10):                                           # 金網は、斜めの細い針金
                for g in(1,-1):
                    c,d=(k/10,0),(k/10+.6,1); c0=max(0,-c[0]/.6) if c[0]<0 else 0; d0=min(1,(1-c[0])/.6); A,B=c[0]+.6*c0,c[0]+.6*d0
                    if B>A: michi.bar(W,"柵",f(A if g>0 else 1-A,.1+1.37*c0),f(B if g>0 else 1-B,.1+1.37*d0),.0028,3)
def side(M,x0,x1,L):
    """このますの線路ぎわ全部"""
    for p,w in lines("x"):
        if x0<=p<x1: k=kind(p,w); k=="止" and shut(M,p,w,L); k in("踏切","人") and cross(M,p,w,L,k=="人")
    if L<3: return
    for a,b in gaps(x0,x1):
        for s in(-1,1):
            r=R("柵",round(a),s); c=a
            while c<b-.5:                                                    # 柵は所どころで種類が変わる
                d=min(b,c+r.uniform(22,60)); d=b if b-d<8 else d; fence(M,c,d,s,r); c=d
            q=a
            while q<b:                                                       # 草は柵の足もとに多く、線路の近くは少ない
                q+=r.uniform(.12,.55) if math.sin(q*.21+s)+math.sin(q*.083)>-.6 else r.uniform(.5,1.6); y=s*(FENCE+r.gauss(0,.22) if r.random()<.6 else r.uniform(1.75,FENCE)); x=min(b-.1,q); tuft(kit.Put(M,x,Y+y),0,0,r)
        michi.band(M,"側溝","y",Y,a,b,2.35,2.67,.075,None,8); [michi.band(M,"側溝","y",Y,a,b,o,0,-.03,.075,8) for o in(2.35,2.67)]; [kit.Put(M,q,Y+2.51).box("側溝",-.03,.03,-.16,.16,-.03,.074) for q in(a+.03,b-.03)]      # ケーブルを通す溝のふた
        q=math.ceil(a/.9)*.9
        while q<b-.05: P=kit.Put(M,q,Y+2.51); P.poly("鉄",[(-.007,-.16,.0765),(.007,-.16,.0765),(.007,.16,.0765),(-.007,.16,.0765)]); q+=.9
        q=math.ceil(a/100)*100
        while q<b: P=kit.Put(M,q,Y-2.3); P.box("看板_白",-.06,.06,-.06,.06,0,.8); q+=100      # 距離の杭
