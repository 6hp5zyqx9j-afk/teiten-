"""梨野の農の施設と、町の火の番。共同選果場（秋に梨を集めて、大きさで分けて箱につめる）、その前の直売所、消防団の詰所と火の見やぐら"""
import math,kit
from city import R
def konte(P,m,x,y,z,a=.52,b=.36,h=.30):
    """重ねる箱。口は開いていて、横に帯がある"""
    P.box(m,x-a/2,x+a/2,y-b/2,y+b/2,z,z+h-.02,"電線"); P.box(m,x-a/2-.012,x+a/2+.012,y-b/2-.012,y+b/2+.012,z+h-.06,z+h-.015)
def yama(P,x,y,nx,ny,nz,r,m):
    P.box("木",x-.05,x+nx*.54+.03,y-.05,y+ny*.38+.03,.0,.12)
    for i in range(nx):
        for j in range(ny):
            for k in range(max(1,nz-(r.random()<.35)-(r.random()<.2))): konte(P,m,x+.25+i*.54,y+.18+j*.38,.12+k*.30)
def senka(P,l,w,d,r,L):
    """共同選果場。広い前庭、のこぎりではない大屋根の建屋、前の深いひさし、横に事務所、道ぎわに直売所"""
    import shisetsu,michi,omote; W,D=min(w-9,38),min(d-17,24); h=5.6; y0=-d/2+max(2,(d-D)*.25); y1=y0+D; x0=-w/2+2; x1=x0+W; shisetsu.ground(P,"道_古い",-w/2+.2,w/2-.2,-d/2+.2,d/2,.005)
    m="鉄板_緑" if r.random()<.5 else "壁_クリーム"; n=max(3,int(W/5.5)); s=W/n
    P.front(m,x0,x1,0,h,y0,-1); P.side(m,y0,y1,0,h,x0,-1); P.side(m,y0,y1,0,h,x1,1); P.front(m,x0,x1,4.3,h,y1,1); kit.gable(P,"屋根_灰",m,x0,x1,y0,y1,h,2.6,.5); P.box("屋根_灰",x0,x1,y1,y1+4.2,4.2,4.34,bottom=True)
    [P.box("鉄_灰",x0+s*i-.1,x0+s*i+.1,y1+3.9,y1+4.1,0,4.2) for i in range(n+1)]; [P.box(m,x0+s*i-.18,x0+s*i+.18,y1-.12,y1,0,4.3) for i in range(1,n)]
    P.poly("側溝",[(x0,y0,.03),(x1,y0,.03),(x1,y1,.03),(x0,y1,.03)])
    if L<2: return
    P.front("壁_灰",x0,x1,0,h,y0+.05,1); shut=r.randrange(n)
    for i in range(n):
        a=x0+s*i
        if i==shut: P.front("シャッター",a+.2,a+s-.2,0,4.3,y1-.03,1)
        P.side("サッシ",y0+D*.2,y0+D*.8,3.6,4.6,x1+.02,1) if i==0 else 0; kit.window(P,a+s*.25,a+s*.75,3.4,4.5,y0,-1,L)
    c=x0+W/2; P.box("看板_白",c-3.4,c+3.4,y1+4.1,y1+4.2,4.36,5.5,bottom=True); omote.text(P,"看板_緑","ナシ",c+1.35,5.42,.98,y1+4.21); [P.box("鉄_灰",c+u-.04,c+u+.04,y1+3.6,y1+4.1,4.34,5.3) for u in(-2.8,0,2.8)]
    if L<3: return
    # 選果の台: ころの列が2すじ。箱が乗って流れる
    for j,yy in enumerate((y1-5.2,y1-8.6)):
        a,b=x0+1.6,x1-2.2; [P.box("鉄板_緑",a,b,yy+o-.04,yy+o+.04,.62,.78,bottom=True) for o in(-.36,.36)]; q=a+.1
        while q<b: michi.bar(P,"サッシ",(q,yy-.33,.76),(q,yy+.33,.76),.028,5); q+=.16
        for q in range(int((b-a)/2)+1): [P.box("鉄_灰",a+2*q-.03,a+2*q+.03,yy+o-.03,yy+o+.03,.0,.62) for o in(-.34,.34)]
        for q in range(int((b-a)/1.7)): r.random()<.5 and konte(P,"看板_黄",a+.6+1.7*q+r.uniform(-.3,.3),yy,.79)
    for i in range(n): i!=shut and r.random()<.8 and yama(P,x0+s*i+.7,y1+.6+r.uniform(0,.5),r.randint(2,4),r.randint(2,4),r.randint(3,6),r,r.choice(("看板_黄","看板_黄","看板_緑","看板_青")))
    [P.box("灯",x0+W*(i+.5)/6-.6,x0+W*(i+.5)/6+.6,yy-.07,yy+.07,4.1,4.17,bottom=True) for i in range(6) for yy in(y1-5.2,y1-8.6)]
    # 事務所と、道ぎわの直売所
    if w/2-x1>5.2:
        a,b=x1+.4,min(w/2-.8,x1+7); P.box("壁_白",a,b,y1-7,y1-1,0,3.1,"屋根_灰"); P.front("玄関戸",a+.4,a+1.25,.05,2.1,y1-.96,1); kit.window(P,a+1.7,b-.5,.9,2.1,y1-1,1,L); P.box("室外機",b-.9,b-.1,y1-.96,y1-.62,.02,.6)
    u=w/2-5.4; v=d/2-3.4; [P.box("鉄_灰",u+x-.04,u+x+.04,v+y-.04,v+y+.04,0,2.5) for x in(0,4.2) for y in(0,2.4)]; P.box("屋根_青",u-.35,u+4.55,v-.3,v+3.0,2.5,2.58,bottom=True); P.box("看板_白",u,u+4.2,v+2.42,v+2.5,1.95,2.45)
    omote.text(P,"看板_赤","ナシ",u+2.75,2.42,.42,v+2.51); P.front("壁_ベージュ",u,u+4.2,0,2.5,v+.02,1); P.box("木",u+.2,u+4.0,v+1.3,v+2.1,0,.72,"木")
    for i in range(6): x=u+.55+i*.6; r.random()<.8 and konte(P,"段ボール",x,v+1.7,.72,.46,.34,.18)
    [kit.car(P,x0+1.8+2.7*k,(y1+4.2+d/2)/2+1.5,r) for k in range(4) if r.random()<.7]; shisetsu.fence(P.M,l,L,r,"網",10,1.2)
