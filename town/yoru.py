"""夜（19時ごろ）。TOWN_YORU=1 で look.py が使う。日を消し、深い青の空と、街灯、店の明かり、家ごとについたり消えたりする窓の明かりにする。
   形は何も足さない。街灯の場所は michi.LAMPS、窓は置き場所で決まるくじ（いつ撮っても同じ家がついている）"""
import bpy,math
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
    """3.3m四方の部屋ごとに、35%だけ明かりがつく。色は電球と蛍光灯"""
    t=m.node_tree; b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None)
    if not b: return
    N=t.nodes.new; L=t.links.new; g=N("ShaderNodeNewGeometry"); v=N("ShaderNodeVectorMath"); v.operation="DIVIDE"; v.inputs[1].default_value=(3.3,3.3,2.9); f=N("ShaderNodeVectorMath"); f.operation="FLOOR"; L(g.outputs["Position"],v.inputs[0]); L(v.outputs[0],f.inputs[0]); q=N("ShaderNodeTexWhiteNoise"); q.noise_dimensions="3D"; L(f.outputs[0],q.inputs[0])
    c=N("ShaderNodeMath"); c.operation="LESS_THAN"; c.inputs[1].default_value=.35; L(q.outputs["Value"],c.inputs[0]); a=N("ShaderNodeMath"); a.operation="MULTIPLY"; a.inputs[1].default_value=k; L(c.outputs[0],a.inputs[0])
    z=N("ShaderNodeSeparateColor"); L(q.outputs["Color"],z.inputs[0]); s=N("ShaderNodeMath"); s.operation="GREATER_THAN"; s.inputs[1].default_value=.72; L(z.outputs[2],s.inputs[0]); x=N("ShaderNodeMix"); x.data_type="RGBA"; L(s.outputs[0],x.inputs[0]); x.inputs[6].default_value=(1,.66,.34,1); x.inputs[7].default_value=(.86,.95,1,1); L(x.outputs[2],b.inputs["Emission Color"]); L(a.outputs[0],b.inputs["Emission Strength"])
def on(S,eyes,far=140):
    """建てたあと、撮る前に1回。eyes は目の場所（x,y）。その近くの街灯だけを本物の明かりにする"""
    [setattr(o.data,"energy",.035) or setattr(o.data,"color",(.62,.74,1)) for o in bpy.data.objects if o.type=="LIGHT" and o.data.type=="SUN"]; sky(S)
    for m in bpy.data.materials:
        n=m.name.split("｜")[-1]; b=next((x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"),None) if m.use_nodes else None
        if not b: continue
        if n in MADO: mado(m,.10 if n=="窓" else .55)
        elif n in TUYO: b.inputs["Emission Color"].default_value=(.90,.96,1,1) if n=="街灯" else b.inputs["Emission Color"].default_value; b.inputs["Emission Strength"].default_value=TUYO[n]
        elif n.startswith("看板灯_"): b.inputs["Emission Strength"].default_value=1.5 if n.endswith("白") else .34
    k=0
    for x,y,z,big in {tuple(round(v,2) for v in q) for q in michi.LAMPS}:
        if eyes and min(math.dist((x,y),e[:2]) for e in eyes)>far: continue
        q=bpy.data.lights.new("街灯の明かり","SPOT"); q.energy=900 if big else 260; q.color=(1,.80,.55) if big else (.86,.95,1); q.spot_size=math.radians(150); q.spot_blend=.6; q.shadow_soft_size=.12; o=bpy.data.objects.new("街灯の明かり",q); o.location=(x,y,z-.12); S.collection.objects.link(o); k+=1
    print("街灯",k)
