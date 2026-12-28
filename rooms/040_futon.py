"""寝ているときの掛け布団。顔の両側で角が立ち、体の上が風船のように張っていたのを、体に沿って重く垂れる形に作り直す。
   体の形は、寝る姿勢（あおむけ、丸まる）ごとに実際のモデルから測り、撮るときの姿勢に合わせて形を切りかえる。材質は元の布団の物をそのまま使う"""
import bpy,math,os,json,random
import numpy as np
from mathutils import Vector
USED,PLAIN="掛布団・使用中","掛布団・通常"; NAME="掛布団｜体に沿う形"; STEP=.0125; THICK=.034; GAP=.010; SLOPE=1.12
KEEP=("敷","枕","シーツ","マット","毛布","タオルケット","ぬいぐるみ")
# ---- 形の計算（Blender が無くても確かめられる）
def smooth(h,n):
    for _ in range(n): p=np.pad(h,1,mode="edge"); h=(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]+4*h)/8
    return h
def noise(shape,cell,seed):
    """なめらかな、でたらめの波。-1〜1"""
    r=np.random.RandomState(seed); a,b=shape; m,n=int(a/cell)+3,int(b/cell)+3; g=r.uniform(-1,1,(m,n)); x,y=np.arange(a)/cell,np.arange(b)/cell; i,j=x.astype(int),y.astype(int); u,v=(x-i)[:,None],(y-j)[None,:]; u,v=u*u*(3-2*u),v*v*(3-2*v)
    return (g[i][:,j]*(1-u)+g[i+1][:,j]*u)*(1-v)+(g[i][:,j+1]*(1-u)+g[i+1][:,j+1]*u)*v
def hang(H,step,slope):
    """盛り上がりから、布が決まった急さより急にならないように垂れた面"""
    h=H.copy(); d=slope*step; e=d*math.sqrt(2)
    for _ in range(max(H.shape)):
        p=np.pad(h,1,mode="constant",constant_values=-9); q=np.maximum.reduce([h,p[:-2,1:-1]-d,p[2:,1:-1]-d,p[1:-1,:-2]-d,p[1:-1,2:]-d,p[:-2,:-2]-e,p[:-2,2:]-e,p[2:,:-2]-e,p[2:,2:]-e])
        if np.abs(q-h).max()<1e-5: break
        h=q
    return h
def drape(floor,body,step,seed=3):
    """floor: 敷布団や床の高さ、body: 体の高さ（無い所は -9）。1つめの向きが足→頭、2つめが横。布の下の面と上の面を返す"""
    H=np.maximum(floor,body+GAP); a,b=H.shape; low=hang(H,step,SLOPE)
    s=low
    for _ in range(4): s=np.maximum(smooth(s,10),H)                       # 折れ目を丸める。体と敷布団の下へは入らない
    s=np.maximum(smooth(s,3),H)
    up=np.clip((s-floor)/.12,0,1); gy,gx=np.gradient(s,step); steep=np.clip(np.hypot(gx,gy)/SLOPE,0,1)
    S,T=np.meshgrid(np.arange(a)*step,np.arange(b)*step,indexing="ij"); w=noise((a,b),.16/step,seed)
    # 体の横に垂れる所の、縦のひだ。間かくも深さもまちまち。足の先では横向きのひだになる
    side=np.abs(gx)/(np.abs(gx)+np.abs(gy)+1e-4); fold=lambda q,k: .60*np.sin(2*math.pi*q/.21+2.6*w+k)+.40*np.sin(2*math.pi*q/.125+3.1*w+2*k)
    ridge=lambda x: np.maximum(0,x)**1.5                                    # 山は細く、谷は広い
    F=(ridge(fold(S,.4))*side+ridge(fold(T,1.7))*(1-side))*steep*.022
    # 上にのる所と、平らに広がる所の、浅いくぼみとしわ
    F+=.0085*noise((a,b),.24/step,seed+1)+.0040*noise((a,b),.11/step,seed+2)*(.4+.6*up)
    # 体で引っぱられてできる、長くてゆるいしわ。体のいちばん高い所から、放射に走る
    c=np.unravel_index(np.argmax(np.where(body>-1,body,-9)),body.shape); an=np.arctan2(T-c[1]*step,S-c[0]*step); d=np.hypot(T-c[1]*step,S-c[0]*step)
    F+=.0105*ridge(np.sin(9*an+2.6*noise((a,b),.30/step,seed+7)))*np.clip((d-.10)/.15,0,1)*np.exp(-np.maximum(0,d-.30)/.28)
    e=np.minimum.reduce([S,(a-1)*step-S,T,(b-1)*step-T]); puff=np.clip(e/.055,0,1)**.5      # ふちへ向かって薄く、丸く
    top=s+THICK*(.30+.70*puff)*(1-.18*steep)+np.maximum(F,-.012)*np.clip(e/.05,0,1)
    # 顔の側のふちは、折り返しで少し厚い。胸の高さのまま持ち上がらず、体に沿って落ちる
    k=(a-1)*step-S; top+=.012*np.exp(-((k-.045)/.040)**2)*np.clip(np.minimum(T,(b-1)*step-T)/.06,0,1)
    return s,np.maximum(top,s+.006)
