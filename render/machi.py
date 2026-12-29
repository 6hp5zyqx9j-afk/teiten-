"""アパートの敷地の外を、街（town/）からそのまま建てる。モデルに SITE_根岸 があるときだけ。
   敷地の中（棟、階段、前庭、裏庭、塀）はモデル、敷地の外（道、線路、崖、家、電柱、空き地）は街。見え方が変わる季節や時刻の物は、ここには入れない"""
import bpy,math,os,sys,time
from mathutils import Matrix,Vector
import basho
X0,Y0,X,Y,A,Z=.99,-.90,716.72,-72.42,3.0692,17.303                          # 正式な原点（APAATO.md）
def frame():
    """街の座標から、モデルの座標へ"""
    return Matrix.Translation((X0,Y0,-Z))@Matrix.Rotation(math.pi-A,4,"Z")@Matrix.Translation((-X,-Y,0))
RAIL=((1.8,6.55,-2.83),(1.8,15.88,-3.316),math.atan2(19.28-11.92,31))        # 列車: 今の線路の上の点、新しい線路の上の点、線路の向き
def train():
    D=bpy.data; a,b,t=RAIL; m=Matrix.Translation(b)@Matrix.Rotation(t,4,"Z")@Matrix.Translation([-v for v in a]); done=set()
    for n in("通過する電車","通過する電車・光"):
        for o in D.collections[n].all_objects if n in D.collections else []:
            if o.parent is None and o not in done: done.add(o); o.matrix_basis=m@o.matrix_basis      # 隠れている間は matrix_world が古い
    return len(done)
LIT={"窓":.7,"すりガラス":.55,"カーテン_白":.5,"カーテン_茶":.3,"カーテン_緑":.28};      # 夜の窓の明るさ
NODES=[]; NIGHT=[]
def lamps(P,big):
    """近くの街灯に本物の明かり。遠くは、光る頭だけ"""
    D=bpy.data; c=D.collections.new("街の夜"); bpy.context.scene.collection.children.link(c)
    for k,(p,b) in enumerate(sorted(zip(P,big),key=lambda t:t[0].length)[:14]):
        if p.length>90: break
        l=D.lights.new("街灯の明かり","SPOT"); l.energy=900 if b else 260; l.color=(1,.80,.52) if b else (.86,.95,1); l.spot_size=2.5; l.spot_blend=.8; l.shadow_soft_size=.12; o=D.objects.new(l.name,l); o.location=p; c.objects.link(o); NIGHT.append(o)
    l=D.lights.new("夜空の照り返し","SUN"); l.energy=.13; l.angle=.9; l.color=(.66,.78,1); o=D.objects.new(l.name,l); o.rotation_euler=(.45,.35,0); c.objects.link(o); NIGHT.append(o)      # 月と街の空のかすかな明るさ。街灯の届かない線路ぎわと道が、まっ黒にならない
def glow(m,k,cell=None):
    """材質を夜に光らせる。cell があれば、その大きさの升ごとに、ついている窓といない窓に分ける"""
    t=m.node_tree; b=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED"); v=t.nodes.new("ShaderNodeValue"); v.outputs[0].default_value=0; N=lambda op,x,y: (lambda n:(setattr(n,"operation",op),[t.links.new(q,n.inputs[i]) if hasattr(q,"links") else setattr(n.inputs[i],"default_value",q) for i,q in enumerate((x,y))],n.outputs[0])[2])(t.nodes.new("ShaderNodeMath"))
    if cell is None: b.inputs["Emission Color"].default_value=(1,.90,.72,1); t.links.new(N("MULTIPLY",v.outputs[0],k),b.inputs["Emission Strength"]); NODES.append((v,None)); return
    g=t.nodes.new("ShaderNodeNewGeometry"); s=t.nodes.new("ShaderNodeVectorMath"); s.operation="SNAP"; s.inputs[1].default_value=(cell,cell,cell); t.links.new(g.outputs["Position"],s.inputs[0]); w=t.nodes.new("ShaderNodeTexWhiteNoise"); t.links.new(s.outputs[0],w.inputs["Vector"])
    r=t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation="CONSTANT"; e=r.color_ramp.elements; e[0].color=(1,.62,.28,1); e[1].position=.45; e[1].color=(1,.76,.46,1); x=e.new(.72); x.color=(.82,.92,1,1); y=e.new(.93); y.color=(.45,.6,1,1)
    a=t.nodes.new("ShaderNodeSeparateColor"); t.links.new(w.outputs["Color"],a.inputs[0]); t.links.new(a.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs["Emission Color"]); t.links.new(N("MULTIPLY",N("LESS_THAN",w.outputs["Value"],v.outputs[0]),k),b.inputs["Emission Strength"]); NODES.append((v,1))
