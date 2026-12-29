"""みかんの皮を干した竹ざる。電子レンジの上。3日で縮んで、反って、色が沈む。
   皮は、へたの所でつながった花の形に剥いたものと、ちぎれた切れはし。色は頂点ごとに塗る。
   出るのは 2026-12-22 から12日ごとの3日間（1-3〜5 など）。TRY もその日に合わせる"""
import math,random

RULES=[{"type":"prop","name":"PROP_みかんの皮_1","stages":["PROP_みかんの皮_1","PROP_みかんの皮_2","PROP_みかんの皮_3"],"stage_days":1,"season":"冬","cycle":[12,3]}]
TRY=[("2027-01-03","c4_empty_day",240,""),("2027-01-04","c4_empty_lit",410,""),("2027-01-05","c2_empty_day",240,"")]
CX,CY,TOP=.50,-2.44,1.5118; R=.101

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def grid(n,m): return [(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]
def bowl(d): return .0035+.0235*step(.45,1.02,d/R)**1.3                # ざるの底の高さ（d は中心から）

def zaru(seed=4):
    """竹ひごを1本おきにくぐらせた、浅いざる。ふちは二重の竹を細いひごで巻く"""
    r=random.Random(seed); out=[]; BAM=(.50,.36,.17); OLD=(.30,.19,.08)
    N=44; tone=[r.uniform(0,1) for _ in range(N*2)]                      # たてのひご
    for k in range(N):
        a=2*math.pi*k/N; w=.0024; v=[]; col=[]; n=30
        for i in range(n+1):
            d=.0015+(R-.0015)*i/n; ring=(d-.012)/.0052; up=.0009*math.cos(math.pi*(ring+k)); ww=min(w,d*math.pi/N*.80)
            for s in(-1,1): v.append((CX+d*math.cos(a)-s*ww*math.sin(a),CY+d*math.sin(a)+s*ww*math.cos(a),TOP+bowl(d)+up*step(.004,.012,d)+.00004*(k%7))); col.append(lerp(lerp(BAM,OLD,.55*tone[k]),(.16,.09,.04),.35*max(0,math.sin(37*d*10+k))**6))
        out.append(("竹ひご",v,grid(n,1),col,False))
    for q in range(17):                                                  # 横のひご。上下が1本ごとに入れかわる
        d=.0146+.0052*q; n=N*2; v=[]; col=[]; c0=lerp(BAM,OLD,r.uniform(.05,.7))
        for i in range(n+1):
            a=2*math.pi*i/n; up=-.0011*math.cos(math.pi*(i/2+q))
            for s in(-1,1): e=d+s*.0021; v.append((CX+e*math.cos(a),CY+e*math.sin(a),TOP+bowl(e)+up+.0002)); col.append(lerp(c0,OLD,.35+.35*math.sin(3*a+q)))
        out.append(("竹ひご",v,grid(n,1),col,False))
    for e,z,t in((R-.001,.0295,.0034),(R+.0032,.0290,.0030)):             # ふち
        n,m=96,8; v=[]; col=[]
        for i in range(n+1):
            a=2*math.pi*i/n
            for j in range(m+1): b=2*math.pi*j/m; v.append((CX+(e+t*.55*math.cos(b))*math.cos(a),CY+(e+t*.55*math.cos(b))*math.sin(a),TOP+z+t*math.sin(b))); col.append(lerp((.46,.32,.14),OLD,.4+.35*math.sin(5*a)+.2*math.sin(23*a)))
        out.append(("ざるのふち",v,grid(n,m),col,True))
    for k in range(40):                                                  # 巻いたひご
        a=2*math.pi*(k+r.uniform(-.1,.1))/40; w=.0016; v=[]; col=[]
        for j in range(9):
            b=2*math.pi*j/8; e=R+.0011+.0062*math.cos(b); z=.0292+.0044*math.sin(b)
            for s in(-1,1): g=a+s*w/R+.03*math.sin(b); v.append((CX+e*math.cos(g),CY+e*math.sin(g),TOP+z)); col.append(lerp((.42,.28,.12),OLD,r.random()*.6))
        out.append(("ざるの巻き",v,grid(8,1),col,False))
    return out

FRESH=(.80,.27,.012); DRY=(.36,.105,.012); PITH=(.80,.70,.47); PITHD=(.50,.33,.15)
def peel(seed,x,y,z,turn,dry,up=1,petals=5,only=None,size=1,tilt=0):
    """花の形に開いた皮。up=1 で橙の外がわが上（伏せた形）、-1 で白い内がわが上（皿の形）"""
    r=random.Random(seed); n,m=16,14; ro,so=[],[]; F=[]; k=size*(1-.20*dry); L=.0475*k; T=.0021*(1-.35*dry); cols=[],[]; tone=r.uniform(-.12,.12); G=2*math.pi/petals
    A=[turn+G*p+r.uniform(-.14,.14) for p in range(petals)]; tl=math.radians(tilt); td=r.uniform(0,6.28)
    for p in(range(petals) if only is None else only):
        W=G*r.uniform(.45,.497); ln=L*r.uniform(.74,1.08); curl=r.uniform(.6,1.2); tw=r.uniform(-.25,.25)*(.5+dry); f=[r.uniform(0,6.28) for _ in range(4)]; tip=r.uniform(-.25,.25); fat=r.uniform(.0185,.0245); base=len(ro)
        for i in range(n+1):
            u=i/n
            for j in range(m+1):
                w=2*j/m-1; e=1-.05*abs(w)**2.2-(.035*math.sin(5*w+f[0])+.02*math.sin(13*w+f[1]))*step(.7,1,u); s=ln*u*e; half=W*(1 if u<.45 else 1-.30*step(.45,1.03,u))
                half=min(half*max(s,.004),fat*k*math.sqrt(max(.04,1-max(0,(u-.55)/.47)**2.6)))   # 横の広がり（長さ）
                q=w*half*(1+.05*math.sin(9*u+f[1]+2*w)); a=A[p]+tw*u*u+tip*step(.5,1,u)
                # 丸みの残り: 先へ行くほど反る。伏せた形は先が下がり、皿の形は先が上がる。乾くと丸まりが強い
                b=(.62+.55*dry)*curl; ph=b*u; rr=s*(1-.17*b*u*u); h=(s*.5*ph*(.55+.45*u))+(q*q)*(6+16*dry)/(1 if up<0 else 1.15)+dry*.0021*math.sin(7*u+f[2])*w+.0008*math.sin(15*u+7*w+f[3])*dry
                X=rr*math.cos(a)-q*math.sin(a); Y=rr*math.sin(a)+q*math.cos(a)
                edge=step(.80,1,abs(w))+step(.93,1,u); pore=.5+.5*math.sin(r.random()*6.28); c=lerp(FRESH,DRY,dry*(.80+.25*pore)+tone+.18*dry*math.sin(5*u+3*w+f[1])); c=lerp(c,(.50,.36,.03),.35*(1-step(.04,.24,u))*(1-dry)); c=tuple(v*(.90+.12*pore) for v in c); c=lerp(c,lerp(PITH,PITHD,dry),.42*min(1,edge)*(1-.4*dry))
                d=lerp(PITH,PITHD,dry*.95+.10*pore-.05); d=lerp(d,lerp((.78,.45,.14),(.36,.17,.05),dry),.55*step(.3,1,abs(math.sin(4.2*w*u+f[0])))*step(.15,.6,u)*.6)      # 白い筋と、うすく透ける橙
                ro.append((X,Y,h)); so.append((X*(1-.03),Y*(1-.03),h+T*(1-.72*min(1,edge)))); cols[0].append(c); cols[1].append(d)
        F+=[tuple(base+i for i in g) for g in grid(n,m)]
        rim=[base+j for j in range(m+1)]+[base+i*(m+1)+m for i in range(1,n+1)]+[base+n*(m+1)+j for j in range(m-1,-1,-1)]+[base+i*(m+1) for i in range(n-1,0,-1)]; E=[(rim[i],rim[(i+1)%len(rim)]) for i in range(len(rim))]
        F+=[("e",a,b) for a,b in E]
    # 外がわが h の下の面。up=1 はひっくり返す
    def P(v):
        X,Y,h=v; h=-h if up>0 else h; return X,Y,h
    A_,B_=[P(v) for v in ro],[P(v) for v in so]; c,s=math.cos(td),math.sin(td); D=[]
    for X,Y,h in A_+B_: g=X*c+Y*s; D.append((x+X,y+Y,h+g*math.sin(tl)))
    # ざるの底に触れるまで下ろす。めり込む所は底に沿わせる
    lift=max(TOP+z+bowl(math.hypot(X-CX,Y-CY))+.0016-h for X,Y,h in D); low=sorted(TOP+z+bowl(math.hypot(X-CX,Y-CY))+.0016-h for X,Y,h in D)[int(len(D)*.90)]; lift=(lift+low)/2
    V=[(X,Y,max(h+lift,TOP+z+bowl(math.hypot(X-CX,Y-CY))+.0014)) for X,Y,h in D]; N=len(ro); fs=[]
    for g in F: fs+=([g,tuple(i+N for i in g)] if g[0]!="e" else [(g[1],g[2],g[2]+N,g[1]+N)])
    out=[("みかんの皮",V,fs,cols[0]+cols[1],True)]
    if only is None and up>0:                                            # へた
        h=max(V[j][2] for j in range(m+1)); st=[]; sc=[]
        for i in range(4):
            for j in range(11): a=2*math.pi*j/10; q=(.0001,.0022,.0031,.0036)[i]*(1+.22*math.cos(5*a)*(i>1)); st.append((x+q*math.cos(a),y+q*math.sin(a),h+(.0021,.0019,.0009,-.0006)[i])); sc.append(lerp((.17,.22,.06),(.16,.11,.04),dry*.8+.2*(i==0)))
        out.append(("へた",st,grid(3,10),sc,True))
    return out

def parts():
    D={}
    for k,dry in enumerate((.06,.50,.95)):
        q=1-.07*dry; at=lambda x,y:(CX+x*q,CY+y*q)
        L=zaru(); L+=peel(3,*at(-.040,.030),0,.3,dry,1,4); L+=peel(8,*at(.043,.022),0,1.0,min(1,dry+.05),-1,3); L+=peel(12,*at(.004,-.046),0,2.2,dry,1,4,None,.98); L+=peel(15,*at(-.054,-.034),.0005,.7,dry,-1,4,(0,),.9,6); L+=peel(21,*at(.060,-.040),.0005,2.6,min(1,dry+.1),1,4,(0,1),.95,-4)
        L+=peel(26,*at(.002,.020),.0105-.0035*dry,4.0,max(0,dry-.12),-1,4,(1,2),.95,8)
        D[f"PROP_みかんの皮_{k+1}"]=L
    return D

def build():
    import bpy,fittings as F
    def paint(n,rough,wax=0):
        m=F.mat("みかん｜"+n,(.5,.4,.2),rough,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if not b.inputs["Base Color"].links: a=T.nodes.new("ShaderNodeAttribute"); a.attribute_name="色"; T.links.new(a.outputs["Color"],b.inputs["Base Color"])
        if wax and "Subsurface Weight" in b.inputs: b.inputs["Subsurface Weight"].default_value=wax; b.inputs["Subsurface Radius"].default_value=(.004,.002,.001); b.inputs["Subsurface Scale"].default_value=1
        return m
    for k,L in parts().items():
        c=F.coll(k)
        for n,v,f,col,smooth in L:
            me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); at=me.color_attributes.new("色","FLOAT_COLOR","POINT")
            for i,q in enumerate(col): at.data[i].color=(*q,1)
            F.put(n,me,paint("皮",.46,.10) if "皮" in n else paint("竹",.62),c,smooth)
