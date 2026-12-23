"""昼の光: 時刻、季節、天気で、太陽の向きと高さ、色、明るさを変える。モデルの昼の明かり（LIGHTS_DAY）を晴れた昼として扱い、そこからの差だけを付ける"""
import bpy,math,datetime,mathutils,os
BEAM=float(os.environ.get("BEAM","3000"))
D=bpy.data; BASE={}
SUNS=("Sun",); FAR=("線路の直射",); WARM=("対岸の照り返し","襖からの返り","台所の返り","土間の返り","枕元の返り")
mix=lambda a,b,t:[x+(y-x)*t for x,y in zip(a,b)]; clip=lambda x,a=0.,b=1.: max(a,min(b,x))
def keep():
    c=D.collections.get("LIGHTS_DAY")
    for o in D.objects:   # 窓ガラスが日差しの影を作ってしまうので、ガラスだけ影を落とさない
        if o.type=="MESH" and o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name.startswith("窓ガラス"): o.visible_shadow=False
    L=[o for o in c.all_objects if o.type=="LIGHT"] if c else []; print("done 昼の明かり",[(o.name,round(o.data.energy,1)) for o in L],"明かり以外",[o.name for o in c.all_objects if o.type!="LIGHT"] if c else None)
    for o in L: BASE[o.name]=(o.data.energy,tuple(o.data.color),tuple(o.rotation_euler))
def beam():
    """向かいの建物に隠れて部屋まで届かない日差しの代わり。窓の外の近くから、太陽の向きに合わせて差し込む"""
    o=D.objects.get("差し込む日")
    if not o:
        l=D.lights.new("差し込む日","SPOT"); l.shadow_soft_size=.035; l.spot_size=math.radians(62); l.spot_blend=.25; o=D.objects.new("差し込む日",l); D.collections["LIGHTS_DAY"].objects.link(o)
    return o
def sunset(iso):   # ウィジェットの sun() と同じ式
    d=datetime.date.fromisoformat(iso); n=d.timetuple().tm_yday-1; c=math.cos(2*math.pi*(n-172)/365); return round((5.55-1.2*c)*60),round((17.75+1.2*c)*60),n
def apply(iso,minute,cloud,sky,cam="CAM01"):
    """minute が None なら真昼。返り値は、部屋の明かりをつけたくなる暗さかどうか"""
    cloud=max(cloud or 0,{"雨":1,"台風":1,"雪":.95}.get(sky,0))   # 雨や雪の日は、予報の雲量が少なくても日は差さない
    S=bpy.context.scene; rise,sett,n=sunset(iso); noon=(rise+sett)/2; t=noon if minute is None else clip(minute,rise+2,sett-2); h=(t-noon)/((sett-rise)/2)   # -1 日の出 … 1 日の入り
    top=54.3+23.4*math.cos(2*math.pi*(n-172)/365); el=max(2.5,top*math.cos(h*math.pi/2)); bright=clip(math.sin(math.radians(el))/math.sin(math.radians(top)))**.55
    gold=clip(1-(el-2.5)/15)**1.2*(1-cloud); dusk=clip(1-(el-2.5)/7)
    dim={"雨":.36,"台風":.22,"雪":.80}.get(sky,1-.38*cloud); az=math.radians(62*h); F=(.24+.76*bright)*dim
    for name,(e,c,r) in BASE.items():
        o=D.objects.get(name)
        if not o: continue
        k=name.split(".")[0]
        if k in SUNS or k in FAR:
            o.data.energy=e*(1-cloud)**1.6*(.30+.85*bright)*(1.25 if k in SUNS else 1); o.data.color=mix(c,(1,.47,.17),gold*.92)
            if k in SUNS: o.rotation_euler=(math.radians(90-min(el,52)),0,math.pi-az)
        else:
            o.data.energy=e*F*(1+.35*gold if k in WARM else 1); col=mix(c,(.83,.88,.94),cloud*.8); o.data.color=mix(mix(col,(1,.60,.33),min(1,gold*(1.05 if k in WARM else .62))),(.50,.62,1),dusk*(.10 if k in WARM else .38)*(1-.5*gold))
    o=beam(); e2=math.radians(clip(el,9,50)); a2=math.radians(48*h); q=(math.sin(a2)*math.cos(e2),math.cos(a2)*math.cos(e2),math.sin(e2)); R=3.4
    o.location=(1.35+q[0]*R,1.75+q[1]*R,.25+q[2]*R); o.rotation_euler=mathutils.Vector([-x for x in q]).to_track_quat("-Z","Y").to_euler(); o.data.energy=(BEAM if cam in("CAM01","CAM02") else 0)*(1-cloud)**2*(.35+.65*bright)*(1 if minute is not None else .5); o.data.color=mix((1,.90,.74),(1,.40,.12),gold)
    bg=S.world.node_tree.nodes["Background"]; bg.inputs[1].default_value=.38*F
    S.view_settings.exposure=-math.log2(max(F,.12))*.20   # 監視カメラの自動露出ぶん
    return sky in("雨","台風") and minute is not None and h>.25
def reset(): bpy.context.scene.view_settings.exposure=0