def night(on,minute=None):
    """on: 夜かどうか。灯っている窓の割合は時刻で変わる（夕方に多く、夜ふけに減り、明け方にまた少し）"""
    if not basho.new() or not NODES: return
    t=1290 if minute is None else minute; K=((0,.10),(120,.05),(270,.04),(330,.14),(400,.34),(480,.2),(1000,.3),(1110,.58),(1260,.62),(1350,.44),(1440,.10)); part=next(a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0]) for a,b in zip(K,K[1:]) if t<=b[0])
    for v,w in NODES: v.outputs[0].default_value=(part if w else 1) if on else 0
    for o in NIGHT: o.hide_render=o.hide_viewport=not on
    m=bpy.data.materials.get("街｜店の灯")                                       # 町の小さな店は、朝9時から夜8時まで。コンビニは夜通し
    if m: next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs["Emission Strength"].default_value=5 if (not on if minute is None else 540<=minute<1200) else 0
BOX=(-5.92,7.90,-7.15,5.35)                                                  # モデルが受け持つ四角（x0,x1,y0,y1）。その外はぜんぶ街
def rest(l,m,c):
    """街の敷地は四角ではない。モデルの四角からはみ出した所を、うちの裏の草の土手と、両わきの土で埋める"""
    import city,kit,doboku,random,build as B
    w=m.inverted(); M=kit.Mesh(); M.L=3; x0,x1,y0,y1=BOX; e=.03; R=random.Random("敷地の外"); Q=[m@Vector((*p[:2],city.ground(*p[:2]))) for p in l["p"]]; n=0
    def cut(k,v,far):
        """敷地のふちと、直線（k=0: x=v、k=1: y=v）が交わる所のうち、far の側のもの"""
        H=[a.lerp(b,(v-a[k])/(b[k]-a[k])) for a,b in zip(Q,Q[1:]+Q[:1]) if (a[k]-v)*(b[k]-v)<=0 and abs(a[k]-b[k])>1e-6]; return (max if far else min)(H,key=lambda p:p[1-k]) if H else None
    def strip(k,far,edge,V,mat,rows):
        nonlocal n; G=[]
        for v in V:
            f=cut(k,v,far); s=1 if far else -1
            if f is None: continue
            a=edge-s*e; b=max(a*s,f[1-k]*s)*s; z=f[2] if b==f[1-k] else -3.02
            G.append([w@Vector((v,q,h) if k==0 else (q,v,h)) for q,h in((a+(b-a)*i/rows,-3.02+(z+3.02)*(i/rows)**1.3+(R.uniform(-.02,.02) if 0<i<rows else 0)) for i in range(rows+1))]+[w@Vector((v,b+s*.2,z-.03) if k==0 else (b+s*.2,v,z-.03))])      # 最後は、となりの地面の下へ少しもぐらせる
        for a,b in zip(G,G[1:]):
            for i in range(rows+1):
                f=[a[i],b[i],b[i+1],a[i+1]]; nz=(f[1]-f[0]).cross(f[3]-f[0]).z; f=f if nz>0 else f[::-1]
                if (f[2]-f[0]).cross(f[3]-f[1]).length>1e-5: M.quad(mat,[tuple(p) for p in f]); n+=1
        return G
    xs=sorted({x0-e,x0,x1,x1+e,*(x0+.45*i for i in range(int((x1-x0)/.45)+1)),*(p.x for p in Q if x0<p.x<x1)}); S=strip(0,True,y1,xs,"草地",7)
    strip(0,False,y0,xs,"土",1); lo,hi=min(p.y for p in Q),max(p.y for p in Q); ys=lambda far:sorted({y0,y1,*(lo+.001+(hi-lo-.002)*i/30 for i in range(31)),*(p.y for p in Q if lo<p.y<hi)})
    H=strip(1,True,x1,ys(1),"土",1); H+=strip(1,False,x0,[y for y in ys(0) if y<=max(y1+.1,*(p.y for p in Q if p.x<x0))],"土",1)
    K=[h[0] for h in H if (m@h[0]).y>y1-.1]; X=lambda k:[p for p in K if ((m@p).x>0)==k]
    for g in(X(1),X(0),S[0][:-1],S[-1][:-1]):          # 土手と両わきの土は高さがちがう。合わせ目から空がのぞかないよう、下へ垂らす
        for p,q in zip(g,g[1:]): M.quad("土",[tuple(p),tuple(q),tuple(q-Vector((0,0,1.2))),tuple(p-Vector((0,0,1.2)))]); n+=1
    for g in S:
        for p in g[1:-2]:
            for _ in range(3): q=p+Vector((R.uniform(-.25,.25),R.uniform(-.25,.25),0)); R.random()<.8 and doboku.grass_(M,q.x,q.y,q.z-.03,R)
    if n: o=bpy.data.objects.new("街｜敷地の裏の土手",B.solid(M,"街｜敷地の裏の土手")); c.objects.link(o)
