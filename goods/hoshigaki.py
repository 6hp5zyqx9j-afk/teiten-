"""軒の干し柿。秋に吊るした渋柿6個（モデルの「窓辺_渋柿を吊るした日」）の、その後。同じ竿の同じ所に、3個ずつ2本。
   3日ごとに4段階で、縮み、しわが寄り、黒ずんで、白い粉をふく。3段階目から、食べた分だけひもの輪が残る。
   晴れた日だけ外に出す。竿の X1.02 から先は洗濯物と靴下が掛かるので、X0.96 までに収める。秋の柿とは月を分ける。
   色と粉は頂点ごとに塗る。1つずつ形も向きも乾き具合もちがう。
   見えるのは CAM03（左の線路の上）。CAM01 からは窓の上に隠れる"""
import math,random

RULES=[{"type":"prop","name":"PROP_干し柿_1","stages":[f"PROP_干し柿_{k}" for k in range(1,5)],"stage_days":3,"weather":"晴れ","month":[12,1],"cycle":[36,12],"start":"2026-12-28"}]
TRY=[("2026-12-29","c3_empty_day",240,""),("2027-01-02","c3_laundry_day",240,""),("2027-01-07","c3_empty_day",240,"")]
PY,PZ,PR=3.72,1.96,.018
#         X、結び目から最初の実まで、実の間、数
STRINGS=((.765,.150,.180,3),(.905,.110,.172,3))
EATEN=((),(),((1,2),),((1,2),(1,1),(0,2)))                                # 段階ごとの、もう無い実（ひも、上から何番目）

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
FRESH=(.56,.170,.018); AMBER=(.27,.050,.009); DARK=(.115,.026,.010); BLOOM=(.40,.33,.27); SKIN=(.50,.085,.008); CALYX=(.17,.12,.055); TWINE=(.50,.47,.40)

