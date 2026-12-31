"""発泡スチロールの箱に植えた青ネギ。ベランダの床の手すりぎわ。買ったネギの根もとを植えたもので、切っては伸びる。
   4日ごとに6段階で、24日でひと回り: 切ったばかり → 伸びはじめ → 伸びる → 伸びきる → 手前の列だけ切る → 手前がまた伸び、奥は倒れる
   切った葉は、切り口が平たく枯れたまま下から伸び、まん中から先のとがった新しい葉が出る。
   箱は魚屋でもらうような白い箱の古い物で、角が1つ欠けている。床の排水の溝（Y3.70〜3.88、深さ3cm）をまたいで角材を2本渡し、その上に置く。小さな赤いシャベルは挿したまま。
   手すりの格子（Y3.969）と、洗濯の時の梨くんの足先（X1.17〜1.75、Y3.68 まで）の間に収めてある。雪の日は部屋へ入れる。
   日なたのベランダは色が2段ほど明るく写るので、暗めに塗ってある。
   試し撮りで、もたれる、洗濯、座る、の3つの場面で梨くんと重ならないのを確かめた（12-31）"""
import math,random

RULES=[{"type":"prop","name":"PROP_ネギの箱","weather":["晴れ","雨"],"season":["秋","冬","春"]},
       {"type":"prop","name":"PROP_青ネギ_1","stages":[f"PROP_青ネギ_{k}" for k in range(1,7)],"stage_days":4,"weather":["晴れ","雨"],"season":["秋","冬","春"],"start":"2027-01-01"}]
TRY=[("2027-01-02","c3_rail_day",240,""),("2027-01-14","c3_laundry_day",240,""),("2027-01-18","c3_sit_day",240,"")]
CX,CY,FZ=1.265,3.822,-.03                                                 # 箱のまん中と、床の高さ
LX,LY,H,W=.225,.122,.150,.021; LIFT=.024; SOIL=.112                        # 箱の半分の長さと幅、高さ、厚み、角材の高さ、土の高さ
BZ=FZ+LIFT
FOAM=(.520,.515,.480); GRIME=(.135,.115,.080); EARTH=(.050,.034,.022); LEAF=(.075,.190,.040); BLUE=(.075,.170,.070); PALE=(.300,.330,.190); WHITE=(.420,.410,.330); DRY=(.270,.200,.095); RED=(.300,.030,.022); WOOD=(.170,.115,.065)

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def noise(seed):
    r=random.Random(seed); K=[(r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1),r.uniform(0,6.28)) for _ in range(9)]
    return lambda x,y,z,k: sum(math.sin(k*(a*x+b*y+c*z)*(1+.35*i)+p) for i,(a,b,c,p) in enumerate(K))/9*1.6
def ring(n,m): return [(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n) for j in range(m)]

def loop(a,b,r,k=9):
    """角の丸い長方形を、ひと回りの点に。長い辺は細かく割る"""
    P=[]
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(k): g=math.pi/2*(i+j/(k-1)); P.append((sx*(a-r)+r*math.cos(g),sy*(b-r)+r*math.sin(g)))
    out=[]
    for p,q in zip(P,P[1:]+P[:1]):
        n=max(1,int(math.dist(p,q)/.012)); out+=[(p[0]+(q[0]-p[0])*t/n,p[1]+(q[1]-p[1])*t/n) for t in range(n)]
    return out
def box():
    """発泡の箱。外の壁、丸めたふち、中の壁を1枚の皮で"""
    N=noise(3); v=[]; c=[]; m=None; prof=[(.012,0),(.005,.002),(.001,.008)]+[(0-.004*t/9,.008+(H-.016)*t/9) for t in range(1,10)]+[(-.0025,H-.003),(.001,H),(W*.5,H+.0005),(W-.003,H),(W,H-.004)]+[(W,H-.004-t*.013) for t in(1,2,3,4)]
    for off,h in prof:
        L=loop(LX,LY,.020)
        for x,y in L:
            r=max(.3,1-off/LX); X=x*(1-off/LX); Y=y*(1-off/LY)
            d=math.hypot(X-LX,Y+LY); cut=step(.062,.030,d) if False else 1-step(.030,.058,d+.008*N(X,Y,0,160)); low=H-.034-.007*N(X,Y,1,210); z=h
            if cut>0 and h>low: z=h+(low-h)*cut                                 # 欠けた角
            g=.0009*N(X,Y,h,60); v.append((CX+X+g,CY+Y+g,BZ+z))
            q=lerp(FOAM,GRIME,.10+.16*N(X,Y,h*.4,26)+.55*(1-step(0,.055,h+.012*N(X,Y,0,70)))+.25*step(.7,1.1,N(X*3,Y*3,h*.5,60)))    # 下は水はね、所々に筋のよごれ
            if off>=W*.5: q=lerp(q,EARTH,.25+.6*step(H-.004,H-.03,h))                         # 中の壁は土でよごれる
            elif h>H-.035: q=lerp(q,EARTH,.42*step(.1,.9,N(X,Y,h,75)))
            if cut>.3 and h>low: q=lerp(q,(.47,.465,.44),.6)                       # 欠けた所は、中の白さが残る
            c.append(q)
        m=len(L)
    return v,ring(len(prof)-1,m)+[tuple(range(m))[::-1]],c