FINE,MID,TREE,WEED=60,190,140,34                                             # 写真に写る細かさ（m）: 塀や窓わくまで作る家、窓だけの家、本物の枝の木、草
def light(B):
    """写真のために軽くする。窓と玄関から見える近くだけ細かく作り、木の形は6つを使い回す。街のコードと散歩アプリの細かさは変えない。返り値は元にもどす関数"""
    import share,kusa,ki,kit,doboku,city,random
    old=(share.put,kit.lot); far=lambda x,y:math.dist((x,y),(X,Y)); R=random.Random("遠くの木")
    def put(P,name,make,x,y,z=0,a=0,size=1):
        q=P.p(x,y,z); d=far(*q[:2])
        if name.startswith("木") and "_" in name:
            h,k=map(int,name[1:].split("_"))
            if d>TREE: doboku.far_tree(P.M,*q,h*size,R); return
            H=min((4,7,10),key=lambda v:abs(v-h)); K=k%2; return old[0](P,f"木{H}_{K}",lambda Q:ki.grow(Q,H,K,city.R("樹",H,K)),x,y,z,a,size*h/H)
        if d<WEED or name.rstrip("0123456789") not in kusa.KIND: return old[0](P,name,make,x,y,z,a,size)
    def lot(M,l,L,ps=()):
        q=l.get("r") or l["p"][0]; keep=M.L; M.L=L=min(L,3 if far(*q[:2])<FINE else 2 if far(*q[:2])<MID else 1)
        try: old[1](M,l,L,ps)
        finally: M.L=keep
    share.put=put; kit.lot=lot
    def back(): share.put,kit.lot=old
    return back
def world(o): return o.matrix_basis.copy() if o.parent is None else world(o.parent)@o.matrix_parent_inverse@o.matrix_basis      # 隠れている物でも使える、本当の位置
SHIFT=-1.55                                                                # 今の道の真ん中（Y=-7.45）から、新しい道の真ん中（Y=-9.0）まで
HANG={"PROP_柵の手袋":("杭",3.12,8.27,-1.57),"PROP_靴下_柵":("針金",5.90,8.27,-1.67),"PROP_迷い猫の貼り紙":("柱",-9.80,-8.505,-3.02)}      # 何に掛かっているか、今の土地でのその物の真ん中と上（柱は足もと）
def hang(kind,x,y,z,c):
    """掛ける相手を、新しい土地の同じ種類の物から選び、そこへの動かし方を返す。相手が無ければ None"""
    import city
    m=frame(); t=0
    if kind=="柱":
        k=city.key(X,Y); Q=[m@Vector((*p[:2],city.ground(*p[:2]))) for a in(-1,0,1) for b in(-1,0,1) for p,_,_ in city.items(k[0]+a,k[1]+b,"電柱")]; g=min(Q,key=lambda q:math.dist(q[:2],(x,y)),default=None)
        if g is None or math.dist(g[:2],(x,y))>6: return None
        to=(g.x+.015*(1 if kind=="柱" else 0),g.y,g.z)
    else:                                                                    # 線路の手前の柵。杭の頭と、いちばん上の針金
        V={"枕木":[],"鉄":[]}; r=city.rail(); w=m.inverted(); side=1 if r.near(X,Y)[2]>0 else -1
        for o in c.objects:
            if o.type!="MESH" or not o.name.startswith("街_"): continue
            M=[(q.name.split("｜")[-1] if q else "") for q in o.data.materials]
            for p in o.data.polygons:
                n=M[p.material_index]
                if n in V:
                    for i in p.vertices:
                        q=o.matrix_basis@o.data.vertices[i].co
                        if abs(q.x-x)<5 and 6<q.y<16 and q.z>-2.8:
                            u=w@q
                            if 4.2<r.near(u.x,u.y)[2]*side<4.8: V[n].append(q)
        P=[]
        for q in V["枕木"]:
            g=next((g for g in P if math.dist(g[0][:2],q[:2])<.4),None); g.append(q) if g else P.append([q])
        P=sorted((sum(q.x for q in g)/len(g),sum(q.y for q in g)/len(g),max(q.z for q in g)) for g in P)
        if len(P)<2: return None
        i=max([0]+[i for i,g in enumerate(P[:-1]) if g[0]<x]); a,b=P[i],P[i+1]; t=math.atan2(b[1]-a[1],b[0]-a[0])
        if kind=="杭": to=min(a,b,key=lambda g:abs(g[0]-x))
        else:
            f=(x-a[0])/(b[0]-a[0]); h=[max((q.z for q in V["鉄"] if abs(q.x-g[0])<.3),default=None) for g in(a,b)]
            if None in h: return None
            to=(x,a[1]+(b[1]-a[1])*f,h[0]+(h[1]-h[0])*f)
    return Matrix.Translation(to)@Matrix.Rotation(t,4,"Z")@Matrix.Translation((-x,-y,-z))
