"""モデルの作り物っぽいところを、撮影のときに仕上げる: 家族写真、鉢植え、梨の肌。モデル側で作り直されていたら、その物には何もしない"""
import bpy,math,random,os
from mathutils import Vector,Matrix,Euler
D=bpy.data; HERE=os.path.dirname(os.path.abspath(__file__))
def box(o): p=[o.matrix_world@Vector(b) for b in o.bound_box]; return Vector([min(q[i] for q in p) for i in range(3)]),Vector([max(q[i] for q in p) for i in range(3)])
def mat(n,color,rough=.6):
    m=D.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough; return m,m.node_tree,b
def photo():
    c=D.collections.get("家族写真"); draw=[o for o in c.all_objects if o.name.startswith(("写真の梨","梨の上部","写った軸","点"))] if c else []
    paper=next((o for o in c.all_objects if o.name.startswith("印画紙")),None) if c else None
    if len(draw)<6 or not paper: return False
    lo,hi=box(paper); x=hi.x+.0006
    me=D.meshes.new("家族の写真"); me.from_pydata([(x,lo.y,lo.z),(x,hi.y,lo.z),(x,hi.y,hi.z),(x,lo.y,hi.z)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],"uv",u) for i,u in enumerate(((0,0),(1,0),(1,1),(0,1)))]
    m,T,b=mat("家族の写真",(1,1,1),.38); t=T.nodes.new("ShaderNodeTexImage"); t.image=D.images.load(os.path.join(HERE,"assets","family.jpg")); T.links.new(t.outputs["Color"],b.inputs["Base Color"]); me.materials.append(m)
    o=D.objects.new("家族の写真",me); c.objects.link(o)
    for p in draw: D.objects.remove(p,do_unlink=True)
    return True