def ground(x,y):
    N=ground.N; return SOIL+.005*N(x,y,0,38)+.0024*N(x,y,1,120)-.004*step(.70,1,max(abs(x)/(LX-W),abs(y)/(LY-W)))
ground.N=noise(8)
def soil():
    n,m=66,38; v=[]; c=[]; f=[]; a,b=LX-W+.003,LY-W+.003; r=random.Random(4); N=ground.N
    for i in range(n+1):
        for j in range(m+1):
            x,y=a*(2*i/n-1),b*(2*j/m-1); v.append((CX+x,CY+y,BZ+ground(x,y)+r.uniform(-.0011,.0011))); c.append(lerp(EARTH,(.095,.070,.046),.5+.5*N(x,y,2,55)))
    f=[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(n) for j in range(m)]
    for k in range(330):                                                 # 土の粒と、白い軽石、枯れた皮
        x,y=r.uniform(-a,a)*.97,r.uniform(-b,b)*.95; s=r.uniform(.0014,.0040); q=(.30,.285,.24) if k%11==0 else lerp(EARTH,(.12,.09,.06),r.random()); z=ground(x,y)+s*.3; o=len(v); t=r.uniform(0,3)
        v+=[(CX+x+s*r.uniform(.7,1.2)*math.cos(t+g),CY+y+s*r.uniform(.7,1.2)*math.sin(t+g),BZ+z) for g in(0,1.57,3.14,4.71)]+[(CX+x,CY+y,BZ+z+s*.8),(CX+x,CY+y,BZ+z-s*.8)]; c+=[q]*6
        f+=[(o+i,o+(i+1)%4,o+4) for i in range(4)]+[(o+(i+1)%4,o+i,o+5) for i in range(4)]
    return v,f,c

def stalk(P,rad,col,m,flat=0,cap=None):
    """点の並びにそった、中の空いた葉。flat は先へ行くほどつぶれる分"""
    from mathutils import Vector
    P=[Vector(p) for p in P]; n=len(P); v=[]; c=[]; ref=Vector((.94,.33,.05))
    for i,p in enumerate(P):
        d=(P[min(n-1,i+1)]-P[max(0,i-1)]).normalized(); a=(ref-d*ref.dot(d)).normalized(); b=d.cross(a); t=i/(n-1); w=rad(t)
        for j in range(m): g=2*math.pi*j/m; v.append(tuple(p+a*(w*math.cos(g)*(1+flat*t*.5))+b*(w*math.sin(g)*(1-flat*t)))); c.append(col(t,j/m))
    f=ring(n-1,m)+[tuple((n-1)*m+j for j in range(m))]
    if cap: v+=v[-m:]; c+=[cap]*m; f[-1]=tuple(n*m+j for j in range(m))
    return v,f,c
def clumps():
    """株の場所。手前と奥の2列。買った時の束ごと、2〜4本ずつ"""
    r=random.Random(12); out=[]
    for row,y in((0,-.047),(1,.040)):
        for k in range(10):
            x0=-.178+.0385*k+r.uniform(-.006,.006); y0=y+r.uniform(-.007,.007)
            if row==0 and k>=8: continue                                    # シャベルの所
            for q in range(r.choice((2,2,3,3))): g=r.uniform(0,6.28); s=r.uniform(.004,.0105); out.append((row,x0+s*math.cos(g),y0+s*math.sin(g),r.randrange(10**6),r.uniform(.78,1.12)))
    return out