def outdoor(c):
    """今の土地に合わせて作られた、外の時限小物（道の補修跡、チョークの絵、通る人など）を、新しい道の上へ移す。出る日や形は変えない。平たい物は路面に沿わせる"""
    from mathutils.bvhtree import BVHTree
    D=bpy.data; T=[(o.matrix_basis.inverted(),BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])) for o in c.objects if o.type=="MESH" and o.name.startswith(("街_","街｜")) and min((o.matrix_basis@v.co).length for v in list(o.data.vertices)[::7])<60]
    def ground(x,y):
        if BOX[0]<x<BOX[1] and BOX[2]<y<BOX[3]: return -3.0
        H=[-1.9-h[3] for m,t in T for h in [t.ray_cast(m@Vector((x,y,-1.9)),Vector((0,0,-1)))] if h[0]]; return max(H) if H else None
    done=[]; left=[]
    for k in [k for k in D.collections if k.name.startswith("PROP_")]:
        O=[o for o in k.all_objects if o.type in("MESH","CURVE","FONT") and (o.type!="MESH" or len(o.data.vertices))]
        if not O: continue
        W={o:[world(o)@Vector(v) for v in o.bound_box] for o in O}; P=[p for v in W.values() for p in v]; lo,hi=[[f(p[i] for p in P) for i in range(3)] for f in(min,max)]; cy=(lo[1]+hi[1])/2
        h=next((v for n,v in HANG.items() if k.name.startswith(n)),None); M=hang(*h,c) if h else None
        if M:
            for o in k.all_objects:
                if o.parent is None: o.matrix_basis=M@o.matrix_basis
            q=M@Vector(((lo[0]+hi[0])/2,cy,(lo[2]+hi[2])/2)); done.append((k.name,h[0],"→",[round(v,2) for v in q])); continue
        if cy>-5.6 or lo[2]>-2.4: (hi[1]>4.6 or lo[1]<-6.5 or lo[2]<-2.4) and left.append((k.name,[round(v,2) for v in lo+hi])); continue
        m=Matrix.Translation((0,SHIFT,0)); cx=(lo[0]+hi[0])/2; g=ground(cx,cy+SHIFT)
        if g is None: left.append((k.name,"地面なし")); continue
        if hi[2]-lo[2]>=.08:                                                 # 立っている物: 足の裏がぜんぶ同じ高さの面に乗る所まで、道のはばの向きへ少しずらし、いちばん高い足もとに合わせる
            F=[q for o in O if o.type=="MESH" for w in(world(o),) for v in o.data.vertices for q in(w@v.co,) if q.z<lo[2]+.03][:400]; best=None
            for i in sorted(range(-30,31),key=abs):
                e=[ground(q.x,q.y+SHIFT+i*.02) for q in F]
                if not e or None in e: continue
                n=(max(e)-min(e)>.004,abs(i),max(e)-min(e)); best=min(best,(n,i*.02,max(e))) if best else (n,i*.02,max(e))
                if not n[0]: break
            if best: m=Matrix.Translation((0,SHIFT+best[1],0)); g=max(h+lo[2]-q.z for q in F for h in(ground(q.x,q.y+SHIFT+best[1]),)); cy+=best[1]
        for o in k.all_objects:
            if o.parent is None or o.parent.name not in k.all_objects: M=m@Matrix.Translation((0,0,g-lo[2]+.001)); o.matrix_basis=(M@o.matrix_basis) if o.parent is None else o.matrix_parent_inverse.inverted()@world(o.parent).inverted()@M@world(o)
        if hi[2]-lo[2]<.08:                                                  # 路面の傾きに、点ごとに合わせる
            for o in O:
                if o.type!="MESH": continue
                if o.data.users>1: o.data=o.data.copy()
                w=world(o); q=w.inverted()
                for v in o.data.vertices:
                    p=w@v.co; h=ground(p.x,p.y)
                    if h is not None: p.z+=h-g; v.co=q@p
                o.data.update()
        done.append((k.name,[round(cx,1),round(cy,1)],"→",round(cy+SHIFT,1),"地面",round(g,3)))
    print("done 外の小物:",len(done),done,"そのまま:",left,flush=True)
