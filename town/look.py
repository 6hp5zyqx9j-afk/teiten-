"""街を撮る。python town/look.py 出力 [ます …]   例: python town/look.py /tmp/town 0_-1
   ますごとに 斜め上 と 道の目線 を2枚。ますを書かなければ、全体の地図と鳥の目
   見たい所を書くこともできる: 道=x,y,向き（近くの道に立って先を見る） / 目=x,y,向く先のx,y（高さは地面から1.55m。5つ目に画角、6つ目に目の高さ）
   TOWN_YORU=1 を付けると夜（yoru.py）"""
import sys,os,math,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
TL=[a for a in sys.argv[2:] if "=" not in a]
if len(TL)>1 and len(TL)==len(sys.argv)-2:                                      # ますがいくつもあるときは、1つずつ別に撮る（まとめると、記憶が足りなくなる）
    import subprocess; sys.exit(max(subprocess.run([sys.executable,*sys.argv[:2],a]).returncode for a in TL))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import city,parts,sora,build as B
from city import T
from mathutils import Vector
def street(a):
    """目=… はそのまま。道=x,y,向き は、いちばん近い道の上に立って、道の先（1 か -1）を見る"""
    k,v=a.split("="); v=[float(q) for q in v.split(",")]
    if k=="目": return v
    r=min((r for r in city.roads() if r.kind!="高"),key=lambda r:r.near(*v[:2])[2]); q=r.near(*v[:2])[0]; d=v[2] if len(v)>2 else 1; p=r.at(q,-d*r.w*.22); t=max(0,min(r.L,q+d*35)); t=t if abs(t-q)>8 else q+d*10; u=r.at(t); g=lambda a,q:r.h(q)-city.ground(*a); return [*p,*u,v[3] if len(v)>3 else 66,1.55+g(p,q),1.6+g(u,t)]
E0=.45                                                                      # いつもの露出
out=sys.argv[1]; os.makedirs(out,exist_ok=True); EYE=[street(a) for a in sys.argv[2:] if "=" in a]; tl=[tuple(map(int,a.split("_"))) for a in sys.argv[2:] if "=" not in a]; REACH=int(os.environ.get("TOWN_REACH","3")); tl+=[k for k in dict.fromkeys(city.key(*e[:2]) for e in EYE) if k not in tl]; S=bpy.context.scene; t0=time.time(); parts.load()
ARU=set(city.masu())
if tl: k=sorted({(a+i,b+j) for a,b in tl for i in range(-REACH,REACH+1) for j in range(-REACH,REACH+1) if (a+i,b+j) in ARU}); n=sum(B.build([q],None if min(max(abs(q[0]-a),abs(q[1]-b)) for a,b in tl)<=int(os.environ.get("TOWN_NEAR","1")) else (99,99)) for q in k)
else: n=B.build(near=(0,-1),reach=0)
print("三角形",n,"秒",round(time.time()-t0,1))
S.render.engine="CYCLES"; SMP=int(os.environ.get("TOWN_SAMPLES","24")); ZOOM=float(os.environ.get("TOWN_ZOOM","1")); S.cycles.samples=SMP; S.cycles.use_denoising=True; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.view_settings.exposure=E0
q=bpy.data.lights.new("日","SUN"); q.energy=3.6; q.angle=.012; q.color=(1,.94,.84); o=bpy.data.objects.new("日",q); o.rotation_euler=(math.radians(-52),0,math.radians(28)); S.collection.objects.link(o); sora.sky(S,o.rotation_euler.to_matrix()@Vector((0,0,1)))
YORU=os.environ.get("TOWN_YORU")=="1"
if YORU: import yoru; yoru.on(S,[e[:2] for e in EYE])                          # 夜の街
def bright(res):
    """本物のカメラのように、日かげの道では露出を上げる。小さく1枚撮って明るさを見る"""
    try:
        q=os.path.join(out,"_try.jpg"); S.render.resolution_x,S.render.resolution_y=160,90; S.cycles.samples=12; S.render.filepath=q; bpy.ops.render.render(write_still=True); i=bpy.data.images.load(q); p=list(i.pixels); bpy.data.images.remove(i); os.remove(q)
        a=sum(sum(p[k:k+3])/3 for k in range(0,len(p),4))/(len(p)/4); return max(0,min(3.2 if YORU else 1.9,math.log2((.45/max(a,.02))**2.2)*.62))
    except Exception as e: print("露出はそのまま",e); return 0
    finally: S.render.resolution_x,S.render.resolution_y=res; S.cycles.samples=SMP
def shot(n,a,b,fov=60,res=(1152,648),ortho=None):
    k=bpy.data.cameras.new(n); k.clip_end=9000; k.clip_start=.05; o=bpy.data.objects.new(n,k); S.collection.objects.link(o); o.location=a; o.rotation_euler=(Vector(b)-Vector(a)).to_track_quat("-Z","Y").to_euler(); k.angle=math.radians(fov)
    if ortho: k.type="ORTHO"; k.ortho_scale=ortho; o.rotation_euler=(0,0,math.pi)
    S.camera=o; res=tuple(int(v*ZOOM) for v in res); S.render.resolution_x,S.render.resolution_y=res; S.render.image_settings.file_format="JPEG"; S.view_settings.exposure=E0-(.6 if YORU else 0)+(0 if ortho or n.endswith(("bird","_ue")) else bright(res)); S.render.filepath=f"{out}/{n}.jpg"; bpy.ops.render.render(write_still=True); S.view_settings.exposure=E0; print("撮影",n)
g=city.ground
def eye(n,x,y,u,v,fov=66,h=1.55,k=None): shot(n,(x,y,g(x,y)+h),(u,v,g(u,v)+(h if k is None else k)),fov)
def walk(tx,ty):
    """道を歩く人の目。広い道と、坂や細い道を1つずつ"""
    L=[r for r in city.items(tx,ty,"道") if r.kind=="道" and r.L>45]; slope=lambda r:abs(r.z[-1]-r.z[0])/r.L
    for r in dict.fromkeys(([max(L,key=lambda r:r.w)] if L else [])+([max(L,key=lambda r:slope(r)*20-r.w*.1)] if L else [])): a=r.at(3,-r.w*.2); b=r.at(min(r.L,40),0); yield (*a,r.h(3)+1.55),(*b,r.h(min(r.L,40))+1.7)
if not tl: shot("map",(0,0,900),(0,0,0),res=(1200,1200),ortho=4200); shot("bird",(-250,820,330),(150,-250,10),62)
for i,e in enumerate(EYE): eye(f"eye{i+1}",*e)
for tx,ty in tl if not EYE else []:
    for i,(p,q,f) in enumerate((city.special(tx,ty) or {}).get("VIEW",[])): shot(f"{tx}_{ty}_koko{i+1}",(*p[:2],g(*p[:2])+p[2]),(*q[:2],g(*q[:2])+q[2]),f)      # 手で作った場所の、見せたい向き
    cx,cy=(tx+.5)*T,(ty+.5)*T; shot(f"{tx}_{ty}_ue",(cx+130,cy+150,g(cx,cy)+85),(cx,cy,g(cx,cy)),58)
    for i,(a,b) in enumerate(walk(tx,ty)): shot(f"{tx}_{ty}_me{i+1}",a,b,68)
