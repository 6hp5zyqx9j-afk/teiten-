"""青い干し網（3段）で作る、輪切りの干し大根と干し椎茸。ベランダの竿の手前、干し柿も洗濯ハンガーも無い日の同じ所に。
   36日ごとの12日間、冬の晴れた日だけ。3日ごとに4段階:
   1 切ったばかり。白くて厚い輪切りと、ふっくらした椎茸で、棚がいっぱい
   2 しんなりして、ふちが波うつ
   3 縮んで反り、飴色になる。椎茸は黒くしわしわ
   4 食べた分だけ減って、上の段に少し残る
   網は、糸のます目を材質で抜いて透けさせてある（形は薄い布のまま）。上のすぼまりと棚ごしに、中の物が見える。
   試し撮りで、洗濯のタオルと梨くんに重ならないのを確かめた。中の物は日なたで飛ぶので、暗めに塗ってある（12-31）。
   日に焼けた青で、口のファスナーは部屋の側。竿の X1.02 から先は洗濯物なので、X0.69〜0.97 に収める"""
import math,random

RULES=[{"type":"prop","name":"PROP_干し網","weather":"晴れ","season":["冬"],"cycle":[36,12],"start":"2027-01-15"},
       {"type":"prop","name":"PROP_干し網の中_1","stages":[f"PROP_干し網の中_{k}" for k in range(1,5)],"stage_days":3,"weather":"晴れ","season":["冬"],"cycle":[36,12],"start":"2027-01-15"}]
TRY=[("2027-01-16","c3_empty_day",240,""),("2027-01-25","c3_laundry_day",240,""),("2027-01-22","c3_empty_day",240,"")]
CX,CY,PZ,PR=.830,3.72,1.96,.018                                          # 竿の中心と半径
R=.134; TOP=1.735; TIER=(1.628,1.510,1.392); APEX=1.872                    # 輪の半径、上の輪、棚3段、すぼまりの高さ
LEAN=(.030,-.022); SAG=.013                                              # 荷の重さの傾き、棚のたるみ
NET=(.030,.120,.235); TAPE=(.022,.075,.160); ZIP=(.330,.330,.300); STEEL=(.200,.195,.180)
WHITE=(.390,.378,.315); CREAM=(.320,.240,.115); AMBER=(.215,.115,.036); CAP=(.150,.080,.038); DARK=(.052,.028,.015); GILL=(.420,.330,.200)

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def noise(seed):
    r=random.Random(seed); K=[(r.uniform(-1,1),r.uniform(-1,1),r.uniform(0,6.28)) for _ in range(8)]
    return lambda x,y,k: sum(math.sin(k*(a*x+b*y)*(1+.4*i)+p) for i,(a,b,p) in enumerate(K))/8*1.6