DRY={"川","池","青緑","硝子","灯","店の灯","店の灯_夜通し","街灯","灯具"}; SKY=[""]          # 濡れも積もりもさせない材質
def bare():
    """今の土地のために作られた、外の水たまりや雪（WEATHER_ のうち、敷地の外か地面の物）を隠す。窓のしずく、ベランダ、外廊下の濡れと雪は残す"""
    n=0
    for c in bpy.data.collections:
        if not c.name.startswith("WEATHER_"): continue
        for o in c.all_objects:
            if o.type not in("MESH","CURVE"): continue
            P=[world(o)@Vector(v) for v in o.bound_box]; lo,hi=[[f(p[i] for p in P) for i in range(3)] for f in(min,max)]; x,y=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2; inside=BOX[0]<=lo[0] and hi[0]<=BOX[1] and BOX[2]<=lo[1] and hi[1]<=BOX[3]
            if hi[2]<-1 and not inside: o.hide_render=o.hide_viewport=True; n+=1
    return n
def sky(show):
    """雨と台風の日は街を濡らし、雪の日はうっすら積もらせる。上を向いた面だけ。晴れの日は材質を元の形に戻すので、重くならない"""
    if not basho.new() or not NODES: return
    k=next((n[8:] for n in show if n.startswith("WEATHER_") and n[8:] in("雨","台風","雪")),""); k="雨" if k=="台風" else k
    if k==SKY[0]: return
    import hosou
    road=set(hosou.PAVE)|set(hosou.PAINT)
    for m in bpy.data.materials:
        n=m.name.split("｜")[-1]
        if not m.name.startswith("街｜") or n in DRY: continue
        t=m.node_tree; b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None)
        if b is None: continue
        C,R=b.inputs["Base Color"],b.inputs["Roughness"]
        for x in [x for x in t.nodes if x.label=="天気"]:                    # 前の天気を外して、元のつなぎに戻す
            if x.name.startswith("元"): (t.links.new(x.inputs[0].links[0].from_socket,C if "色" in x.name else R) if x.inputs[0].is_linked else None)
        for x in [x for x in t.nodes if x.label=="天気"]: t.nodes.remove(x)
        if not k: continue
        def N(kind,**a):
            x=t.nodes.new(kind); x.label="天気"
            for i,v in a.items(): setattr(x,i,v)
            return x
        def src(i,name):
            x=N("NodeReroute"); x.name="元の"+name
            if i.is_linked: t.links.new(i.links[0].from_socket,x.inputs[0]); return x.outputs[0]
            return i.default_value[:] if name=="色" else i.default_value
        def put(o,i): t.links.new(o,i) if hasattr(o,"links") else setattr(i,"default_value",o)
        def ramp(o,a,e,c0=0,c1=1): r=N("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP"); [setattr(r.inputs[i],"default_value",w) for i,w in((1,a),(2,e),(3,c0),(4,c1))]; t.links.new(o,r.inputs[0]); return r.outputs[0]
        def mul(a,c): x=N("ShaderNodeMath",operation="MULTIPLY"); put(a,x.inputs[0]); put(c,x.inputs[1]); return x.outputs[0]
        def mix(f,a,c,color): x=N("ShaderNodeMix",data_type="RGBA" if color else "FLOAT"); i=[q for q in x.inputs if q.enabled]; put(f,i[0]); put(a,i[1]); put(c,i[2]); return next(q for q in x.outputs if q.enabled)
        g=N("ShaderNodeNewGeometry"); z=N("ShaderNodeSeparateXYZ"); t.links.new(g.outputs["Normal"],z.inputs[0]); q=N("ShaderNodeTexNoise"); q.inputs["Scale"].default_value=.9 if k=="雨" else 3.4 if n in road else 1.7; q.inputs["Detail"].default_value=5; t.links.new(g.outputs["Position"],q.inputs["Vector"]); c0,r0=src(C,"色"),src(R,"つや")
        if k=="雨":                                                          # 濡れると暗くなり、平らな所には薄い水がたまって空を映す
            wet=ramp(z.outputs[2],-.2,.6,.35,1); c=mix(mul(wet,.46),c0,(0,0,0,1),True); flat=ramp(z.outputs[2],.90,.985); pool=mul(flat,ramp(q.outputs[0],.50,.60)); r=mix(pool,mix(wet,r0,.42 if n in road else .52,False),.09,False)
        else:                                                                # 1cm ほどの雪。車道は溶けて黒く濡れ、屋根と土には残る
            a,e=(.52,.74) if n in road else (.24,.44); f=mul(ramp(z.outputs[2],.42,.72),ramp(q.outputs[0],a,e)); wet=ramp(z.outputs[2],.3,.9,0,.42 if n in road else .2); c=mix(f,mix(wet,c0,(0,0,0,1),True),(.76,.79,.84,1),True); r=mix(f,r0,.8,False)
        t.links.new(c,C); t.links.new(r,R)
    SKY[0]=k
