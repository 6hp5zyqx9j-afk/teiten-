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
def _set(name,x,y,z,a,size,flip=False):
    if not has(name): return None
    o=bpy.data.objects.new("置いた｜"+name,None); o.instance_type="COLLECTION"; o.instance_collection=READY[name]; (bpy.data.collections.get("TOWN") or bpy.context.scene.collection).objects.link(o)
    o.location=(x,y,z); o.rotation_euler=(0,0,a); o.scale=(-size if flip else size,size,size); return o
def put(name,x,y,face=1,turn=0,size=1): return _set(name,*city.warp(x,y),city.G,city.turn(x,y)+(0 if face>0 else math.pi)+turn,size)
def on(P,name,x,y,z=0,turn=0,size=1,flip=False): return _set(name,*P.p(x,y,z),math.atan2(P.s,P.c)+turn,size,flip)      # P（kit.Put や michi.Way）の敷地の座標で置く。車など、部品の中で使う
# ---- 受け取った形の色と汚れ
def _base(m):
    t=m.node_tree if m and m.use_nodes else None; b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None) if t else None; return t,b
def _streak(t,sx,sz,lo,hi):
    """たてに流れる、むらのある 0〜1"""
    g=t.nodes.new("ShaderNodeNewGeometry"); s=t.nodes.new("ShaderNodeVectorMath"); s.operation="MULTIPLY"; s.inputs[1].default_value=(sx,sx,sz); n=t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=1; n.inputs["Detail"].default_value=6; r=t.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value=lo; r.inputs[2].default_value=hi
    t.links.new(g.outputs["Position"],s.inputs[0]); t.links.new(s.outputs[0],n.inputs["Vector"]); t.links.new(n.outputs[0],r.inputs[0]); return r.outputs[0]
def _mix(t,b,fac,color,most):
    """いまの色に、color を fac の分だけ重ねる"""
    i=b.inputs["Base Color"]; k=t.nodes.new("ShaderNodeMath"); k.operation="MULTIPLY"; k.inputs[1].default_value=most; t.links.new(fac,k.inputs[0]); x=t.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; x.inputs[7].default_value=(*color,1); t.links.new(k.outputs[0],x.inputs[0])
    if i.links: t.links.new(i.links[0].from_socket,x.inputs[6])
    else: x.inputs[6].default_value=i.default_value[:]
    t.links.new(x.outputs[2],i)
def rust(name,key="塗装"):
    """塗った所に、薄い雨だれと錆を1回だけ足す"""
    if not has(name) or NOTE.get(name+"_錆"): return
    k=0
    for m in {s.material for o in READY[name].all_objects if o.type=="MESH" for s in o.material_slots if s.material and key in s.material.name}:
        t,b=_base(m)
        if b: _mix(t,b,_streak(t,2.6,.22,.50,.72),(.11,.10,.09),.45); _mix(t,b,_streak(t,3.7,.45,.60,.70),(.21,.075,.025),.7); k+=1
    NOTE[name+"_錆"]=f"{k}つの材質"; json.dump(NOTE,open("parts.json","w"),ensure_ascii=False)
def colors(name,key,table):
    """塗装の色だけを変えた写しを作り、その名前を返す。形は同じ物を使い回すので軽い"""
    if not has(name): return []
    out=[]; D=bpy.data
    for n,c in table.items():
        q=f"{name}｜{n}"; out.append(q)
        if q in READY: continue
        col=D.collections.new(q); pair={}; paint={}
        for o in READY[name].all_objects:
            w=o.copy(); pair[o]=w; col.objects.link(w)
            for i,s in enumerate(o.material_slots):
                if not s.material or key not in s.material.name: continue
                if s.material not in paint:
                    m=paint[s.material]=s.material.copy(); t,b=_base(m)
                    if b: [t.links.remove(l) for l in list(b.inputs["Base Color"].links)]; b.inputs["Base Color"].default_value=(*c,1); _mix(t,b,_streak(t,1.7,1.1,.45,.75),tuple(x*.55+.05 for x in c),.35)
                w.material_slots[i].link="OBJECT"; w.material_slots[i].material=paint[s.material]
        for o,w in pair.items():
            if o.parent in pair: w.parent=pair[o.parent]; w.matrix_parent_inverse=o.matrix_parent_inverse
        READY[q]=col; NOTE[q]=f"色ちがい（{len(paint)}つの材質）"
    json.dump(NOTE,open("parts.json","w"),ensure_ascii=False); return out
