"""店の裏手。油じみた排気の管、プロパンのボンベ、ビールの箱、ポリバケツ、たたんだ段ボール、裏口のひさし。となりの空き地や広場、建物のすき間から見える
   back(P,x0,x1,y0,d,nb,floors,H,r): y0 が裏の壁、-d/2 が敷地の端。すき間の広さに合わせて、置く物を減らす"""
import math,city,omote
from michi import bar
N={}
def tube(P,m,x,y,z0,z1,q,n=10,top=None):
    """立った筒。ボンベやバケツ"""
    for i in range(n):
        a,b=math.tau*i/n,math.tau*(i+1)/n; p=(x+q*math.cos(a),y+q*math.sin(a)); u=(x+q*math.cos(b),y+q*math.sin(b)); P.poly(m,[(*p,z0),(*u,z0),(*u,z1),(*p,z1)])
    P.poly(top or m,[(x+q*math.cos(math.tau*i/n),y+q*math.sin(math.tau*i/n),z1) for i in range(n)])
def gas(P,x,y,n):
    """プロパンのボンベ。壁に鎖でとめて、細い管でつなぐ"""
    P.box("壁_灰",x-.22,x+.42*n-.2,y,y+.44,.02,.12)
    for i in range(n): u=x+.42*i; v=y+.22; tube(P,"室外機",u,v,.12,1.07,.17,8); tube(P,"雨どい",u,v,1.07,1.24,.09,6); bar(P,"変圧器",(u,v,1.2),(u,y+.42,1.42),.01,3)
    a,b=x-.2,x+.42*n-.24; bar(P,"変圧器",(a,y+.42,1.42),(b,y+.42,1.42),.014,4); bar(P,"鉄",(a,y+.04,.82),(b,y+.04,.82),.008,3); P.box("サッシ",b-.12,b+.1,y+.32,y+.44,1.32,1.54)
def duct(P,x,y0,g,H,r):
    """台所の排気。壁から出て屋上の上まで上がる四角い管と、下の油のしみ"""
    s=min(.42,g*.55); t=2.15; q=y0-.06-s; P.box("室外機",x,x+s,q,y0,t,t+s,bottom=True); P.box("室外機",x,x+s,q,q+s,t+s,H+1.1); P.box("室外機",x-.05,x+s+.05,q-.05,q+s+.05,H+1.25,H+1.32,bottom=True)
    z=t+1.4
    while z<min(H+1,9): P.box("サッシ",x-.025,x+s+.025,q-.025,q+s+.025,z,z+.045); z+=2                                            # つなぎ目
    for u in(.04,s-.04): bar(P,"鉄",(x+u,q+s/2,H+1.1),(x+u,q+s/2,H+1.25),.012,3)
    for i in range(5): a=x-.05+(s+.1)*i/5; w=r.uniform(.03,.08); P.poly("油じみ",[(a+w,y0-.008,t),(a,y0-.008,t),(a+w*.5,y0-.008,t-r.uniform(.25,1.5))])      # 先の細い、垂れたしみ
def crates(P,x,y,r,most):
    """重ねたビールの箱"""
    m=r.choice(("箱_黄","箱_赤","箱_赤","箱_青")); n=r.randint(1,most)
    for j in range(n):
        z=.03+.31*j; a,b,c,d=x,x+.44,y,y+.35; P.box(m,a,b,c,d,z,z+.29); 
        for q in(.09,.2): P.front("側溝",a+.05,b-.05,z+q,z+q+.05,c-.004,-1)                                                         # 箱の穴
    if r.random()<.3: [tube(P,"瓶",x+.07+.1*i,y+.08+.1*(i%3),.32+.31*(n-1),.41+.31*(n-1),.03,4) for i in range(4)]