HEIGHT={1:(.030,.028),2:(.085,.075),3:(.165,.150),4:(.235,.225),5:(.034,.275),6:(.100,.300)}
def greens(stage):
    V,Fc,C=[],[],[]
    def add(L):
        b=len(V); V.extend(L[0]); C.extend(L[2]); Fc.extend(tuple(b+q for q in p) for p in L[1])
    for row,x,y,seed,vig in clumps():
        r=random.Random(seed); h=HEIGHT[stage][row]; fresh=h<.05; stub=.026+r.uniform(-.006,.008); R=r.uniform(.0030,.0046); z=ground(x,y)-.004; tilt=r.uniform(0,6.28); s=r.uniform(.02,.10); tx,ty=s*math.cos(tilt),s*math.sin(tilt)
        green=lerp(LEAF,BLUE,r.random()); dull=r.uniform(.85,1.2); green=tuple(dull*q for q in green)
        top=(x+tx*stub,y+ty*stub,z+stub)
        def sheath(t,j,green=green): return lerp(lerp(lerp(WHITE,EARTH,.35),WHITE,step(0,.25,t)),lerp(PALE,green,.35),step(.45,1,t))
        add(stalk([(CX+x+tx*stub*t,CY+y+ty*stub*t,BZ+z+stub*t) for t in(0,.3,.65,1)],lambda t:R*(1.12-.12*t),sheath,8,0,lerp(PALE,DRY,.25)))      # 白い根もと
        n=4; a0=r.uniform(0,6.28)
        for k in range(n):
            blunt=k<1; full=h*vig*(r.uniform(.40,.66) if blunt and h>.05 else (r.uniform(.88,1.1) if k<3 else r.uniform(.5,.8)))
            if fresh: full=(.008+.012*r.random()) if blunt else .006+.016*r.random()
            a=a0+k*2.2+r.uniform(-.4,.4); lean=(.10+.24*r.random())*(1 if blunt else .8); droop=max(0,full-.10)*r.uniform(2.0,8.0); kink=r.uniform(.45,.68) if full>.2 and r.random()<.30 else None; tip=r.random()
            seg=3 if fresh else max(5,min(10,int(full/.026)+2)); P=[]; px,py,pz=top[0]+.35*R*math.cos(a),top[1]+.35*R*math.sin(a),top[2]-.006; th=lean; L=full+.006
            for i in range(seg+1):
                P.append((CX+px,CY+py,BZ+pz)); t=i/seg; th=lean+droop*t**1.7+(1.55*step(kink-.05,kink+.10,t) if kink else 0); th=min(th,2.75); d=L/seg; q=math.sin(th)
                px+=d*q*math.cos(a)+d*tx*.5; py+=d*q*math.sin(a)*.72-d*.06*t; pz+=d*math.cos(th)
                gx=max(-LX+W+.002,min(LX-W-.002,px)); gy=max(-LY+W+.002,min(LY-W-.002,py)); low=(ground(gx,gy)+.004) if (gx==px and gy==py) else H+.006
                if pz<low: pz=low
                py=min(py,.098)                                             # 手すりの格子と毛布には触れない
            w0=R*(.72 if blunt else .60)*(.85+.5*min(1,full/.2))
            rad=(lambda t,w0=w0:w0*(1-.10*t)) if blunt or fresh else (lambda t,w0=w0:w0*(1-.25*t)*math.sqrt(max(.004,1-step(.55,1.02,t))))
            def col(t,j,full=full,blunt=blunt,tip=tip,green=green,k=k):
                q=lerp(lerp(PALE,green,.35),green,step(0,.035,t*full)); q=lerp(q,tuple(1.35*u for u in q),.35*math.cos(2*math.pi*j)**2)
                if blunt and not fresh: q=lerp(q,DRY,step(full-.012-.012*tip,full-.002,t*full)*.95)                       # 前に切った口が枯れる
                elif not blunt and tip>.55 and full>.12: q=lerp(q,DRY,step(.90,.98,t)*.9)
                if k==0 and tip>.86 and full>.10: q=lerp(q,(.250,.215,.075),.75)                                           # 黄ばんだ外の葉
                return q
            add(stalk(P,rad,col,6,.35 if not fresh else .1,(lerp(PALE,green,.3) if fresh else lerp(DRY,EARTH,.2)) if blunt or fresh else None))
    return V,Fc,C