# ---- 部屋のモデルから測る
def world(o,dg):
    e=o.evaluated_get(dg); m=e.to_mesh(); n=len(m.vertices); v=np.empty(n*3,np.float32); m.vertices.foreach_get("co",v); m.calc_loop_triangles(); t=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get("vertices",t); M=np.array(o.matrix_world); e.to_mesh_clear()
    return v.reshape(-1,3)@M[:3,:3].T+M[:3,3],t.reshape(-1,3)
def raster(tris,X,Y,H):
    """三角形の、上から見た高さを升目に書き込む。X,Y は升目の座標（まっすぐな格子）"""
    x0,y0,dx,dy=X[0],Y[0],X[1]-X[0],Y[1]-Y[0]
    for P in tris:
        i,j=(P[:,0]-x0)/dx,(P[:,1]-y0)/dy; a,b=max(0,math.ceil(i.min()-1e-6)),min(len(X)-1,math.floor(i.max()+1e-6)); c,d=max(0,math.ceil(j.min()-1e-6)),min(len(Y)-1,math.floor(j.max()+1e-6))
        if a>b or c>d: continue
        D=(i[1]-i[0])*(j[2]-j[0])-(i[2]-i[0])*(j[1]-j[0])
        if abs(D)<1e-9: continue
        I,J=np.meshgrid(np.arange(a,b+1),np.arange(c,d+1),indexing="ij"); u=((I-i[0])*(j[2]-j[0])-(i[2]-i[0])*(J-j[0]))/D; v=((i[1]-i[0])*(J-j[0])-(I-i[0])*(j[1]-j[0]))/D; ok=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
        if ok.any(): z=P[0,2]+u*(P[1,2]-P[0,2])+v*(P[2,2]-P[0,2]); w=H[a:b+1,c:d+1]; w[ok]=np.maximum(w[ok],z[ok])
