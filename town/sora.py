"""空。高い所ほど濃い青、地平の白いかすみ、日の方の明るさ、底に影のあるちぎれ雲、高い所のすじ雲。遠くの建物は、空の色にかすむ
   sky(scene, 日の向き) を1回呼ぶ。雲は、カメラと窓や車の映り込みにだけ見える。町を照らす明かりは、雲のない一色のまま（ざらつきと時間を増やさない）"""
import bpy,math
from mathutils import Vector
import hosou
LIGHT=(.375,.465,.60)                                                      # 町に届く空の明かり
TOP=(.07,.175,.44); MID=(.20,.38,.69); LOW=(.62,.73,.84)                 # 天頂、中ほど、地平
FAR=14000                                                                  # この距離で、約6割がかすむ（m）
def _dome(t,sun):
    N=hosou.Net(t); V=t.nodes.new("ShaderNodeTexCoord").outputs["Generated"]
    def vec(op,a,b): x=t.nodes.new("ShaderNodeVectorMath"); x.operation=op; N.put(x.inputs[0],a); N.put(x.inputs[1],b); return x.outputs["Value" if op=="DOT_PRODUCT" else "Vector"]
    def xyz(a,b,c): x=t.nodes.new("ShaderNodeCombineXYZ"); [N.put(x.inputs[i],q) for i,q in enumerate((a,b,c))]; return x.outputs[0]
    s=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(V,s.inputs[0]); x,y,z=s.outputs; up=N.m("MAXIMUM",z,0.)
    c=N.mix(N.ramp(up,.0,.30),LOW,MID); c=N.mix(N.ramp(up,.16,.95),c,TOP)
    near=N.m("MAXIMUM",vec("DOT_PRODUCT",V,tuple(sun)),0.); glow=N.m("ADD",N.m("MULTIPLY",N.m("POWER",near,5.),.22),N.m("MULTIPLY",N.m("POWER",near,60.),.5)); c=N.mix(glow,c,(1.05,1.02,.96))
    h=N.m("ADD",up,.075); P=xyz(N.m("DIVIDE",x,h),N.m("DIVIDE",y,h),0.)     # 雲は平らな層。地平に近いほど、つぶれて重なる
    def puff(at): return N.noise(.62,9,.56,at).outputs[0]
    off=vec("ADD",P,(3.7,11.2,2.1)); w=N.noise(1.1,3,.5,off).outputs[1]; w=vec("MULTIPLY",w,(.30,.30,0)); at=vec("ADD",off,w); d=puff(at); e=puff(vec("ADD",at,(sun.x*.16,sun.y*.16,0)))
    big=N.noise(.17,2,.5,off).outputs[0]; edge=N.m("SUBTRACT",.525,N.m("MULTIPLY",N.m("SUBTRACT",big,.5),.55)); q=N.m("SUBTRACT",d,edge)
    a=N.m("MULTIPLY",N.ramp(q,0.,.085),N.ramp(up,.015,.12)); lit=N.ramp(N.m("SUBTRACT",N.m("SUBTRACT",d,e),N.m("MULTIPLY",q,.55)),-.13,.05)      # 日の側は白く、厚い所と裏は灰色
    f=N.noise(1.,6,.62,vec("MULTIPLY",vec("ADD",P,(8.,2.,0)),(.22,1.5,1))).outputs[0]; c=N.mix(N.m("MULTIPLY",N.m("MULTIPLY",N.ramp(f,.50,.78),N.ramp(up,.05,.3)),.42),c,(.80,.86,.92))      # すじ雲
    cloud=N.mix(lit,(.55,.61,.70),(1.45,1.42,1.37)); cloud=N.mix(N.ramp(up,.0,.20,.60,0.),cloud,LOW); return N.mix(N.m("MULTIPLY",a,.94),c,cloud)
def sky(S,sun):
    w=S.world=bpy.data.worlds.new("空"); w.use_nodes=True; t=w.node_tree; bg=next(x for x in t.nodes if x.type=="BACKGROUND"); o=next(x for x in t.nodes if x.type=="OUTPUT_WORLD"); bg.inputs[0].default_value=(*LIGHT,1)
    see=t.nodes.new("ShaderNodeBackground"); t.links.new(_dome(t,Vector(sun).normalized()),see.inputs[0]); l=t.nodes.new("ShaderNodeLightPath"); m=t.nodes.new("ShaderNodeMath"); m.operation="MAXIMUM"; t.links.new(l.outputs["Is Camera Ray"],m.inputs[0]); t.links.new(l.outputs["Is Glossy Ray"],m.inputs[1])
    x=t.nodes.new("ShaderNodeMixShader"); t.links.new(m.outputs[0],x.inputs[0]); t.links.new(bg.outputs[0],x.inputs[1]); t.links.new(see.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0]); haze(S)
def haze(S):
    """遠くほど、地平の空の色に近づける。撮ったあとに距離で重ねるので、時間は増えない"""
    S.view_layers[0].use_pass_z=True; g=bpy.data.node_groups.new("かすみ","CompositorNodeTree"); g.interface.new_socket("Image",in_out="OUTPUT",socket_type="NodeSocketColor"); S.compositing_node_group=g; S.render.use_compositing=True
    r=g.nodes.new("CompositorNodeRLayers"); o=g.nodes.new("NodeGroupOutput"); z=next(x for x in r.outputs if x.name in("Depth","Z"))
    def m(op,a,b):
        x=g.nodes.new("ShaderNodeMath"); x.operation=op
        for i,v in enumerate((a,b)):
            if hasattr(v,"is_output"): g.links.new(v,x.inputs[i])
            else: x.inputs[i].default_value=v
        return x.outputs[0]
    f=m("MULTIPLY",m("SUBTRACT",1.,m("EXPONENT",m("DIVIDE",z,-FAR),0.)),m("LESS_THAN",z,50000.))
    x=g.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; g.links.new(f,x.inputs[0]); g.links.new(r.outputs["Image"],x.inputs[6]); x.inputs[7].default_value=(*(k*.92 for k in LOW),1); g.links.new(x.outputs[2],o.inputs[0])
