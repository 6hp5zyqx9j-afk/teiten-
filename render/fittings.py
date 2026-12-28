"""足りない設備を足し、おかしな所を直す。モデル側で同じ物が作られたら（名前で見分ける）、その分は何もしない。
   寸法は m。+Y が南（線路側）、+X が西、2 階の床が Z=0、天井が 2.4、地面が Z=-3"""
import bpy,bmesh,math,os,basho
from mathutils import Vector,Matrix,Euler
D=bpy.data; HERE=os.path.dirname(os.path.abspath(__file__)); MATS={}; COL=None
def box(o): b=[o.matrix_world@Vector(v) for v in o.bound_box]; return Vector([min(v[i] for v in b) for i in range(3)]),Vector([max(v[i] for v in b) for i in range(3)])
def has(*ks): return any(k in o.name for o in D.objects for k in ks)
def taken(lo,hi,size):
    """その場所に、モデル側でもう物が置かれているか"""
    for o in D.objects:
        if o.type!="MESH" or o.name.startswith("設備｜"): continue
        a,b=box(o); c=(a+b)/2
        if all(lo[i]<=c[i]<=hi[i] for i in range(3)) and size<max(b-a)<1.4: return True
def base(o): return o.name.rsplit(".",1)[0] if o.name[-4:-3]=="." and o.name[-3:].isdigit() else o.name
def coll(n="設備"):
    c=D.collections.get(n)
    if not c: c=D.collections.new(n); bpy.context.scene.collection.children.link(c)
    return c
def mat(n,color,rough=.5,metal=0,dirt=.12,trans=0,emit=None):
    """少しだけ汚れとむらのある材質"""
    if n in MATS: return MATS[n]
    m=D.materials.new("設備｜"+n); m.use_nodes=True; T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if trans: b.inputs["Transmission Weight"].default_value=trans; b.inputs["IOR"].default_value=1.35
    if emit: b.inputs["Emission Color"].default_value=(*color,1); b.inputs["Emission Strength"].default_value=emit
    b.inputs["Base Color"].default_value=(*color,1)
    if dirt:
        g=T.nodes.new("ShaderNodeNewGeometry"); n1=T.nodes.new("ShaderNodeTexNoise"); r=T.nodes.new("ShaderNodeValToRGB"); n1.inputs["Scale"].default_value=7; n1.inputs["Detail"].default_value=7; n1.inputs["Roughness"].default_value=.68
        e=r.color_ramp.elements; e[0].position=.36; e[1].position=.62; e[0].color=(color[0]*(1-dirt),color[1]*(1-dirt*1.12),color[2]*(1-dirt*1.4),1); e[1].color=(*color,1)
        T.links.new(g.outputs["Position"],n1.inputs["Vector"]); T.links.new(n1.outputs[0],r.inputs[0]); T.links.new(r.outputs[0],b.inputs["Base Color"])
    MATS[n]=m; return m
def put(n,me,m,c=None,smooth=False):
    if m: me.materials.append(m)
    if smooth: [setattr(p,"use_smooth",True) for p in me.polygons]
    o=D.objects.new("設備｜"+n,me); (c or coll()).objects.link(o); return o
def cube(n,lo,hi,m,r=0,c=None,seg=3):
    """面取りした箱"""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); lo,hi=Vector(lo),Vector(hi); s=hi-lo
    for v in bm.verts: v.co=Vector([v.co[i]*s[i] for i in range(3)])+(lo+hi)/2
    if r: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(r,min(s)*.49),segments=seg,profile=.5,affect="EDGES")
    me=D.meshes.new(n); bm.to_mesh(me); bm.free(); o=put(n,me,m,c)
    if r: [setattr(p,"use_smooth",p.area<max(q.area for q in me.polygons)*.2) for p in me.polygons]
    return o
def lathe(n,prof,at,m,axis=(0,0,1),c=None,seg=28):
    """(半径, 高さ) の並びを回した形"""
    v=[]; f=[]
    for r,z in prof: v+=[(r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z) for i in range(seg)]
    for k in range(len(prof)-1): f+=[(k*seg+i,k*seg+(i+1)%seg,(k+1)*seg+(i+1)%seg,(k+1)*seg+i) for i in range(seg)]
    if prof[0][0]>1e-5: f.append(tuple(reversed(range(seg))))
    if prof[-1][0]>1e-5: f.append(tuple((len(prof)-1)*seg+i for i in range(seg)))
    me=D.meshes.new(n); me.from_pydata(v,[],f); q=Vector((0,0,1)).rotation_difference(Vector(axis)); me.transform(Matrix.Translation(at)@q.to_matrix().to_4x4()); me.update()
    o=put(n,me,m,c); a=math.radians(38)
    for p in me.polygons: p.use_smooth=len(p.vertices)<=4
    try: me.set_sharp_from_angle(angle=a)
    except Exception: pass
    return o
def rod(n,p,q,r,m,c=None,seg=14): p,q=Vector(p),Vector(q); return lathe(n,[(r,0),(r,(q-p).length)],p,m,q-p,c,seg)
def tube(n,pts,r,m,c=None,bend=True,cyc=False):
    cu=D.curves.new(n,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=3; cu.resolution_u=8; s=cu.splines.new("NURBS" if bend else "POLY"); s.points.add(len(pts)-1)
    for a,b in zip(s.points,pts): a.co=(*b,1)
    if bend: s.order_u=min(4,len(pts)); s.use_endpoint_u=True
    s.use_cyclic_u=cyc; cu.materials.append(m); o=D.objects.new("設備｜"+n,cu); (c or coll()).objects.link(o); return o
def face(n,at,nor,w,h,img,c=None,rough=.6,alpha=False,color=None):
    """絵や文字を貼った薄い面。nor は見える側の向き（水平）"""
    a=Vector(at); u=Vector((0,0,1)).cross(Vector(nor)).normalized()*w/2; z=Vector((0,0,h/2)); me=D.meshes.new(n); me.from_pydata([a-u-z,a+u-z,a+u+z,a-u+z],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],"uv",q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]
    k="絵｜"+img
    if k not in MATS:
        m=D.materials.new("設備｜"+k); m.use_nodes=True; T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=rough; t=T.nodes.new("ShaderNodeTexImage"); t.image=D.images.load(os.path.join(HERE,"assets",img))
        if alpha: t.image.colorspace_settings.name="Non-Color"; b.inputs["Base Color"].default_value=(*color,1); q=T.nodes.new("ShaderNodeMath"); q.operation="MULTIPLY"; q.inputs[1].default_value=.34; T.links.new(t.outputs["Color"],q.inputs[0]); T.links.new(q.outputs[0],b.inputs["Alpha"])
        else: T.links.new(t.outputs["Color"],b.inputs["Base Color"])
        MATS[k]=m
    return put(n,me,MATS[k],c)
def drop(os_):
    for o in list(os_): D.objects.remove(o,do_unlink=True)
def copy(o,dx=0,dy=0,dz=0,c=None):
    q=o.copy(); q.parent=None; q.matrix_world=Matrix.Translation((dx,dy,dz))@o.matrix_world
    if q.type=="CURVE": q.data=o.data
    (c or coll()).objects.link(q); q.name="設備｜"+base(o); q.hide_render=q.hide_viewport=False; return q
def cut(o,lo,hi):
    """箱の形に穴をあける"""
    k=cube("抜き型",lo,hi,None); md=o.modifiers.new("穴","BOOLEAN"); md.object=k; md.solver="EXACT"; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=D.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.remove(md); o.data=me; drop([k])
