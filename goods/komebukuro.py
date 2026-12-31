"""実家から届いた米の紙袋。台所の西の壁ぎわの床。茶色い30kgの紙袋で、一人暮らしの梨には大きすぎる。
   20日ごとに6段階で減る: 口をひもで結んだまま → 開けて口を外へ巻く → 米が減るたびに口を巻き下げ、袋が低く、くたっとなる → 底に少し。120日でひと回りし、また新しい袋が来る
   中には、すり切りに使う緑の計量カップが挿してある。刷ってあるのは帯と空の枠だけで、読める文字は無い。
   台所の壁ぎわは日かげで、床と同じ色に沈んだので、紙は明るめに塗ってある（12-31 の試し撮り）"""
import math,random

N=6
RULES=[{"type":"prop","name":"PROP_米の紙袋_1","stages":[f"PROP_米の紙袋_{k}" for k in range(1,N+1)],"stage_days":20,"start":"2026-12-28"}]
TRY=[("2027-01-05","c2_empty_day",240,""),("2027-01-25","c2_sink_day",240,""),("2027-03-12","c2_trash_day",240,"")]
CX,CY,FZ,YAW=1.754,-1.432,.0008,math.radians(6)                             # 底のまん中、床の高さ、手前へ少し振った向き。壁の手拭い（X1.861〜1.883、Y-1.63〜-1.43、Z0.37 から上）の手前に立つ
A,B=.166,.080                                                             # 袋の半分の幅と厚み
# 段階ごとの、米の高さ、口の高さ、巻いた太さ、米で張っている度合い
STAGE={1:(.525,.665,0,1),2:(.450,.560,.013,1),3:(.360,.455,.017,.95),4:(.260,.350,.020,.88),5:(.160,.245,.023,.78),6:(.070,.160,.026,.66)}
KRAFT=(.390,.245,.128); PALE=(.510,.350,.205); DARK=(.180,.106,.054); RICE=(.640,.610,.520); CUP=(.060,.250,.120); STRING=(.470,.430,.340)

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def noise(seed):
    r=random.Random(seed); K=[(r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1),r.uniform(0,6.28)) for _ in range(9)]
    return lambda x,y,z,k: sum(math.sin(k*(a*x+b*y+c*z)*(1+.35*i)+p) for i,(a,b,c,p) in enumerate(K))/9*1.6
def place(x,y,z):
    """袋の中の座標を部屋へ。+x が壁にそった幅、-y が部屋の側"""
    c,s=math.cos(YAW),math.sin(YAW); return (CX+y*c+x*s,CY-x*c+y*s,FZ+z)

M=132
def outline(a,b,e,j):
    """角の丸い、ふくらんだ長方形のひと回り。j は点の番号"""
    g=2*math.pi*j/M; c,s=math.cos(g),math.sin(g); return a*math.copysign(abs(c)**e,c),b*math.copysign(abs(s)**e,s)
def dims(k,z):
    """その高さでの、米の上の紙だけの度合い、底の丸み、半分の幅と厚み"""
    rice,top,roll,full=STAGE[k]; t=z/max(rice,.01); up=step(rice-.02,top if roll else rice+.075,z); base=step(-.004,.030,z)
    a=A*(1+.055*math.sin(math.pi*min(1,t*.9))*full-.03*up)*(.90+.10*base); b=B*(.80+.20*base)*(1+.16*math.sin(math.pi*min(1,t)))*(.80+.20*full)
    if not roll: return up,base,a*(1-up)+A*1.09*up,b*(1-up)+.0055*up                         # 結んだ袋は、上がひらたく閉じる
    return up,base,a,b*(1-.13*up*(1-.3*full))
