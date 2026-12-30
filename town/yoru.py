"""夜（19時ごろ）。TOWN_YORU=1 で look.py が使う。日を消し、深い青の空と、街灯、店の明かり、家ごとについたり消えたりする窓の明かりにする。
   形は何も足さない。街灯の場所は michi.LAMPS、窓は1つごとに、置き場所で決まるくじ（いつ撮っても同じ窓がついている）"""
import bpy,math,random
from mathutils import Vector
import michi
SORA=((.0030,.0060,.0170),(.010,.017,.038),(.030,.036,.054))                # 天頂、中ほど、地平（町の明かりで少し明るい）
MADO=("カーテン_白","カーテン_茶","カーテン_緑","すりガラス","窓")                       # 家の中の明かりがもれる材質
TUYO={"灯":1.1,"店の灯":7.,"街灯":14.,"スクリーン":.12}                                   # 光る強さ
def sky(S):
    w=S.world=bpy.data.worlds.new("夜の空"); w.use_nodes=True; t=w.node_tree; bg=next(x for x in t.nodes if x.type=="BACKGROUND"); c=t.nodes.new("ShaderNodeTexCoord"); s=t.nodes.new("ShaderNodeSeparateXYZ"); r=t.nodes.new("ShaderNodeValToRGB")
    t.links.new(c.outputs["Generated"],s.inputs[0]); t.links.new(s.outputs[2],r.inputs[0]); t.links.new(r.outputs[0],bg.inputs[0]); E=r.color_ramp.elements; E[0].position=0; E[0].color=(*SORA[2],1); E[1].position=1; E[1].color=(*SORA[0],1); e=E.new(.28); e.color=(*SORA[1],1)
    S.render.use_compositing=False
def mado(m,k):
    """窓1つごとの「あかり」（heya が決める）で光る。0 は消えた窓、整数の部分は色（1 電球、2 蛍光灯）、小数は強さ"""
    t=m.node_tree; b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None)
    if not b: return
    N=t.nodes.new; L=t.links.new; q=N("ShaderNodeAttribute"); q.attribute_name="あかり"; f=N("ShaderNodeMath"); f.operation="FRACT"; L(q.outputs["Fac"],f.inputs[0]); a=N("ShaderNodeMath"); a.operation="MULTIPLY"; a.inputs[1].default_value=k; L(f.outputs[0],a.inputs[0])
    s=N("ShaderNodeMath"); s.operation="GREATER_THAN"; s.inputs[1].default_value=2; L(q.outputs["Fac"],s.inputs[0]); x=N("ShaderNodeMix"); x.data_type="RGBA"; L(s.outputs[0],x.inputs[0]); x.inputs[6].default_value=(1,.66,.34,1); x.inputs[7].default_value=(.86,.95,1,1); L(x.outputs[2],b.inputs["Emission Color"]); L(a.outputs[0],b.inputs["Emission Strength"])
def heya():
    """窓の面を、つながった1つの窓ごとにまとめ、くじで明かりを決める。空き家と閉めた店の窓はつかない"""
    from mathutils.kdtree import KDTree
    import city; A=[(l["r"],math.hypot(l["r"][3],l["r"][4])/2) for l in city.chizu()["敷地"] if l.get("st") in("空き家","閉店") and l.get("r")]; n=[0,0]
    for me in {o.data for o in bpy.data.objects if o.type=="MESH"}:
        I={i for i,m in enumerate(me.materials) if m and m.name.split("｜")[-1] in MADO}
        if not I: continue
        F=[p for p in me.polygons if p.material_index in I]; V=[(tuple(me.vertices[v].co),j) for j,p in enumerate(F) for v in p.vertices]; T=KDTree(len(V)); [T.insert(c,i) for i,(c,_) in enumerate(V)]; T.balance(); oya=list(range(len(F)))
        def ne(i):
            while oya[i]!=i: oya[i]=oya[oya[i]]; i=oya[i]
            return i
        for c,j in V:
            for _,i,_ in T.find_range(c,.13): p,q=ne(j),ne(V[i][1]); oya[max(p,q)]=min(p,q)
        G={}; [G.setdefault(ne(j),[]).append(p) for j,p in enumerate(F)]; W=[0.]*len(me.polygons); yo=[a for a in A if abs(a[0][0]-F[0].center.x)<420 and abs(a[0][1]-F[0].center.y)<420]
        for P in G.values():
            x,y,z=(sum(p.center[k] for p in P)/len(P) for k in range(3)); r=random.Random(f"{x:.1f},{y:.1f},{z:.1f}"); n[0]+=1
            if min(P[0].normal.dot(p.normal) for p in P)<-.5: continue                         # 裏表のある板は、ベランダの目かくし。窓ではない
            if r.random()>.44 or any(math.hypot(x-R[0],y-R[1])<g and abs((x-R[0])*math.cos(R[2])+(y-R[1])*math.sin(R[2]))<R[3]/2 and abs((y-R[1])*math.cos(R[2])-(x-R[0])*math.sin(R[2]))<R[4]/2 for R,g in yo): continue
            v=(2 if r.random()<.34 else 1)+r.uniform(.45,.98); n[1]+=1
            for p in P: W[p.index]=v
        (me.attributes.get("あかり") or me.attributes.new("あかり","FLOAT","FACE")).data.foreach_set("value",W)
    print("窓",*n)
def on(S,eyes,far=140):
    """建てたあと、撮る前に1回。eyes は目の場所（x,y）。その近くの街灯だけを本物の明かりにする"""
    [setattr(o.data,"energy",.035) or setattr(o.data,"color",(.62,.74,1)) for o in bpy.data.objects if o.type=="LIGHT" and o.data.type=="SUN"]; sky(S); heya()
    for m in bpy.data.materials:
        n=m.name.split("｜")[-1]; b=next((x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"),None) if m.use_nodes else None
        if not b: continue
        if n in MADO: mado(m,.14 if n=="窓" else .75)
        elif n in TUYO: b.inputs["Emission Color"].default_value=(.90,.96,1,1) if n=="街灯" else b.inputs["Emission Color"].default_value; b.inputs["Emission Strength"].default_value=TUYO[n]
        elif n.startswith("看板灯_"): b.inputs["Emission Strength"].default_value=1.5 if n.endswith("白") else .34
    k=0
    for x,y,z,big in {tuple(round(v,2) for v in q) for q in michi.LAMPS}:
        if eyes and min(math.dist((x,y),e[:2]) for e in eyes)>far: continue
        q=bpy.data.lights.new("街灯の明かり","SPOT"); q.energy=900 if big else 260; q.color=(1,.80,.55) if big else (.86,.95,1); q.spot_size=math.radians(150); q.spot_blend=.6; q.shadow_soft_size=.12; o=bpy.data.objects.new("街灯の明かり",q); o.location=(x,y,z-.12); S.collection.objects.link(o); k+=1
    for x,y,z,*e in {tuple(round(v,2) for v in q) for q in michi.DENKYU}:
        if eyes and min(math.dist((x,y),e[:2]) for e in eyes)>far: continue
        q=bpy.data.lights.new("裸電球","POINT"); q.energy=e[0] if e else 46; q.color=(1,.72,.40); q.shadow_soft_size=.05; o=bpy.data.objects.new("裸電球",q); o.location=(x,y,z); S.collection.objects.link(o)
    print("街灯",k)