def leafmesh(L,W,droop,curl,R):
    """中央の葉脈で少し折れ、先へ向かって垂れる 1 枚の葉。根元が原点で +X へ伸びる"""
    N,M=14,6; v=[]; f=[]; rib=[]
    ph=R.uniform(0,6)
    for i in range(N+1):
        t=i/N; w=W/2*(math.sin(math.pi*t**.72)**.85)*(1-.12*t); x=L*(t-.12*droop*t*t); z=L*(.20*t-droop*t*t)
        for j in range(-M//2,M//2+1):
            s=j/(M/2); wave=.004*math.sin(9*t+ph+s*2)*abs(s); v.append((x,w*s,z+abs(s)*w*.42*(1-curl*t)+wave-curl*w*s*s*.5)); rib.append(abs(s))
    for i in range(N):
        for j in range(M): a=i*(M+1)+j; f.append((a,a+1,a+M+2,a+M+1))
    me=D.meshes.new("葉身"); me.from_pydata(v,[],f); [setattr(p,"use_smooth",True) for p in me.polygons]
    at=me.attributes.new("rib","FLOAT","POINT"); at.data.foreach_set("value",rib); return me
def leafmat(n,dark,light,trans):
    m,T,b=mat(n,dark,.42); N,K=T.nodes.new,T.links.new; no=N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=38; no.inputs["Detail"].default_value=4; oi=N("ShaderNodeObjectInfo"); mx=N("ShaderNodeMix"); mx.data_type="RGBA"; ad=N("ShaderNodeMath"); ad.operation="MULTIPLY_ADD"
    K(oi.outputs["Random"],ad.inputs[0]); ad.inputs[1].default_value=.7; K(no.outputs[0],ad.inputs[2]); mr=N("ShaderNodeMapRange"); K(ad.outputs[0],mr.inputs["Value"]); mr.inputs["From Min"].default_value=.45; mr.inputs["From Max"].default_value=1.15
    K(mr.outputs["Result"],mx.inputs["Factor"]); c=[i for i in mx.inputs if i.type=="RGBA"]; c[0].default_value=(*dark,1); c[1].default_value=(*light,1); out=next(o for o in mx.outputs if o.type=="RGBA")
    at=N("ShaderNodeAttribute"); at.attribute_name="rib"; r2=N("ShaderNodeMapRange"); K(at.outputs["Fac"],r2.inputs["Value"]); r2.inputs["From Max"].default_value=.22; r2.inputs["To Min"].default_value=.55; r2.inputs["To Max"].default_value=0
    m2=N("ShaderNodeMix"); m2.data_type="RGBA"; K(r2.outputs["Result"],m2.inputs["Factor"]); d=[i for i in m2.inputs if i.type=="RGBA"]; K(out,d[0]); d[1].default_value=(*[min(1,x*1.9+.03) for x in light],1); o2=next(o for o in m2.outputs if o.type=="RGBA")
    K(o2,b.inputs["Base Color"]); tr=N("ShaderNodeBsdfTranslucent"); K(o2,tr.inputs["Color"]); ms=N("ShaderNodeMixShader"); ms.inputs[0].default_value=trans; K(b.outputs[0],ms.inputs[1]); K(tr.outputs[0],ms.inputs[2]); K(ms.outputs[0],next(x for x in T.nodes if x.type=="OUTPUT_MATERIAL").inputs["Surface"]); return m
def plants():
    done=[]; green=dry=pot=soil=None
    for k in range(5):
        c=D.collections.get(f"植物_{k}")
        if not c: continue
        ls=sorted((o for o in c.all_objects if o.type=="MESH" and o.name.startswith("葉") and len(o.data.vertices)==544),key=lambda o:box(o)[0].z)
        pots=[o for o in c.all_objects if o.name.startswith("素焼き鉢") and o.data.materials and o.data.materials[0].name.startswith("杉")]
        if pots and not pot:
            pot,T,b=mat("素焼き",(.42,.17,.08),.88); n=T.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=11; n.inputs["Detail"].default_value=7; q=T.nodes.new("ShaderNodeValToRGB"); q.color_ramp.elements[0].position=.35; q.color_ramp.elements[0].color=(.30,.115,.055,1); q.color_ramp.elements[1].position=.68; q.color_ramp.elements[1].color=(.55,.31,.19,1)
            tc=T.nodes.new("ShaderNodeTexCoord"); T.links.new(tc.outputs["Object"],n.inputs["Vector"]); T.links.new(n.outputs[0],q.inputs[0]); T.links.new(q.outputs[0],b.inputs["Base Color"])
        for o in pots: o.data=o.data.copy(); o.data.materials[0]=pot
        for o in [o for o in c.all_objects if o.name.startswith("土") and o.data.materials and o.data.materials[0].name.startswith("黒い合皮")] if pots else []:   # 鉢の口がふたのように見えるので、縁の内側に土を見せる
            if not soil:
                soil,T,b=mat("湿った土",(.035,.022,.014),.95); n=T.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=60; bu=T.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.9; bu.inputs["Distance"].default_value=.006; T.links.new(n.outputs[0],bu.inputs["Height"]); T.links.new(bu.outputs[0],b.inputs["Normal"])
            o.data=o.data.copy(); o.data.materials[0]=soil; lo,hi=box(o); m=(lo+hi)/2; o.matrix_world=Matrix.Translation(m+Vector((0,0,.004)))@Matrix.Diagonal((.93,.93,1,1))@Matrix.Translation(-m)@o.matrix_world
        if not ls: continue
        if not green: green=leafmat("葉・緑",(.022,.062,.014),(.085,.17,.034),.28); dry=leafmat("葉・枯れ",(.13,.065,.022),(.30,.19,.075),.2)
        R=random.Random(40+k); withered=k==3
        for i,o in enumerate(ls):
            lo,hi=box(o); left=o.matrix_world.to_euler().y>0 if not withered else o.matrix_world.to_euler().y<0; base=Vector((hi.x-.004 if left else lo.x+.004,(lo.y+hi.y)/2,(lo.z+hi.z)/2)); t=i/max(1,len(ls)-1)
            L=(.062 if k==0 else (.15-.055*t)*R.uniform(.88,1.12)); W=L*R.uniform(.40,.50); dr=R.uniform(.75,1.0) if withered else (.18 if k==0 else R.uniform(.30,.62)-.18*t)
            me=leafmesh(L,W*(.62 if withered else 1),dr,.8 if withered else R.uniform(0,.3),R); me.materials.append(dry if withered or (i==0 and k==2) else green)
            a=(math.pi if left else 0)+(0 if k==0 else R.uniform(-.25,.25)+(i//2)*1.15); n=D.objects.new("葉身",me); n.matrix_world=Matrix.Translation(base)@Euler((R.uniform(-.15,.15),(-.35 if k==0 else -.18-.35*t) if not withered else .25,a)).to_matrix().to_4x4(); c.objects.link(n)
        for o in ls: D.objects.remove(o,do_unlink=True)
        done.append(k)
    return done
def skin():
    """皮目（和梨の細かい点々）が、カメラの距離では小さすぎて見えないので、少し大きく、はっきりさせる"""
    ok=False
    for m in D.materials:
        if not m.node_tree or "皮目" not in m.name: continue
        n=m.node_tree.nodes; v=n.get("Voronoi Texture"); r=n.get("Map Range"); b=next((x for x in n if x.type=="BSDF_PRINCIPLED"),None)
        if v and r and abs(v.inputs["Scale"].default_value-85)<1:
            v.inputs["Scale"].default_value=SK[0]; r.inputs["From Min"].default_value=SK[2]; r.inputs["From Max"].default_value=SK[3]; "Randomness" in v.inputs and setattr(v.inputs["Randomness"],"default_value",.75); r.inputs["To Min"].default_value=SK[1]; ok=True
            if b and not b.inputs["Roughness"].is_linked: b.inputs["Roughness"].default_value=max(.72,b.inputs["Roughness"].default_value)
            l=b.inputs["Base Color"].links
            if l: t=m.node_tree; s=l[0].from_socket; no=t.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=2.6; no.inputs["Detail"].default_value=5; hs=t.nodes.new("ShaderNodeHueSaturation"); mr=t.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=.3; mr.inputs["From Max"].default_value=.7; mr.inputs["To Min"].default_value=.84; mr.inputs["To Max"].default_value=1.10; tc=t.nodes.get("Texture Coordinate"); tc and t.links.new(tc.outputs["Object"],no.inputs["Vector"]); t.links.new(no.outputs[0],mr.inputs["Value"]); t.links.new(mr.outputs["Result"],hs.inputs["Value"]); t.links.new(s,hs.inputs["Color"]); t.links.new(hs.outputs[0],b.inputs["Base Color"])
    return ok
def neighbor():
    """202号室のりんご。ふだんは隠れていて、ごくまれに廊下の奥に映る。三輪車は一人暮らしに合わないので外す"""
    c=D.collections.get("隣_荷物")
    for o in list(c.all_objects) if c else []:
        if o.name.split(".")[0] in("タイヤ","ホイール","三輪車","フレーム","ハンドル","バー","サドル"): D.objects.remove(o,do_unlink=True)
    if "隣の人" in D.collections: return "モデルのものを使う"
    A=D.collections.new("隣の人"); D.collections["PROPS"].children.link(A); H=.60; N,M=48,40; v=[]; f=[]
    for i in range(M+1):   # りんごの断面: 上と下がへこみ、肩が張る
        t=math.pi*i/M; r=.335*math.sin(t)**.82*(1+.10*math.cos(t)); z=.29*math.cos(t)*(1+.05*math.cos(2*t)); r=max(r,.0)
        z-=.075*math.exp(-(r/.085)**2)*(1 if t<math.pi/2 else -.6)
        for j in range(N): a=2*math.pi*j/N; k=1+.022*math.cos(5*a+.4)*(.35+.65*(math.cos(t)<0))+.012*math.sin(2*a); v.append((r*k*math.cos(a),r*k*math.sin(a),z+.10+H/2))
    for i in range(M):
        for j in range(N): f.append((i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N))
    me=D.meshes.new("りんごの体"); me.from_pydata(v,[],f); [setattr(p,"use_smooth",True) for p in me.polygons]; me.validate()
    m,T,b=mat("りんごの皮",(.45,.03,.02),.36); K=T.links.new; tc=T.nodes.new("ShaderNodeTexCoord"); mp=T.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(9,9,.9); n=T.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=2.6; n.inputs["Detail"].default_value=5; q=T.nodes.new("ShaderNodeValToRGB"); e=q.color_ramp.elements; e[0].position=.36; e[0].color=(.30,.012,.012,1); e[1].position=.74; e[1].color=(.62,.24,.055,1); x=e.new(.55); x.color=(.46,.03,.02,1)
    K(tc.outputs["Object"],mp.inputs["Vector"]); K(mp.outputs[0],n.inputs["Vector"]); K(n.outputs[0],q.inputs[0]); K(q.outputs[0],b.inputs["Base Color"]); me.materials.append(m)
    root=D.objects.new("隣の人",None); A.objects.link(root); body=D.objects.new("りんごの体",me); A.objects.link(body); body.parent=root
    skinm,_,_=mat("りんごの手足",(.60,.33,.17),.6); eye,_,_=mat("りんごの目",(.006,.006,.006),.12); stem,_,_=mat("りんごの軸",(.10,.055,.025),.8)
    def limb(n,pts,rad,mt):
        cu=D.curves.new(n,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=rad; cu.bevel_resolution=6; cu.use_fill_caps=True; sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1)
        for p,w in zip(sp.bezier_points,pts): p.co=w; p.handle_left_type=p.handle_right_type="AUTO"
        cu.materials.append(mt); o=D.objects.new(n,cu); A.objects.link(o); o.parent=root; return o
    def ball(n,at,s,mt):
        g=D.meshes.new(n); import bmesh; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=1); bm.to_mesh(g); bm.free(); [setattr(p,"use_smooth",True) for p in g.polygons]; g.materials.append(mt); o=D.objects.new(n,g); A.objects.link(o); o.parent=root; o.location=at; o.scale=s
    for s in(-1,1):
        limb("りんごの腕",[(.27*s,-.02,.47),(.37*s,-.05,.36),(.375*s,-.09,.24)],.043,skinm); ball("りんごの手",(.375*s,-.092,.225),(.05,.05,.052),skinm)
        limb("りんごの脚",[(.12*s,-.02,.17),(.125*s,-.03,.05)],.055,skinm); ball("りんごの足",(.125*s,-.075,.045),(.068,.10,.045),skinm)
        ball("りんごの目",(.085*s,-.318,.46),(.026,.014,.022),eye)
    limb("りんごの軸",[(0,0,.60),(.012,.01,.70),(.04,.015,.76)],.011,stem); return True
SK=[float(x) for x in os.environ.get("SKIN","42,.62,.16,.25").split(",")]
def dress():
    r={}
    for n,f in(("家族写真",photo),("鉢植え",plants),("肌",skin),("隣の人",neighbor)):
        try: r[n]=f()
        except Exception as e: r[n]="できず: "+type(e).__name__+" "+str(e)[:80]
    print("仕上げ:",r,flush=True); return r
