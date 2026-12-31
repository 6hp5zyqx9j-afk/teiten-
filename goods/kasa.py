"""雨の日に、外廊下へ広げて干した深緑の傘。201の扉の西、電気のメーターの下。骨が1本曲がったまま使っている。床に水の輪がにじむ
   雨の日だけ。1日ごとに向きの違う2通りが入れかわる。扉が開くと当たるので、開いている間は消える
   CAM05 の手前に大きく写り、昼も夜も傘と分かる。扉の前の梨くんの体の中心から41cm以上はなしてある（12-31 の試し撮り）"""
import math,random

RULES=[{"type":"prop","name":"PROP_干した傘_1","stages":["PROP_干した傘_1","PROP_干した傘_2"],"stage_days":1,"start":"2026-12-30","weather":["雨"],"door":True}]
TRY=[("2027-01-03","c5_empty_day",240,"雨"),("2027-01-04","c5_door-muf_day",240,"雨"),("2027-01-03","c5_empty_lit",410,"雨")]
FLOOR=0.0                                                                 # 外廊下の床の高さ
R,H,L=.400,.158,.670                                                      # 骨の先までの半径、張りの深さ、石突きから柄の先まで
HOOK=.028                                                                 # 柄の曲がりの半径
N=8; BAD=3                                                                # 骨の数と、曲がった骨の番号
PLACE={1:(1.627,-4.580,math.radians(-36)),2:(1.782,-4.605,math.radians(88))}  # 傘の真ん中の X、Y、石突きの向き

def lerp(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def noise(seed):
    r=random.Random(seed); K=[(r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1),r.uniform(0,6.28)) for _ in range(9)]
    return lambda x,y,z,k: sum(math.sin(k*(a*x+b*y+c*z)*(1+.35*i)+p) for i,(a,b,c,p) in enumerate(K))/9*1.6
def arc(s):
    """骨にそった割合 s（0〜1）での (半径, 石突きからの下がり)。先ほど急に下がる"""
    a=s*1.02; return R*math.sin(a)/math.sin(1.02),H*(1-math.cos(a))/(1-math.cos(1.02))
def rib(k,s):
    """k本目の骨の上の点。曲がった骨は、6割の所で折れて、先が内へ落ちる"""
    r,z=arc(s); g=2*math.pi*(k+.5)/N
    if k%N==BAD and s>.60: q=s-.60; r-=q*.190; z+=q*.235; g+=q*.22
    return r*math.cos(g),r*math.sin(g),-z