def build(reach=3):
    """reach: 屋根だけのますの広さ（1ます250m）"""
    if not basho.new(): return
    t0=time.time(); D=bpy.data; sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"town"))
    import city,build as B,michi; P=getattr(michi,"LAMPS",[]); P.clear()
    old=D.collections.get("TOWN")
    if old: old.name="モデルのTOWN"
    T=city.T; c0=D.collections.new("TOWN"); bpy.context.scene.collection.children.link(c0); k=city.key(X,Y); L=min((l for l in city.chizu()["敷地"] if l.get("name")=="梨くんのアパート"),key=lambda l:abs(l["r"][0]-X)); n=0; tile=B.tile
    B.tile=lambda x,y,l,omit=():tile(x,y,l,(L["s"],)); back=light(B)
    def level(q):
        """そのますの、いちばん近い所までの距離で決める"""
        dx,dy=max(q[0]*T-X,0,X-(q[0]+1)*T),max(q[1]*T-Y,0,Y-(q[1]+1)*T); d=math.hypot(dx,dy); return 3 if d<FINE else 2 if d<MID else 1
    for q in sorted((a,b) for a in range(k[0]-reach,k[0]+reach+1) for b in range(k[1]-reach,k[1]+reach+1) if -8<=a<8 and -8<=b<8): me=B.solid(B.tile(*q,level(q)),f"街_{q[0]}_{q[1]}"); c0.objects.link(D.objects.new(me.name,me)); n+=sum(p.loop_total-2 for p in me.polygons)
    B.tile=tile; back(); c=D.collections["TOWN"]; m=frame(); rest(L,m,c)
    for o in c.objects: o.matrix_basis=m@o.matrix_basis
    c.name="街"; lamps([m@Vector(q[:3]) for q in P],[q[3] for q in P]); w=train() if RAIL else 0; outdoor(c); h=bare()
    for q,k in LIT.items(): (x:=D.materials.get("街｜"+q)) and glow(x,k,3.1)
    for q,k in(("街灯",14),("灯具",5)): (x:=D.materials.get("街｜"+q)) and glow(x,k)
    for x in D.materials:                                                    # 街の窓や灯は数が多い。光を探す相手から外し、見えたときと、当たったときだけ光らせる。部屋の灯の分を取らない
        if x.name.startswith("街｜"): x.cycles.emission_sampling="NONE"
    night(False); bpy.context.view_layer.update(); print("done 街:",n,"三角形",len(c.objects),"個 列車",w,"今の土地の雨と雪を隠した",h,round(time.time()-t0,1),"秒",flush=True)
