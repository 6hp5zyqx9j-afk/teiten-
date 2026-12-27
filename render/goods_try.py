"""手元の試し撮り。部屋のモデルが無くても、仮の台に置いて近くと監視カメラから撮る
   python render/goods_try.py goods/shimekazari.py [出力の場所]"""
import sys,os,math,tempfile; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import goods,fittings as F
from mathutils import Vector,Euler
f=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else "/tmp/goods"; os.makedirs(out,exist_ok=True); S=bpy.context.scene; D=bpy.data
CAM={"CAM01":((3.31,.35,2.28),(50.1,0,51.3),96.7),"CAM02":((1.48,-3.09,2.29),(47.1,0,23.7),96.7),"CAM03":((.55,3.39,2.27),(38.6,0,-77.5),100.4),"CAM04":((.78,-2.15,2.27),(41.9,0,-168.3),104.3),"CAM05":((2.48,-5.36,2.30),(47.2,0,61.0),100.4)}
d=tempfile.mkdtemp()+"/"; keep=goods.glob.glob; goods.glob.glob=lambda p: [f] if p.endswith("*.py") else keep(p); P={}; goods.build(d,P); goods.glob.glob=keep; print("結果",P)
if any(isinstance(v,str) for v in P.values()): sys.exit(1)
dg=bpy.context.evaluated_depsgraph_get(); dg.update(); pts=[]
for o in S.objects:
    if o.type!="EMPTY": e=o.evaluated_get(dg); m=e.to_mesh(); pts+=[o.matrix_world@x.co for x in m.vertices]; e.to_mesh_clear()
lo=Vector([min(p[i] for p in pts) for i in range(3)]); hi=Vector([max(p[i] for p in pts) for i in range(3)]); mid=(lo+hi)/2; size=(hi-lo).length; print("範囲",[round(x,3) for x in lo],[round(x,3) for x in hi])
g=F.mat("仮の台",(.30,.30,.28),.7)   # 部屋の代わりの、おおまかな台
for n,a,b in(("ドア",(.555,-4.04,0),(1.465,-3.96,2)),("外の壁",(1.49,-4.05,0),(3.6,-3.94,2.4)),("廊下",(-3,-5.5,-.18),(3.6,-4.04,0)),("台所の床",(0,-3.9,-.06),(1.98,0,0)),("踏み台",(.644,-1.725,.41),(1.152,-.485,.45)),("冷蔵庫",(.02,-2.72,0),(.59,-2.08,1.17)),("レンジ",(.15,-2.66,1.22),(.61,-2.11,1.51)),("靴箱",(.02,-3.84,0),(.46,-3.14,.73)),("居間の床",(0,0,-.06),(3.6,2.7,0)),("ベランダ",(0,2.8,-.18),(3.6,4.1,-.03)),("室外機",(2.67,2.88,.08),(3.51,3.2,.67))): F.cube(n,a,b,g)
F.rod("竿",(.12,3.72,1.96),(3.47,3.72,1.96),.018,g)
S.world=D.worlds.new("w"); S.world.color=(.45,.47,.5); q=D.lights.new("s","SUN"); q.energy=2.2; q.angle=.1; t=D.objects.new("s",q); t.rotation_euler=(.8,.25,.3); S.collection.objects.link(t)
S.render.engine="CYCLES"; S.cycles.samples=32; S.render.resolution_x,S.render.resolution_y=768,364
def shot(n,loc,rot,a):
    k=D.cameras.new(n); k.clip_start=.01; o=D.objects.new(n,k); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; k.angle=math.radians(a); S.camera=o; S.render.filepath=f"{out}/{n}.png"; bpy.ops.render.render(write_still=True); print("撮影",S.render.filepath)
seen=["CAM0"+x[1][1] for x in goods.read(f).get("TRY",[]) if len(x)>1]; best=seen[0] if seen else min(CAM,key=lambda c:(Vector(CAM[c][0])-mid).length); used={best,*seen}
k=D.lights.new("手元","AREA"); k.size=.5; k.energy=9; o=D.objects.new("手元",k); o.location=mid+(Vector(CAM[best][0])-mid).normalized()*.9+Vector((0,0,.35)); o.rotation_euler=(mid-o.location).to_track_quat("-Z","Y").to_euler(); S.collection.objects.link(o)
for c in sorted(used): shot(c,CAM[c][0],Euler([math.radians(x) for x in CAM[c][1]]),CAM[c][2])
v=(Vector(CAM[best][0])-mid).normalized()
for n,w in(("near",v),("side",Vector((v.y*.9,-v.x*.9,.25)).normalized() if abs(v.z)<.99 else Vector((1,0,.2)))): loc=mid+w*size*2.2; shot(n,loc,(mid-loc).to_track_quat("-Z","Y").to_euler(),36)