def box(o): p=[o.matrix_world@Vector(b) for b in o.bound_box]; return [min(q[i] for q in p) for i in range(3)],[max(q[i] for q in p) for i in range(3)]
def shown(o,L): return not o.hide_render
def improve():
    D,S=bpy.data,bpy.context.scene; old,plain=D.collections.get(USED),D.collections.get(PLAIN); rig=next((o for o in D.objects if o.type=="ARMATURE" and any(c.name=="RESIDENT" or c.name in [k.name for k in D.collections["RESIDENT"].children_recursive] for c in o.users_collection)),None) if "RESIDENT" in D.collections else None
    if not old or not rig or NAME in D.objects: return "名前が見つかりません" if not old or not rig else "もう直してあります"
    # どの場面で使うか
    J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","render","scenes.json"))); use=[]
    for j in J.values():
        r=j.get("res")
        if r and USED in j["show"] and not r.get("pos"):
            k=(r["spot"],r["pose"],r["frame"],r.get("turn") or 0)
            if k not in use and k[0] in D.objects and "POSE_"+k[1] in D.actions: use.append(k)
    if not use: return "寝る場面が見つかりません"
    ms=[o for o in old.all_objects if o.type=="MESH"]; gone=[o for o in ms if not any(k in o.name for k in KEEP)]
    if not gone: return "掛け布団が見つかりません: "+"、".join(o.name for o in ms)[:160]
    big=max(gone,key=lambda o:(lambda a,b:(b[0]-a[0])*(b[1]-a[1])*(b[2]-a[2]))(*box(o))); lo,hi=box(big)
    # 測る間だけ、上にかぶさる物と住人を外す
    dg=bpy.context.evaluated_depsgraph_get(); hold=(rig.location.copy(),rig.rotation_euler.copy(),rig.animation_data.action if rig.animation_data else None,S.frame_current)
    res={o for o in D.collections["RESIDENT"].all_objects}; body=[o for o in res if o.type=="MESH" and not any(k in c.name for c in o.users_collection for k in("HOLD_","WEAR_","STEM_"))]; stay=[(c,c.hide_viewport) for c in[D.collections["RESIDENT"],*D.collections["RESIDENT"].children_recursive]]; back=[(o,o.hide_viewport) for o in body]
    LC={}
    def walk(l): LC[l.collection.name]=l; [walk(c) for c in l.children]
    walk(bpy.context.view_layer.layer_collection); lay=[(LC[c.name],LC[c.name].hide_viewport,LC[c.name].exclude) for c,_ in stay if c.name in LC]
    try:
        for l,_,_ in lay: l.exclude=False; l.hide_viewport=False
        for c,_ in stay: c.hide_viewport=False
        for o,_ in back: o.hide_viewport=False
        shapes=[]; faces=[]; act=rig.animation_data
        for spot,pose,frame,turn in use:
            act.action=D.actions["POSE_"+pose]
            if hasattr(act,"action_slot") and act.action_slot is None: act.action_slot=act.action.slots[0]
            S.frame_set(frame); s=D.objects[spot]; rig.location=s.matrix_world.translation; rig.rotation_euler=(0,0,s.matrix_world.to_euler().z+turn); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); T=[]
            eye=[o for o in res if o.type=="MESH" and any("EYES" in c.name for c in o.users_collection)]; f=np.median(np.concatenate([world(o,dg)[0] for o in eye]),0) if eye else None; faces.append(f)
            for o in body:
                v,t=world(o,dg)
                if not len(t): continue
                a,b=v.min(0),v.max(0)                                      # 使っていない持ち物などが、離れた所に置いてある。顔の近くの物だけを体とみなす
                if b[2]<1.05 and (f is None or np.abs((a+b)/2-f)[:2].max()<.75): T.append(v[t])
            shapes.append(np.concatenate(T))
    finally:
        if rig.animation_data: rig.animation_data.action=hold[2]
        rig.location,rig.rotation_euler=hold[0],hold[1]; S.frame_set(hold[3])
        for o,h in back: o.hide_viewport=h
        for c,h in stay: c.hide_viewport=h
        for l,h,e in lay: l.hide_viewport=h; l.exclude=e
    # 布団の置き場所。長い方が体の向き。頭は目のある側
    P=np.concatenate(shapes).reshape(-1,3); pl=[box(o) for o in (plain.all_objects if plain else []) if o.type=="MESH" and not any(k in o.name for k in KEEP)]; blo,bhi=P.min(0),P.max(0)
    lng=1 if (hi[1]-lo[1])>=(hi[0]-lo[0]) else 0; wid=1-lng; f=next((q for q in faces if q is not None),None); mid=(blo+bhi)/2; sg=1 if (f[lng] if f is not None else hi[lng])>=(lo[lng]+hi[lng])/2 else -1
    under=[o for o in D.objects if o.type=="MESH" and o not in res and o not in gone and any(k in o.name for k in("敷","シーツ","マット")) and box(o)[1][2]<.45 and box(o)[0][2]>-.05]
    bed=[box(o) for o in under if box(o)[1][lng]-box(o)[0][lng]>.8 and box(o)[0][wid]<mid[wid]<box(o)[1][wid]]
    a0,a1=(min(b[0][wid] for b in bed),max(b[1][wid] for b in bed)) if bed else (lo[wid],hi[wid]); w0,w1=max(a0-.10,lo[wid]-.06,.03),min(a1+.10,hi[wid]+.06,3.57 if wid==0 else 2.68)
    # 足もとの端: 前の布団、たたむ前の布団、体の先のうち、いちばん遠い所。敷布団からは少しだけ出る
    far=lambda b: max(-b[0][lng]*sg,-b[1][lng]*sg)
    foot=max([far(box(g)) for g in gone]+[far(b) for b in pl]+[far((blo,bhi))+.22]); foot=min(foot,max(map(far,bed))+.10) if bed else foot; foot=max(foot,far((blo,bhi))+.10); foot=-foot*sg
    # 顔の側の端: 姿勢ごとに、口もとまで掛ける。奥のカメラから、閉じた目が見えるように
    tip=[max((t.reshape(-1,3)[:,lng]*sg)) for t in shapes]; C=[min(max((q[lng]*sg if q is not None else k-.35)-.19,k-.62),k-.13) for q,k in zip(faces,tip)]
    L=max(C)-foot*sg; n,m=max(20,round(L/STEP)),max(20,round((w1-w0)/STEP)); AA=[np.array([(foot*sg+(c-foot*sg)*i/n)*sg for i in range(n+1)]) for c in C]; B=np.linspace(w0,w1,m+1)
    # 敷布団と床の高さ
    def field(A,tris,start):
        X,Y=(A,B) if lng==0 else (B,A); H=np.full((len(X),len(Y)),float(start)); raster(tris,X,Y,H); return H if lng==0 else H.T
    dg=bpy.context.evaluated_depsgraph_get(); T=[]
    for o in under+[o for o in ms if o not in gone]:
        v,t=world(o,dg)
        if len(t): T.append(v[t])
    H=[drape(field(A,np.concatenate(T),0.0) if T else np.zeros((n+1,m+1)),field(A,t,-9.0),STEP) for A,t in zip(AA,shapes)]
    # 1枚の布にする。上の面、下の面、ふち
    def verts(A,low,top):
        V=[]
        for Z in(top,low+.002): Q=np.empty((n+1,m+1,3)); Q[...,lng]=A[:,None]; Q[...,wid]=B[None,:]; Q[...,2]=Z; V.append(Q.reshape(-1,3))
        return np.concatenate(V)
    V=[verts(A,*h) for A,h in zip(AA,H)]; N=(n+1)*(m+1); flip=(sg>0)==(lng==0); F=[]; M=[]
    cuff=max(1,round(.085/STEP))
    for i in range(n):
        for j in range(m): q=[i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1]; q=q if flip else q[::-1]; F+=[q,[k+N for k in q[::-1]]]; M+=[1 if i>=n-cuff else 0,1]
    rim=[j for j in range(m+1)]+[i*(m+1)+m for i in range(1,n+1)]+[n*(m+1)+j for j in range(m-1,-1,-1)]+[i*(m+1) for i in range(n-1,0,-1)]
    for a,b in zip(rim,rim[1:]+rim[:1]): q=[a,b,b+N,a+N]; F.append(q if flip else q[::-1]); M.append(1)
    me=D.meshes.new(NAME); me.from_pydata(V[0].tolist(),[],F); mats=[s.material for s in big.material_slots if s.material]; cnt={}
    for p in big.data.polygons: cnt[p.material_index]=cnt.get(p.material_index,0)+1
    order=[big.material_slots[i].material for i,_ in sorted(cnt.items(),key=lambda q:-q[1]) if i<len(big.material_slots) and big.material_slots[i].material]; cover=order[0] if order else None
    light=lambda m: (lambda b: sum(b.inputs["Base Color"].default_value[:3]) if b else 0)(next((x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"),None) if m.use_nodes else None)
    rest=[s.material for c in(old,plain) if c for o in c.all_objects if o.type=="MESH" for s in o.material_slots if s.material and s.material!=cover]; back_=max(rest,key=light) if rest else cover
    for q in(cover,back_): me.materials.append(q)
    me.polygons.foreach_set("material_index",M); me.polygons.foreach_set("use_smooth",[True]*len(F)); uv=me.uv_layers.new(name=(big.data.uv_layers.active.name if big.data.uv_layers.active else "UVMap")); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get("vertex_index",vi); k=vi%N; uv.data.foreach_set("uv",np.stack([(k%(m+1))/m,(k//(m+1))/n],1).astype(np.float32).ravel()); me.update()
    o=D.objects.new(NAME,me); old.objects.link(o)
    head=(sum(q[lng] for q in faces if q is not None)/max(1,sum(q is not None for q in faces))) if any(q is not None for q in faces) else None; low=lambda o: head is not None and "割り縫い" in o.name and abs(sum(q[lng] for q in box(o))/2-head)>.55      # 足もと側にある縫い目（枕の縫い目は残す）
    trim=[o for o in old.all_objects if o.type=="CURVE" and ("パイピング" in o.name or low(o))]      # 元のふちに付いていた飾りの線。残すと宙に浮く
    seam=[o for o in D.objects if o.type=="CURVE" and o.name.startswith("キルティング")]                      # ふだんの掛け布団の縫い目。寝ている間は、布団と一緒に隠れるようにする
    left=[(o.name,[[round(float(v),2) for v in q] for q in box(o)]) for o in old.all_objects if o.type=="CURVE" and o not in trim]
    for g in seam if plain else []:
        for c in list(g.users_collection): c.objects.unlink(g)
        plain.objects.link(g)
    for g in gone+trim:                                                       # 前の形は、この集まりから外すだけ（ほかで使っていれば残る）
        for c in[old,*old.children_recursive]:
            if g.name in c.objects: c.objects.unlink(g)
        if not g.users_collection: g.use_fake_user=False
    if len(V)>1:
        o.shape_key_add(name="0"); key={}
        for q,v in enumerate(V[1:],1): s=o.shape_key_add(name=str(q)); s.data.foreach_set("co",v.astype(np.float32).ravel()); s.value=0
        for q,(_,pose,_,_) in enumerate(use): key.setdefault("POSE_"+pose,q)
        def follow(scene,*_):
            a=rig.animation_data and rig.animation_data.action
            if a and a.name in key and NAME in bpy.data.objects:
                for b in bpy.data.objects[NAME].data.shape_keys.key_blocks[1:]: b.value=float(b.name==str(key[a.name]))
        bpy.app.handlers.frame_change_pre.append(follow)
    return f"{len(use)}つの姿勢、{n+1}×{m+1}、向き{'XY'[lng]}{sg:+d}、長さ{L:.2f} 幅{w1-w0:.2f}、高さ{max(float(h[1].max()) for h in H):.2f}（前は{hi[2]:.2f}）、外した物 {[g.name for g in gone]} と飾りの線 {len(trim)}、縫い目 {len(seam)}、残した線 {left}、下 {[u.name for u in under][:6]}、材質 {[x.name for x in (cover,back_) if x]}"