def fruit(at,k,seed):
    """皮をむいた渋柿。へたが上、先が少しとがる。k は乾き具合 0〜1"""
    r=random.Random(seed); f=[r.uniform(0,6.28) for _ in range(9)]; n,m=40,60; R=.0335*r.uniform(.92,1.07)*(1-.33*k); H=.076*r.uniform(.94,1.06)*(1-.17*k); turn=r.uniform(0,6.28); lx,ly=r.uniform(-.10,.10),r.uniform(-.10,.10); flat=1-.20*k*r.random(); v=[]; col=[]
    for i in range(n+1):
        t=i/n; a=math.pi*t; base=math.sin(a)**.78*(1-.30*step(.45,1,t)); z=-H*(.5-.5*math.cos(a))
        for j in range(m):
            b=2*math.pi*j/m; w=math.sin(a)
            peel=.5+.5*math.cos(15*b+2.2*math.sin(3*t+f[0])+f[1])                       # 包丁でむいた、たての面
            q=base*(1+.045*math.cos(4*b)*(1-.5*t)-.016*(1-k)*(1-peel)**3*w)
            W=b+.35*math.sin(4*t+f[2])+.22*math.sin(9*t+2*b+f[3]); fold=(1-abs(math.sin(2.5*W+.9*math.sin(2*b+f[1])+f[3])))**2*(.30+.30*math.sin(6*t+3*b+f[6])**2)+(1-abs(math.sin(6.5*W+2.4*math.sin(8*t+f[4])+f[5])))**2*(.15+.35*math.sin(5*t-2*b+f[7])**2)+.22*(1-abs(math.sin(13*t+2.2*math.sin(3*b+f[5])+f[0])))**3      # 乾いて寄る、たてじわ
            q*=1-(.02+.24*k**1.1)*k**.4*fold*w; q*=1+.05*k*math.sin(2*b+f[6]+4*t)
            x,y=R*q*math.cos(b),R*q*math.sin(b)*flat; v.append((x,y,z-.0025*k*math.sin(3*b+f[7])*w))
            c=lerp(FRESH,AMBER,1.5*k+.10*math.sin(3*b+f[7])); c=lerp(c,DARK,step(.38,1,k+.10*math.sin(2*b+5*t+f[8]))*.92); c=lerp(c,DARK,.55*fold*k)
            c=lerp(c,(.66,.30,.07),.30*(1-k)*(1-peel)**3); c=lerp(c,SKIN,(1-step(.13,.17,t+.012*math.sin(7*b)))*.85*(1-.6*k))                     # へたのまわりだけ皮が残る
            dust=step(.72,1,k)*step(.35,1,.5+.26*math.sin(2*b+f[2]+5*t)+.20*math.sin(5*b-11*t+f[4])+.16*math.sin(11*b+17*t+f[6])+r.uniform(-.10,.10))*(1-.6*fold); c=lerp(c,BLOOM,.60*dust); col.append(tuple(max(0,s*r.uniform(.94,1.06)) for s in c))
    F=[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)]
    c,s=math.cos(turn),math.sin(turn); place=lambda p:(at[0]+p[0]*c-p[1]*s+lx*p[2],at[1]+p[0]*s+p[1]*c+ly*p[2],at[2]+p[2])
    out=[("柿の実",[place(p) for p in v],F,col,True)]
    v=[(0,0,.0010)]; fc=[]; col=[CALYX]; M=32                                          # へた。4枚の萼が反り返る
    for g,rad in enumerate((.35,.7,1)):
        for j in range(M):
            b=2*math.pi*j/M; p=abs(math.cos(2*b))**.55; q=R*.80*(.42+.58*p)*rad if g else R*.80*.35; v.append((q*math.cos(b),q*math.sin(b),.0015-.0030*rad+(.0075+.004*k)*(rad==1)*p*(.6+.4*math.sin(b+f[0])))); col.append(lerp(CALYX,(.07,.05,.03),.5*(rad<.5)+.25*r.random()))
    fc=[(0,1+j,1+(j+1)%M) for j in range(M)]+[(1+g*M+j,1+(g+1)*M+j,1+(g+1)*M+(j+1)%M,1+g*M+(j+1)%M) for g in range(2) for j in range(M)]
    out.append(("柿のへた",[place(p) for p in v],fc,col,True))
    out.append(pipe("柿の枝",[place(p) for p in((-.014,0,.0150),(-.005,.0008,.0138),(.005,0,.0142),(.0135,.0005,.0132))],.0021,[(.13,.085,.045)]*4)); out.append(pipe("柿の枝",[place(p) for p in((0,0,-.001),(0,0,.0138))],.0022,[(.13,.085,.045)]*2)); return out

def pipe(n,P,rad,C,sides=6):
    """折れ線に沿った細い管"""
    v=[]; col=[]; N=len(P)
    for i,p in enumerate(P):
        a,b=P[max(0,i-1)],P[min(N-1,i+1)]; d=[b[q]-a[q] for q in range(3)]; l=math.sqrt(sum(q*q for q in d)) or 1; d=[q/l for q in d]; h=(1,0,0) if abs(d[0])<.8 else (0,0,1)
        u=[d[1]*h[2]-d[2]*h[1],d[2]*h[0]-d[0]*h[2],d[0]*h[1]-d[1]*h[0]]; l=math.sqrt(sum(q*q for q in u)); u=[q/l for q in u]; w=[d[1]*u[2]-d[2]*u[1],d[2]*u[0]-d[0]*u[2],d[0]*u[1]-d[1]*u[0]]
        for j in range(sides): t=2*math.pi*j/sides; v.append(tuple(p[q]+rad*(u[q]*math.cos(t)+w[q]*math.sin(t)) for q in range(3))); col.append(C[i])
    return n,v,[(i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j) for i in range(N-1) for j in range(sides)]+[tuple(range(sides))[::-1],tuple((N-1)*sides+j for j in range(sides))],col,True