def yagura(P,x,y,L,H=12.5):
    """火の見やぐら。鉄の足が4本、はしご、見張り台、とんがり屋根、半鐘、サイレンの拡声器"""
    from michi import bar,drum; m="鉄_灰"; f=lambda z:1.15-.72*z/H; C=((-1,-1),(1,-1),(1,1),(-1,1)); Z=[0,2.6,5,7.2,9.2,H-2.2]
    for a,b in zip(Z,Z[1:]):
        u,v=f(a),f(b)
        for i,(p,q) in enumerate(C):
            s,t=C[(i+1)%4]; bar(P,m,(x+p*u,y+q*u,a),(x+p*v,y+q*v,b),.055,4)
            if L>=2: bar(P,m,(x+p*u,y+q*u,a),(x+s*v,y+t*v,b),.022,3); bar(P,m,(x+s*u,y+t*u,a),(x+p*v,y+q*v,b),.022,3); bar(P,m,(x+p*v,y+q*v,b),(x+s*v,y+t*v,b),.03,3)
    z=H-2.2; k=.95; P.box(m,x-k,x+k,y-k,y+k,z,z+.06,bottom=True); u=.42; [bar(P,m,(x+p*u,y+q*u,z),(x+p*u,y+q*u,H),.04,4) for p,q in C]
    for g in(.5,1.0): [bar(P,m,(x+p*k,y+q*k,z+g),(x+C[(i+1)%4][0]*k,y+C[(i+1)%4][1]*k,z+g),.02,4) for i,(p,q) in enumerate(C)]
    [bar(P,m,(x+p*k,y+q*k,z),(x+p*k,y+q*k,z+1),.022,4) for p,q in C]; e=.95; [P.poly("屋根_灰",[(x+a[0]*e,y+a[1]*e,H),(x+b[0]*e,y+b[1]*e,H),(x,y,H+1.0)]) for a,b in zip(C,C[1:]+C[:1])]; [P.poly("鉄",[(x+b[0]*e,y+b[1]*e,H),(x+a[0]*e,y+a[1]*e,H),(x,y,H+.6)]) for a,b in zip(C,C[1:]+C[:1])]; bar(P,m,(x,y,H+.9),(x,y,H+1.7),.02,4)
    if L>=3:
        drum(P,"青緑",x,y,.2,.13,H-.95,H-.45,12); bar(P,m,(x,y,H-.45),(x,y,H),.012,4)
        for s in(-.17,.17): bar(P,m,(x+s,y+f(0)+.06,0),(x+s,y+f(z)+.06,z+.9),.018,4)
        for i in range(int(z/.32)): q=f(.3+.32*i)+.06; bar(P,m,(x-.17,y+q,.3+.32*i),(x+.17,y+q,.3+.32*i),.012,4)
        for s in(-1,1): drum(P,"車_白",x+s*.62,y+.1,.05,.05,z+1.0,z+1.25,8); P.box("車_白",x+s*.62-.17,x+s*.62+.17,y-.1,y+.42,z+1.2,z+1.5,bottom=True)
def tsumesho(P,l,w,d,r,L):
    """消防団の詰所。1階は赤いシャッターの車庫、2階は畳の部屋。となりに火の見やぐら"""
    import shisetsu,michi,omote; shisetsu.ground(P,"側溝",-w/2+.1,w/2-.1,-d/2+.1,d/2,.012); W=min(5.4,w-3.6); D=min(8,d-2.4); x0=-w/2+.6; x1=x0+W; y1=d/2-1.5; y0=y1-D; H=5.9
    P.box("壁_クリーム",x0,x1,y0,y1,0,H,"屋上"); P.box("サッシ",x0-.04,x1+.04,y0-.04,y1+.04,H,H+.06)
    if L>=2: P.front("看板_赤",x0+.4,x0+3.6,0,2.75,y1+.02,1); P.front("玄関戸",x1-1.2,x1-.35,.05,2.1,y1+.03,1) if W>5 else 0; [kit.window(P,x0+.5+i*2.3,x0+2.2+i*2.3,3.7,5.0,y1,1,L) for i in range(int(W/2.4))]
    if L>=3:
        [P.box("看板_赤",x0+.4,x0+3.6,y1,y1+.035,z,z+.02) for z in[.12*i for i in range(1,23)]]; P.box("サッシ",x0+.3,x0+3.7,y1,y1+.18,2.75,2.95); michi.drum(P,"サッシ",x0+2,y1+.16,.10,.10,3.0,3.05,10); michi.drum(P,"看板灯_赤",x0+2,y1+.16,.085,.06,3.05,3.24,10); P.box("看板_白",x1-.3,x1-.1,y1,y1+.05,.9,2.6)

    x=min(w/2-1.5,x1+1.7); yagura(P,x,y1-1.4,L)