def shovel():
    """子どもの砂場のような、小さな赤いシャベル。土に挿したまま、日に焼けて色が抜けている"""
    from mathutils import Matrix,Vector
    M=Matrix.Translation((CX+.166,CY-.052,BZ+SOIL-.055))@Matrix.Rotation(math.radians(13),4,"Y")@Matrix.Rotation(math.radians(9),4,"X")@Matrix.Rotation(math.radians(24),4,"Z"); N=noise(17); v=[]; c=[]; f=[]
    def tone(z,x): return lerp(lerp(RED,(.400,.140,.095),.40+.35*N(x,z,0,60)),EARTH,.85*(1-step(.055,.082,z+.007*N(x,0,z,130))))
    n,m=18,12
    for s in(0,1):                                                       # 刃。まん中がくぼむ板
        for i in range(n+1):
            t=i/n; z=.090*t; w=.026*math.sqrt(max(.02,1-(1-min(1,t*2.2))**2))*(1-.25*step(.75,1,t))
            for j in range(m+1): u=2*j/m-1; v.append((u*w,.010*u*u*step(0,.4,t)+.0022*s,z)); c.append(tone(z,u*w))
    q=(n+1)*(m+1)
    for i in range(n):
        for j in range(m): a=i*(m+1)+j; f+=[(a,a+1,a+m+2,a+m+1),(q+a+m+1,q+a+m+2,q+a+1,q+a)]
    E=[j for j in range(m+1)]+[i*(m+1)+m for i in range(1,n+1)]+[n*(m+1)+j for j in range(m-1,-1,-1)]+[i*(m+1) for i in range(n-1,0,-1)]
    f+=[(a,b,q+b,q+a) for a,b in zip(E,E[1:]+E[:1])]
    b=len(v); G=[(.0075,.0045,.080),(.0078,.0050,.095),(.0066,.0056,.110),(.0070,.0062,.135),(.0088,.0066,.160),(.0100,.0068,.176),(.0092,.0060,.184),(.0060,.0038,.1885),(.0015,.0010,.190)]
    for rx,ry,z in G:
        for j in range(18): g=2*math.pi*j/18; v.append((rx*math.cos(g),.002+ry*math.sin(g),z)); c.append(tone(z,rx*math.cos(g)))
    f+=[tuple(b+k for k in p) for p in ring(len(G)-1,18)]+[tuple(b+(len(G)-1)*18+j for j in range(18))]
    return [tuple(M@Vector(p)) for p in v],f,c

def build():
    import bpy,bmesh,fittings as F
    def paint(n,rough,scale=0,depth=0):
        m=F.mat("青ネギ｜"+n,(.3,.3,.3),rough,0,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if b.inputs["Base Color"].links: return m
        N=T.nodes.new; L=T.links.new; a=N("ShaderNodeAttribute"); a.attribute_name="色"; col=a.outputs["Color"]
        if scale:
            g=N("ShaderNodeTexCoord"); w=N("ShaderNodeTexVoronoi" if n=="発泡" else "ShaderNodeTexNoise"); w.inputs["Scale"].default_value=scale; L(g.outputs["Object"],w.inputs["Vector"])
            u=N("ShaderNodeBump"); u.inputs["Strength"].default_value=.5; u.inputs["Distance"].default_value=depth; u.invert=n=="発泡"; L(w.outputs[0],u.inputs["Height"]); L(u.outputs["Normal"],b.inputs["Normal"])
            r=N("ShaderNodeMapRange"); r.inputs["From Min"].default_value=.2; r.inputs["From Max"].default_value=.75; r.inputs["To Min"].default_value=1.04 if n=="発泡" else .75; r.inputs["To Max"].default_value=.84 if n=="発泡" else 1.2; L(w.outputs[0],r.inputs["Value"])
            k=N("ShaderNodeMix"); k.data_type="RGBA"; k.blend_type="MULTIPLY"; k.inputs[0].default_value=1; L(col,k.inputs[6]); L(r.outputs[0],k.inputs[7]); col=k.outputs[2]
        L(col,b.inputs["Base Color"]); return m
    def lay(n,part,m,c,smooth=True):
        v,f,q=part; me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); at=me.color_attributes.new("色","FLOAT_COLOR","POINT")
        for i,k in enumerate(q): at.data[i].color=(*(max(.003,h) for h in k),1)
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); F.put("青ネギ｜"+n,me,m,c,smooth)
    c=F.coll("PROP_ネギの箱"); lay("発泡の箱",box(),paint("発泡",.72,260,.0006),c); lay("土",soil(),paint("土",.96,420,.0012),c,False); lay("シャベル",shovel(),paint("シャベル",.48,120,.0002),c)
    w=F.mat("青ネギ｜角材",WOOD,.9,0,.4)
    for x in(-.150,.138): F.cube("青ネギ｜角材",(CX+x-.017,CY-.137,FZ+.0003),(CX+x+.017,CY+.128,BZ+.0003),w,.002,c)
    for s in HEIGHT: lay("葉",greens(s),paint("葉",.46,150,.0003),F.coll(f"PROP_青ネギ_{s}"))
