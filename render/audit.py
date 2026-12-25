"""世界の点検: 撮影と同じ状態の部屋と建物を、いろいろな所から撮り、浮き・重なり・材質の抜けを調べる
   python render/audit.py <出力> <予定表> <モデル> <何番/いくつ> [場面] [見る所の組]"""
import sys,os,math,json,collections,random
A=sys.argv[:]; sys.argv=["shoot"]+A[1:5]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import shoot,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S,D=shoot.S,shoot.D; OUT=A[1]; SH=shoot.SHARD; SCENE=(A[5] if len(A)>5 and A[5] else "2026-12-26/c1_empty_day~240"); SETS=(A[6] if len(A)>6 and A[6] else "all").split(",")
shoot.P=json.load(open(A[2])); d,n=SCENE.split("/"); sc,_,day,slot,act=shoot.scene_of(d,n); shoot.setup(sc,day); os.makedirs(OUT,exist_ok=True)
V={ # 名前: 目の位置, 見る所, 画角
"room":{"r1_tv":((3.2,.5,1.5),(0,1.5,.7),80),"r2_window":((1.8,.25,1.5),(1.8,2.7,1.1),85),"r3_futon":((.6,1.3,1.5),(3.6,1.4,.9),85),"r4_inner":((1.8,2.35,1.5),(1.8,0,1.1),85),"r5_ceiling":((1.8,1.3,.4),(1.8,1.36,2.4),100),"r6_kotatsu":((2.3,.55,1.05),(1.1,1.45,.35),60),"r7_tvclose":((1.35,1.75,.95),(.2,2.2,.6),65),"r8_corner":((2.3,1.5,1.4),(3.55,.05,.8),75)},
"kitchen":{"k1_long":((1.0,-.25,1.5),(.9,-3.9,.9),80),"k2_sink":((1.75,-1.3,1.5),(0,-1.3,.95),85),"k3_wall":((.45,-1.5,1.5),(2,-1.6,1.1),90),"k4_ceiling":((1.0,-1.6,.6),(1.0,-1.66,2.4),105),"k5_fridge":((1.6,-2.6,1.4),(.2,-2.7,.7),75),"k6_stove":((1.3,-.7,1.35),(.2,-.6,.9),65),"e1_door":((1.0,-2.5,1.5),(1.0,-4,.9),85),"e2_inside":((.95,-3.85,1.6),(1,-1.5,.9),85),"e3_genkan":((1.1,-2.9,1.5),(1.0,-3.8,0),75)},
"bath":{"b1_in":((2.2,-1.9,1.6),(3.5,-3.4,.6),90),"b2_back":((3.45,-3.7,1.8),(2.2,-.8,.5),90),"b3_ceiling":((2.8,-2.4,.5),(2.8,-2.46,2.4),100),"b4_toilet":((3.4,-2.2,1.6),(2.4,-.6,.4),90),"b5_vanity":((2.9,-1.0,1.5),(2.8,-3.8,.9),90)},
"balcony":{"v1_west":((.35,3.35,1.5),(3.5,3.3,.7),85),"v2_east":((3.3,3.35,1.5),(0,3.3,.7),85),"v3_wall":((1.8,3.9,1.45),(1.8,2.7,1.1),95),"v4_eave":((1.8,3.3,.6),(1.8,3.36,2.6),100),"v5_out":((1.8,3.2,1.5),(1.8,10,-1),80)},
"corridor":{"c1_door":((1.0,-5.4,1.5),(1.0,-4,1.15),95),"c2_east":((2.6,-4.8,1.55),(-6,-4.8,1.1),70),"c3_west":((-1.5,-4.8,1.55),(6,-4.8,1.0),70),"c4_ceiling":((1,-4.8,.5),(1,-4.86,2.6),100),"c5_202":((-2.2,-5.4,1.5),(-2.2,-4,1.15),95),"c6_landing":((-5.0,-4.8,1.5),(-6.6,-3.0,.2),85)},
"outside":{"o1_stairs":((-4.6,-6.6,-1.4),(-6.0,-3.4,-.9),80),"o2_posts":((-4.5,-5.35,-1.5),(-4.5,-4.1,-1.75),75),"o3_front":((1,-8.6,-.6),(1,-4,-.2),95),"o4_frontwest":((9.5,-8.2,-1.2),(4,-4,-.6),80),"o5_roof":((-3,-13,8.5),(1,0,2.5),65),"o6_south":((1.8,9.4,-.4),(1.8,3,-.2),90),"o7_yard":((6.5,4.4,-1.5),(-3,3.0,-2.2),80),"o8_van":((-5.6,-7.4,-1.6),(-2.6,-7.7,-2.3),75),"o9_track":((-7,6.5,-1.6),(8,6.6,-2.2),75),"oa_opp":((1,8.6,-1.2),(1.5,11,-.3),95),"ob_gate":((3,-5.0,1.5),(5.2,-4.7,.9),80),"oc_eastend":((-10,-7,-1.5),(-20,-7,-1.2),80),"od_westend":((14,-7,-1.5),(24,-7,-1.2),80),"oe_gable":((13,-1,1.5),(7,0,0),70)}}
def shown(o): return o.type in("MESH","CURVE","FONT") and not o.hide_render and o.visible_get() and o.visible_camera
if SH[0]==0 and "nocheck" not in SETS:   # 自動の点検。結果はファイルに書く
    LOG=open(os.path.join(OUT,"check.txt"),"w")
    def say(*a): LOG.write(" ".join(map(str,a))+"\n"); LOG.flush()
    dg=bpy.context.evaluated_depsgraph_get(); BOX={}; R=random.Random(3)
    for o in D.objects:
        if not shown(o): continue
        b=[o.matrix_world@Vector(v) for v in o.bound_box]; lo=[min(v[i] for v in b) for i in range(3)]; hi=[max(v[i] for v in b) for i in range(3)]
        if lo[0]>-11 and hi[0]<13 and lo[1]>-12 and hi[1]<14: BOX[o.name]=(o,lo,hi)
    say("INFO 数",len(BOX))
    # 何がどこにあるか（同じ名前はまとめる）
    def area(c):
        x,y,z=c
        if 0<=x<=3.6 and 0<=y<=2.75 and z>-.1: return "居間"
        if 0<=x<=2.02 and -4<=y<0 and z>-.1: return "台所と玄関"
        if 2.02<x<=3.6 and -4<=y<0 and z>-.1: return "水回り"
        if -.1<=x<=3.7 and 2.7<y<=4.2 and z>-.1: return "ベランダ"
        if y<-3.95 and y>-5.7 and z>-.1: return "外廊下"
        return "外"
    G=collections.defaultdict(lambda: collections.defaultdict(list))
    for k,(o,lo,hi) in BOX.items(): G[area([(l+h)/2 for l,h in zip(lo,hi)])][k.split(".")[0]].append((lo,hi))
    for a in G:
        say("INFO 一覧 ##",a,len(G[a]))
        for k,L in sorted(G[a].items()): say("INFO 一覧",a,k,len(L),[round(x,2) for x in L[0][0]],[round(x,2) for x in L[0][1]])
    # 浮いている物: 外形が触れそうな相手とだけ、表面どうしの近さを測り、大きな物（壁や床）までたどれないもの
    import time; T0=time.time(); NEAR={k:v for k,v in BOX.items() if v[1][0]>-7.5 and v[2][0]<8 and v[1][1]>-9.2 and v[2][1]<4.8 and v[0].type=="MESH"}; TREE={}; PTS={}
    def tree(k):
        if k not in TREE: o=NEAR[k][0]; TREE[k]=BVHTree.FromObject(o,dg); 
        return TREE[k]
    def near(k,x,gap=.012):
        o,q=NEAR[k][0],NEAR[x][0]
        if k not in PTS: e=o.evaluated_get(dg); m=e.to_mesh(); M=e.matrix_world.copy(); vs=[M@v.co for v in m.vertices]; e.to_mesh_clear(); PTS[k]=(R.sample(vs,30) if len(vs)>30 else vs)+sorted(vs,key=lambda p:p.z)[:6]
        I=q.matrix_world.inverted(); sc=max(q.matrix_world.to_scale())
        try: t=tree(x)
        except Exception: return False
        return any(h[3] is not None and h[3]*sc<gap for h in (t.find_nearest(I@p) for p in PTS[k]))
    dims={k:max(h-l for l,h in zip(v[1],v[2])) for k,v in NEAR.items()}; big={k for k in NEAR if dims[k]>1.6}; link=collections.defaultdict(set); L=sorted(NEAR,key=lambda k:NEAR[k][1][0]); starts=[NEAR[k][1][0] for k in L]
    import bisect; W=max(dims.values())
    for k in NEAR:
        if k in big: continue
        _,lo,hi=NEAR[k]; g=.012
        for x in L[bisect.bisect_left(starts,lo[0]-W-g):bisect.bisect_right(starts,hi[0]+g)]:
            if x==k or x in link[k]: continue
            _,a,b=NEAR[x]
            if all(a[i]<hi[i]+g and b[i]>lo[i]-g for i in range(3)) and (near(k,x) or (dims[x]<=1.6 and near(x,k))): link[k].add(x); link[x].add(k)
    seen=set(big); st=list(big)
    while st:
        for x in link[st.pop()]:
            if x not in seen: seen.add(x); st.append(x)
    for k,(o,lo,hi) in sorted(NEAR.items()):
        if k in seen or dims[k]<.012: continue
        c=[(l+h)/2 for l,h in zip(lo,hi)]; ok,h,_n,_i,ob,_m=S.ray_cast(dg,Vector((c[0],c[1],lo[2]-.002)),Vector((0,0,-1)),distance=5)
        say("INFO 浮き",k,[round(x,2) for x in lo],[round(x,2) for x in hi],o.users_collection[0].name,"下まで",round(lo[2]-h.z,3) if ok else None,ob.name if ok else "")
    say("INFO 浮き調べ",len(NEAR),round(time.time()-T0),"秒")
    # 同じ位置で重なる面
    F=collections.defaultdict(list)
    for k,(o,lo,hi) in NEAR.items():
        if o.type!="MESH" or len(o.data.polygons)>500: continue
        M=o.matrix_world; N=M.to_3x3()
        for p in o.data.polygons:
            nn=(N@p.normal).normalized(); ax=max(range(3),key=lambda i:abs(nn[i]))
            if abs(nn[ax])<.9999: continue
            q=[M@o.data.vertices[i].co for i in p.vertices]; u=[i for i in range(3) if i!=ax]; r=(min(v[u[0]] for v in q),max(v[u[0]] for v in q),min(v[u[1]] for v in q),max(v[u[1]] for v in q))
            if (r[1]-r[0])*(r[3]-r[2])>.0008: F[(ax,nn[ax]>0,round(q[0][ax]*2500))].append((k,r,q[0][ax]))
    hit={}
    for (ax,s,_),L in F.items():
        if len(L)>700: continue
        for i,(a,r,z) in enumerate(L):
            for b,t,z2 in L[i+1:]:
                if a==b: continue
                w=min(r[1],t[1])-max(r[0],t[0]); h=min(r[3],t[3])-max(r[2],t[2])
                if w>.004 and h>.004 and w*h>.0012: hit[(a,b)]=max(hit.get((a,b),(0,))[0:1]+(w*h,)),"xyz"[ax],round(z,3),[round(max(r[0],t[0]),2),round(min(r[1],t[1]),2),round(max(r[2],t[2]),2),round(min(r[3],t[3]),2)]
    for (a,b),v in sorted(hit.items(),key=lambda x:-x[1][0])[:160]:
        ma,mb=[(q.material_slots[0].material.name if q.material_slots and q.material_slots[0].material else None) for q in(D.objects[a],D.objects[b])]
        if ma!=mb: say("INFO 重面",a,"|",b,round(v[0],4),*v[1:],ma,"|",mb)
    for k,(o,lo,hi) in BOX.items():
        if not o.material_slots or not any(q.material for q in o.material_slots): say("INFO 材質なし",k,[round(x,2) for x in lo],[round(x,2) for x in hi],o.users_collection[0].name)
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=800,520,100; S.cycles.samples=20; S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=88
c=D.objects.new("点検",D.cameras.new("点検")); S.collection.objects.link(c); S.camera=c; c.data.clip_start=.02; c.data.clip_end=300
l=D.lights.new("手元の明かり","POINT"); l.energy=float(os.environ.get("TORCH","14")); l.shadow_soft_size=.12; t=D.objects.new("手元の明かり",l); S.collection.objects.link(t)
if SH[0]==0 and "nocheck" not in SETS:
    for o in D.objects:
        if o.type=="LIGHT" and o.name in {x.name for c in("LIGHTS_ROOM","LIGHTS_BATH_201","LIGHTS_DAY","LIGHTS_HALL") if c in D.collections for x in D.collections[c].all_objects}: say("INFO 灯",o.name,o.data.type,[round(x,2) for x in o.matrix_world.translation],[round(x,2) for x in o.rotation_euler],round(o.data.energy,1),[c.name for c in o.users_collection])
        if o.name.startswith(("SPOT_","CAM0")): say("INFO 所",o.name,[round(x,2) for x in o.matrix_world.translation],[round(x,2) for x in o.matrix_world.to_euler()],round(math.degrees(o.data.angle)) if o.type=="CAMERA" else "")
    for n in("玄関ドア・閉","玄関ドア・開","洗濯物","通過する電車","冷蔵庫・開"):
        if n in D.collections: say("INFO 組",n,[(o.name,[round(x,2) for x in o.dimensions]) for o in D.collections[n].all_objects][:60])
X=[v.split(":") for v in SETS if v.count(":")==3]; V["自由"]={a:(tuple(map(float,b.split("/"))),tuple(map(float,c.split("/"))),float(d)) for a,b,c,d in X}; SETS=[v for v in SETS if v.count(":")!=3]+(["自由"] if X else [])
T=[(n,)+v for g in V for n,v in V[g].items() if "all" in SETS or g in SETS or n in SETS]
for n,p,q,f in T[SH[0]::SH[1]]:
    c.location=p; r=Vector(q)-Vector(p); c.rotation_euler=r.to_track_quat("-Z","Y").to_euler(); c.data.angle=math.radians(f); t.location=Vector(p)+Vector((0,0,.1)); t.hide_render=n[0]=="o" and n not in V["自由"]
    S.render.filepath=os.path.join(OUT,n+".jpg"); bpy.ops.render.render(write_still=True); print("INFO done",n,flush=True)
