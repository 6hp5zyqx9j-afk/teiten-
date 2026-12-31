"""ドアノブに掛かった、おすそ分けの野菜の袋。だれかが留守のあいだに、201の外のノブへ白いレジ袋を掛けていく。
   20日ごとに1日だけ。中身は毎回ちがう: 葉つきの大根 → みかん → 長ネギ3本。11月から3月まで。扉が開いている間は消える。書き置きは無く、だれからかは分からない
   CAM05 では袋が25×40画素ほど。白い袋と緑の葉が、青緑の扉の上で読める（12-31 の試し撮り）"""
import math,random

RULES=[{"type":"prop","name":"PROP_おすそ分け_1","stages":[f"PROP_おすそ分け_{k}" for k in(1,2,3)],"stage_days":20,"cycle":[20,1],"start":"2027-01-08","month":[11,12,1,2,3],"door":True,"hide":["PROP_靴下_袋"]}]          # 片方の靴下の袋も同じノブに掛かるので、この日は隠す
TRY=[("2027-01-08","c5_empty_day",240,""),("2027-01-28","c5_empty_day",240,""),("2027-02-17","c5_door-muf_day",240,"")]
DOOR=-4.040                                                               # 扉の表の面（Y）。d は扉から手前（-Y）への遠さ
KX,KZ,ND=.670,.900,.026                                                   # ノブの芯と、玉の後ろの細い首までの遠さ
CX,CD=.690,.084; Z0,ZR=.425,.690                                          # 袋の中心、底、口の高さ
A,B=.112,.066
M=168
def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def noise(seed):
    r=random.Random(seed); K=[(r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1),r.uniform(0,6.28)) for _ in range(9)]
    return lambda x,y,z,k: sum(math.sin(k*(a*x+b*y+c*z)*(1+.35*i)+p) for i,(a,b,c,p) in enumerate(K))/9*1.6
def at(u,d,z): return (CX+u,DOOR-max(.004,d),z)
def unit(a): q=math.sqrt(sum(x*x for x in a)) or 1; return [x/q for x in a]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]

def fruit(k):
    """みかんの玉の (u, d, z, 半径)"""
    r=random.Random(5); P=[]
    for z,n,q in((.036,5,.052),(.084,6,.062),(.132,5,.058),(.172,3,.038)):
        for i in range(n): g=2*math.pi*(i+.5*(z>.05))/n+r.uniform(-.2,.2); P.append((q*1.12*math.cos(g),CD+q*.52*math.sin(g),Z0+z+r.uniform(-.006,.006),r.uniform(.028,.032)))
    return P
def section(k,t):
    """底からの割合 t（0〜1）での、半分の幅と厚み"""
    low=math.sin(min(1,t/.17)*math.pi/2)**.50; belly={1:.90,2:1.0,3:.74}[k]
    full=belly+(1-belly)*.4*t; waist=1-.20*step(.55,1,t)
    return A*low*full*(1-.10*step(.5,1,t)),B*low*full*waist
def bag(k):
    """袋の皮。口は四すみ（持ち手の付け根）が吊られて高く、前と後ろの真ん中が下がる"""
    n1,n2=noise(k*7),noise(k*7+3); balls=fruit(k) if k==2 else []; rows=46; v=[]
    for i in range(rows+1):
        t=i/rows
        for j in range(M):
            g=2*math.pi*j/M; c,s=math.cos(g),math.sin(g); lift=max(0,abs(math.sin(2*g)))**1.6; rim=ZR-.028+.062*lift-.012*(s>0)*abs(s)
            z=Z0+(rim-Z0)*t; a,b=section(k,t); e=.78; x=a*math.copysign(abs(c)**e,c); y=b*math.copysign(abs(s)**e,s)
            nx,ny=unit((c/A,s/B,0))[:2]; pull=step(.35,1,t)
            fold=1-2*abs(math.sin(g*7+3.2*n2(c*.1,s*.1,z*.7,11))); fine=1-2*abs(math.sin(g*17+4*n1(c*.1,s*.1,z,14))); w=(.0050*fold+.0022*fine)*(.10+pull)*step(.02,.3,t)+.0022*n1(c*.10,s*.10,z*.5,42)*step(0,.15,t)-.0030*abs(n2(x,y,z*1.4,75))*step(.04,.2,t)*(1-.5*pull)
            for bu,bd,bz,br in balls:
                q=math.hypot(x-bu,(CD+y)-bd,z-bz); w+=.0075*math.exp(-(q/(br*.95))**2)
            v.append(at(x+nx*w,CD+y+ny*w,z+(.004*n1(x,y,0,40) if i<4 else 0)))
    f=[(i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j) for i in range(rows) for j in range(M)]
    v.append(at(0,CD,Z0-.002)); f+=[(len(v)-1,(j+1)%M,j) for j in range(M)]
    return v,f
