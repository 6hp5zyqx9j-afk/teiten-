"""木と生垣。形は少しだけ作って、share.py で使い回す（ますの三角形は増えない）
   木は3つの樹形（丸い、立ち上がる、横に広がる）。先に葉のかたまりの場所を決め、そこへ届くように枝をつなぐ"""
import math,random,share
from city import R
LEAF=("葉","葉_明","葉_暗","生垣")
FORM=((.30,.62,.36,.40,.95),(.36,.62,.29,.40,1.7),(.24,.60,.47,.33,.75))      # 樹形ごとの 幹が枝分かれする高さ、樹冠の中心の高さ、横の広がり、縦の広がり、枝の立ち方（どれも木の高さが 1）
def tree(P,x,y,h,r,kind=None):
    H=max(2,round(h)); k=r.randrange(3); a=r.uniform(0,6.283); k=k if kind is None else kind; return share.put(P,f"木{H}_{k}",lambda Q: grow(Q,H,k,R("樹",H,k)),x,y,0,a,h/H)
def leaf(P,m,X,n,t,r,droop=.25):
    """1枚の葉。n の向きを表にして、中ほどで少し折れる。t は長さの半分"""
    a=r.uniform(0,6.283); d=[math.cos(a),math.sin(a),r.uniform(-.7,.25)-droop]; k=sum(d[i]*n[i] for i in range(3)); d=[d[i]-k*n[i] for i in range(3)]; l=math.sqrt(sum(i*i for i in d)) or 1; d=[i/l for i in d]
    s=(n[1]*d[2]-n[2]*d[1],n[2]*d[0]-n[0]*d[2],n[0]*d[1]-n[1]*d[0]); w=t*r.uniform(.46,.62); f=t*r.uniform(.08,.3)
    P.poly(m,[tuple(X[i]-d[i]*t for i in range(3)),tuple(X[i]+s[i]*w+n[i]*f-d[i]*t*.1 for i in range(3)),tuple(X[i]+d[i]*t for i in range(3)),tuple(X[i]-s[i]*w+n[i]*f-d[i]*t*.1 for i in range(3))])