def string(x,s,first,gap,count,k,gone):
    r=random.Random(s*11+5); out=[]; rr=PR+.0024; top=PZ-rr
    for q in(-.0035,.0035):                                                       # 竿に2巻き
        P=[(x+q+.0016*math.sin(3*t),PY+rr*math.cos(t),PZ+rr*math.sin(t)) for t in(2*math.pi*i/20 for i in range(21))]; out.append(pipe("ひも",P,.0018,[TWINE]*21))
    out.append(pipe("ひも",[(x-.004,PY-rr*.4,top+.004),(x+.003,PY-.004,top-.004),(x-.002,PY+.003,top-.010)],.0040,[TWINE]*3)); out.append(pipe("ひも",[(x,PY,top-.006),(x+.012,PY-.010,top-.016),(x+.016,PY-.013,top-.046)],.0015,[TWINE]*3))      # 結び目と余り
    sway=r.uniform(-.012,.012); Z=[top-first-gap*i+r.uniform(-.009,.009) for i in range(count)]; pts=[]; col=[]; at=lambda z:(x+sway*(top-z)/.6+.0025*math.sin(23*z+s),PY+.003*math.sin(17*z+2*s),z)
    n=70; low=Z[-1]+.012
    for i in range(n+1): z=top-.004+(low-top+.004)*i/n; pts.append(at(z)); col.append(lerp(TWINE,(.34,.29,.20),.35+.35*math.sin(40*z+s)))
    out.append(pipe("ひも",pts,.0017,col))
    for i,z in enumerate(Z):
        a=at(z+.0125); side=(-1 if i%2 else 1); g=r.uniform(0,6.28); c=(a[0]+.004*math.cos(g),a[1]+.004*math.sin(g),z)
        if (s,i) in gone:                                                  # 食べたあとの、ひもの輪
            out.append(pipe("ひも",[(a[0]+.011*math.sin(t)*side,a[1]+.003*math.sin(t),a[2]-.016+.016*math.cos(t)) for t in(2*math.pi*j/14 for j in range(15))],.0015,[TWINE]*15)); continue
        out.append(pipe("ひも",[(c[0]+.0050*math.cos(t),c[1]+.0050*math.sin(t),z+.0095+.0012*math.sin(2*t)) for t in(2*math.pi*j/12 for j in range(13))],.0018,[TWINE]*13))
        out+=fruit(c,max(0,min(1,k+r.uniform(-.09,.07))),s*17+i)
    return out

def parts(): return {f"PROP_干し柿_{q+1}":[p for s,a in enumerate(STRINGS) for p in string(a[0],s,*a[1:],k,EATEN[q])] for q,k in enumerate((.52,.70,.85,.98))}

def join(L):
    """同じ材質の物を1つにまとめる"""
    D={}
    for n,v,f,c,_ in L: V,F,C=D.setdefault(n,([],[],[])); b=len(V); V+=v; C+=c; F+=[tuple(b+q for q in p) for p in f]
    return D

def build():
    import bpy,fittings as F
    def paint(n):
        m=F.mat("干し柿｜"+n,(.4,.2,.1),{"柿の実":.50}.get(n,.88),dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if not b.inputs["Base Color"].links:
            a=T.nodes.new("ShaderNodeAttribute"); a.attribute_name="色"; T.links.new(a.outputs["Color"],b.inputs["Base Color"])
            if n=="柿の実": b.inputs["Subsurface Weight"].default_value=.22; b.inputs["Subsurface Radius"].default_value=(1,.32,.08); b.inputs["Subsurface Scale"].default_value=.008      # 日に透ける
        return m
    for k,L in parts().items():
        c=F.coll(k)
        for n,(v,f,col) in join(L).items():
            me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); at=me.color_attributes.new("色","FLOAT_COLOR","POINT")
            for i,q in enumerate(col): at.data[i].color=(*q,1)
            F.put(n,me,paint(n),c,True)
