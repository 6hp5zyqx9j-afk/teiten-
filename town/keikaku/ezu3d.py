"""地図を立体に撮る。python ezu3d.py 置き場 名前 強調 目E 目N 目の高さ 見るE 見るN 広さ 幅 高さ [点のファイル]"""
import bpy,numpy as np,math,sys,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
O,name=sys.argv[1:3]; ex,ce,cn,cz,te,tn,fov,RX,RY=map(float,sys.argv[3:12]); RX,RY=int(RX),int(RY)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; H=np.load(O+'/ezuH.npy')[20:-20,20:-20]; n=H.shape[0]; A=np.linspace(-2000,2000,n); E,N=np.meshgrid(A,A); V=np.c_[E.ravel(),N.ravel(),H.ravel()*ex]/1000
def mesh(nm,V,F,m,uv=None,col=None):
    me=bpy.data.meshes.new(nm); me.vertices.add(len(V)); me.vertices.foreach_set("co",np.asarray(V,np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index",F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,F.size,4,dtype=np.int32)); me.update()
    if uv is not None: me.uv_layers.new(name="u").data.foreach_set("uv",uv.astype(np.float32).ravel())
    if col is not None: a=me.color_attributes.new("c","FLOAT_COLOR","CORNER"); a.data.foreach_set("color",col.astype(np.float32).ravel())
    me.materials.append(m); o=bpy.data.objects.new(nm,me); S.collection.objects.link(o); return me
def mat(nm): m=bpy.data.materials.new(nm); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value=.95; return m,m.node_tree,b
i=np.arange(n*n).reshape(n,n); F=np.c_[i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel()]
m,t,b=mat("地"); q=t.nodes.new("ShaderNodeTexImage"); q.image=bpy.data.images.load(O+'/tex.png'); t.links.new(q.outputs[0],b.inputs["Base Color"]); me=mesh("地",V,F,m,((V[:,:2]*1000+2000)/4000)[F.ravel()]); me.polygons.foreach_set("use_smooth",[True]*len(F))
B=np.load(O+'/box.npz')["b"]; e,nn,a,w,d,z,h=B[:,:7].T; u=np.c_[np.cos(a),np.sin(a)]; v=np.c_[-np.sin(a),np.cos(a)]; P=[]
for su,sv in((-1,-1),(1,-1),(1,1),(-1,1)): P.append(np.c_[e,nn]+u*(su*w/2)[:,None]+v*(sv*d/2)[:,None])
P=np.stack(P,1); lo=np.repeat(((z-1.5)*ex)[:,None],4,1); hi=np.repeat((z*ex+h*ex)[:,None],4,1); W=np.concatenate([np.dstack([P,lo]),np.dstack([P,hi])],1).reshape(-1,3)/1000; k=np.arange(len(B))[:,None,None]*8; f=np.array([[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])[None]+k
c=B[:,7:10]; wall=np.array([.66,.63,.57]); C=np.ones((len(B),5,4,4)); C[:,:,:,:3]=c[:,None,None,:]; big=h>9; C[~big,1:,:,:3]=wall
m,t,b=mat("家"); q=t.nodes.new("ShaderNodeVertexColor"); q.layer_name="c"; t.links.new(q.outputs[0],b.inputs["Base Color"]); "家なし" in name or mesh("家",W,f.reshape(-1,4),m,None,C.reshape(-1,4)).shade_flat()
G=V.reshape(n,n,3); vs=[];fs=[]
for L in(G[0],G[-1],G[:,0],G[:,-1]):
    L=[tuple(p) for p in L[::4]]+[tuple(L[-1])]
    for p,q_ in zip(L,L[1:]): vs+=[p,q_,(q_[0],q_[1],-.06),(p[0],p[1],-.06)]; k=len(vs); fs.append((k-4,k-3,k-2,k-1))
m,t,b=mat("土"); b.inputs["Base Color"].default_value=(.27,.19,.13,1); mesh("土",vs,np.array(fs),m)
w_=bpy.data.worlds.new("w"); S.world=w_; w_.use_nodes=True; g=w_.node_tree.nodes["Background"]; g.inputs[0].default_value=(.80,.86,.93,1); g.inputs[1].default_value=.75
q=bpy.data.lights.new("s","SUN"); q.energy=2.9; q.angle=.02; q.color=(1,.95,.86); l=bpy.data.objects.new("s",q); l.rotation_euler=(math.radians(50),0,math.radians(-42)); S.collection.objects.link(l)
cam=bpy.data.cameras.new("c"); cam.clip_start=.001; co=bpy.data.objects.new("c",cam); S.collection.objects.link(co); co.location=(ce/1000,cn/1000,cz/1000); D=Vector((te/1000,tn/1000,.012*ex))-co.location; co.rotation_euler=D.to_track_quat("-Z","Y").to_euler(); cam.angle=math.radians(fov); S.camera=co
S.render.engine="CYCLES"; S.cycles.samples=40; S.cycles.use_denoising=True; S.cycles.max_bounces=3; S.render.resolution_x,S.render.resolution_y=RX,RY; S.view_settings.view_transform="Standard"; S.render.filepath=f'{O}/{name}.png'; bpy.ops.render.render(write_still=True); bpy.context.view_layer.update()
if len(sys.argv)>12:
    pts={}
    for ln in open(sys.argv[12]):
        x=ln.split()
        if x: e_,n_=float(x[1]),float(x[2]); up=float(x[3]) if len(x)>3 else 0; z=(H[int(round((n_+2000)/4000*(n-1))),int(round((e_+2000)/4000*(n-1)))]+up)*ex/1000; k=world_to_camera_view(S,co,Vector((e_/1000,n_/1000,z))); pts[x[0]]=[(k.x*RX,(1-k.y)*RY)]*2
    json.dump(pts,open(f'{O}/pts.json','w'),ensure_ascii=False)