def unit(v): l=math.sqrt(sum(i*i for i in v)) or 1; return tuple(i/l for i in v)
def grow(P,h,kind,r):
    import michi
    fork,cz,rx,rz,up=FORM[kind]; C=[]; n=34+4*min(h,9); tries=0
    lump=[(r.uniform(0,6.283),r.uniform(-.5,.9),r.uniform(.12,.3)) for _ in range(7)]      # 樹冠のでこぼこ
    while len(C)<n and tries<6000:                                                        # 葉のかたまり。外側ほど多く、たがいに近づきすぎない
        tries+=1; a=r.uniform(0,6.283); b=math.asin(r.uniform(-.75,1)); c=r.uniform(.25,1)**.45; k=1-.16*sum(1 for p,q,_ in lump if abs((a-p+3.1416)%6.2832-3.1416)<.5 and abs(b-q)<.45)
        X=(rx*h*c*k*math.cos(a)*math.cos(b),rx*h*c*k*math.sin(a)*math.cos(b),h*(cz+rz*.9*c*k*math.sin(b)))
        if all(math.dist(X,q)>h*.082 for q in C): C.append(X)
    # 枝: 幹に近い順に、いちばん近い枝の点へつなぐ
    N=[(0,0,0)]; up_=[None]; a=r.uniform(0,6.283); w=.018*h
    for i in range(1,5): N.append((w*math.cos(a+i*1.9)*i/4,w*math.sin(a+i*1.9)*i/4,h*fork*i/4)); up_.append(i-1)
    if kind!=2:
        for i in range(1,5): N.append((w*math.cos(a+i*2.3),w*math.sin(a+i*2.3),h*(fork+(cz+rz*.35-fork)*i/4))); up_.append(len(N)-2)
    O=N[4]; tip=[]
    for X in sorted(C,key=lambda q: math.dist(q,O)):
        j=min(range(4,len(N)),key=lambda i: math.dist(N[i],X)+.55*max(0,N[i][2]+.03*h-X[2])*up+.25*math.dist(N[i],O)); A=N[j]; l=math.dist(A,X); p=j
        for f in(.36,.70,1): e=math.sin(f*3.1416)*l; N.append((A[0]+(X[0]-A[0])*f+r.uniform(-.06,.06)*e,A[1]+(X[1]-A[1])*f+r.uniform(-.06,.06)*e,A[2]+(X[2]-A[2])*f-(.14/up)*e*(1 if f<.5 else .4)+r.uniform(-.03,.03)*e)); up_.append(p); p=len(N)-1
        tip.append(p)
    load=[0]*len(N)
    for p in tip:
        while p is not None: load[p]+=1; p=up_[p]
    g=lambda i: .0205*h*(max(load[i],1)/len(tip))**.56+.0025
    D=[None]*len(N); kid={}      # 太い枝の輪をつなげて、継ぎ目に段を出さない
    for i in range(1,len(N)): j=up_[i]; D[i]=unit(tuple(N[i][q]-N[j][q] for q in range(3))); kid[j]=i if j not in kid or load[i]>load[kid[j]] else kid[j]
    turn=lambda i: unit(tuple(D[i][q]+D[kid[i]][q] for q in range(3))) if i in kid else D[i]
    for i in range(1,len(N)):
        j=up_[i]; main=j and kid[j]==i
        if i==1: root(P,N[1],g(1),h,r); continue
        rod(P,"幹",N[j],N[i],(g(j) if main else g(i)*1.1) if j else g(1)*1.45,g(i),14 if load[i]>len(tip)*.4 else 9 if load[i]>5 else 5 if load[i]>1 else 3,turn(j) if main else D[i],turn(i))
    m=int(min(430,190+44*h)); t=(.044,.042,.038)[kind]+.0034*h; o=(0,0,h*(cz-.08))
    for X in C:
        k=h*r.uniform(.075,.115); out=unit(tuple((X[i]-o[i])/(rx if i<2 else rz) for i in range(3)))
        for _ in range(m):
            v=unit((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))); c=k*r.random()**.42; Y=(X[0]+v[0]*c*1.15,X[1]+v[1]*c*1.15,X[2]+v[2]*c*.72-.02*h*(c/k)**2)
            e=sum(v[i]*out[i] for i in range(3))*c/k; q="葉_明" if e+r.uniform(-.5,.5)>.62 else "葉_暗" if e+r.uniform(-.5,.5)<-.35 else "葉"
            leaf(P,q,Y,unit((v[0]*.5+out[0]*.4+r.gauss(0,.45),v[1]*.5+out[1]*.4+r.gauss(0,.45),.75+r.gauss(0,.4))),t*r.uniform(.7,1.2),r)
def root(P,b,g,h,r):
    """幹の根もと。土をつかむように、何本かの根へ張り出す。坂に立っても浮かないように、地面の下まで続ける"""
    n=20; K=[(6.2832*(i+r.uniform(-.28,.28))/5,r.uniform(.5,1.15)) for i in range(5)]; s=.034*h; G=[]
    for z in(-1.5,-.7,-.3,-.12,0,.05*b[2],.12*b[2],.22*b[2],.38*b[2],.62*b[2],b[2]):
        k=max(0,z)/b[2]; f=(.62*math.exp(-max(0,z)/s)*(1-k)+.30*min(1.5,max(0,-z))); q=[]
        for i in range(n+1):
            a=6.2832*(i%n)/n; e=max(w*math.exp(-(((a-c+3.1416)%6.2832-3.1416)/.30)**2) for c,w in K); d=g*(1+f*(.35+1.5*e)); q.append((b[0]*k+d*math.cos(a),b[1]*k+d*math.sin(a),z))
        G.append(q)
    for u,v in zip(G,G[1:]): [P.poly("幹",[u[i],u[i+1],v[i+1],v[i]]) for i in range(n)]
