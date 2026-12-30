"""昼の光: 時刻、季節、天気で、太陽の向きと高さ、色、明るさを変える。モデルの昼の明かり（LIGHTS_DAY）を晴れた昼として扱い、そこからの差だけを付ける"""
import bpy,math,datetime,mathutils,os,across,basho
BEAM=float(os.environ.get("BEAM","15"))
D=bpy.data; BASE={}; EAST=-1   # 夕方の太陽が、棚のある壁の反対側（+x）に来る
SUNS=("Sun",); FAR=("線路の直射",); WARM=("対岸の照り返し","襖からの返り","台所の返り","土間の返り","枕元の返り")
mix=lambda a,b,t:[x+(y-x)*t for x,y in zip(a,b)]; clip=lambda x,a=0.,b=1.: max(a,min(b,x))
def keep():
    c=D.collections.get("LIGHTS_DAY")
    for o in D.objects:   # 窓ガラスが日差しの影を作ってしまうので、ガラスだけ影を落とさない
        if o.type=="MESH" and o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name.startswith("窓ガラス"): o.visible_shadow=False
    if c and not D.objects.get("道の空"):   # 北側の道と外廊下に届く、空の明るさ
        p,w,h=basho.at("道の空"); l=D.lights.new("道の空","AREA"); l.shape="RECTANGLE"; l.size=w; l.size_y=h; l.energy=float(os.environ.get("ROAD","2600")); l.color=(.86,.93,1); o=D.objects.new("道の空",l); o.location=p; c.objects.link(o); o.visible_camera=False
    L=[o for o in c.all_objects if o.type=="LIGHT"] if c else []; print("done 昼の明かり",[(o.name,round(o.data.energy,1)) for o in L],"明かり以外",[o.name for o in c.all_objects if o.type!="LIGHT"] if c else None)
    two_floors(); link()
    for o in L: BASE[o.name]=(o.data.energy,tuple(o.data.color),tuple(o.rotation_euler))
ROOF=2.62
def vis_on(n):
    c=D.collections[n]; c.hide_render=c.hide_viewport=False
    def walk(l):
        if l.collection==c: l.exclude=False; l.hide_viewport=False
        for k in l.children: walk(k)
    walk(bpy.context.view_layer.layer_collection)
