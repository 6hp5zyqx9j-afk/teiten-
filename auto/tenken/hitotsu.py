# hitotsu.py モジュール 関数 w d OUT 目=x,y,z,x,y,z,画角 …   1つの建物だけを平らな地面に建てて撮る（敷地の座標）。YORU=1 で夜
import os; TOWN=os.environ.get("TOWN_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","town")
import sys,os,math,random; sys.path.insert(0,TOWN); os.environ.setdefault("TOWN_PARTS","model")
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import kit,share,sora,build as B,importlib
from mathutils import Vector
mod,fn,w,d,out=sys.argv[1:6]; w,d=float(w),float(d); m=importlib.import_module(mod); M=kit.Mesh(); M.L=3; P=kit.Put(M,0,0,0,0); P.era=1990; P.d=d; l=dict(p=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)],r=(0,0,0,w,d),s="試し",z=0,fl=int(os.environ.get("FL","2")),use=os.environ.get("USE",""),name=os.environ.get("NAME",""),m="根岸",k="")
P.l=l; r=random.Random(1); P.poly("道",[(-60,d/2,-.02),(60,d/2,-.02),(60,d/2+7,-.02),(-60,d/2+7,-.02)]); P.poly("地面",[(-60,-60,-.03),(60,-60,-.03),(60,60,-.03),(-60,60,-.03)])
getattr(m,fn)(P,l,w,d,r,3)
import collections; print("面",sum(len(f) for f in M.f.values()))
me=B.solid(M,"試し") ; o=bpy.data.objects.new("試し",me); S=bpy.context.scene; S.collection.objects.link(o); mats=[k for k in M.v if k not in B.C]; print("材質なし",mats)
S.render.engine="CYCLES"; S.cycles.samples=int(os.environ.get("SMP","14")); S.cycles.use_denoising=True; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"
q=bpy.data.lights.new("日","SUN"); q.energy=3.6; q.angle=.012; q.color=(1,.94,.84); o=bpy.data.objects.new("日",q); o.rotation_euler=(math.radians(-52),0,math.radians(28)); S.collection.objects.link(o); sora.sky(S,o.rotation_euler.to_matrix()@Vector((0,0,1)))
if os.environ.get("YORU"): import yoru; yoru.on(S,[])
S.render.resolution_x,S.render.resolution_y=864,486; S.render.image_settings.file_format="JPEG"; L=[]
for i,a in enumerate(sys.argv[6:]):
    v=[float(x) for x in a.split("=")[1].split(",")]; k=bpy.data.cameras.new("c"); k.clip_start=.05; c=bpy.data.objects.new("c",k); S.collection.objects.link(c); c.location=v[:3]; c.rotation_euler=(Vector(v[3:6])-Vector(v[:3])).to_track_quat("-Z","Y").to_euler(); k.angle=math.radians(v[6]); S.camera=c
    def go(p,e): S.view_settings.exposure=e; S.render.filepath=p; bpy.ops.render.render(write_still=True)
    n=S.cycles.samples; S.render.resolution_percentage=20; S.cycles.samples=8; go("/tmp/_h.jpg",.45); im=bpy.data.images.load("/tmp/_h.jpg"); p=list(im.pixels); bpy.data.images.remove(im); g=sum(sum(p[j:j+3])/3 for j in range(0,len(p),4))/(len(p)/4); S.render.resolution_percentage=100; S.cycles.samples=n
    f=f"/tmp/h_{os.getpid()}_{i}.jpg"; go(f,.45+max(0,min(3.2 if os.environ.get("YORU") else 2.2,math.log2((.45/max(g,.02))**2.2)*.62))); L.append(f)
from subprocess import run
run([sys.executable,"-c","""
import sys
from PIL import Image
I=[Image.open(f) for f in sys.argv[2:]]; w,h=I[0].size; m=Image.new('RGB',(w*2,h*((len(I)+1)//2))); [m.paste(p,(w*(k%2),h*(k//2))) for k,p in enumerate(I)]; m.save(sys.argv[1],quality=88)""",out,*L])