def grid(n,m): return [(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]
def at(x,y,z): return (CX+x,CY+y,z+LEAN[0]*x+LEAN[1]*y)
def floor(x,y): return -SAG*max(0,1-(x*x+y*y)/(R*R))                       # 棚の網のたるみ

# 形は (材質, 点, 面, 色, 元の座標)
def veil():
    """網の布。すぼまり、横の壁、3枚の棚。元の座標は糸の並ぶ向き(m)、3つ目は寄って濃くなる分"""
    out=[]; N=noise(5); n,m=16,96; v=[]; o=[]
    for i in range(n+1):                                                  # 上のすぼまり。ひもの所へ寄って、ひだになる
        t=i/n; r0=.006+(R-.006)*(t**1.25); z=APEX-(APEX-TOP)*(t**.80)
        for j in range(m+1):
            a=2*math.pi*j/m; f=(1-t)*t*4; r=r0*(1+.085*f*math.sin(11*a+.8*math.sin(2*a))+.03*f*math.sin(5*a+1)); v.append(at(r*math.cos(a),r*math.sin(a),z-.006*f*math.sin(11*a+1))); o.append((a*R,t*.19,.22*(1-t)**2))
    out.append(("網",v,grid(n,m),None,o))
    H=(TOP,)+TIER
    for k in range(3):                                                    # 段のあいだの壁。まん中が少しへこみ、縦の寄りじわ
        n=8; v=[]; o=[]
        for i in range(n+1):
            t=i/n; b=math.sin(math.pi*t)
            for j in range(m+1): a=2*math.pi*j/m; r=R*(1-.050*b)+.0035*b*math.sin(9*a+k*2+.6*math.sin(3*a))+.0025*b*N(math.cos(a),math.sin(a)+k,4); v.append(at(r*math.cos(a),r*math.sin(a),H[k]+(H[k+1]-H[k])*t)); o.append((a*R,(H[0]-H[k])+(H[k]-H[k+1])*t,0))
        out.append(("網",v,grid(n,m),None,o))
    for z in TIER:                                                        # 棚
        n=10; v=[]; o=[]
        for i in range(n+1):
            for j in range(m//2+1): a=4*math.pi*j/m; r=(R-.001)*i/n; x,y=r*math.cos(a),r*math.sin(a); v.append(at(x,y,z+floor(x,y))); o.append((x,y,.04))
        out.append(("網",v,grid(n,m//2),None,o))
    return out
def wire(P,r,col,kind,m=8,closed=False,rz=None):
    from mathutils import Vector
    P=[Vector(p) for p in P]; v=[]; n=len(P); up=Vector((.13,.17,.97)); rz=rz or r
    for i,p in enumerate(P):
        d=((P[(i+1)%n]-P[i-1]) if closed else (P[min(n-1,i+1)]-P[max(0,i-1)])).normalized(); a=d.cross(up).normalized(); b=d.cross(a)
        for j in range(m): g=2*math.pi*j/m; v.append(tuple(p+a*(r*math.cos(g))+b*(rz*math.sin(g))))
    q=n if closed else n-1; f=[(i*m+j,i*m+(j+1)%m,(i+1)%n*m+(j+1)%m,(i+1)%n*m+j) for i in range(q) for j in range(m)]
    if not closed: f+=[tuple(range(m))[::-1],tuple((n-1)*m+j for j in range(m))]
    return kind,v,f,[col]*len(v),[(0,0,0)]*len(v)
def frame():
    out=[]; N=noise(9); G=[2*math.pi*i/72 for i in range(72)]
    for z in(TOP,)+TIER:                                                 # 輪の針金をくるんだ、ふちの布テープ
        k,v,f,c,o=wire([at(R*math.cos(a),R*math.sin(a),z) for a in G],.0026,TAPE,"布",8,True,.0062); c=[lerp(TAPE,(.105,.170,.215),.45+.6*N(p[0]*3,p[1]*3,9)) for p in v]; out.append((k,v,f,c,o))
    za=math.radians(-104)                                                # ファスナー。上の輪から下の段まで、部屋の側に
    n=60; v=[]; c=[]; H=(TOP,)+TIER
    for i in range(n+1):
        z=TOP+(TIER[2]-TOP)*i/n; b=max((math.sin(math.pi*(a-z)/(a-q)) for a,q in zip(H,H[1:]) if q<=z<=a),default=0)
        for j,u in enumerate((-.0095,-.0022,-.0018,.0018,.0022,.0095)): a=za+u/R; r=R*(1-.050*b)+.0030+(.0012 if j in(2,3) else 0); v.append(at(r*math.cos(a),r*math.sin(a),z)); c.append((.150,.150,.140) if j in(2,3) and i%2 else ZIP if j in(2,3) else TAPE)
    out.append(("布",v,grid(n,5),c,[(0,0,0)]*len(v)))
    r=R+.006; q=lambda u,z,e=0:at((r+e)*math.cos(za+u/R),(r+e)*math.sin(za+u/R),z); out.append(wire([q(0,TOP-.006),q(0,TOP-.016,.002),q(.001,TOP-.034,.003)],.0026,STEEL,"金具",8))       # つまみ
    top=APEX+.004; out.append(wire([(CX,CY,APEX-.010),(CX,CY,APEX+.002),(CX,CY,top+.006)],.0072,TAPE,"布",12))                                                        # しぼった口
    out.append(wire([(CX+.0078*math.cos(g),CY+.0078*math.sin(g),APEX+.0005*math.sin(2*g)) for g in[2*math.pi*i/20 for i in range(20)]],.0016,(.300,.285,.235),"布",6,True))            # 巻いたひも
    hz=top+.026; out.append(wire([(CX+.0085*math.sin(g),CY,top+.013-.013*math.cos(g)) for g in[2*math.pi*i/18 for i in range(18)]],.0014,(.300,.285,.235),"布",6,True))               # ひもの輪
    K=[(CX,CY+.010*math.sin(g),hz-.001-.010*math.cos(g)+.008) for g in[math.radians(x) for x in(-110,-70,-35,0,35,70,105)]]+[(CX,CY+.004,hz+.022)]                                                # S字の鉤
    K+=[(CX+.003*math.sin(g),CY+(PR+.0026)*math.cos(g),PZ+(PR+.0026)*math.sin(g)) for g in[math.radians(-86+x) for x in range(0,236,12)]]; out.append(wire(K,.0021,STEEL,"金具",10))
    return out

def pack(seed,sizes,lim,rounds=400):
    """丸い物を、重ならないように棚へ広げる"""
    r=random.Random(seed); P=[]
    for s in sizes: a=r.uniform(0,6.28); d=lim*math.sqrt(r.random())*.9; P.append([d*math.cos(a),d*math.sin(a),s])
    for _ in range(rounds):
        for i,p in enumerate(P):
            for q in P[:i]:
                dx,dy=p[0]-q[0],p[1]-q[1]; d=math.hypot(dx,dy) or 1e-4; e=(p[2]+q[2]+.0012-d)*.5
                if e>0: p[0]+=dx/d*e; p[1]+=dy/d*e; q[0]-=dx/d*e; q[1]-=dy/d*e
            d=math.hypot(p[0],p[1]); e=d+p[2]-lim
            if e>0: p[0]-=p[0]/d*e; p[1]-=p[1]/d*e
    return P
def seat(L,x,y,z,yaw):
    """形をまわして棚へ置く。いちばん低い所が網にちょうど着く"""
    c,s=math.cos(yaw),math.sin(yaw); W=[(x+a*c-b*s,y+a*s+b*c,h) for a,b,h in L]; up=max(floor(a,b)-h for a,b,h in W)+.0008; return [at(a,b,z+h+up) for a,b,h in W]
def closed(n,m): return [(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n) for j in range(m)]
def daikon(seed,s,dry):
    """輪切りの大根。乾くと縮み、皮の側が先に反って、ふちが波うつ"""
    r=random.Random(seed); N=noise(seed); m=36; k=1-.25*dry*r.uniform(.80,1.20); s*=k; th=(.0078-.0052*dry)*r.uniform(.9,1.15); ph=r.uniform(0,6.28); cup=r.uniform(.04,.24)*dry*s*r.choice((1,1,-1)); sad=r.uniform(.08,.22)*dry*s; wav=.0019*dry
    prof=[(.0,1),(.22,1),(.45,1),(.66,1),(.80,1),(.90,1),(.965,.9),(1,.55),(1,-.55),(.965,-.9),(.88,-1),(.6,-1),(.3,-1),(0,-1)]; v=[]; c=[]; o=[]; base=lerp(lerp(WHITE,CREAM,dry*1.7),AMBER,(dry-.55)*1.5*r.uniform(.7,1.3)); tone=r.uniform(.90,1.08)
    for q,h in prof:
        for j in range(m):
            a=2*math.pi*j/m; e=1+.018*math.sin(2*a+ph)+.035*dry*math.sin(3*a+ph*2)+.016*dry*math.sin(7*a+ph); x,y=q*s*e*math.cos(a),q*s*e*math.sin(a)
            z=cup*q**2.2+sad*q*q*math.cos(2*a+ph)+wav*q**4*math.sin(5*a+ph*3)+.0016*dry*N(x,y,190)+h*th/2*(1-.30*dry*(1-q)); v.append((x,y,z))
            g=lerp(base,tuple(.72*u for u in base),.55*math.exp(-((q-.86)/.035)**2)+.30*dry*max(0,N(x,y,150)))                              # 皮の内側の輪と、すじ
            if q>=.96: g=lerp(g,(.30,.30,.19) if dry<.4 else tuple(.62*u for u in base),.40)
            c.append(tuple(tone*u for u in g)); o.append((x,y,0))
    return v,closed(len(prof)-1,m),c,o
def shiitake(seed,s,dry):
    """椎茸。かさを下にして、ひだを日に当てる物と、上を向いた物"""
    r=random.Random(seed); N=noise(seed); m=36; s*=1-.23*dry*r.uniform(.80,1.20); hi=.60*s; ph=r.uniform(0,6.28); v=[]; c=[]; o=[]; flip=seed%3!=0; dk=lerp(CAP,DARK,dry); gl=lerp(GILL,(.250,.160,.070),dry)
    prof=[(0,1),(.25,.97),(.48,.86),(.70,.66),(.87,.40),(.97,.14),(1,-.03),(.95,-.10),(.86,-.02),(.68,.10),(.46,.17),(.27,.19),(.20,.10),(.185,-.22),(.17,-.36),(0,-.38)]
    for i,(q,h) in enumerate(prof):
        for j in range(m):
            a=2*math.pi*j/m; e=1+.03*math.sin(2*a+ph)+dry*(.045*math.sin(3*a+ph*2)+.028*math.sin(5*a+ph)+.022*N(math.cos(a),math.sin(a),6)); x,y=q*s*e*math.cos(a),q*s*e*math.sin(a); z=h*hi+(.0030*dry*N(x,y,230)+.0022*dry*q*N(math.cos(a)+3,math.sin(a),7))*(1 if i<9 else .3); v.append((x,y,-z if flip else z))
            if i<8: g=lerp(dk,(.290,.200,.110),.55*max(0,N(x,y,170))*(1-.6*dry)+.35*step(.8,1,q))                                       # かさの、うすい割れ
            elif i<12: g=lerp(gl,tuple(.55*u for u in gl),.5+.5*math.sin(18*a))                                                     # ひだ
            else: g=lerp(gl,(.33,.25,.15),.5)
            c.append(g); o.append((x,y,0))
    return v,closed(len(prof)-1,m),c,o
def strip(seed,dry):
    """中の段の、細い切り干し。乾くほど細く、ちぢれる"""
    r=random.Random(seed); L=.064*(1-.25*dry)*r.uniform(.75,1.2); w=.0021*(1-.42*dry); a0=0; x=y=0; P=[]; n=8; bend=r.uniform(-1,1)*(1.3+1.4*dry); w2=r.uniform(0,6.28)
    for i in range(n+1): P.append((x,y,.0028*dry*(1+math.sin(i*1.7+w2)))); a0+=bend/n+(.12+.38*dry)*math.sin(i*1.9+w2); x+=L/n*math.cos(a0); y+=L/n*math.sin(a0)
    mx,my=sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P); v=[]; k=r.uniform(.85,1.1); g=tuple(k*u for u in lerp(WHITE,AMBER,dry*.75))
    for i,p in enumerate(P):
        q,b=P[min(n,i+1)],P[max(0,i-1)]; d=math.hypot(q[0]-b[0],q[1]-b[1]) or 1; nx,ny=-(q[1]-b[1])/d*w,(q[0]-b[0])/d*w
        for s,h in((-1,-1),(1,-1),(1,1),(-1,1)): v.append((p[0]-mx+nx*s,p[1]-my+ny*s,p[2]+h*w*.8))
    return v,closed(n,4)+[(0,1,2,3),(n*4+3,n*4+2,n*4+1,n*4)],[g]*len(v),[(a,b,0) for a,b,_ in v]
def food(stage):
    dry={1:0,2:.42,3:1,4:1}[stage]; out=[]; r=random.Random(77)
    kinds=[("大根",r.uniform(.0215,.0275)) for _ in range(12)]+[("椎茸",r.uniform(.0195,.0240)) for _ in range(5)]; r.shuffle(kinds); P=pack(3,[s for _,s in kinds],R-.010)
    for i,((k,_),(x,y,s)) in enumerate(zip(kinds,P)):                        # 上の段。最後は、手の届く手前から減っている
        yaw=r.uniform(0,6.28); jx,jy=r.uniform(-.004,.004)*dry,r.uniform(-.004,.004)*dry
        if stage==4 and not(x*.8+y*.6>-.005 and i%5): continue
        L=(daikon if k=="大根" else shiitake)(100+i,s,dry); out.append((k,seat(L[0],x+jx,y+jy,TIER[0],yaw),*L[1:]))
    if stage==4: return out
    for i in range(150):                                                 # 中の段。重なりは、少しずつ高く
        a=r.uniform(0,6.28); d=(R-.040)*math.sqrt(r.random()); L=strip(300+i,dry); out.append(("大根",[(p[0],p[1],p[2]+.0052*(1-.45*dry)*(i//38)) for p in seat(L[0],d*math.cos(a),d*math.sin(a),TIER[1],r.uniform(0,6.28))],*L[1:]))
    S=[r.uniform(.0205,.0245) for _ in range(9)]
    for i,(x,y,s) in enumerate(pack(8,S,R-.012)): L=shiitake(500+i,s,dry); out.append(("椎茸",seat(L[0],x,y,TIER[2],r.uniform(0,6.28)),*L[1:]))
    return out

def build():
    import bpy,bmesh,fittings as F
    def paint(n):
        m=F.mat("干し網｜"+n,NET,{"大根":.55,"椎茸":.8,"金具":.45}.get(n,.85),.7 if n=="金具" else 0,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if m.get("済み"): return m
        m["済み"]=1; N=T.nodes.new; L=T.links.new
        def M(op,p,q=0):
            k=N("ShaderNodeMath"); k.operation=op
            for i,x in enumerate((p,q)):
                if isinstance(x,(int,float)): k.inputs[i].default_value=x
                else: L(x,k.inputs[i])
            return k.outputs[0]
        if n=="網":                                                         # 2.2mm のます目。糸の所だけ残して抜く
            g=N("ShaderNodeAttribute"); g.attribute_name="元"; X=N("ShaderNodeSeparateXYZ"); L(g.outputs["Vector"],X.inputs[0]); w=M("ADD",.135,X.outputs[2]); P=.0022
            f=[M("LESS_THAN",M("FRACT",M("ADD",M("DIVIDE",X.outputs[i],P),1000)),w) for i in(0,1)]; L(M("MAXIMUM",*f),b.inputs["Alpha"]); t=N("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=9; c=N("ShaderNodeTexCoord"); L(c.outputs["Object"],t.inputs["Vector"])
            k=N("ShaderNodeMix"); k.data_type="RGBA"; L(t.outputs[0],k.inputs[0]); k.inputs[6].default_value=(*NET,1); k.inputs[7].default_value=(.075,.185,.285,1); L(k.outputs[2],b.inputs["Base Color"]); return m
        a=N("ShaderNodeAttribute"); a.attribute_name="色"; L(a.outputs["Color"],b.inputs["Base Color"])
        if n in("大根","椎茸"):
            if n=="大根": b.inputs["Subsurface Weight"].default_value=.25; b.inputs["Subsurface Radius"].default_value=(.004,.003,.002); b.inputs["Subsurface Scale"].default_value=1
            g=N("ShaderNodeAttribute"); g.attribute_name="元"; t=N("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=420; L(g.outputs["Vector"],t.inputs["Vector"]); u=N("ShaderNodeBump"); u.inputs["Strength"].default_value=.35; u.inputs["Distance"].default_value=.0006; L(t.outputs[0],u.inputs["Height"]); L(u.outputs["Normal"],b.inputs["Normal"])
        return m
    def lay(name,parts):
        c=F.coll(name)
        for n in dict.fromkeys(p[0] for p in parts):
            V,Q,C,E=[],[],[],[]
            for kind,v,f,col,org in parts:
                if kind==n: k=len(V); V+=v; C+=col or [NET]*len(v); E+=org; Q+=[tuple(k+q for q in p) for p in f]
            me=bpy.data.meshes.new(n); me.from_pydata(V,[],Q); ca=me.color_attributes.new("色","FLOAT_COLOR","POINT"); og=me.attributes.new("元","FLOAT_VECTOR","POINT")
            for i,(q,e) in enumerate(zip(C,E)): ca.data[i].color=(*(max(.003,h) for h in q),1); og.data[i].vector=e
            if n!="網": bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
            F.put("干し網｜"+n,me,paint(n),c,True)
    lay("PROP_干し網",veil()+frame())
    for s in range(1,5): lay(f"PROP_干し網の中_{s}",food(s))