def two_floors():
    """向かいの建物を 2 階建てにする。3 階の窓や手すりを外し、外壁を切り下げて、屋上のふちと給水タンクを載せる"""
    if not basho.at("向かい"): return
    if D.collections.get("向かい_屋上"): vis_on("向かい_屋上"); print("done 向かいの2階建てはモデルのものを使う",flush=True); return   # モデル側で作られたら、こちらでは作らない
    n=0
    for o in list(D.objects):
        if o.type not in("MESH","CURVE") or (o.type=="MESH" and not o.data.vertices): continue
        b=[o.matrix_world@mathutils.Vector(v) for v in o.bound_box]; y0,y1,z0,z1=min(v.y for v in b),max(v.y for v in b),min(v.z for v in b),max(v.z for v in b)
        if y0<9.8 or y1>14: continue
        if z0>2.4: D.objects.remove(o,do_unlink=True); n+=1
        elif z1>ROOF and o.type=="MESH":
            I=o.matrix_world.inverted(); o.data=o.data.copy()
            for v in o.data.vertices:
                w=o.matrix_world@v.co
                if w.z>ROOF: w.z=ROOF; v.co=I@w
    wall=D.materials.get("モルタル雨垂れ"); metal=D.materials.get("赤錆"); L=D.collections["EXTERIOR"]
    def box(name,lo,hi,m):
        me=D.meshes.new(name); me.from_pydata([(x,y,z) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); m and me.materials.append(m); o=D.objects.new(name,me); L.objects.link(o); return o
    box("向かい屋上｜ふち",(-15.1,10.62,ROOF-.16),(15.1,11.3,ROOF+.10),wall); box("向かい屋上｜階段室",(-8.6,11.6,ROOF),(-6.2,13.4,ROOF+1.7),wall); box("向かい屋上｜給水タンク",(4.3,11.7,ROOF+.35),(5.8,12.9,ROOF+1.55),wall)
    for x in(-13,-4.9,-.6,2.7,7.6,12): box("向かい屋上｜柵",(x,10.7,ROOF),(x+.04,10.74,ROOF+.75),metal)
    for z in(.4,.72): box("向かい屋上｜柵",(-15,10.705,ROOF+z),(15,10.735,ROOF+z+.035),metal)
    print("done 向かいを2階建てに:",n,"個を外した",flush=True)
def link():
    """太陽は 1 つ。本当の高さと向きで差し、向かいの 2 階建ての影も本当の形で落ちる"""
    sun=D.objects.get("Sun")
    if sun:   # 窓ガラスは影を落とさないまま。家の中だけにある昼の明かりは触らない
        sun.data.use_shadow=True
def sunset(iso):   # ウィジェットの sun() と同じ式
    d=datetime.date.fromisoformat(iso); n=d.timetuple().tm_yday-1; c=math.cos(2*math.pi*(n-172)/365); return round((5.55-1.2*c)*60),round((17.75+1.2*c)*60),n
def sunpos(n,H):   # H: 南中からの時角（度）。y が南、x が西
    d=math.radians(23.44*math.cos(2*math.pi*(n-172)/365)); f=math.radians(35.68); H=math.radians(H)
    return mathutils.Vector((-math.cos(d)*math.sin(H)*EAST,math.sin(f)*math.cos(d)*math.cos(H)-math.cos(f)*math.sin(d),max(.02,math.sin(f)*math.sin(d)+math.cos(f)*math.cos(d)*math.cos(H)))).normalized()
def apply(iso,minute,cloud,sky,cam="CAM01"):
    """minute が None なら真昼。返り値は、部屋の明かりをつけたくなる暗さかどうか"""
    cloud=max(cloud or 0,{"雨":1,"台風":1,"雪":.95}.get(sky,0))   # 雨や雪の日は、予報の雲量が少なくても日は差さない
    S=bpy.context.scene; rise,sett,n=sunset(iso); noon=(rise+sett)/2; t=noon if minute is None else clip(minute,rise+2,sett-2); h=(t-noon)/((sett-rise)/2)   # -1 日の出 … 1 日の入り
    top=54.3+23.4*math.cos(2*math.pi*(n-172)/365); el=max(2.5,top*math.cos(h*math.pi/2)); bright=clip(math.sin(math.radians(el))/math.sin(math.radians(top)))**.55
    gold=clip(1-(el-2.5)/15)**1.2*(1-cloud); dusk=clip(1-(el-2.5)/7)
    dim={"雨":.36,"台風":.22,"雪":.80}.get(sky,1-.38*cloud); az=math.radians(62*h); T=.24+.76*bright; F=T*dim
    for name,(e,c,r) in BASE.items():
        o=D.objects.get(name)
        if not o: continue
        k=name.split(".")[0]
        if k in SUNS or k in FAR:
            o.data.energy=e*(1-cloud)**1.6*(.30+.85*bright)*(1.25 if k in SUNS else 1); o.data.color=mix(c,(1,.47,.17),gold*.92)
            if k in SUNS: o.rotation_euler=(math.radians(90-min(el,52)),0,math.pi-az)
        else:
            o.data.energy=e*F*(1+.35*gold if k in WARM else 1); col=mix(c,(.83,.88,.94),cloud*.8); o.data.color=mix(mix(col,(1,.60,.33),min(1,gold*(1.05 if k in WARM else .62))),(.50,.62,1),dusk*(.10 if k in WARM else .38)*(1-.5*gold))
    o=D.objects.get("Sun"); clear=0
    if o:   # 部屋、ベランダ、線路、外廊下、道に、同じ太陽が本当の向きで差す（東京の緯度。窓は南向き）
        q=sunpos(n,(t-noon)/4); o.rotation_euler=q.to_track_quat("Z","Y").to_euler(); o.data.angle=math.radians(.6); clear=(1-cloud)**2
        o.data.energy=BEAM*clear*(.35+.65*bright)*(1 if minute is not None else .6); o.data.color=mix((1,.90,.74),(1,.40,.12),gold)
        for k2,v in(("線路の直射",.08),("対岸の照り返し",.42),("線路側の空",.42)):
            if k2 in BASE: D.objects[k2].data.energy*=1+(v-1)*clear
    across.apply(iso,minute,sky,cloud,dusk)
    bg=S.world.node_tree.nodes["Background"]; bg.inputs[1].default_value=.38*F
    S.view_settings.exposure=-math.log2(max(T,.12))*.20-math.log2(dim)*.95   # 監視カメラの自動露出ぶん。朝夕の暗さは残し、昼の雨や曇りの暗さは、カメラがほとんど取り戻す
    if cam in("CAM04","CAM05"): S.view_settings.exposure+=.55*(1-T)
    return sky in("雨","台風") and minute is not None and h>.25
def reset(): bpy.context.scene.view_settings.exposure=0; across.clear()