def build():
    import bpy,bmesh,fittings as F
    from mathutils import Vector,Matrix
    def bsdf(m): return next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED")
    def cloth():
        """濡れた傘の布。点の色に、細かい水の粒のでこぼこを重ねる。うすく光を通す"""
        m=F.mat("干した傘｜布",(.02,.03,.07),.34,0,dirt=0); T=m.node_tree; K=T.links.new; A=T.nodes.new; b=bsdf(m); out=next(x for x in T.nodes if x.type=="OUTPUT_MATERIAL")
        a=A("ShaderNodeAttribute"); a.attribute_name="色"; K(a.outputs["Color"],b.inputs["Base Color"])
        p=A("ShaderNodeAttribute"); p.attribute_name="元"; v=A("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=95; K(p.outputs["Vector"],v.inputs["Vector"])
        d=A("ShaderNodeMapRange"); d.inputs["From Min"].default_value=.34; d.inputs["From Max"].default_value=.10; K(v.outputs["Distance"],d.inputs["Value"])
        u=A("ShaderNodeBump"); u.inputs["Strength"].default_value=.55; u.inputs["Distance"].default_value=.0016; K(d.outputs[0],u.inputs["Height"]); K(u.outputs[0],b.inputs["Normal"])
        g=A("ShaderNodeMapRange"); g.inputs["To Min"].default_value=.46; g.inputs["To Max"].default_value=.10; K(d.outputs[0],g.inputs["Value"]); K(g.outputs[0],b.inputs["Roughness"])
        t=A("ShaderNodeBsdfTranslucent"); K(a.outputs["Color"],t.inputs[0]); x=A("ShaderNodeMixShader"); x.inputs[0].default_value=.22; K(b.outputs[0],x.inputs[1]); K(t.outputs[0],x.inputs[2]); K(x.outputs[0],out.inputs["Surface"]); return m
    def wet():
        """床にしみた水。ふちは不規則に消え、床の模様が透けて見える"""
        m=F.mat("干した傘｜水",(.012,.012,.012),.50,0,dirt=0); bsdf(m).inputs["Specular IOR Level"].default_value=.22; T=m.node_tree; K=T.links.new; A=T.nodes.new; b=bsdf(m); a=A("ShaderNodeAttribute"); a.attribute_name="色"; K(a.outputs["Color"],b.inputs["Alpha"]); return m
    fabric,water=cloth(),wet(); steel=F.mat("干した傘｜骨",(.50,.51,.52),.32,.9,.25); black=F.mat("干した傘｜柄",(.018,.016,.015),.30,0,.1); tip=F.mat("干した傘｜露先",(.52,.52,.50),.4,0,.2); rust=F.mat("干した傘｜さび",(.17,.070,.030),.75,.2,.3)
    # 寝かせる: となり合う2本の骨の先（k=N-1 と 0 の間が +X）と、柄の曲がりの先が床に着く
    flat=R*math.cos(math.pi/N); a0,b0=flat,-H; a1,b1=HOOK*2+.011,-L+HOOK
    ang=math.atan2(a1-a0,b0-b1); down=Vector((math.cos(ang),0,math.sin(ang)))          # 傘の中での「下」
    ax=Vector((0,0,1)); fwd=(ax-down*ax.dot(down)).normalized(); left=(-down).cross(fwd)
    B=Matrix((fwd,left,-down)); low=max(Vector((a0,0,b0)).dot(down),Vector((a1,0,b1)).dot(down))
    for k,(cx,cy,yaw) in PLACE.items():
        c=F.coll(f"PROP_干した傘_{k}"); mid=B@Vector((0,0,-L*.42)); Z=Matrix.Rotation(yaw,3,"Z")
        def at(p,lift=.0035): q=B@Vector(p); q=Z@Vector((q.x-mid.x,q.y-mid.y,0))+Vector((cx,cy,FLOOR+low+q.z+lift)); q.z=max(q.z,FLOOR+.0015); return q
        # 布。骨と骨の間は内へ引かれ、ふちは弓なりにへこむ。曲がった骨の両どなりはたるむ
        n1=noise(11); U,V=26,14; v=[]; col=[]; org=[]; f=[]
        for i in range(U+1):
            s=max(.012,i/U)
            for j in range(N*V):
                h=j//V; t=(j%V)/V; w=4*t*(1-t); e=s*(1-.075*w*s**3); p=rib(h,e); q=rib(h+1,e); x,y,z=lerp(p,q,t); slack=1 if BAD in(h,(h+1)%N) else 0
                ro=math.hypot(x,y); bul=w*(.030*math.sin(math.pi*min(1,s*.94))*(1 if not slack else .35)); z+=bul*.55; x*=1+bul*.35/max(ro,.05); y*=1+bul*.35/max(ro,.05)
                if slack: z+=.012*w*s*s*math.sin(9*t+7*s)-.020*w*s*s
                z+=.0022*n1(x,y,0,26)*s*w; v.append(at((x,y,z))); org.append((x,y,z))
                fade=.5+.5*n1(x,y,z,9); base=lerp((.010,.034,.022),(.020,.056,.036),fade*.6+.4*s); seam=1-step(0,.05,min(t,1-t)); base=lerp(base,(.005,.015,.010),seam*.6)
                band=step(.835,.842,s)*(1-step(.868,.875,s)); col.append(lerp(base,(.23,.23,.17),band*.85))
        M=N*V; f=[(i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j) for i in range(U) for j in range(M)]
        me=bpy.data.meshes.new("布"); me.from_pydata(v,[],f); q=me.color_attributes.new("色","FLOAT_COLOR","POINT"); o=me.attributes.new("元","FLOAT_VECTOR","POINT")
        for i in range(len(v)): q.data[i].color=(*col[i],1); o.data[i].vector=org[i]
        ob=F.put("干した傘｜布",me,fabric,c,True)
        # 骨、受け骨、露先
        slide=-.255                                                       # 下ろくろの高さ
        for h in range(N):
            P=[at(Vector(rib(h,s))*(1 if h!=BAD else 1-.018*s)-Vector((0,0,.004 if h!=BAD else .009))) for s in(x/26 for x in range(1,27))]; F.tube("干した傘｜親骨",P,.0016,steel,c,False)
            g=2*math.pi*(h+.5)/N; F.rod("干した傘｜受け骨",at((.012*math.cos(g),.012*math.sin(g),slide)),at(Vector(rib(h,.50))-Vector((0,0,.006))),.0015,steel,c,8)
            e=Vector(rib(h,1.0)); d=(e-Vector(rib(h,.96))).normalized(); F.rod("干した傘｜露先",at(e-d*.008),at(e+d*.010),.0030,tip,c,10)
            if h==BAD: F.rod("干した傘｜折れ目",at(Vector(rib(h,.575))-Vector((0,0,.004))),at(Vector(rib(h,.625))-Vector((0,0,.004))),.0030,rust,c,10)
        # 中棒、ろくろ、石突き、柄
        F.rod("干した傘｜中棒",at((0,0,-.002)),at((0,0,-L+.115)),.0050,steel,c,16); F.rod("干した傘｜下ろくろ",at((0,0,slide-.035)),at((0,0,slide+.012)),.0105,black,c,18)
        F.rod("干した傘｜石突き",at((0,0,-.006)),at((0,0,.050)),.0060,steel,c,16); F.rod("干した傘｜石突きの先",at((0,0,.048)),at((0,0,.066)),.0050,black,c,14); F.rod("干した傘｜菊座",at((0,0,-.003)),at((0,0,.004)),.0190,black,c,24)
        J=[(0,0,-L+z) for z in(.140,.110,.080,.055,HOOK+.004)]+[(HOOK-HOOK*math.cos(t),0,-L+HOOK-HOOK*math.sin(t)) for t in(math.pi*i/10 for i in range(1,11))]+[(HOOK*2,0,-L+HOOK+.022)]
        F.tube("干した傘｜柄",[at(p) for p in J],.0105,black,c)
        # 床の水
        n2=noise(40+k); C=Z@Vector(((B@Vector((flat,0,-H))).x-mid.x+.02,0,0))+Vector((cx,cy,0)); rr,ss=16,72; v=[]; al=[]
        for i in range(rr+1):
            t=i/rr
            for j in range(ss):
                g=2*math.pi*j/ss; lim=1+.30*n2(math.cos(g),math.sin(g),0,1.7)+.10*n2(math.cos(g),math.sin(g),2,5); p=Z@Vector((.17*t*lim*math.cos(g),.33*t*lim*math.sin(g),0)); v.append((C.x+p.x,C.y+p.y,FLOOR+.0012)); al.append(.44*(1-step(.70,1.0,t)))
        me=bpy.data.meshes.new("水"); me.from_pydata(v,[],[(i*ss+j,(i+1)*ss+j,(i+1)*ss+(j+1)%ss,i*ss+(j+1)%ss) for i in range(rr) for j in range(ss)]); q=me.color_attributes.new("色","FLOAT_COLOR","POINT")
        for i,x in enumerate(al): q.data[i].color=(x,x,x,1)
        F.put("干した傘｜水",me,water,c,True)
