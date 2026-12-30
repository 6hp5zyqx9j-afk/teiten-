"""干した毛布。ベランダの手すりにかけた、色あせた花柄の毛布と、日に焼けた布団ばさみ2つ。晴れた日だけ。
   柄は頂点ごとに塗る。表と裏で色の濃さが逆の、昔よくあった織り。
   物干し竿は洗濯の場面のタオルが使うので、手すり（上の桟は Y3.958〜4.002、上面 Z1.097）に、部屋の側を長く掛ける。
   梨くんがもたれる所（X1.6〜2.2）は空けておく。日なたで白く飛ぶので、色は暗めに塗ってある"""
import math,random

RULES=[{"type":"prop","name":"PROP_干した毛布","weather":"晴れ","month":[12,1,2,3,4],"cycle":[18,1]}]
TRY=[("2027-01-09","c3_laundry_day",240,""),("2027-01-09","c1_empty_day",240,""),("2027-01-09","c3_rail_day",240,"")]
PY,PZ,PR=3.98,1.075,.022; X0,X1=.48,1.49; FRONT,BACK=.86,.66; TH=.013      # 上の桟の中心と、その半分の太さ、毛布の幅、部屋の側と外の側に下がる長さ、厚み

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def grid(n,m): return [(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]
BASE=(.52,.36,.26); ROSE=(.42,.085,.07); PINK=(.60,.27,.20); LEAF=(.20,.21,.075); GOLD=(.50,.32,.10); TRIM=(.33,.075,.05)

def flower(u,v,cx,cy,R,turn):
    """大きな花。花びらの重なりを、輪ごとの濃さで出す。(濃さ, 色) か None"""
    x,y=u-cx,v-cy; d=math.hypot(x,y)/R; a=math.atan2(y,x)+turn
    if d>1.75: return None
    out=.86+.14*math.cos(5*a)
    if d<out:
        ring=d/out*3.2; k=int(ring); t=ring-k; s=.5+.5*math.cos(5*a+k*2.1+.8*math.sin(3*a)); c=lerp(ROSE,PINK,.18+.75*t*(.55+.45*s)); c=lerp((.24,.045,.045),c,.35+.65*step(.02,.26,t)); return lerp(c,GOLD,.8*(1-step(.05,.16,d)))
    for q in(.55,2.2,3.9,5.3):                                           # まわりの葉
        g=(a-q+math.pi)%(2*math.pi)-math.pi; l=(d-.85)/.80
        if 0<l<1 and abs(g)<.30*math.sin(math.pi*l)**.8: return lerp(LEAF,(.33,.33,.15),.6*(abs(g)<.03)+.35*l)
    return None
def pattern(u,v,r):
    """u は幅、v は長さ（m）"""
    c=BASE
    if abs((u*7.1+v*3.3)%1-.5)<.035 or abs((u*7.1-v*3.3)%1-.5)<.035: c=lerp(BASE,GOLD,.55)      # 地の細い格子
    for i in range(-1,5):
        for j in range(-1,7):
            cx=.19+.335*i+(.1675 if j%2 else 0); cy=.17+.285*j
            if abs(u-cx)<.24 and abs(v-cy)<.24:
                h=random.Random(i*31+j*7); f=flower(u,v,cx,cy,.108+.02*h.random(),h.uniform(0,6.28)); c=f or c
    return c

def cloth(seed=6):
    r=random.Random(seed); n,m=150,112; L=FRONT+BACK; f=[r.uniform(0,6.28) for _ in range(8)]; rr=PR+TH/2+.002; rc=.013; flat=2*(rr-rc); bend=math.pi/2*rc; arc=2*bend+flat; ZT=PZ+rr-rc; out=[]; mid=[]; T=[]
    A=FRONT-arc/2
    def place(s,x):
        w=(x-X0)/(X1-X0); sk=.018*math.sin(2.2*w+f[0])                     # 少し斜めにかかっている
        s=s+sk
        if s<A: d=A-s; y=-rr; z=-d; g=-1
        elif s>A+arc: d=s-A-arc; y=rr; z=-d; g=1
        else:                                                            # 四角い桟の上を、角で丸く折れて越える
            q=s-A; h=min(q,arc-q); g=-1 if q<arc/2 else 1; a=min(h,bend)/rc; e=max(0,h-bend)
            return x,PY+g*(rr-rc+rc*math.cos(a)-e),ZT+rc*math.sin(a),0
        k=step(0,.55,d); fold=.030*math.sin(9.5*w+f[1]+.7*g)+.014*math.sin(21*w+f[2]+2*d)+.006*math.sin(43*w+f[3]-3*d)
        q=.017*k+k*fold*(.85 if g<0 else .6)+.004*math.sin(17*d+f[4]+3*w)*k; y+=g*(q+math.sqrt(q*q+.00008))/2;      # 格子より内へは入らない
        z+=.006*k*math.cos(9.5*w+f[1])
        return x+.010*k*math.cos(9.5*w+f[1])+.006*(w-.5)*k*-2,PY+y,ZT+z,k
    P=[[place(L*i/n,X0+(X1-X0)*j/m) for j in range(m+1)] for i in range(n+1)]
    for side in(1,-1):
        v=[]; col=[]
        for i in range(n+1):
            for j in range(m+1):
                p=P[i][j]; a=P[min(n,i+1)][j]; b=P[max(0,i-1)][j]; c=P[i][min(m,j+1)]; d=P[i][max(0,j-1)]; e=[a[q]-b[q] for q in range(3)]; h=[c[q]-d[q] for q in range(3)]; N=(e[1]*h[2]-e[2]*h[1],e[2]*h[0]-e[0]*h[2],e[0]*h[1]-e[1]*h[0]); l=math.sqrt(sum(q*q for q in N)) or 1
                ed=min(i,n-i,j,m-j); t=TH/2*(.25,.72,.95,1)[min(3,ed)]*side*-1+(.0009*(r.random()-.5) if ed else 0); v.append(tuple(p[q]+N[q]/l*t for q in range(3)))
                u,s=(X1-X0)*j/m,L*i/n; C=pattern(u*1.0,s,r)
                if side<0: C=lerp(lerp(C,BASE,.35),(.60,.50,.38),.45)      # 裏は淡い
                C=lerp(C,(.62,.53,.42),.24+.10*math.sin(3.1*s+f[5])+.08*math.sin(5*u+f[6]))      # 日と洗濯で色がさめる
                if min(s,L-s)<.052: q=.5+.5*math.sin(min(s,L-s)*420); C=lerp(TRIM,(.52,.20,.13),.28+.30*q+.12*r.random())      # つるつるのふち布
                C=tuple(q*.62*(.93+.12*r.random()) for q in C); col.append(C)      # 日なたは白く飛ぶので、暗めに塗る
        F=grid(n,m); out.append(("毛布",v,F if side>0 else [q[::-1] for q in F],col,True)); T.append(v)
    rim=[j for j in range(m+1)]+[i*(m+1)+m for i in range(1,n+1)]+[n*(m+1)+j for j in range(m-1,-1,-1)]+[i*(m+1) for i in range(n-1,0,-1)]; k=len(rim); v=[T[0][q] for q in rim]+[T[1][q] for q in rim]; out.append(("毛布",v,[(q,(q+1)%k,(q+1)%k+k,q+k) for q in range(k)],[(.42,.25,.17)]*(2*k),True))
    hv=[]; hf=[]; hc=[]                                                  # 毛羽。ふちと折り目で、光にすける短い毛
    for _ in range(5200):
        i=r.randrange(4,n-4) if r.random()<.55 else r.choice((0,1,n-1,n)); j=r.randrange(1,m) if r.random()<.5 else r.choice((0,m)); q=i*(m+1)+j; s=r.choice((0,1)); p=T[s][q]; o=T[1-s][q]; d=[p[a]-o[a] for a in range(3)]; l=math.sqrt(sum(a*a for a in d)) or 1; h=r.uniform(.003,.007); e=[p[a]+d[a]/l*h+r.uniform(-.003,.003) for a in range(3)]; b=len(hv); w=.00035
        if j in(0,m): e[0]+=(-1 if j==0 else 1)*h
        hv+=[(p[0]-w,p[1],p[2]),(p[0]+w,p[1],p[2]),(e[0]+w*.4,e[1],e[2]),(e[0]-w*.4,e[1],e[2])]; hf.append((b,b+1,b+2,b+3)); hc+=[lerp(out[s][3][q],(.66,.56,.45),.5)]*4
    out.append(("毛羽",hv,hf,hc,False)); return out

def clip(x,seed,color):
    """布団ばさみ。上が取っ手、桟をはさんで下が爪"""
    r=random.Random(seed); out=[]; W=.042; t=.0045; tl=r.uniform(-.10,.10)
    for g in(-1,1):
        C=[(-.030,.108),(-.027,.092),(-.018,.070),(-.004,.052),(.014,.044),(.032,.030),(.042,.008),(.042,-.016),(.035,-.038),(.029,-.052),(.031,-.062)]; C=[(a*1.32,b*1.32) for a,b in C]; n=len(C)-1; v=[]; col=[]      # 桟が太いので、ひとまわり大きい物
        for i,(y,z) in enumerate(C):
            a=C[max(0,i-1)]; b=C[min(n,i+1)]; dy,dz=b[0]-a[0],b[1]-a[1]; l=math.hypot(dy,dz); ny,nz=-dz/l*t,dy/l*t; w=W*(.5 if i>2 else .5+.10*(2-i)/2)
            for (sx,k) in((-1,1),(1,1),(1,-1),(-1,-1),(-1,1)):
                Y,Z=y+ny*k,z+nz*k; v.append((x+sx*w+tl*Z*.6,PY+g*Y,PZ+.004+Z)); col.append(tuple(.42*c for c in lerp(color,(.62,.64,.62),.12+.28*step(-.02,.10,z)+.12*r.random())))
        out.append(("布団ばさみ",v,grid(n,4),col,False)); e=len(v); out.append(("布団ばさみ",v[:4]+v[e-5:e-1],[(0,1,2,3),(7,6,5,4)],col[:8],False))
    v=[]; col=[]; N=60                                                   # ばね
    for i in range(N+1):
        a=2*math.pi*i/12; xx=x+(-.5+i/N)*W*1.15
        for k in range(6): b=2*math.pi*k/5; q=.0075+.0011*math.cos(b); v.append((xx+.0011*math.sin(b)+tl*.05*.6,PY+q*math.cos(a),PZ+.074+q*math.sin(a))); col.append((.30,.27,.24))
    out.append(("ばね",v,grid(N,5),col,True)); return out

def parts(): return {"PROP_干した毛布":cloth()+clip(X0+.17,2,(.10,.25,.42))+clip(X1-.20,5,(.42,.14,.17))}

def build():
    import bpy,fittings as F
    def paint(n,rough,fuzz=0):
        m=F.mat("毛布｜"+n,(.5,.4,.3),rough,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if not b.inputs["Base Color"].links: a=T.nodes.new("ShaderNodeAttribute"); a.attribute_name="色"; T.links.new(a.outputs["Color"],b.inputs["Base Color"])
        if fuzz and "Sheen Weight" in b.inputs: b.inputs["Sheen Weight"].default_value=fuzz; b.inputs["Sheen Roughness"].default_value=.5
        return m
    for k,L in parts().items():
        c=F.coll(k)
        for n,v,f,col,smooth in L:
            me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); at=me.color_attributes.new("色","FLOAT_COLOR","POINT")
            for i,q in enumerate(col): at.data[i].color=(*q,1)
            F.put(n,me,paint("布",.95,.45) if n in("毛布","毛羽") else paint("ばね",.45) if n=="ばね" else paint("樹脂",.55),c,smooth)