def bark(t,b,n,c):
    """樹皮。縦の割れ目、灰色の地衣、根もとと日かげの苔"""
    from hosou import Net
    import build
    N=Net(t); s=t.nodes.new("ShaderNodeVectorMath"); s.operation="MULTIPLY"; s.inputs[1].default_value=(1,1,.13); t.links.new(N.bend(9,.045),s.inputs[0]); q=s.outputs[0]
    fib=N.noise(60,5,.75,q).outputs[0]; gap=N.ramp(N.m("ADD",N.cell(44,"DISTANCE_TO_EDGE",q).outputs[0],N.m("MULTIPLY",N.m("SUBTRACT",fib,.5),.55)),-.04,.15); tone=N.m("MULTIPLY",N.ramp(gap,0,1,.70,1.08),N.ramp(fib,.3,.7,.68,1.26)); tone=N.m("MULTIPLY",tone,N.ramp(N.noise(1.3,3).outputs[0],.3,.7,.8,1.15)); col=N.scale((c[0]*1.05,c[1]*1.05,c[2]*1.06),tone)
    col=N.mix(N.m("MULTIPLY",N.ramp(N.noise(6.5,4,.7).outputs[0],.58,.66),.45),col,N.scale((.235,.245,.205),tone)); z=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(N.P,z.inputs[0]); low=N.ramp(build.foot(t,z.outputs[2]),.1,1.5,.62,.10)
    col=N.mix(N.m("MULTIPLY",low,N.ramp(N.noise(4.2,4,.7).outputs[0],.40,.60)),col,N.scale((.066,.086,.028),tone)); t.links.new(col,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.95; b.inputs["Specular IOR Level"].default_value=.15
    p=t.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value=.9; p.inputs["Distance"].default_value=.007; t.links.new(gap,p.inputs["Height"]); t.links.new(p.outputs[0],b.inputs["Normal"])
def rod(P,m,a,b,r0,r1,n,da=None,db=None):
    """先が細くなる枝。da、db は両はしの切り口の向き"""
    d=unit(tuple(b[i]-a[i] for i in range(3))); w=[]
    for e in(da or d,db or d): k=(1,0,0) if abs(e[0])<.9 else (0,1,0); u=unit((k[1]*e[2]-k[2]*e[1],k[2]*e[0]-k[0]*e[2],k[0]*e[1]-k[1]*e[0])); w.append((u,(e[1]*u[2]-e[2]*u[1],e[2]*u[0]-e[0]*u[2],e[0]*u[1]-e[1]*u[0])))
    c=[(math.cos(6.2832*i/n),math.sin(6.2832*i/n)) for i in range(n+1)]; f=lambda o,k,q,z: tuple(o[i]+k*(q[0]*w[z][0][i]+q[1]*w[z][1][i]) for i in range(3))
    for p,q in zip(c,c[1:]): P.poly(m,[f(a,r0,p,0),f(a,r0,q,0),f(b,r1,q,1),f(b,r1,p,1)])
# ---- 生垣
LONG,THICK,HIGH=2.0,.45,1.35
def hedge(P,x0,x1,y0,y1,h,name):
    """x か y の長い方へ、2m の形を並べる。中に暗い芯の箱を入れて、向こうが透けすぎないようにする"""
    if x1-x0<.3 or y1-y0<.3: return
    r=R("生垣",name,round(P.x),round(P.y),round(x0,1)); al=x1-x0>=y1-y0; a,b=(x0,x1) if al else (y0,y1); c=(y0+y1)/2 if al else (x0+x1)/2; n=max(1,round((b-a)/LONG)); l=(b-a)/n
    for i in range(n):
        u=a+l*(i+.5); k=r.randrange(3); o=share.put(P,f"生垣{k}",lambda Q: clip(Q,R("刈り込み",k)),*((u,c) if al else (c,u)),0,(0 if al else math.pi/2)+r.choice((0,math.pi))); o.scale=(l/LONG,((y1-y0) if al else (x1-x0))/THICK,h/HIGH*r.uniform(.985,1.02))
def clip(P,r):
    """刈り込んだ生垣の 2m。表の面に、小さな葉をすき間なく出す"""
    X,Y,Z=LONG/2,THICK/2,HIGH; P.box("葉_暗",-X+.07,X-.07,-Y+.09,Y-.09,.12,Z-.09,bottom=True); w=[r.uniform(0,6.283) for _ in range(6)]
    bump=lambda u,v: .018*math.sin(u*6.2832+w[0]+v*3)+.014*math.sin(u*12.566+w[1]-v*7)+.010*math.sin(v*11+w[2])      # 2m でくり返すので、つなぎ目が合う
    for i in range(9): u=-X+LONG*(i+.5)/9+r.uniform(-.05,.05); rod(P,"幹",(u,r.uniform(-.05,.05),0),(u+r.uniform(-.05,.05),0,.5),.014,.010,5)
    F=[(1,HIGH*LONG),(-1,HIGH*LONG),(0,THICK*LONG),(2,THICK*HIGH*1.5),(-2,THICK*HIGH*1.5)]
    for f,area in F:
        for _ in range(int(area*2100)):
            e=.075*r.random()**1.6; u=r.uniform(-X,X); v=1-(1-.06)*r.random()**.92
            if abs(f)==1: z=v*Z; round_=.05*max(0,(z-Z+.12)/.12)**2; p=(u,f*(Y-e+bump(u,z)-round_),z); n=(0,f,.45)
            elif f==0: s=r.uniform(-Y,Y); p=(u,s,Z-e+bump(u,s)); n=(0,s*1.2,1)
            else: s=r.uniform(-Y,Y); p=(f/2*(X-e),s,v*Z); n=(f/2,0,.45)
            q=r.random()+e*5; leaf(P,"葉_明" if q<.20 else "生垣" if q<.95 else "葉_暗",p,unit((n[0]+r.gauss(0,.5),n[1]+r.gauss(0,.5),n[2]+r.gauss(0,.45))),r.uniform(.020,.034),r,.1)
    for _ in range(26): u=r.uniform(-X,X); s=r.uniform(-Y,Y); z=Z+r.uniform(.03,.10); rod(P,"葉",(u,s,Z-.04),(u,s,z),.003,.002,3); [leaf(P,"葉_明",(u,s,z-.02*i),unit((r.gauss(0,1),r.gauss(0,1),.8)),r.uniform(.02,.03),r) for i in range(4)]      # 伸びた芽
# ---- 材質
def surface(t,b,n,c):
    """葉の材質。1枚ごとに色が少しちがい、日が裏へ透ける"""
    N=t.nodes; L=t.links; g=N.new("ShaderNodeNewGeometry"); q=N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value=.45; q.inputs["Detail"].default_value=3; L.new(g.outputs["Position"],q.inputs["Vector"])
    a=N.new("ShaderNodeMapRange"); a.inputs[1].default_value=.3; a.inputs[2].default_value=.7; a.inputs[3].default_value=.0; a.inputs[4].default_value=.45; L.new(q.outputs[0],a.inputs[0]); s=N.new("ShaderNodeMath"); s.operation="MULTIPLY_ADD"; s.inputs[1].default_value=.55; L.new(g.outputs["Random Per Island"],s.inputs[0]); L.new(a.outputs[0],s.inputs[2])
    x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.inputs[6].default_value=(c[0]*.62,c[1]*.72,c[2]*.75,1); x.inputs[7].default_value=(c[0]*1.55,c[1]*1.28,c[2]*1.1,1); L.new(s.outputs[0],x.inputs[0]); L.new(x.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.52; b.inputs["Specular IOR Level"].default_value=.22 if n in("笹の葉","厚い葉") or n[:2]=="落葉" else .5
    v=N.new("ShaderNodeVectorMath"); v.operation="MULTIPLY"; v.inputs[1].default_value=(1.9,1.75,.75); L.new(x.outputs[2],v.inputs[0]); w=N.new("ShaderNodeBsdfTranslucent"); L.new(v.outputs[0],w.inputs[0]); m=N.new("ShaderNodeMixShader"); m.inputs[0].default_value=.36; L.new(b.outputs[0],m.inputs[1]); L.new(w.outputs[0],m.inputs[2]); o=next(k for k in N if k.type=="OUTPUT_MATERIAL"); L.new(m.outputs[0],o.inputs[0])