def bag(k):
    rice,top,roll,full=STAGE[k]; n1,n2=noise(20+k),noise(40+k); v=[]; col=[]; uv=[]; rows=[]
    H=[0,.004,.012,.026]; z=.04
    end=top-2.7*roll
    while z<end-.004: H.append(z); z+=.0095
    H.append(end)
    for z in H: rows.append(("外",z,0))
    if roll:
        for i in range(0,12): g=math.pi*(.03+1.02*i/11); u=math.pi-g; q=1.35*roll; rows.append(("巻き",top-q*(1-math.copysign(abs(math.cos(u))**.6,math.cos(u))),.0035+.46*roll*(math.sin(u)+.9)))     # 巻いた口は、押されて平たい
        rows.append(("巻き",top-.0025,.002)); z=top-.009
        while z>rice-.02: rows.append(("中",z,-.0030)); z-=.011
    for part,z,off in rows:
        up,base,a,b=dims(k,z)
        e=.42+.16*step(0,.10,z)-.06*up
        for j in range(M):
            x,y=outline(a,b,e,j); d=math.hypot(x/a,y/b); nx,ny=x/a/a,y/b/b; q=math.hypot(nx,ny); nx/=q; ny/=q
            f=abs(n1(x,y,z,24)); g=abs(n2(x*1.3,y*1.3,z*.8,46)); loose=.35+.95*up+.5*(1-full)
            w=(.0075*(.45-f)-.0040*(.3-g))*loose*base*(1 if roll or up<.5 else .5)
            if part=="巻き": w=.0030*n2(x,y,z*.4,30)+.0022*n1(x,y,z,70)
            crease=-.010*math.exp(-(y/.016)**2)*step(.03,.2,z)*(1-.6*up) if part!="巻き" and roll else 0           # 横のまち（内へ折れる）
            wob=(.008*n1(x,y,0,13)+.010*x/A*(1 if k%2 else -1))*up if roll else 0                       # 口は水平でない
            r=off+w+crease; X,Y=x+nx*r,y+ny*r; v.append(place(X,Y,max(0,z+wob)))
            c=lerp(KRAFT,PALE,.40+.9*(.35-f)*loose); c=lerp(c,DARK,.55*step(.045,0,z+.012*n2(x,y,z,40))+.10*step(.2,.9,n1(x,y,z,12)))
            if part!="外": c=lerp(c,PALE,.55)
            col.append(c)
            s=z if part=="外" else 9
            uv.append((x,s,1 if y<0 and abs(x)<A*.93 and part=="外" else 0))
    n=len(rows); f=[(i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j) for i in range(n-1) for j in range(M)]+[tuple(range(M))[::-1]]
    if not roll: f.append(tuple((n-1)*M+j for j in range(M)))
    return v,f,col,uv
def grains(k):
    """米の面。すくった所がくぼみ、壁ぎわが高い"""
    rice,top,roll,full=STAGE[k]; w=noise(60+k); n=22; v=[]; c=[]; f=[]; r=random.Random(k); a,b=dims(k,rice)[2:]; a-=.0125; b-=.0085
    for i in range(n+1):
        for j in range(72):
            g=2*math.pi*j/72; t=i/n; x=a*t*math.copysign(abs(math.cos(g))**.55,math.cos(g)); y=b*t*math.copysign(abs(math.sin(g))**.55,math.sin(g))
            z=rice+.007*w(x,y,0,22)-.030*math.exp(-((x-.050)**2+(y-.004)**2)/.0032)+.010*t*t
            v.append(place(x,y,z+r.uniform(-.0006,.0006))); c.append(lerp(RICE,(.500,.465,.375),.5+.5*w(x,y,1,60)))
    f=[(i*72+j,i*72+(j+1)%72,(i+1)*72+(j+1)%72,(i+1)*72+j) for i in range(n) for j in range(72)]
    for q in range(420):                                                    # 面から起きた粒
        x,y=r.uniform(-a,a)*.80,r.uniform(-b,b)*.75; z=rice+.007*w(x,y,0,22)-.030*math.exp(-((x-.050)**2+(y-.004)**2)/.0032)+.010*((x/a)**2+(y/b)**2)+.0012; g=r.uniform(0,3.14); o=len(v); L,W=.0027,.0014
        for dx,dy,dz in((L,0,0),(0,W,0),(-L,0,0),(0,-W,0),(0,0,.0012),(0,0,-.0012)): v.append(place(x+dx*math.cos(g)-dy*math.sin(g),y+dx*math.sin(g)+dy*math.cos(g),z+dz)); c.append((.70,.68,.60))
        f+=[(o+i,o+(i+1)%4,o+4) for i in range(4)]+[(o+(i+1)%4,o+i,o+5) for i in range(4)]
    return v,f,c

