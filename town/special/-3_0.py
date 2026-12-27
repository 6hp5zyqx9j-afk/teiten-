"""駅の横の給水塔。線路の向こうからも見える、町の目印。塔はdotsくんの形、囲いと小屋はこちら"""
import parts,michi
X,Y,W,D=-642.1,26.7,18.1,14.5; T="TOWN_給水塔"
CLEAR=[(X-W/2+.2,X+W/2-.2,Y-D/2+.2,Y+D/2-.2)] if parts.has(T) else []
FX,FY,FW,FD=-704.8,26.7,16.4,14.5; F="TOWN_駅前の噴水"                                   # 線路の向かいの小さな広場。噴水はdotsくんの形
if parts.has(F): CLEAR.append((FX-FW/2,FX+FW/2,FY-FD/2,FY+FD/2))
VIEW=[((-618,-7.4,1.6),(X+1,Y,8.0),62),((-655,16.6,1.6),(X-1,Y-1,7.6),82),((FX+7.5,15.4,1.6),(FX-.5,FY,.7),66)]      # 見に行く所: 立つ所、見る所、広さ
def plaza(kit,put):
    """水の止まった噴水のある広場。敷石、木、ベンチ、草"""
    import kawa,senro
    r=kit.R("噴水"); P=put(FX,FY,-1); a,b,c,d=-FW/2,FW/2,-FD/2,FD/2; P.box("歩道",a,b,c,d,-.05,.05); n,m=22,20
    for i in range(1,n): x=a+(b-a)*i/n; P.poly("側溝",[(x-.008,c,.052),(x+.008,c,.052),(x+.008,d,.052),(x-.008,d,.052)])      # 敷石の目地
    for j in range(1,m): y=c+(d-c)*j/m; P.poly("側溝",[(a,y-.008,.052),(b,y-.008,.052),(b,y+.008,.052),(a,y+.008,.052)])
    for _ in range(16): i,j=r.randrange(n),r.randrange(m); x,y,u,v=a+(b-a)*i/n,c+(d-c)*j/m,(b-a)/n,(d-c)/m; P.poly(r.choice(("側溝","道_継ぎ")),[(x+.02,y+.02,.0535),(x+u-.02,y+.02,.0535),(x+u-.02,y+v-.02,.0535),(x+.02,y+v-.02,.0535)])      # 入れ替えた石
    parts.rust(F,"石"); parts.on(P,F,0,-.4,.05)
    for x,y in((a+1.7,c+1.7),(b-1.7,c+1.7),(a+1.7,d-3.2),(b-1.7,d-3.2)): P.box("塀_ブロック",x-1,x+1,y-1,y+1,.05,.42); P.box("土",x-.86,x+.86,y-.86,y+.86,.05,.44); Q=kit.Put(P.M,FX,FY,-1); michi.leafy(Q,x,y,r.uniform(4.2,6),r,.6); [michi.bush(P,x+r.uniform(-.6,.6),y+r.uniform(-.6,.6),.42,r.uniform(.15,.3),r,10) for _ in range(6)]
    for x,y in((-4.2,-.4),(4.2,-.4)):
        for v in(-.7,.7): P.box("側溝",x-.19,x+.19,y+v-.07,y+v+.07,.05,.42)
        for u in(-.15,0,.15): P.box("木",x+u-.06,x+u+.06,y-.95,y+.95,.42,.465)
    for i in range(int((b-a)/1.5)): x=a+.7+1.5*i; senro.stripe(P,x,d-.25,.045,.05,.78,.2,8) if abs(x)>1.4 else None      # 車止め
    for _ in range(90): x=a+(b-a)*r.randrange(n+1)/n; y=r.uniform(c,d); senro.tuft(P,max(a+.05,min(b-.05,x)),y,r,.45)      # 目地の草
def build(kit,put,ground):
    if parts.has(F): plaza(kit,put)
    if not parts.has(T): return
    r=kit.R("給水塔"); P=put(X,Y,-1); P.box("砕石",-W/2+.1,W/2-.1,-D/2,D/2,-.02,.05); parts.rust(T); parts.on(P,T,1.2,-1.2)
    a,b,c,d=-W/2+.35,W/2-.35,-D/2+.35,D/2-.35                                              # 金網のかわりの細い柵。表に門
    def fence(p,q):
        n=max(1,round(((q[0]-p[0])**2+(q[1]-p[1])**2)**.5/1.8)); f=lambda i,z:(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,z)
        for i in range(n+1): michi.bar(P,"柵",f(i,0),f(i,1.75),.024,5)
        for z in(.12,.6,1.15,1.7): michi.bar(P,"柵",f(0,z),f(n,z),.012,4)
        for i in range(n*6): michi.bar(P,"柵",f(i/6,.1),f(i/6,1.7),.005,3)
    fence((a,c),(b,c)); fence((a,c),(a,d)); fence((b,c),(b,d)); fence((a,d),(-1.3,d)); fence((1.7,d),(b,d)); fence((-1.2,d+.03),(.2,d+.03)); fence((.25,d+.03),(1.6,d+.03))
    P.box("看板_白",3.0,3.9,d+.04,d+.06,1.0,1.5); P.front("看板_赤",3.05,3.85,1.36,1.46,d+.064)
    P.box("壁_灰",-W/2+1,-W/2+3.6,-D/2+1,-D/2+3.2,0,2.35); P.box("屋根_灰",-W/2+.8,-W/2+3.8,-D/2+.8,-D/2+3.5,2.35,2.47,bottom=True); P.front("玄関戸",-W/2+1.7,-W/2+2.6,.05,2.05,-D/2+3.24); michi.bar(P,"鉄_灰",(-W/2+3.6,-D/2+2,.45),(1.2,-1.2,.45),.09,8)      # ポンプ小屋と管
    for _ in range(46): x=r.uniform(a,b); y=r.choice((c+.2,d-.2,r.uniform(c,d))); michi.bush(P,x,y,.03,r.uniform(.10,.28),r,9,r.choice(("葉","葉_明","芝")))      # 草