def strap(k,s):
    """持ち手。前の角から上がり、ノブの首をまたいで、反対がわの後ろの角へ下りる"""
    a,b=section(k,1); o=KX-CX; u=.71*a; q=.70*b
    P=[(s*u,CD+q,ZR-.050),(s*u*.94+o*.1,CD+q*.9,ZR+.030),(s*.040+o*.7,CD-.004,ZR+.105),(s*.021+o,ND+.012,KZ-.030),(s*.0165+o,ND+.002,KZ+.004),(o,ND,KZ+.0190),(-s*.0165+o,ND-.002,KZ+.004),(-s*.022+o,ND-.002,KZ-.034),(-s*.040+o*.7,.030,ZR+.100),(-s*u*.94+o*.1,CD-q*.9,ZR+.030),(-s*u,CD-q,ZR-.050)]
    def cat(t):
        t=t*(len(P)-1); i=min(int(t),len(P)-2); t-=i; p=[P[max(0,min(len(P)-1,i+h))] for h in(-1,0,1,2)]
        return [.5*(2*p[1][m]+(p[2][m]-p[0][m])*t+(2*p[0][m]-5*p[1][m]+4*p[2][m]-p[3][m])*t*t+(3*p[1][m]-p[0][m]-3*p[2][m]+p[3][m])*t**3) for m in range(3)]
    n,m=110,16; w=noise(30+k+s); v=[]
    for i in range(n+1):
        t=i/n; p=cat(t); q=cat(min(1,t+.004)); r=cat(max(0,t-.004)); T=unit([x-y for x,y in zip(q,r)]); neck=math.exp(-((t-.5)/.17)**2)
        side=unit([(1-neck)*(-s if t<.5 else s)*.9,neck+(1-neck)*(.35 if t<.5 else -.35)*1,0]); h=sum(x*y for x,y in zip(side,T)); side=unit([x-h*y for x,y in zip(side,T)]); N=cross(T,side)
        half=.0065+.023*(1-neck)**1.5; amp=.0018+.0030*(1-neck)
        for j in range(m+1):
            g=j/m*2-1; e=amp*math.sin(g*8.5+2.2*w(t,0,0,9))+.0020*w(g*.2,t,0,16); v.append(at(*[p[c]+side[c]*half*g+N[c]*e for c in range(3)]))
    return v,[(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]
def frond(base,dirn,L,seed,W=.026):
    """大根の葉1枚。太い筋の両がわに、切れこんだ葉。先はしおれて垂れる"""
    r=random.Random(seed); n=40; m=6; v=[]; col=[]; p=list(base); d=unit(dirn); rib=[]; tw=r.uniform(-.5,.5); fl=r.uniform(0,6)
    for i in range(n+1):
        t=i/n; rib.append(tuple(p)); side=unit(cross(d,(0,0,1))); up=cross(side,d); c,s=math.cos(tw*t*2),math.sin(tw*t*2); side=[a*c+b*s for a,b in zip(side,up)]; up=unit(cross(side,d))
        lobe=.32+.68*abs(math.sin(t*math.pi*7.5+fl))**.7; w=W*step(.12,.55,t)*(1-step(.86,1.02,t)*.75)*lobe+.0015
        for j in range(-m,m+1):
            g=j/m; z=.55*abs(g)*w-.010*math.sin(t*31+g*4+fl)*abs(g)*step(.2,.5,t); v.append(at(*[p[a]+side[a]*w*g+up[a]*z for a in range(3)])); col.append(lerp((.052,.140,.026),(.105,.215,.045),.5+.5*math.sin(t*19+g*6+fl)) if abs(j)>0 else (.22,.31,.12))
            if t>.88: col[-1]=lerp(col[-1],(.25,.22,.06),(t-.88)*5)
        p=[a+b*L/n for a,b in zip(p,d)]; d=unit([d[0],d[1],d[2]-.055*(.3+1.6*t)])
    q=2*m+1; return v,[(i*q+j,i*q+j+1,(i+1)*q+j+1,(i+1)*q+j) for i in range(n) for j in range(q-1)],col,rib

def build():
    import bpy,bmesh,fittings as F
    from mathutils import Vector
    def bsdf(m): return next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED")
    def film():
        m=F.mat("おすそ分け｜袋",(.80,.81,.79),.36,0,dirt=0); T=m.node_tree; L=T.links.new; N=T.nodes.new; b=bsdf(m); out=next(x for x in T.nodes if x.type=="OUTPUT_MATERIAL")
        tc=N("ShaderNodeTexCoord").outputs["Object"]; e=N("ShaderNodeTexNoise"); e.inputs["Scale"].default_value=16; L(tc,e.inputs["Vector"]); sc=N("ShaderNodeVectorMath"); sc.operation="SCALE"; sc.inputs[3].default_value=.10; L(e.outputs[1],sc.inputs[0]); ad=N("ShaderNodeVectorMath"); L(tc,ad.inputs[0]); L(sc.outputs[0],ad.inputs[1])
        w=N("ShaderNodeTexVoronoi"); w.feature="DISTANCE_TO_EDGE"; w.inputs["Scale"].default_value=30; L(ad.outputs[0],w.inputs["Vector"]); r=N("ShaderNodeMapRange"); r.inputs["From Max"].default_value=.40; L(w.outputs[0],r.inputs["Value"])
        u=N("ShaderNodeBump"); u.inputs["Strength"].default_value=.45; u.inputs["Distance"].default_value=.0025; L(r.outputs[0],u.inputs["Height"]); L(u.outputs[0],b.inputs["Normal"])
        t=N("ShaderNodeBsdfTranslucent"); t.inputs[0].default_value=(.80,.81,.78,1); x=N("ShaderNodeBsdfTransparent"); a=N("ShaderNodeMixShader"); a.inputs[0].default_value=.38; L(b.outputs[0],a.inputs[1]); L(t.outputs[0],a.inputs[2])
        c=N("ShaderNodeMixShader"); c.inputs[0].default_value=.26; L(a.outputs[0],c.inputs[1]); L(x.outputs[0],c.inputs[2]); L(c.outputs[0],out.inputs["Surface"]); return m
    def painted(n,rough):
        m=F.mat("おすそ分け｜"+n,(.5,.5,.5),rough,0,dirt=0); T=m.node_tree; a=T.nodes.new("ShaderNodeAttribute"); a.attribute_name="色"; T.links.new(a.outputs["Color"],bsdf(m).inputs["Base Color"]); return m
    def lay(n,v,f,m,c,col=None):
        me=bpy.data.meshes.new(n); me.from_pydata(v,[],f)
        if col:
            q=me.color_attributes.new("色","FLOAT_COLOR","POINT")
            for i,k in enumerate(col): q.data[i].color=(*k,1)
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return F.put("おすそ分け｜"+n,me,m,c,True)
    def stick(n,pts,rad,colr,m,c,seg=20):
        """曲がった筋にそって太さと色の変わる棒"""
        v=[]; col=[]; k=len(pts)
        for i,p in enumerate(pts):
            T=unit([a-b for a,b in zip(pts[min(k-1,i+1)],pts[max(0,i-1)])]); s=unit(cross(T,(0,1,.01))); u=cross(s,T)
            for j in range(seg): g=2*math.pi*j/seg; v.append(at(*[p[a]+rad(i/(k-1))[0]*math.cos(g)*s[a]+rad(i/(k-1))[1]*math.sin(g)*u[a] for a in range(3)])); col.append(colr(i/(k-1),j/seg))
        f=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(k-1) for j in range(seg)]+[tuple(range(seg)),tuple((k-1)*seg+j for j in range(seg))]
        return lay(n,v,f,m,c,col)
    P=film(); leaf=painted("葉",.55); root=painted("根",.42)
    for k in(1,2,3):
        c=F.coll(f"PROP_おすそ分け_{k}"); lay("袋",*bag(k),P,c)
        for s in(1,-1): lay("持ち手",*strap(k,s),P,c)
        if k==1:
            for i,(u0,u1,d0,L,R) in enumerate(((-.030,.030,CD+.012,.27,.036),(.052,-.034,CD-.016,.24,.031))):
                n1=noise(80+i); pts=[(u0+(u1-u0)*t+.004*math.sin(3*t),d0,Z0+.014+L*t) for t in(x/30 for x in range(31))]; w=lambda t,R=R:(R*(step(-.02,.42,t)**.6*.98+.02)*(1-.30*step(.93,1,t)),)*2
                stick("大根",pts,w,lambda t,j,n1=n1:lerp(lerp((.70,.68,.58),(.62,.58,.44),.5+.5*n1(j,t,0,16)),(.36,.45,.17),step(.72,.98,t)*.75),root,c,28)
                r=random.Random(9+i); top=pts[-1]
                for h in range(9):
                    g=2*math.pi*h/9+r.uniform(-.3,.3); lean=r.uniform(.25,.75); v,f,col,rib=frond((top[0]+.012*math.cos(g),top[1]+.010*math.sin(g),top[2]-.004),(lean*math.cos(g)+(.16 if i==0 else -.06),lean*math.sin(g)*.7+.22,1),r.uniform(.17,.27),r.random()); lay("葉",v,f,leaf,c,col)
                    F.tube("おすそ分け｜葉の筋",[at(*q) for q in rib[::5]],.0024,F.mat("おすそ分け｜筋",(.33,.42,.17),.5,0,0),c)
        elif k==2:
            sk=F.mat("おすそ分け｜みかん",(.66,.215,.022),.42,0,.10)
            for u,d,z,r in fruit(k):
                q=random.Random(u); F.lathe("おすそ分け｜みかん",[(r*math.sin(math.pi*i/16)*(1.0),-r*.84*math.cos(math.pi*i/16)*(1-.10*(i in(15,16)))) for i in range(17)],at(u,d,z),sk,Vector((q.uniform(-1,1),q.uniform(-1,1),1)),c,24)
        else:
            for i,(u0,u1,d0,L) in enumerate(((-.030,.034,CD+.016,.36),(.004,.070,CD-.010,.39),(.034,.090,CD+.014,.34))):
                pts=[(u0+(u1-u0)*t,d0+.03*t*t,Z0+.024+L*t) for t in(x/36 for x in range(37))]
                stick("長ネギ",pts,lambda t:(.0125+.0025*t,.0125),lambda t,j:lerp((.70,.69,.58),(.16,.30,.09),step(.55,.80,t)),root,c,18)
                r=random.Random(40+i); top=pts[-1]
                for h in range(4):
                    fan=(-1.15,-.35,.45,1.2)[h]; p=[top[0]+.004*fan,top[1]+.002*(h%2),top[2]-.035]; d=unit((.20*fan+.17,.07*(h%2)+.10,1)); L2=r.uniform(.17,.25)*(1.1-.18*abs(fan)); q=[]
                    kink=r.randint(11,19) if h in(0,3) or r.random()<.35 else 99
                    for a in range(25):
                        q.append(tuple(p)); p=[x+y*L2/24 for x,y in zip(p,d)]; d=unit([d[0],d[1],d[2]-(.018+.0012*a)]) if a!=kink else unit([d[0]*1.6+.15*fan,d[1]+.12,-.55])
                    stick("ネギの葉",q,lambda t:(.0098*(1-t**3)*(1-.35*t)+.0005,.0056*(1-t**3)*(1-.45*t)+.0004),lambda t,j:lerp((.090,.205,.060),(.060,.150,.052),t) if t<.9 else (.28,.24,.09),leaf,c,12)
                for h in range(9):                                            # ひげ根
                    g=2*math.pi*h/9; F.tube("おすそ分け｜ひげ根",[at(u0+.006*math.cos(g),d0+.006*math.sin(g),Z0+.026),at(u0+.011*math.cos(g),d0+.010*math.sin(g),Z0+.016)],.0007,root,c,False)
