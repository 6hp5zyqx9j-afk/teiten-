"""街を撮る。python town/look.py 出力 [ます …]   例: python town/look.py /tmp/town 0_-1
   ますごとに 斜め上 と 道の目線 を2枚。ますを書かなければ、全体の地図と鳥の目"""
import sys,os,math,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import city,parts,sora,build as B
from city import T,warp,G
from mathutils import Vector
E0=.45                                                                      # いつもの露出
out=sys.argv[1]; os.makedirs(out,exist_ok=True); tl=[tuple(map(int,a.split("_"))) for a in sys.argv[2:]]; S=bpy.context.scene; t0=time.time(); parts.load()
if tl: k=sorted({(a+i,b+j) for a,b in tl for i in range(-3,4) for j in range(-3,4) if -8<=a+i<8 and -8<=b+j<8}); n=sum(B.build([q],None if min(max(abs(q[0]-a),abs(q[1]-b)) for a,b in tl)<=1 else (99,99)) for q in k)
else: n=B.build(near=(-1,0),reach=2)
print("三角形",n,"秒",round(time.time()-t0,1))
S.render.engine="CYCLES"; S.cycles.samples=24; S.cycles.use_denoising=True; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.view_settings.exposure=E0
q=bpy.data.lights.new("日","SUN"); q.energy=3.6; q.angle=.012; q.color=(1,.94,.84); o=bpy.data.objects.new("日",q); o.rotation_euler=(math.radians(-52),0,math.radians(28)); S.collection.objects.link(o); sora.sky(S,o.rotation_euler.to_matrix()@Vector((0,0,1)))
def bright(res):
    """本物のカメラのように、日かげの道では露出を上げる。小さく1枚撮って明るさを見る"""
    try:
        q=os.path.join(out,"_try.jpg"); S.render.resolution_x,S.render.resolution_y=160,90; S.cycles.samples=12; S.render.filepath=q; bpy.ops.render.render(write_still=True); i=bpy.data.images.load(q); p=list(i.pixels); bpy.data.images.remove(i); os.remove(q)
        a=sum(sum(p[k:k+3])/3 for k in range(0,len(p),4))/(len(p)/4); return max(0,min(1.9,math.log2((.45/max(a,.02))**2.2)*.62))
    except Exception as e: print("露出はそのまま",e); return 0
    finally: S.render.resolution_x,S.render.resolution_y=res; S.cycles.samples=24
def shot(n,a,b,fov=60,res=(1152,648),ortho=None):
    k=bpy.data.cameras.new(n); k.clip_end=9000; k.clip_start=.05; o=bpy.data.objects.new(n,k); S.collection.objects.link(o); o.location=a; o.rotation_euler=(Vector(b)-Vector(a)).to_track_quat("-Z","Y").to_euler(); k.angle=math.radians(fov)
    if ortho: k.type="ORTHO"; k.ortho_scale=ortho; o.rotation_euler=(0,0,math.pi)
    S.camera=o; S.render.resolution_x,S.render.resolution_y=res; S.render.image_settings.file_format="JPEG"; S.view_settings.exposure=E0+(0 if ortho or n.endswith(("bird","_ue")) else bright(res)); S.render.filepath=f"{out}/{n}.jpg"; bpy.ops.render.render(write_still=True); S.view_settings.exposure=E0; print("撮影",n)
if not tl: shot("map",(0,0,900),(0,0,0),res=(1200,1200),ortho=4200); shot("bird",(420,900,330),(-500,-300,0),62)
for tx,ty in tl:
    for i,(p,q,f) in enumerate((city.special(tx,ty) or {}).get("VIEW",[])): shot(f"{tx}_{ty}_koko{i+1}",(*warp(*p[:2]),G+p[2]),(*warp(*q[:2]),G+q[2]),f)      # 手で作った場所の、見せたい向き
    cx,cy=(tx+.5)*T,(ty+.5)*T; a=warp(cx+130,cy+150); b=warp(cx,cy); shot(f"{tx}_{ty}_ue",(*a,85),(*b,G),58)
    Y=[p for p,v in city.lines("y") if ty*T<=p<(ty+1)*T and abs(p-6.55)>7]; X=[p for p,v in city.lines("x") if tx*T<=p<(tx+1)*T]
    for i,(ax,L) in enumerate((("y",Y),("x",X))):
        if not L: continue
        p=L[len(L)//2]; c=(tx+.12)*T if ax=="y" else (ty+.12)*T; f=(lambda s: warp(s,p)) if ax=="y" else (lambda s: warp(p,s)); shot(f"{tx}_{ty}_me{i+1}",(*f(c),G+1.55),(*f(c+45),G+2.1),68)
