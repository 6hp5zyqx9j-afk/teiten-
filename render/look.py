"""建物を外から見て、構造と周りを確かめる: python render/look.py <出力> <モデル>"""
import bpy,sys,math,os
from mathutils import Vector
OUT,R=sys.argv[1:3]; os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=R.rstrip("/")+"/Apartment_201.blend",load_ui=False,use_scripts=False); S=bpy.context.scene; D=bpy.data
print("INFO コレクション",[(c.name,len(c.all_objects)) for c in D.collections if c.name.startswith(("WORLD","外","EXT","EMPTY","向","2","1","大家"))])
WORLD=[c for c in D.collections if c.name.startswith("WORLD_")]
def tree(c,k=0):
    print("INFO 木","-"*k,c.name,len(c.objects),"隠" if c.hide_render else ""); [tree(x,k+1) for x in c.children]
[tree(c) for c in WORLD]
def lc(l):
    n=l.collection.name
    if any(l.collection==w or l.collection in w.children_recursive for w in WORLD):
        on=not(n.startswith("実家") or any(k in n for k in("暮らし","夜","昼","人","住","跡","WORLD_実家"))); l.exclude=False; l.hide_viewport=False; l.collection.hide_render=l.collection.hide_viewport=not on
    [lc(x) for x in l.children]
lc(bpy.context.view_layer.layer_collection)
bpy.context.view_layer.update()
big=[]
for o in D.objects:
    if o.type!="MESH" or not o.data.vertices: continue
    b=[o.matrix_world@Vector(v) for v in o.bound_box]; lo=[min(v[i] for v in b) for i in range(3)]; hi=[max(v[i] for v in b) for i in range(3)]; d=sorted(h-l for h,l in zip(hi,lo))
    if d[2]>2.5 and d[1]>.8 and abs(lo[0])<60: big.append((o.name,[round(x,1) for x in lo],[round(x,1) for x in hi],[c.name for c in o.users_collection],[s.material.name for s in o.material_slots if s.material][:1]))
for b in sorted(big,key=lambda b:(b[1][1],b[1][2])): print("INFO 大",*b)
W=S.world.node_tree.nodes["Background"]; W.inputs[0].default_value=(.75,.82,.95,1); W.inputs[1].default_value=.55
for o in D.objects:
    if o.type=="LIGHT": o.hide_render=True
l=D.lights.new("s","SUN"); l.energy=3; s=D.objects.new("s",l); S.collection.objects.link(s); s.rotation_euler=Vector((-.5,.7,.6)).to_track_quat("Z","Y").to_euler()
S.render.engine="CYCLES"; S.cycles.samples=12; S.cycles.use_denoising=True; S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=960,600,100; S.view_settings.exposure=0
S.render.film_transparent=False
c=D.objects.new("c",D.cameras.new("c")); S.collection.objects.link(c); S.camera=c; c.data.clip_end=500
V={"1_kita_road":((11,-10.2,3.4),(-1,-4.5,-1),80),"2_minami_track":((11,9.6,5.2),(-1,2,0),75),"3_ue":((0,2,42),(0,2,0),50),"4_yoko_nishi":((24,2,2),(0,2,0),50),"5_yoko_higashi":((-26,-3,4),(0,1,0),50),"6_road_me":((6,-9.5,-1.4),(-4,-6,-.6),75)}
for n,(p,t,f) in V.items():
    c.location=p; q=Vector(t)-Vector(p); c.rotation_euler=q.to_track_quat("-Z","Y").to_euler() if n[0]!="3" else (0,0,0); c.data.angle=math.radians(f); S.render.filepath=os.path.join(OUT,n+".png"); bpy.ops.render.render(write_still=True); print("INFO done",n,flush=True)