def build():
    import bpy,bmesh,fittings as F
    from mathutils import Vector
    def attr(T,n): a=T.nodes.new("ShaderNodeAttribute"); a.attribute_name=n; return a
    def math_(T,op,a,b=None):
        m=T.nodes.new("ShaderNodeMath"); m.operation=op
        for i,x in enumerate((a,b)):
            if x is None: continue
            if isinstance(x,(int,float)): m.inputs[i].default_value=x
            else: T.links.new(x,m.inputs[i])
        return m.outputs[0]
    def paper():
        m=F.mat("米袋｜紙",KRAFT,.82,0,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED"); L=T.links.new; NW=T.nodes.new; col=attr(T,"色").outputs["Color"]
        g=NW("ShaderNodeSeparateXYZ"); L(attr(T,"元").outputs["Vector"],g.inputs[0]); x,z,on=g.outputs
        tc=NW("ShaderNodeTexCoord").outputs["Object"]; q=NW("ShaderNodeTexNoise"); q.inputs["Scale"].default_value=95; q.inputs["Detail"].default_value=5; L(tc,q.inputs["Vector"]); wear=math_(T,"GREATER_THAN",q.outputs[0],.40)
        def box(cx,cz,w,h): return math_(T,"MAXIMUM",math_(T,"SUBTRACT",math_(T,"ABSOLUTE",math_(T,"SUBTRACT",x,cx)),w),math_(T,"SUBTRACT",math_(T,"ABSOLUTE",math_(T,"SUBTRACT",z,cz)),h))
        def fill(s): return math_(T,"LESS_THAN",s,0)
        def line(s): return math_(T,"LESS_THAN",math_(T,"ABSOLUTE",s),.0013)
        green=[fill(box(0,.455,.128,.016)),fill(box(0,.428,.128,.004)),line(box(0,.115,.112,.050)),line(box(0,.115,.112,.017)),line(box(-.072,.115,.040,.050)),fill(box(0,.050,.128,.004))]
        s=green[0]
        for h in green[1:]: s=math_(T,"MAXIMUM",s,h)
        d=math_(T,"SQRT",math_(T,"ADD",math_(T,"POWER",x,2),math_(T,"POWER",math_(T,"SUBTRACT",z,.295),2))); red=math_(T,"LESS_THAN",math_(T,"ABSOLUTE",math_(T,"SUBTRACT",d,.062)),.009)
        for mask,c in((s,(.030,.120,.060)),(red,(.330,.040,.026))):
            k=NW("ShaderNodeMix"); k.data_type="RGBA"; L(math_(T,"MULTIPLY",math_(T,"MULTIPLY",math_(T,"MULTIPLY",mask,on),wear),.86),k.inputs[0]); L(col,k.inputs[6]); k.inputs[7].default_value=(*c,1); col=k.outputs[2]
        L(col,b.inputs["Base Color"])
        w=NW("ShaderNodeTexVoronoi"); w.feature="DISTANCE_TO_EDGE"; w.inputs["Scale"].default_value=11; e=NW("ShaderNodeTexNoise"); e.inputs["Scale"].default_value=9; L(tc,e.inputs["Vector"]); ad=NW("ShaderNodeVectorMath"); L(tc,ad.inputs[0]); sc=NW("ShaderNodeVectorMath"); sc.operation="SCALE"; sc.inputs[3].default_value=.17; L(e.outputs[1],sc.inputs[0]); L(sc.outputs[0],ad.inputs[1]); L(ad.outputs[0],w.inputs["Vector"])
        r=NW("ShaderNodeMapRange"); r.inputs["From Max"].default_value=.42; L(w.outputs[0],r.inputs["Value"]); u=NW("ShaderNodeBump"); u.inputs["Strength"].default_value=.55; u.inputs["Distance"].default_value=.0055; L(r.outputs[0],u.inputs["Height"]); L(u.outputs[0],b.inputs["Normal"]); return m
    def rice():
        m=F.mat("米袋｜米",RICE,.55,0,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED"); L=T.links.new; NW=T.nodes.new
        w=NW("ShaderNodeTexVoronoi"); w.inputs["Scale"].default_value=260; L(NW("ShaderNodeTexCoord").outputs["Object"],w.inputs["Vector"]); u=NW("ShaderNodeBump"); u.invert=True; u.inputs["Strength"].default_value=.8; u.inputs["Distance"].default_value=.0016; L(w.outputs[0],u.inputs["Height"]); L(u.outputs[0],b.inputs["Normal"])
        r=NW("ShaderNodeMapRange"); r.inputs["From Max"].default_value=.75; r.inputs["To Min"].default_value=1.08; r.inputs["To Max"].default_value=.55; L(w.outputs[0],r.inputs["Value"]); k=NW("ShaderNodeMix"); k.data_type="RGBA"; k.blend_type="MULTIPLY"; k.inputs[0].default_value=1; L(attr(T,"色").outputs["Color"],k.inputs[6]); L(r.outputs[0],k.inputs[7]); L(k.outputs[2],b.inputs["Base Color"]); return m
    def lay(n,part,m,c):
        v,f,q=part[:3]; me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); at=me.color_attributes.new("色","FLOAT_COLOR","POINT")
        for i,k in enumerate(q): at.data[i].color=(*(max(.003,h) for h in k),1)
        if len(part)>3:
            g=me.attributes.new("元","FLOAT_VECTOR","POINT")
            for i,k in enumerate(part[3]): g.data[i].vector=k
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); F.put("米袋｜"+n,me,m,c,True)
    P,R=paper(),rice(); string=F.mat("米袋｜紙ひも",STRING,.85,0,.2); cup=F.mat("米袋｜計量カップ",CUP,.38,0,.1)
    for k in STAGE:
        c=F.coll(f"PROP_米の紙袋_{k}"); lay("袋",bag(k),P,c); lv,top,roll,_=STAGE[k]
        if not roll:                                                          # 口のひも。前で蝶結び
            z=.618; F.tube("米袋｜ひも",[place(*p) for p in((-A*1.10-.004,0,z),(-.12,-.012,z-.002),(0,-.013,z+.001),(.12,-.012,z),(A*1.10+.004,0,z+.002),(.12,.012,z),(0,.013,z),(-.12,.012,z))],.0024,string,c,cyc=True)
            for s in(1,-1): F.tube("米袋｜結び",[place(*p) for p in((0,-.016,z),(.026*s,-.024,z+.016),(.056*s,-.022,z+.006),(.040*s,-.026,z-.014),(0,-.017,z))],.0022,string,c); F.tube("米袋｜ひもの先",[place(*p) for p in((0,-.016,z),(.014*s,-.040,z-.030),(.024*s,-.066,z-.062),(.020*s,-.088,z-.105))],.0022,string,c)
            continue
        lay("米",grains(k),R,c); a=place(.050,.004,lv-.045); F.lathe("米袋｜計量カップ",[(0,0),(.029,0),(.0305,.002),(.034,.082),(.0362,.083),(.0362,.086),(.0325,.086),(.0288,.004),(0,.004)],a,cup,Vector((-.12,-.22,1)),c,40)
