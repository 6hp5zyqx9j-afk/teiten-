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
import town; town.fix()
W=S.world.node_tree.nodes["Background"]; W.inputs[0].default_value=(.75,.82,.95,1); W.inputs[1].default_value=.55
for o in D.objects:
    if o.type=="LIGHT": o.hide_render=True
l=D.lights.new("s","SUN"); l.energy=3; s=D.objects.new("s",l); S.collection.objects.link(s); s.rotation_euler=Vector((-.5,.7,.6)).to_track_quat("Z","Y").to_euler()
S.render.engine="CYCLES"; S.cycles.samples=12; S.cycles.use_denoising=True; S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=960,600,100; S.view_settings.exposure=0
S.render.film_transparent=False
c=D.objects.new("c",D.cameras.new("c")); S.collection.objects.link(c); S.camera=c; c.data.clip_end=500
MODE=os.environ.get("LOOK","walk")
dg=bpy.context.evaluated_depsgraph_get()
def box(o): b=[o.matrix_world@Vector(v) for v in o.bound_box]; return [round(min(v[i] for v in b),2) for i in range(3)],[round(max(v[i] for v in b),2) for i in range(3)]
A=[(o,)+box(o) for o in D.objects if o.type=="MESH" and o.data.vertices and not any(c.name.startswith(("実家","WEATHER","SEASON")) for c in o.users_collection)]
def pr(tag,f,n=14):
    for o,lo,hi in [a for a in A if f(*a)][:n]: print("INFO",tag,o.name,lo,hi,[c.name for c in o.users_collection])
pr("柱",lambda o,lo,hi: hi[2]-lo[2]>1.8 and max(hi[0]-lo[0],hi[1]-lo[1])<.45 and -12<lo[1]<-4.2,40)
pr("突き当たり",lambda o,lo,hi:"突き当たり" in o.name); pr("塀",lambda o,lo,hi:"塀" in o.name); pr("階段",lambda o,lo,hi:any(c.name=="外｜鉄階段とポスト" for c in o.users_collection),90)
pr("道",lambda o,lo,hi:any(c.name=="外｜道と駐車場" for c in o.users_collection),60); pr("建物",lambda o,lo,hi:any(c.name=="外｜建物" for c in o.users_collection) and max(h-l for l,h in zip(lo,hi))>1,60)
pr("車",lambda o,lo,hi:"車体" in o.name or "バンパー" in o.name or "タイヤ" in o.name,14); pr("戸",lambda o,lo,hi:any(k in o.name for k in("玄関ドア","扉","ドア")),14); pr("柵",lambda o,lo,hi:"手すり" in o.name and lo[1]<0,14); pr("電車",lambda o,lo,hi:"車体" in o.name and "通過" in o.users_collection[0].name)
V={"1_stairs_bottom":((-6.2,3.2,-1.55),(-6.1,-2,-1.2),80),"2_landing":((-6.3,-5.2,1.5),(0,-4.75,1),85),"3_corridor_end":((-1,-4.75,1.5),(-7,-4.8,.7),80),"4_ground_corridor":((7.0,-5.2,-1.55),(-4,-4.7,-1.7),75),"5_road_west":((12,-7.2,-1.5),(-8,-7,-1.5),75),"6_road_east":((-13,-7.2,-1.5),(8,-7,-1.5),75),"7_trackside":((-9,4.4,-1.5),(6,4.4,-1.2),80),"8_van":((-.5,-6.0,-.2),(-3.4,-8.0,-1.9),75)}
S.render.resolution_x,S.render.resolution_y=768,480
W.inputs[1].default_value=.9
for n,(p,t,f) in V.items():
    c.location=p; q=Vector(t)-Vector(p); c.rotation_euler=q.to_track_quat("-Z","Y").to_euler() if n[0]!="3" else (0,0,0); c.data.angle=math.radians(f); S.render.filepath=os.path.join(OUT,n+".png"); bpy.ops.render.render(write_still=True); print("INFO done",n,flush=True)
