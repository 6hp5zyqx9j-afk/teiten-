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
def build(near=1,reach=3):
    """near: 塀や草まで作るますの広さ。reach: 屋根と窓だけのますの広さ（1ます250m）"""
    if not basho.new(): return
    t0=time.time(); D=bpy.data; sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"town"))
    import city,build as B,michi; michi.LAMPS.clear()
    old=D.collections.get("TOWN")
    if old: old.name="モデルのTOWN"
    k=city.key(X,Y); L=min((l for l in city.chizu()["敷地"] if l.get("name")=="梨くんのアパート"),key=lambda l:abs(l["r"][0]-X)); n=0; tile=B.tile
    B.tile=lambda x,y,l,omit=():tile(x,y,l,(L["s"],))
    for q in sorted((a,b) for a in range(k[0]-reach,k[0]+reach+1) for b in range(k[1]-reach,k[1]+reach+1) if -8<=a<8 and -8<=b<8): n+=B.build([q],None if max(abs(q[0]-k[0]),abs(q[1]-k[1]))<=near else (99,99))
    B.tile=tile; c=D.collections["TOWN"]; m=frame()
    bpy.context.view_layer.update()
    for o in c.objects:
        if o.parent is None: o.matrix_world=m@o.matrix_world
    c.name="街"; lamps([m@Vector(q[:3]) for q in michi.LAMPS],[q[3] for q in michi.LAMPS]); w=train() if RAIL else 0
    for q,k in LIT.items(): (x:=D.materials.get("街｜"+q)) and glow(x,k,3.1)
    for q,k in(("街灯",14),("灯具",5)): (x:=D.materials.get("街｜"+q)) and glow(x,k)
    night(False); bpy.context.view_layer.update(); print("done 街:",n,"三角形",len(c.objects),"個 列車",w,round(time.time()-t0,1),"秒",flush=True)