def bucket(P,x,y,r): m=r.choice(("箱_青","箱_青","側溝")); tube(P,m,x,y,.02,.62,.23,9); tube(P,m,x,y,.62,.68,.26,9); bar(P,m,(x-.08,y,.71),(x+.08,y,.71),.018,4)
def boxes(P,x,y0,r):
    """壁に立てかけた、たたんだ段ボール"""
    for i in range(r.randint(2,5)): w,h=r.uniform(.5,.95),r.uniform(.6,1.1); u=x+r.uniform(-.08,.08); v=y0-.07-.045*i; P.poly("段ボール",[(u+w,v-.16,.02),(u,v-.16,.02),(u,v,h),(u+w,v,h)]); P.poly("段ボール",[(u,v-.13,.02),(u+w,v-.13,.02),(u+w,v+.02,h),(u,v+.02,h)])
def seen(t):
    """裏が駐車場や空き地に面した店の場所"""
    import kit,akichi; A,B=[],[]
    for x,y,w,d,_,z,_s,f in city.lots(*t):
        if not city.free(x,y,w,d) or z not in("繁華街","商店街","住宅"): continue
        (B if akichi.pick(kit.Put(None,x,y,f),w,d,z)[0] else A).append((x,y,w,d,f))
    return {(round(q[0],1),round(q[1],1)) for x,y,w,d,f in A if any(g==-f and abs(x-u)<(w+v)/2-2 and abs(abs(y-k)-(d+e)/2)<1.5 for u,k,v,e,g in B) for q in(city.warp(x,y),)}
def some(P):
    """空き地ごしに見える裏手は必ず作る。ほかは、店の多いますほど数をしぼって重さをそろえる"""
    t=(math.floor(P.x/city.T),math.floor(P.y/city.T))
    if t not in N: N[t]=(sum(l[5] in("繁華街","商店街") for l in city.lots(*t)) or 1,seen(t))
    n,S=N[t]; return (round(P.x,1),round(P.y,1)) in S or omote.rnd(P,"裏の数").random()<60/n
def back(P,x0,x1,y0,d,nb,floors,H,r):
    g=y0+d/2; w=x1-x0; e=y0-g
    if g<.95 or w<5: return      # 狭いすき間は見えないので、置かない
    P.poly("壁_灰",[(x0,e,.025),(x1,e,.025),(x1,y0,.025),(x0,y0,.025)])                                                                # 裏の通路のコンクリート
    bar(P,"雨どい",(x1-.12,y0-.07,.05),(x1-.12,y0-.07,H),.045,4)
    s=w/nb; first=1
    for i in range(nb):
        if nb>2 and r.random()<.3: continue      # 裏口（もとの小窓の所）と、その横に置いた物
        x=x0+s*i; k=x+1.45; end=x+s+.25 if i<nb-1 else x1-.3; L=["gas","crates","bucket","boxes","crates","bucket"]; r.shuffle(L)
        if r.random()<.72:
            P.front("サッシ",x+.32,x+1.33,.03,2.16,y0-.036,-1); P.front(r.choice(("鉄","玄関戸","壁_灰","壁_薄緑")),x+.37,x+1.28,.05,2.11,y0-.044,-1); P.box("変圧器",x+1.16,x+1.22,y0-.09,y0-.04,.98,1.04); P.box("屋根_灰",x+.2,x+1.45,y0-min(.55,g*.8),y0,2.26,2.31,bottom=True); P.box("灯具",x+.72,x+.92,y0-.13,y0,2.42,2.54,bottom=True)
        else: k-=.9 if r.random()<.4 else 0
        if first and floors<8 and k+.7<end: duct(P,k,y0,g,H,r); k+=.62; first=0
        for t in L[:r.randint(2,4)]:
            if t=="gas" and k+1.0<end: n=3 if k+1.6<end and r.random()<.4 else 2; gas(P,k+.2,y0-.46,n); k+=.42*n+.12
            elif t=="crates" and k+.5<end: crates(P,k,y0-.42,r,4); k+=.5
            elif t=="bucket" and k+.6<end: bucket(P,k+.3,y0-.32,r); k+=.58
            elif t=="boxes" and k+1<end: boxes(P,k,y0,r); k+=1.02
        if r.random()<.5: q=min(k+.05,x1-.2); bar(P,"雨どい",(q,y0-.05,.05),(q,y0-.05,min(H,3.05*r.randint(1,3))),.03,4)
