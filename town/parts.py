"""dotsくんが Blender で作った街の形（iCloud の Town_○○.blend）を並べる。中のコレクション TOWN_名前 が1つの形。原点が敷地の中心、+Y が道の側、Z=0 が地面
   使い方: import parts; parts.has("TOWN_給水塔") / parts.put("TOWN_給水塔",x,y,face=1,turn=0,size=1) / parts.on(P,"TOWN_車",x,y)。同じ形をいくつ並べても軽い。届いていなければ何もしない"""
import bpy,os,glob,math,json,city
DIR=os.environ.get("TOWN_PARTS","model"); LIMIT=300000; READY=None; NOTE={}
def load():
    global READY
    if READY is not None: return READY
    READY={}; D=bpy.data
    for f in sorted(glob.glob(os.path.join(DIR,"Town_*.blend"))):
        n=os.path.basename(f)
        try:
            with D.libraries.load(f,link=False) as (a,b): b.collections=[c for c in a.collections if c.startswith("TOWN_") and c not in READY]
            if not b.collections: NOTE[n]="TOWN_ で始まるコレクションがありません"
            for c in b.collections:
                for o in list(c.all_objects):
                    if o.type not in("MESH","CURVE","EMPTY","FONT"): D.objects.remove(o,do_unlink=True)      # ライト、カメラなどは外す
                k=sum(len(p.vertices)-2 for o in c.all_objects if o.type=="MESH" for p in o.data.polygons)
                if not 0<k<=LIMIT: NOTE[c.name]=f"使えません: 三角形 {k}（1〜{LIMIT}）"
                else: READY[c.name]=c; NOTE[c.name]=f"使えます: 三角形 {k}"
        except Exception as e: NOTE[n]="読めません: "+type(e).__name__
    for l in list(D.libraries): D.libraries.remove(l)
    json.dump(NOTE,open("parts.json","w"),ensure_ascii=False); return READY
def has(name): return name in load()
def _set(name,x,y,z,a,size):
    if not has(name): return None
    o=bpy.data.objects.new("置いた｜"+name,None); o.instance_type="COLLECTION"; o.instance_collection=READY[name]; (bpy.data.collections.get("TOWN") or bpy.context.scene.collection).objects.link(o)
    o.location=(x,y,z); o.rotation_euler=(0,0,a); o.scale=(size,)*3; return o
def put(name,x,y,face=1,turn=0,size=1): return _set(name,*city.warp(x,y),city.G,city.turn(x,y)+(0 if face>0 else math.pi)+turn,size)
def on(P,name,x,y,z=0,turn=0,size=1): return _set(name,*P.p(x,y,z),math.atan2(P.s,P.c)+turn,size)      # P（kit.Put や michi.Way）の敷地の座標で置く。車など、部品の中で使う