# ---- 居間
def aircon():
    if has("室内機","エアコン｜") or taken((3.25,1.5,1.99),(3.6,2.6,2.33),.35): return
    w=mat("黄ばんだ樹脂",(.74,.70,.59),.42,0,.10); d=mat("暗いすき間",(.03,.03,.028),.8,0,0); X,Y0,Y1,Z=3.6,1.72,2.51,1.975
    prof=[(0,0),(-.115,0),(-.165,.022),(-.196,.062),(-.205,.12),(-.205,.225),(-.192,.262),(-.165,.278),(0,.278)]; n=len(prof)   # 横から見た形
    v=[(X-.004+x,y,Z+z) for y in(Y0,Y1) for x,z in prof]; f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))]
    me=D.meshes.new("室内機"); me.from_pydata(v,[],f); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs(e.verts[0].co.y-e.verts[1].co.y)<1e-6],offset=.008,segments=3,profile=.5,affect="EDGES"); bm.to_mesh(me); bm.free(); put("エアコン｜室内機",me,w); 
    for i in range(20): cube("エアコン｜吸込口の桟",(X-.182+i*.0085,Y0+.03,Z+.276),(X-.1785+i*.0085,Y1-.03,Z+.282),d)
    o=cube("エアコン｜前板の合わせ目",(X-.2105,Y0+.012,Z+.086),(X-.205,Y1-.012,Z+.0895),d); a=cube("エアコン｜風向板",(X-.19,Y0+.05,Z+.012),(X-.06,Y1-.05,Z+.018),w,.002); a.data.transform(Matrix.Translation((X-.19,0,Z+.03))@Matrix.Rotation(-.36,4,"Y")@Matrix.Translation((-X+.19,0,-Z-.03)))
    cube("エアコン｜受光部",(X-.2105,Y1-.13,Z+.105),(X-.206,Y1-.07,Z+.118),mat("暗い窓",(.05,.03,.03),.2,0,0),.001)
    c=mat("配管の化粧カバー",(.72,.69,.60),.5,0,.10); cube("エアコン｜配管カバー・横",(3.436,Y1-.01,Z+.012),(3.506,2.697,Z+.082),c,.012); cube("エアコン｜配管カバー・縦",(3.434,2.636,1.79),(3.508,2.700,Z+.090),c,.012); cube("エアコン｜配管カバー・受け",(3.426,2.628,1.735),(3.516,2.700,1.80),c,.014); lathe("エアコン｜貫通部のパテ",[(.05,0),(.045,.01),(.02,.016)],(3.47,2.702,1.735),mat("パテ",(.42,.40,.35),.9),(0,-1,0))
    e=mat("コンセントの樹脂",(.76,.72,.62),.45); k=mat("黒いプラグ",(.05,.05,.05),.5,0,0); cube("エアコン｜専用コンセント",(X-.008,1.55,2.06),(X-.001,1.62,2.18),e,.003); cube("エアコン｜差込プラグ",(X-.036,1.571,2.105),(X-.008,1.60,2.135),k,.004); tube("エアコン｜電源コード",[(X-.03,1.585,2.105),(X-.034,1.59,2.03),(X-.022,1.63,1.985),(X-.018,1.70,1.995),(X-.02,1.74,2.02)],.0035,mat("灰色のコード",(.45,.44,.41),.5))
    cube("エアコン｜リモコン受け",(3.494,.022,1.18),(3.509,.078,1.26),w,.003); cube("エアコン｜リモコン",(3.482,.027,1.20),(3.500,.073,1.335),mat("リモコンの樹脂",(.78,.75,.67),.45),.004); cube("エアコン｜リモコンの表示",(3.4812,.034,1.285),(3.4822,.066,1.322),mat("液晶",(.27,.30,.24),.25,0,0)); [cube("エアコン｜リモコンの釦",(3.4805,.035+.011*(i%3),1.25-.014*(i//3)),(3.4822,.042+.011*(i%3),1.258-.014*(i//3)),mat("釦",(.35,.40,.42),.5,0,0)) for i in range(6)]
    return "エアコンの室内機"
def alarms():
    if has("火災警報","煙感知","熱感知","住宅用警報"): return
    w=mat("警報器の樹脂",(.80,.77,.68),.5); d=mat("暗いすき間",(.03,.03,.028),.8,0,0)
    for n,x,y in(("煙",.85,.78),("熱",1.62,-2.35)):
        lathe(f"住宅用火災警報器・{n}｜本体",[(.052,0),(.052,.010),(.047,.026),(.038,.036),(0,.038)],(x,y,2.4),w,(0,0,-1)); lathe(f"住宅用火災警報器・{n}｜すき間",[(.0485,.016),(.0495,.0195)],(x,y,2.4),d,(0,0,-1)); tube(f"住宅用火災警報器・{n}｜引きひも",[(x+.03,y,2.375),(x+.03,y+.001,2.30),(x+.031,y,2.24)],.0011,w); lathe(f"住宅用火災警報器・{n}｜確認灯",[(.003,0),(.003,.0385),(0,.040)],(x-.02,y,2.4),mat("消えた赤い灯",(.25,.03,.02),.3,0,0),(0,0,-1))
    return "火災警報器"
def television():
    """窓のすみから入るアンテナ線を、柱と巾木に沿ってテレビ台の受信機まで。途中で終わっていた線は外す"""
    if has("チューナ","受信機"): return
    old=[o for o in D.objects if "引き込み線" in o.name and o.type=="CURVE"]; drop(old); g=mat("同軸線",(.58,.55,.47),.5); k=mat("受信機の黒",(.035,.035,.038),.4); s=mat("留め具",(.66,.63,.55),.6)
    lathe("アンテナ線｜壁の口",[(.016,0),(.014,.006),(.006,.010)],(.108,2.700,2.27),s,(0,-1,0)); X=.0945
    tube("アンテナ線",[(.108,2.70,2.27),(.108,2.682,2.27),(.104,2.676,2.24),(X,2.672,2.18),(X,2.672,1.6),(X,2.670,.9),(X,2.670,.30),(X-.002,2.664,.12),(.075,2.60,.052),(.056,2.52,.048),(.050,2.40,.046),(.050,2.2,.046),(.052,2.05,.046),(.060,1.99,.05),(.072,1.96,.10),(.078,1.91,.19),(.12,1.86,.205),(.20,1.80,.206)],.0028,g)
    for z in(1.95,1.5,1.05,.6,.22): cube("アンテナ線｜留め具",(.0905,2.666,z),(.0985,2.678,z+.007),s,.0015)
    for y in(2.46,2.27,2.10): cube("アンテナ線｜留め具",(.0405,y,.042),(.054,y+.007,.0505),s,.0015)
    cube("地上波の受信機",(.20,1.62,.186),(.345,1.82,.222),k,.004); cube("地上波の受信機｜表示",(.3452,1.65,.198),(.3458,1.672,.210),mat("待機の灯",(.02,.30,.08),.3,0,0,0,.6))
    return "テレビの受信機とアンテナ線"
def lampbody():
    m=next((o for o in D.objects if base(o)=="笠" and o.type=="MESH" and box(o)[1].z<2.38 and box(o)[0].z>2.2 and 1<box(o)[0].x<2),None)
    if not m or has("引掛シーリング"): return
    lo,hi=box(m); c=(lo+hi)/2; w=mat("古い琺瑯の白",(.76,.74,.66),.32,0,.10); m.data=m.data.copy(); m.data.materials.clear(); m.data.materials.append(w)
    lathe("引掛シーリング｜天井の受け",[(.045,0),(.045,.022),(.034,.026),(.034,.060)],(c.x,c.y,2.4),mat("黒いベークライト",(.045,.04,.035),.35),(0,0,-1)); lathe("引掛シーリング｜まん中のふた",[(.058,0),(.056,.012),(.030,.020),(0,.021)],(c.x,c.y,lo.z+.004),w,(0,0,-1))
    for a in(.5,2.6,4.7): x,y=c.x+.232*math.cos(a),c.y+.232*math.sin(a); tube("引掛シーリング｜管の受け金",[(x,y,lo.z+.004),(x,y,2.236),(x+.012*math.cos(a),y+.012*math.sin(a),2.222),(x+.026*math.cos(a),y+.026*math.sin(a),2.226),(x+.028*math.cos(a),y+.028*math.sin(a),2.245)],.0022,mat("ばね鋼",(.55,.55,.53),.3,1))
    return "居間の灯具の本体"
def stains():
    o=[o for o in D.objects if base(o)=="手ずれ" and o.type=="MESH"]
    if len(o)<6: return
    drop(o); face("壁の手ずれ",(.0016,2.27,.55),(1,0,0),.62,.27,"fit_yogore.png",alpha=True,color=(.20,.14,.075),rough=.9); return "壁の手ずれの輪"
def walls():
    """居間の北の壁だけ白い塗装だったので、ほかの三方と同じ砂壁に"""
    s=D.objects.get("砂壁") or D.objects.get("垂壁"); done=0
    if not s or not s.data.materials: return
    sm=next((m for m in D.objects["垂壁"].data.materials if m),s.data.materials[0]) if D.objects.get("垂壁") else s.data.materials[0]
    for o in list(D.objects):
        if o.type!="MESH" or base(o) not in("腰壁","垂壁","間仕切り") or not o.data.materials: continue
        lo,hi=box(o)
        if not(-.02<hi.y<.01 and lo.x>-.1 and hi.x<3.7): continue
        o.data=o.data.copy(); o.data.materials.append(sm); k=len(o.data.materials)-1; M=o.matrix_world
        for p in o.data.polygons:
            if (M.to_3x3()@p.normal).normalized().y>.9 and (M@p.center).y>hi.y-.012 and o.data.materials[p.material_index]!=sm: p.material_index=k; done+=1
    return f"北の壁の仕上げ {done} 面" if done else None
# ---- 台所と玄関
def peep():
    n=0; b=mat("くすんだ真鍮",(.30,.20,.08),.36,.9,.2); g=mat("のぞき穴のレンズ",(.01,.01,.012),.06,0,0)
    for o in [o for o in D.objects if base(o)=="覗き穴" and o.type=="MESH" and max(o.dimensions)>.04]:
        o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(b); o.data.transform(Matrix.Diagonal((.46,.46,.62,1))); s=1 if (o.name in("覗き穴.001","覗き穴.003","覗き穴.005","覗き穴.007")) else -1; n+=1
        z=max(abs(v.co.z) for v in o.data.vertices)
        for q in(1,-1):
            l=lathe("のぞき穴｜レンズ",[(.0058,-.001),(.0050,.0006),(0,.0014)],(0,0,z*q),g,(0,0,q),o.users_collection[0],16); l.parent=o; l.matrix_parent_inverse=Matrix()
    return f"のぞき穴 {n}" if n else None
def door():
    """ドアクローザーとドアチェーン。開いた扉にも、同じ位置関係で付ける"""
    a=D.objects.get("玄関扉"); b=next((o for o in D.collections["玄関ドア・開"].all_objects if base(o)=="玄関扉"),None) if "玄関ドア・開" in D.collections else None
    if not a or has("クローザ","チェーン"): return
    m=mat("クローザーの塗装",(.40,.39,.36),.42,.4); s=mat("くすんだ鋼",(.42,.41,.39),.35,1,.15); T0=Matrix(); jobs=[(D.collections["玄関ドア・閉"],T0)]+([(D.collections["玄関ドア・開"],b.matrix_world@a.matrix_world.inverted())] if b else [])
    y=box(a)[1].y; fix=Vector((.98,-3.913,2.006)); l1,l2=.285,.195
    for c,T in jobs:
        P=[cube("ドアクローザー｜本体",(1.19,y-.001,1.862),(1.425,y+.050,1.922),m,.008,c),lathe("ドアクローザー｜軸",[(.013,0),(.013,.024)],(1.36,y+.027,1.922),s,c=c)]
        P+=[cube("ドアチェーン｜扉の受け",(.60,y-.001,1.205),(.715,y+.010,1.235),s,.003,c),cube("ドアチェーン｜扉の受けの溝",(.612,y+.0098,1.217),(.703,y+.0106,1.223),mat("暗いすき間",(.03,.03,.028),.8,0,0),0,c)]
        for o in P: o.data.transform(T)
        q=T@Vector((1.36,y+.027,1.940)); f=Vector((fix.x,fix.y,q.z)); d=f-q; L=min(d.length,l1+l2-.002); t=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-t*t)); u=d.normalized(); n=Vector((-u.y,u.x,0)); n=n if n.y>0 else -n; e=q+u*t+n*h   # ひじの位置
        for k,(p,r) in enumerate(((q,e),(e,f))): r_=(r-p); w=cube("ドアクローザー｜腕",(0,-.010 if k==0 else -.006,-.003),(r_.length,.010 if k==0 else .006,.003),s,.0015,c); w.data.transform(Matrix.Translation(p+Vector((0,0,.006*k)))@Matrix.Rotation(math.atan2(r_.y,r_.x),4,"Z"))
        lathe("ドアクローザー｜ひじ",[(.010,-.006),(.010,.014)],e,s,c=c); cube("ドアクローザー｜枠の受け",(fix.x-.045,-3.921,1.985),(fix.x+.045,-3.900,2.022),s,.003,c); rod("ドアクローザー｜枠の軸",(fix.x,fix.y,q.z-.004),(fix.x,fix.y,2.0),.006,s,c)
    cube("ドアチェーン｜枠の受け",(.532,-3.922,1.20),(.568,-3.912,1.25),s,.003)
    for i in range(13):   # 外したまま、枠から下がっている鎖
        z=1.208-i*.0135; r=D.meshes.new("鎖"); bm=bmesh.new(); N,K=14,6
        vs=[[bm.verts.new(((.0052+.0014*math.cos(2*math.pi*k/K))*math.cos(2*math.pi*j/N),.0014*math.sin(2*math.pi*k/K),(.0092+.0014*math.cos(2*math.pi*k/K))*math.sin(2*math.pi*j/N))) for k in range(K)] for j in range(N)]
        for j in range(N):
            for k in range(K): bm.faces.new((vs[j][k],vs[j][(k+1)%K],vs[(j+1)%N][(k+1)%K],vs[(j+1)%N][k]))
        bm.to_mesh(r); bm.free(); r.transform(Matrix.Translation((.55+.001*math.sin(i),-3.907,z))@Matrix.Rotation(math.pi/2*(i%2)+.3,4,"Z")); put("ドアチェーン｜鎖",r,s,None,True)
    lathe("ドアチェーン｜先のつまみ",[(.003,0),(.0065,.004),(.0065,.010),(.003,.013),(.003,.022)],(.55,-3.907,1.010),s); return "ドアクローザーとドアチェーン"
def knob():
    """折戸に替えたのに残っていた、前の戸のノブ（戸から 3 cm 浮いていた）"""
    if not has("外折戸"): return
    o=[o for o in D.objects if base(o)=="ノブ" and o.type=="MESH" and 1.8<box(o)[0].x<1.95 and -3.2<box(o)[0].y<-2.8]; drop(o); return "浮いていたノブ" if o else None
def switches():
    if has("浴室灯・換気のスイッチ"): return
    e=mat("コンセントの樹脂",(.76,.72,.62),.45); w=mat("釦の白",(.82,.79,.72),.4); k=mat("差込口",(.04,.035,.03),.7,0,0)
    if has("外折戸"):
        cube("浴室灯・換気のスイッチ｜板",(1.942,-2.11,1.16),(1.9505,-2.04,1.28),e,.003); [cube("浴室灯・換気のスイッチ｜釦",(1.938,-2.089,z),(1.9425,-2.061,z+.034),w,.002) for z in(1.185,1.226)]; cube("浴室灯・換気のスイッチ｜灯",(1.9375,-2.078,1.250),(1.9381,-2.072,1.253),mat("消えた赤い灯",(.25,.03,.02),.3,0,0))
    x=.05 if has("油染タイル") else 0
    cube("流し脇のコンセント｜板",(x,-2.02,1.035),(x+.007,-1.95,1.155),e,.003)
    for z in(1.068,1.110):
        for y in(-1.993,-1.980): cube("流し脇のコンセント｜差込口",(x+.0068,y,z),(x+.0074,y+.0028,z+.010),k)
    return "スイッチとコンセント"
def kettle():
    if any("やかん" in o.name and "焼け" not in o.name for o in D.objects): return
    g=next((o for o in D.objects if base(o)=="火口" and box(o)[0].y<-.6 and box(o)[0].z>.8),None)
    if not g: return
    lo,hi=box(g); x,y=(lo.x+hi.x)/2,(lo.y+hi.y)/2; z=.934; a=mat("アルマイトのやかん",(.46,.36,.20),.46,.75,.35); k=mat("黒いベークライト",(.045,.04,.035),.35)
    lathe("やかん｜胴",[(.070,0),(.084,.006),(.092,.028),(.090,.058),(.074,.090),(.050,.106),(.046,.110)],(x,y,z),a,seg=40); lathe("やかん｜ふた",[(.050,.108),(.047,.114),(.030,.122),(.008,.126),(.006,.132)],(x,y,z),a,seg=36); lathe("やかん｜つまみ",[(.006,.130),(.013,.138),(.013,.146),(.004,.150)],(x,y,z),k)
    for r0,p,q in((.017,(.060,.036),(.115,.074)),(.012,(.113,.072),(.140,.112))): u=Vector((.55,-.835,0)); rod("やかん｜注ぎ口",Vector((x,y,z))+u*p[0]+Vector((0,0,p[1])),Vector((x,y,z))+u*q[0]+Vector((0,0,q[1])),r0,a)
    u=Vector((.55,-.835,0)); P=[(-.078,.086),(-.080,.13),(-.066,.178),(-.034,.200),(.034,.200),(.066,.178),(.080,.13),(.078,.086)]; tube("やかん｜つる",[Vector((x,y,z))+u*s+Vector((0,0,h)) for s,h in P],.0032,a); tube("やかん｜握り",[Vector((x,y,z))+u*s+Vector((0,0,h)) for s,h in((-.040,.1945),(-.02,.1995),(.02,.1995),(.040,.1945))],.0085,k); return "やかん"
def memos():
    o=sorted([o for o in D.objects if base(o)=="貼り紙" and o.type=="MESH" and o.dimensions.z<.3],key=lambda o:o.matrix_world.translation.y)
    if len(o)<4: return
    for k,q in enumerate(o[:4]):
        lo=[min(v.co[i] for v in q.data.vertices) for i in range(3)]; hi=[max(v.co[i] for v in q.data.vertices) for i in range(3)]; m=D.materials.new(f"設備｜走り書き {k}"); m.use_nodes=True; T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=.9
        tc=T.nodes.new("ShaderNodeTexCoord"); sp=T.nodes.new("ShaderNodeSeparateXYZ"); T.links.new(tc.outputs["Object"],sp.inputs[0]); cb=T.nodes.new("ShaderNodeCombineXYZ"); t=T.nodes.new("ShaderNodeTexImage"); t.image=D.images.load(os.path.join(HERE,"assets",f"fit_memo_{k}.jpg")); t.extension="EXTEND"
        for i,s in((1,"X"),(2,"Y")): r=T.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value=lo[i]; r.inputs["From Max"].default_value=hi[i]; T.links.new(sp.outputs[i],r.inputs["Value"]); T.links.new(r.outputs["Result"],cb.inputs[s])
        T.links.new(cb.outputs[0],t.inputs["Vector"]); T.links.new(t.outputs["Color"],b.inputs["Base Color"]); q.data=q.data.copy(); q.data.materials.clear(); q.data.materials.append(m); [setattr(p,"material_index",0) for p in q.data.polygons]
    return "台所の走り書き"
# ---- 便所と浴室
def louver(n,x0,x1,z0,z1,y,real,c=None):
    """ガラスルーバーの小窓と、外の面格子。real なら壁に本当に穴をあける"""
    al=mat("古いアルミ",(.46,.44,.40),.42,.8,.2); gl=mat("型板ガラス",(.80,.90,.86),.5,0,0,.92) if real else mat("暗い型板ガラス",(.10,.13,.13),.22,0,.1); t=.022
    for a,b in(((x0-t,z0-t),(x1+t,z0)),((x0-t,z1),(x1+t,z1+t)),((x0-t,z0),(x0,z1)),((x1,z0),(x1+t,z1))): cube(n+"｜枠",(a[0],y-.020,a[1]),(b[0],y+.012,b[1]),al,.002,c)
    N=round((z1-z0)/.072); h=(z1-z0)/N
    for i in range(N): o=cube(n+"｜ガラス羽根",(x0,-.0022,-h*.60),(x1,.0022,h*.60),gl,0,c); o.data.transform(Matrix.Translation((0,y+(.03 if real else -.002),z0+h*(i+.5)))@Matrix.Rotation(.42 if real else .22,4,"X"))
    if not real: cube(n+"｜奥",(x0,y-.001,z0),(x1,y+.001,z1),mat("暗い奥",(.02,.022,.022),.9,0,0),0,c)
    k=mat("面格子",(.50,.48,.44),.4,.8,.2)
    for z in(z0+.03,z1-.03): cube(n+"｜格子の横",(x0-.03,y-.062,z-.006),(x1+.03,y-.052,z+.006),k,.002,c); [cube(n+"｜格子の足",(x-.006,y-.056,z-.006),(x+.006,y-.001,z+.006),k,0,c) for x in(x0-.024,x1+.024)]
    for i in range(5): x=x0+(x1-x0)*(i+.5)/5; cube(n+"｜格子の縦",(x-.005,y-.072,z0-.03),(x+.005,y-.062,z1+.03),k,.002,c)
def windows():
    """窓が一つもなかった便所に、廊下側の小窓。201 は本物の穴、ほかの部屋は外から見える分だけ"""
    if has("便所の小窓") or taken((2.35,-4.3,1.4),(2.8,-3.9,1.9),.2): return
    x0,x1,z0,z1=2.42,2.71,1.36,1.80; w=[o for o in D.objects if o.type=="MESH" and (base(o)=="玄関壁" or "浴室｜南の壁" in o.name) and box(o)[0].x<x0 and box(o)[1].x>x1 and -.2<box(o)[0].z<.1]
    if not w or not has("浴室｜南の壁"): return
    for o in w: cut(o,(x0-.0215,-4.2,z0-.0215),(x1+.0215,-3.8,z1+.0215))
    louver("便所の小窓",x0,x1,z0,z1,-4.055,True); t=.025; f=mat("窓の木枠",(.62,.58,.49),.55)
    for a,b in(((x0-t,z0-t),(x1+t,z0)),((x0-t,z1),(x1+t,z1+t)),((x0-t,z0),(x0,z1)),((x1,z0),(x1+t,z1))): cube("便所の小窓｜内枠",(a[0],-4.046,a[1]),(b[0],-3.914,b[1]),f,.002)
    for n,dx,dz,y in(("202",-3.6,0,-4.07),("101",0,-3,-4.077),("102",-3.6,-3,-4.077),("大家",3.6,-3,-4.077)): louver(f"便所の小窓・{n}",x0+dx,x1+dx,z0+dz,z1+dz,y,False)
    return "便所の小窓"
def bath():
    if has("洗面の鏡") or taken((2.05,-3.8,1.1),(2.2,-3.2,1.6),.25): return
    if not has("浴室｜洗い場"): return
    w=mat("洗面の白",(.78,.76,.70),.35); s=mat("くすんだ鋼",(.42,.41,.39),.35,1,.15); X=2.07
    cube("洗面の鏡｜縁",(X,-3.69,1.08),(X+.012,-3.35,1.52),w,.004); cube("洗面の鏡",(X+.0121,-3.678,1.092),(X+.0135,-3.362,1.508),mat("曇りかけの鏡",(.80,.82,.80),.05,1,.05)); cube("洗面の棚",(X,-3.68,1.030),(X+.095,-3.36,1.042),w,.003)
    lathe("歯みがきのコップ",[(.028,0),(.033,.085),(.031,.085),(.027,.004),(0,.004)],(X+.050,-3.60,1.042),mat("青いコップ",(.20,.38,.46),.3,0,.05)); rod("歯ブラシ｜柄",(X+.046,-3.612,1.050),(X+.066,-3.576,1.195),.0032,mat("歯ブラシの柄",(.62,.22,.18),.35,0,0)); rod("歯ブラシ｜毛",(X+.0635,-3.5775,1.180),(X+.070,-3.5815,1.181),.0045,w); cube("石けん置き",(X+.022,-3.47,1.042),(X+.078,-3.385,1.050),w,.003); cube("石けん",(X+.028,-3.462,1.050),(X+.072,-3.393,1.068),mat("使いかけの石けん",(.74,.69,.52),.45),.008,seg=4)
    lathe("便所の刷毛立て",[(.050,0),(.054,.02),(.047,.15),(.044,.15),(.046,.02),(0,.015)],(3.46,-3.80,0),w); rod("便所の刷毛",(3.46,-3.80,.03),(3.472,-3.808,.40),.0065,w)
    p=mat("ちり紙",(.80,.78,.73),.95,0,.03)
    for i,(x,y) in enumerate(((2.81,-3.715),(2.93,-3.715))): lathe("替えの巻紙",[(.019,.108),(.019,.114),(.055,.114),(.055,0),(.019,0),(.019,.108)],(x,y,.870),p)
    c=mat("風呂の樹脂",(.47,.57,.55),.4,0,.15); x,y,z=2.50,-1.24,-.045
    cube("風呂の腰掛け｜座",(x-.15,y-.11,z+.17),(x+.15,y+.11,z+.20),c,.012); [cube("風呂の腰掛け｜脚",(x+a,y-.10,z),(x+a+.022,y+.10,z+.175),c,.008) for a in(-.143,.121)]
    lathe("洗面器",[(.080,0),(.090,.004),(.112,.085),(.120,.098),(.117,.101),(.108,.088),(.087,.008),(0,.006)][::-1],(x+.01,y,z+.303),mat("洗面器の黄",(.70,.55,.13),.35,0,.12),(0,0,-1),seg=44); return "洗面の鏡と風呂の道具"
# ---- ベランダ
def washer():
    if has("洗濯機") or taken((.08,2.88,.2),(1.2,3.5,.7),.4): return
    w=mat("洗濯機の白",(.55,.54,.49),.40,0,.20); g=mat("洗濯機の灰",(.30,.33,.35),.4); k=mat("暗いすき間",(.03,.03,.028),.8,0,0); f=-.018; x0,x1,y0,y1=.095,.635,2.895,3.405
    cube("洗濯機｜胴",(x0,y0,f+.035),(x1,y1,f+.86),w,.022,seg=4); cube("洗濯機｜台",(x0+.02,y0+.02,f+.012),(x1-.02,y1-.02,f+.05),g,.006); [lathe("洗濯機｜足",[(.022,0),(.022,.014)],(x,y,f),k) for x in(x0+.06,x1-.06) for y in(y0+.06,y1-.06)]
    cube("洗濯機｜上枠",(x0-.004,y0-.002,f+.852),(x1+.004,y1+.004,f+.885),w,.012); cube("洗濯機｜操作部",(x0+.004,y0+.002,f+.875),(x1-.004,y0+.125,f+.945),w,.014); cube("洗濯機｜表示",(x0+.06,y0+.1245,f+.895),(x1-.17,y0+.1262,f+.928),g,.001)
    [cube("洗濯機｜釦",(x1-.15+i*.036,y0+.1245,f+.900),(x1-.128+i*.036,y0+.128,f+.922),mat("釦",(.35,.40,.42),.5,0,0),.002) for i in range(4)]; cube("洗濯機｜ふた",(x0+.05,y0+.135,f+.884),(x1-.05,y1-.03,f+.896),mat("ふたの青い樹脂",(.16,.23,.29),.25,0,.08),.006); cube("洗濯機｜ふたの折れ目",(x0+.052,y0+.305,f+.8958),(x1-.052,y0+.309,f+.8965),k); cube("洗濯機｜ふたの手掛け",(x0+.21,y1-.036,f+.893),(x1-.21,y1-.022,f+.903),g,.003)
    h=mat("給水ホース",(.42,.43,.42),.45); s=mat("くすんだ鋼",(.42,.41,.39),.35,1,.15); W=2.842
    lathe("洗濯機の蛇口｜座",[(.026,0),(.026,.004),(.014,.010)],(.33,W,1.23),s,(0,1,0)); rod("洗濯機の蛇口｜胴",(.33,W,1.23),(.33,W+.075,1.23),.0105,s); rod("洗濯機の蛇口｜口",(.33,W+.062,1.232),(.33,W+.066,1.175),.0095,s); lathe("洗濯機の蛇口｜ハンドル",[(.004,0),(.004,.024),(.022,.026),(.022,.034),(.004,.037)],(.33,W+.040,1.238),s,seg=10); rod("洗濯機の蛇口｜継手",(.33,W+.066,1.178),(.33,W+.067,1.145),.016,mat("継手の青",(.18,.26,.36),.4))
    tube("洗濯機｜給水ホース",[(.33,W+.067,1.15),(.331,W+.07,1.08),(.36,W+.055,1.00),(.42,W+.045,.97),(.45,W+.052,.94),(.45,W+.07,.90)],.0085,h); tube("洗濯機｜排水ホース",[(x1-.02,3.25,f+.09),(x1+.035,3.255,f+.075),(x1+.05,3.32,f+.03),(x1+.035,3.46,f+.018),(x1+.03,3.60,f+.016),(x1+.04,3.70,f+.012),(x1+.045,3.76,f-.010)],.015,mat("排水ホース",(.50,.49,.45),.55))
    [lathe("洗濯機｜排水ホースの節",[(.0165,-.002),(.0165,.002)],(x1+.033,3.50+i*.014,f+.0172),h,(0,1,0),seg=16) for i in range(12)]
    e=mat("防雨コンセント",(.52,.51,.47),.5); cube("防雨コンセント",(.505,W,1.27),(.575,W+.036,1.39),e,.006); tube("洗濯機｜電源コード",[(.54,W+.03,1.275),(.541,W+.036,1.20),(.52,W+.028,1.08),(.50,W+.03,.99),(.49,W+.05,.93)],.0035,mat("灰色のコード",(.45,.44,.41),.5)); tube("洗濯機｜アース線",[(.525,W+.028,1.275),(.522,W+.03,1.18),(.49,W+.024,1.05),(.475,W+.03,.97),(.47,W+.05,.92)],.0015,mat("緑の線",(.10,.30,.12),.5,0,0)); return "洗濯機"
def partition():
    o=D.objects.get("隔板")
    if not o or has("非常時の表示"): return
    lo,hi=box(o); [face("非常時の表示",(hi.x+.0012 if s>0 else lo.x-.0012,(lo.y+hi.y)/2+.02*s,1.18),(s,0,0),.36,.18,"fit_hijou.jpg") for s in(1,-1)]; return "隔板の表示"
# ---- 外廊下と建物の外
def extinguisher():
    if has("消火器") or taken((-.6,-4.3,.1),(-.05,-4.06,.5),.25): return
    x,y=-.215,-4.165; r=mat("消火器の赤",(.33,.028,.022),.34,0,.22); k=mat("黒いゴム",(.03,.03,.03),.6,0,0); s=mat("くすんだ鋼",(.42,.41,.39),.35,1,.15)
    lathe("消火器｜台",[(.088,0),(.088,.012),(.074,.018),(.074,.05),(.070,.05),(.070,.014),(0,.014)],(x,y,.001),mat("消火器の台",(.16,.16,.15),.6),seg=36); lathe("消火器｜胴",[(.058,.016),(.0635,.024),(.0635,.345),(.058,.375),(.040,.400),(.022,.412),(.020,.425)],(x,y,.001),r,seg=36); lathe("消火器｜口金",[(.017,.424),(.017,.452),(.011,.456)],(x,y,.001),s)
    cube("消火器｜下のレバー",(x-.085,y-.010,.449),(x+.020,y+.010,.457),k,.003); o=cube("消火器｜上のレバー",(-.105,-.011,-.004),(.0,.011,.004),k,.003); o.data.transform(Matrix.Translation((x+.016,y,.486))@Matrix.Rotation(-.16,4,"Y")); lathe("消火器｜安全栓",[(.011,-.0015),(.011,.0015)],(x-.012,y-.022,.472),mat("安全栓の黄",(.70,.50,.05),.4,0,0),(0,1,0),seg=18); rod("消火器｜圧力計",(x,y-.012,.44),(x,y-.030,.44),.0145,s)
    tube("消火器｜ホース",[(x+.015,y,.440),(x+.060,y-.004,.452),(x+.090,y-.010,.40),(x+.086,y-.016,.30),(x+.074,y-.014,.19)],.0075,k); rod("消火器｜ノズル",(x+.074,y-.014,.195),(x+.070,y-.013,.125),.0105,k)
    N=9; me=D.meshes.new("消火器の札"); v=[]; R=.0642   # 胴に沿って曲がった札
    for i in range(N+1): a=-math.pi/2-.95+1.9*i/N; v+=[(x+R*math.cos(a),y+R*math.sin(a),.14),(x+R*math.cos(a),y+R*math.sin(a),.285)]
    me.from_pydata(v,[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N)]); uv=me.uv_layers.new()
    for p in me.polygons:
        for l in p.loop_indices: q=me.loops[l].vertex_index; uv.data[l].uv=((q//2)/N,q%2)
    h=face("消火器の標識",(x,-4.0725,1.42),(0,-1,0),.080,.240,"fit_shoukaki.jpg",rough=.35); f=face("消火器｜仮",(0,0,-50),(0,-1,0),.01,.01,"fit_shoukaki2.jpg"); put("消火器｜札",me,f.data.materials[0],None,True); drop([f]); return "消火器"
def heaters():
    """201 にしか無かった給湯器を、ほかの部屋にも。電気のメーターが無かった 1 階にはメーターも"""
    if "WORLD_202" not in D.collections and not D.collections.get("建物まわり"): return
    H=[o for o in D.objects if o.name.startswith(("201改｜屋外給湯器","201改｜給湯器の通気スリット"))]; p=mat("保温された管",(.52,.50,.45),.7); done=[]
    for n,dx,dz,dy in(("202",-3.6,0,-.012),("101",0,-3,-.02),("102",-3.6,-3,-.02),("大家",3.6,-3,-.02)):
        if not H or has(n+" 給湯器",n+"給湯器",n+"｜給湯器"): continue
        for o in H: copy(o,dx,dy,dz)
        for x,r in((2.84,.012),(2.90,.010),(2.98,.015)): rod(f"給湯器の管・{n}",(x+dx,-4.105+dy,dz),(x+dx,-4.105+dy,1.285+dz),r,p); lathe(f"給湯器の管・{n}｜座",[(r+.014,0),(r+.012,.006)],(x+dx,-4.105+dy,dz),p)
        done.append(n+"の給湯器")
    M=[o for o in D.objects if o.type=="MESH" and base(o) in("メーター箱","検針窓","検針数字","電力量計","ビス","通気スリット") and 1.95<box(o)[0].x and box(o)[1].x<2.4 and 1.1<box(o)[0].z<1.7 and box(o)[1].y<-4]; S=.62
    if M and any(base(o)=="メーター箱" for o in M) and not has("101 電力量計","101電力量計","101 電気メータ","101 検針"):
        done.append("1階の電気メーター")
        for n,x in(("101",.300),("102",-3.300),("大家",3.900)):   # 小ぶりの同じ形
            T=Matrix.Translation((x,-4.077,-1.02))@Matrix.Diagonal((S,S,S,1))@Matrix.Translation((-2.164,4.055,-1.38))
            for o in M: q=copy(o); q.matrix_world=T@o.matrix_world
            tube(f"電気の管・{n}",[(x,-4.10,-1.14),(x,-4.10,-1.28),(x,-4.10,-1.345),(x+.004,-4.092,-1.372),(x+.012,-4.07,-1.38)],.010,p); lathe(f"電気の管・{n}｜座",[(.024,0),(.018,.006)],(x+.011,-4.076,-1.380),p,(0,-1,0)); rod(f"電気の管・上 {n}",(x,-4.10,-.90),(x,-4.10,-.62),.010,p)
    return "・".join(done) or None
def brackets():
    """宙に浮いていたガスのメーターを、管と受け金で壁に留める"""
    n=0; s=mat("亜鉛の受け金",(.40,.39,.36),.5,.7,.2); p=mat("ガス管",(.46,.44,.40),.5,.4,.2)
    for o in [o for o in D.objects if o.name.startswith("共同設備｜") and "ガスメータ本体" in o.name]:
        lo,hi=box(o); w=-4.056 if lo.z>0 else -4.073
        if any(q.name.startswith("設備｜ガスメータの受け") and abs(box(q)[0].x-lo.x)<.1 and abs(box(q)[0].z-lo.z)<.2 for q in D.objects): continue
        cube("ガスメータの受け｜棚",(lo.x+.012,lo.y+.02,lo.z-.005),(hi.x-.012,w,lo.z+.001),s,.001); cube("ガスメータの受け｜背",(lo.x+.02,w-.004,lo.z-.06),(hi.x-.02,w+.002,lo.z+.02),s,.001)
        for x in(lo.x+.034,hi.x-.034): rod("ガスメータの受け｜継手",(x,(lo.y+hi.y)/2,hi.z-.002),(x,(lo.y+hi.y)/2,hi.z+.020),.014,s); tube("ガスメータの受け｜管",[(x,(lo.y+hi.y)/2,hi.z+.01),(x,(lo.y+hi.y)/2,hi.z+.055),(x,(lo.y+hi.y)/2+.012,hi.z+.074),(x,w+.01,hi.z+.076)],.0095,p)
        n+=1
    return f"ガスメーターの受け金 {n}" if n else None
def mailbox():
    B=sorted([o for o in D.objects if base(o)=="冬至｜集合郵便受け"],key=lambda o:(-round(o.matrix_world.translation.z,1),o.matrix_world.translation.x))
    if len(B)!=6 or has("郵便受けの札"): return
    P=[box(o) for o in B]; lo=Vector([min(p[0][i] for p in P) for i in range(3)]); hi=Vector([max(p[1][i] for p in P) for i in range(3)]); m=next((m for m in B[0].data.materials if m),mat("亜鉛の受け金",(.40,.39,.36),.5))
    cube("郵便受けの枠｜背",(lo.x-.006,hi.y-.006,lo.z-.006),(hi.x+.006,hi.y+.006,hi.z+.006),m); cube("郵便受けの枠｜底",(lo.x-.008,lo.y+.012,lo.z-.010),(hi.x+.008,hi.y,lo.z+.001),m,.002); cube("郵便受けの枠｜中",(lo.x,lo.y+.004,P[3][1].z-.002),(hi.x,hi.y,P[0][0].z+.002),m); [cube("郵便受けの枠｜仕切り",(P[i][1].x-.0021,lo.y+.0065,lo.z),(P[i+1][0].x+.002,hi.y,hi.z),m) for i in(0,1)]
    r=cube("郵便受けの雨よけ",(lo.x-.02,lo.y-.045,hi.z+.004),(hi.x+.02,hi.y+.02,hi.z+.010),m,.002); r.data.transform(Matrix.Translation((0,hi.y,hi.z))@Matrix.Rotation(.07,4,"X")@Matrix.Translation((0,-hi.y,-hi.z)))
    for (a,b),n in zip(P,("201","202",None,"101","102","ooya")):
        if n: x=a.x+.085; cube("郵便受けの札入れ",(x-.050,a.y-.0035,a.z+.050),(x+.050,a.y+.001,a.z+.092),mat("くすんだ鋼",(.42,.41,.39),.35,1,.15),.001); face("郵便受けの札",(x,a.y-.0042,a.z+.071),(0,-1,0),.088,.033,f"fit_post_{n}.jpg")
    return "集合郵便受けの枠と札"
def antenna():
    if has("屋根のアンテナ") or not has("棟包み"): return
    s=mat("亜鉛の柱",(.44,.44,.42),.42,.9,.2); a=mat("くすんだアルミ",(.52,.52,.50),.36,1,.12); k=mat("黒い線",(.03,.03,.03),.6,0,0); x,y,z=1.15,-1.2,3.42; t=5.05; w=mat("控え線",(.40,.40,.38),.4,.9,0)
    for d in(-.16,.16): tube("屋根のアンテナ｜屋根馬",[(x+d*1.5,y-.26,z-.10),(x+d*.2,y,z+.20),(x+d*1.5,y+.26,z-.10)],.010,s,bend=False)
    rod("屋根のアンテナ｜柱",(x,y,z+.05),(x,y,t),.0125,s)
    for dx,dy in((-1.5,-1.3),(1.5,-1.3),(-1.5,1.3),(1.5,1.3)): rod("屋根のアンテナ｜控え線",(x,y,t-.55),(x+dx,y+dy,3.40-abs(dy)*.295),.0014,w,seg=5)
    u=Vector((.86,-.51,0)); q=Vector((-u.y,u.x,0)); c=Vector((x,y,t-.12)); rod("屋根のアンテナ｜腕",c-u*.42,c+u*.78,.0085,a)
    for i in range(14): p=c+u*(-.16+.066*i); l=.092-.0016*i; rod("屋根のアンテナ｜導波器",p-q*l,p+q*l,.0028,a,seg=6)
    for h in(-.13,-.065,.065,.13): p=c-u*.40+Vector((0,0,h)); rod("屋根のアンテナ｜反射器",p-q*.17,p+q*.17,.0028,a,seg=6)
    rod("屋根のアンテナ｜反射器の柱",c-u*.40-Vector((0,0,.15)),c-u*.40+Vector((0,0,.15)),.005,a); cube("屋根のアンテナ｜給電部",c-u*.20-Vector((.02,.02,.028)),c-u*.20+Vector((.02,.02,.008)),k,.004); tube("屋根のアンテナ｜線",[c-u*.20-Vector((0,0,.025)),c-u*.1-Vector((0,0,.09)),(x+.016,y+.01,t-.4),(x+.016,y+.01,z+.35),(x+.05,y+.16,z+.02),(x-.2,y+1.4,z-.36),(x-.6,y+3.2,z-.86),(.15,3.10,2.63)],.004,k); return "屋根のアンテナ"
def plates():
    """2 台の軽バンが同じ番号だった。別々にして、何も書いていなかった後ろにも"""
    n=0
    for i,s in enumerate(("",".001")):
        f,b=D.objects.get("登録番号"+s),D.objects.get("後ナンバー"+s)
        if not f or not b: continue
        c=f.users_collection[0]; lo,hi=box(f); face("車の番号",(hi.x+.0006,(lo.y+hi.y)/2,(lo.z+hi.z)/2),(1,0,0),.330,.165,f"fit_plate_{i}.jpg",c,.4); drop([f]); lo,hi=box(b); face("車の番号・後ろ",(lo.x-.0012,(lo.y+hi.y)/2,(lo.z+hi.z)/2),(-1,0,0),.330,.165,f"fit_plate_{i}.jpg",c,.4); n+=1
    return "車の番号" if n else None
def wires():
    """空中で終わっていた電線を、柱から柱へ。東と西の端に、同じ柱を 1 本ずつ足す"""
    P=[o for o in D.objects if base(o)=="電柱" and o.type=="MESH"]; W=[o for o in D.objects if base(o)=="電線" and o.type=="CURVE" and box(o)[1].x-box(o)[0].x>15]
    if len(P)!=4 or not W: return
    c=coll("設備｜電柱"); Y=sorted({round(o.matrix_world.translation.y,1) for o in P})
    for y in Y:
        L=sorted([o.matrix_world.translation.x for o in P if abs(o.matrix_world.translation.y-y)<.1]); a,b=L; d=b-a
        S=[o for o in D.objects if o.type in("MESH","CURVE") and o.users_collection and o.users_collection[0].name=="EXTERIOR" and base(o) in("電柱","バンド","腕金","碍子","足場釘","番号札") and abs((box(o)[0].x+box(o)[1].x)/2-a)<.35 and box(o)[0].y>y-1.1 and box(o)[1].y<y+1.1]
        for o in S: copy(o,-d,0,0,c); copy(o,2*d,0,0,c)
        for o in [o for o in D.objects if base(o)=="架線" and o.type=="CURVE" and abs(box(o)[0].x-a)<.3 and abs((box(o)[0].y+box(o)[1].y)/2-y)<1.2]: copy(o,-d,0,0,c)
        top=max(box(o)[1].z for o in P); z=top-.42; X=[a-d,a,b,b+d]; s=mat("赤さびの金具",(.22,.12,.08),.7,.4,.3); w=mat("碍子の白",(.72,.71,.66),.25); k=mat("黒い線",(.03,.03,.03),.6,0,0)   # 柱の上が空だったので、高圧線を渡す
        for x in X:
            cube("高圧の腕金",(x-.045,y-.86,z),(x+.045,y+.86,z+.075),s,.004,c); lathe("柱の頭のふた",[(.142,-.05),(.142,.01),(.10,.03),(0,.035)],(x,y,top),mat("柱のふた",(.30,.30,.28),.7),c=c)
            for q in(-.76,-.42,.76): lathe("高圧の碍子",[(.012,0),(.012,.05),(.050,.06),(.030,.09),(.045,.10),(.022,.13),(.018,.15)],(x,y+q,z+.07),w,c=c,seg=16)
        for x,x2 in zip(X,X[1:]):
            for q in(-.76,-.42,.76): tube("高圧線",[(x+(x2-x)*t,y+q,z+.215-.30*4*t*(1-t)) for t in(0,.15,.35,.5,.65,.85,1)],.0062,k,c)
        if y<0: rod("支線",(X[0]-.10,y,z-.9),(X[0]-2.25,y,-3.0),.0065,mat("控え線",(.40,.40,.38),.4,.9,0),c,8); u=Vector((-2.15,0,-3.0-(z-.9))).normalized(); rod("支線の黄色い覆い",Vector((X[0]-2.25,y,-3.0))-u*.10,Vector((X[0]-2.25,y,-3.0))-u*2.1,.026,mat("支線の黄",(.66,.47,.06),.45),c)
    drop(W); hang=[o for o in D.objects if base(o)=="引込" and o.type=="CURVE" and box(o)[1].x>9]; drop(hang)   # 建物のない所へ伸びていた引込線
    s=mat("赤さびの金具",(.22,.12,.08),.7,.4,.3); w=mat("碍子の白",(.72,.71,.66),.25)
    for o in [o for o in D.objects if base(o)=="変圧器" and o.type=="MESH"]:   # 柱から離れていた変圧器を、腕金と帯で留める
        lo,hi=box(o); m=(lo+hi)/2; p=min(P,key=lambda q:(q.matrix_world.translation.xy-m.xy).length).matrix_world.translation; e=1 if m.x>p.x else -1
        for z in(lo.z+.10,hi.z-.12): cube("変圧器の腕金",(min(p.x+.10*e,m.x-.02*e),m.y-.05,z),(max(p.x+.10*e,m.x-.02*e),m.y+.05,z+.045),s,.004,c); lathe("変圧器の帯",[(.146,0),(.146,.045)],(p.x,p.y,z),s,c=c)
        for a in(-.11,0,.11): lathe("変圧器の碍子",[(.026,0),(.018,.03),(.028,.045),(.014,.075),(.010,.09)],(m.x+.05*e,m.y+a,hi.z-.004),w,c=c,seg=14)
    I=[o for o in D.objects if base(o)=="引込" and o.type=="CURVE" and box(o)[0].y>3.5]   # ベランダの庇へ来る線の受け
    if I: x=max(box(o)[1].x for o in I)-.01; cube("引込の受け｜腕",(x-.02,4.02,2.52),(x+.02,4.20,2.555),s,.003,c); cube("引込の受け｜柱",(x-.018,4.165,2.54),(x+.018,4.20,2.80),s,.003,c); [lathe("引込の受け｜碍子",[(.020,-.022),(.012,-.008),(.012,.008),(.020,.022)],(x,4.19,z),w,(1,0,0),c,14) for z in(2.60,2.68,2.755)]
    return "電線の端の柱と変圧器の腕金"
def mirror():
    """曲がり角の先が見えない道に、カーブミラー"""
    if basho.new() or has("カーブミラー","道路反射鏡") or "外｜道と駐車場" not in D.collections: return      # 新しい土地では、道の物は街のコードだけが作る
    x,y,g=19.0,-5.15,-3.02; o=mat("橙の柱",(.62,.24,.05),.45,0,.2); rod("カーブミラー｜柱",(x,y,g),(x,y,g+3.25),.038,o,seg=20); lathe("カーブミラー｜根元",[(.16,0),(.16,.06),(.05,.075)],(x,y,g),mat("根元の土台",(.42,.41,.38),.9)); d=Vector((-.62,-.76,-.16)).normalized(); c=Vector((x,y,g+2.72))+d*.13
    lathe("カーブミラー｜鏡",[(.30,.0),(.24,.026),(.16,.046),(.08,.057),(0,.061)],c,mat("曇りかけの鏡",(.80,.82,.80),.05,1,.05),d,seg=40); lathe("カーブミラー｜縁",[(.295,-.02),(.325,-.012),(.325,.012),(.297,.006)],c,o,d,seg=40); lathe("カーブミラー｜背",[(.30,.02),(.24,.05),(0,.06)],c,o,-d,seg=30); rod("カーブミラー｜腕",(x,y,g+2.72),c,.018,o)
    h=cube("カーブミラー｜ひさし",(-.27,-.02,.300),(.27,.14,.306),o,.002); h.data.transform(Matrix.Translation(c)@Vector((0,1,0)).rotation_difference(Vector((d.x,d.y,0))).to_matrix().to_4x4()); return "カーブミラー"
def faces():
    """面がぴったり重なって、ちらつく所を 3 mm ずらす"""
    n=0
    for name,ax,at,side in(("冬至｜和室仕切り.001",0,0,-1),):
        o=D.objects.get(name)
        if not o or o.type!="MESH": continue
        o.data=o.data.copy(); I=o.matrix_world.inverted()
        for v in o.data.vertices:
            w=o.matrix_world@v.co
            if abs(w[ax]-at)<.002: w[ax]+=.003*side; v.co=I@w; n+=1
    for o in [o for o in D.objects if base(o)=="ドア枠" and o.type=="MESH" and o.dimensions.x>.8]:   # 戸枠の角で、たての枠と横の枠の面が重なって黒く抜ける
        o.data=o.data.copy(); I=o.matrix_world.inverted(); lo,hi=box(o); m=(lo.y+hi.y)/2
        for v in o.data.vertices: w=o.matrix_world@v.co; w.y+=.0016*(1 if w.y>m else -1); v.co=I@w
        n+=1
    return f"重なった面 {n}" if n else None
ALL=[aircon,alarms,television,lampbody,stains,walls,peep,door,knob,switches,kettle,memos,windows,bath,washer,partition,extinguisher,heaters,brackets,mailbox,antenna,plates,wires,mirror,faces]
def reveal():
    """隠れたコレクションの物は位置が計算されないので、作業のあいだだけ見えるようにする。戻す関数を返す"""
    L=[]; st=[bpy.context.view_layer.layer_collection]
    while st: l=st.pop(0); L.append((l,l.exclude,l.hide_viewport,l.collection.hide_viewport)); st+=list(l.children)
    for l,e,h,c in L:
        if e: l.exclude=False
        l.hide_viewport=False; l.collection.hide_viewport=False
    bpy.context.view_layer.update()
    def back():
        for l,e,h,c in L:
            l.collection.hide_viewport=c; l.hide_viewport=h
            if e: l.exclude=True
        bpy.context.view_layer.update()
    return back
def fit():
    back=reveal(); done=[]; bad=[]
    for f in ALL:
        try:
            r=f(); bpy.context.view_layer.update()
            if r: done.append(r)
        except Exception as e:   # 1 つ失敗しても、撮影は止めない
            import traceback; bad.append(f"{f.__name__}: {type(e).__name__} {e} {traceback.extract_tb(e.__traceback__)[-1].lineno}")
    for c,ks in(("家具_テレビ",("地上波の受信機",)),("FURNITURE",("やかん","歯みがき","歯ブラシ","石けん","替えの巻紙","洗面器","風呂の腰掛け","便所の刷毛","洗濯機"))):   # 建物の設備ではなく、住人の持ち物
        t=D.collections.get(c)
        for o in list(coll().objects) if t else []:
            if o.name.startswith(tuple("設備｜"+k for k in ks)) and "蛇口" not in o.name: coll().objects.unlink(o); t.objects.link(o)
    back(); print("INFO done 設備:",len(coll().all_objects),done,flush=True)
    if bad: print("Error 設備で飛ばしたもの:",bad,flush=True)
