"""のっぺりした白い壁に、年月の汚れを足す。台所と玄関は、床ぎわの黒ずみ、低い所の手あか、壁紙の継ぎ目、天井ぎわの黄ばみ。外廊下は、雨だれ、床からのはね、細いひび。雨だれは、メーターの箱と小窓の下に集める"""
import bpy
from mathutils import Vector
NAMES=("薄い塗装","洗面側の古い壁紙")
class G:
    """節をつなぐ小さな道具。数字と節の出口を、同じように渡せる"""
    def __init__(s,t): s.t=t
    def put(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        else: i.default_value=v
    def m(s,op,a,b=0.,c=0.):
        n=s.t.nodes.new("ShaderNodeMath"); n.operation=op
        for i,v in zip(n.inputs,(a,b,c)): s.put(i,v)
        return n.outputs[0]
    def ramp(s,v,a,b,lo=0.,hi=1.):
        """v が a から b へ動くとき、lo から hi へなめらかに変わる"""
        n=s.t.nodes.new("ShaderNodeMapRange"); n.interpolation_type="SMOOTHSTEP"
        if a>b: a,b,lo,hi=b,a,hi,lo
        for k,x in(("Value",v),("From Min",a),("From Max",b),("To Min",lo),("To Max",hi)): s.put(n.inputs[k],x)
        return n.outputs[0]
    def vec(s,x,y,z):
        n=s.t.nodes.new("ShaderNodeCombineXYZ")
        for i,v in zip(n.inputs,(x,y,z)): s.put(i,v)
        return n.outputs[0]
    def noise(s,v,scale,detail=4,dist=0.):
        n=s.t.nodes.new("ShaderNodeTexNoise"); s.put(n.inputs["Vector"],v); n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=detail; n.inputs["Distortion"].default_value=dist
        return n.outputs[0]
    def tint(s,col,f,c):
        """汚れの色 c を、濃さ f で掛ける"""
        n=s.t.nodes.new("ShaderNodeMix"); n.data_type="RGBA"; n.blend_type="MULTIPLY"; i=[x for x in n.inputs if x.enabled]; o=next(x for x in n.outputs if x.enabled)
        s.put(i[0],f); s.put(i[1],col); s.put(i[2],(*c,1)); return o
def ledges():
    """雨だれの出どころ。外の壁に付いた箱と、小窓の (左, 右, 下)。物が動いても付いていく"""
    r=[]
    for o in bpy.data.objects:
        if o.type!="MESH" or not("メーター箱" in o.name or "屋外のガスメータ" in o.name or "便所の小窓｜枠" in o.name): continue
        q=[o.matrix_world@Vector(b) for b in o.bound_box]; lo=[min(v[i] for v in q) for i in range(3)]; hi=[max(v[i] for v in q) for i in range(3)]
        if -4.6<lo[1]<-4.0 and lo[2]>.3 and hi[2]<2.4 and hi[0]-lo[0]>.12: r.append((round(lo[0],2),round(hi[0],2),round(lo[2],2)))
    low={}
    for a,b,z in sorted(set(r)): low[(a,b)]=min(z,low.get((a,b),9))   # 窓枠は上と下がある。下だけ
    return [(a,b,z) for (a,b),z in low.items()][:8]
def age(m,L):
    t=m.node_tree; b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None)
    if not b or t.nodes.get("年月"): return 0
    g=G(t); geo=t.nodes.new("ShaderNodeNewGeometry"); geo.name="年月"; P=geo.outputs["Position"]
    p=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(P,p.inputs[0]); x,y,z=p.outputs
    q=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(geo.outputs["True Normal"],q.inputs[0]); nx,ny,nz=q.outputs
    up=g.m("LESS_THAN",g.m("ABSOLUTE",nz),.5); out=g.m("MULTIPLY",up,g.m("LESS_THAN",y,-4.0)); inn=g.m("MULTIPLY",up,g.m("GREATER_THAN",y,-4.0))
    side=g.m("GREATER_THAN",g.m("ABSOLUTE",nx),.5); u=g.m("ADD",g.m("MULTIPLY",side,y),g.m("MULTIPLY",g.m("SUBTRACT",1,side),x))   # 壁にそった横の位置
    big=g.noise(P,1.3,4,.6); mid=g.noise(P,5.5,6,.4); fine=g.noise(P,38,4); soft=g.noise(P,4.2,2)
    f=b.inputs["Base Color"]; col=f.links[0].from_socket if f.is_linked else tuple(f.default_value)
    M=lambda *a: a[0] if len(a)==1 else g.m("MULTIPLY",a[0],M(*a[1:]))
    # どこも: ゆっくりした色むら
    col=g.tint(col,g.ramp(big,.38,.66,0,.55),(.90,.86,.77)); 
    # 部屋の中
    foot=M(inn,g.ramp(z,.26,.0),g.ramp(mid,.30,.62,.25,1.)); col=g.tint(col,M(foot,.75),(.46,.38,.28))
    hand=M(inn,g.ramp(z,.24,.44),g.ramp(z,.86,.56),g.ramp(soft,.40,.72),g.ramp(big,.38,.62)); col=g.tint(col,M(hand,.55),(.60,.51,.38))   # 身長80cmの手の高さ
    top=M(inn,g.ramp(z,1.75,2.4),g.ramp(big,.30,.65,.4,1.)); col=g.tint(col,M(top,.6),(.80,.70,.50))
    w=g.m("PINGPONG",g.m("ADD",u,.31),.46); seam=M(inn,g.ramp(w,.0032,.0008),g.ramp(mid,.35,.55,.25,1.)); col=g.tint(col,M(seam,.6),(.50,.42,.31))   # 92cm 幅の継ぎ目
    dust=M(inn,g.ramp(w,.035,.0),g.ramp(mid,.40,.65)); col=g.tint(col,M(dust,.22),(.62,.52,.38))
    # 外廊下
    run=g.noise(g.vec(g.m("MULTIPLY",u,9),0,g.m("MULTIPLY",z,.55)),1,5,.25); wide=g.noise(g.vec(g.m("MULTIPLY",u,2.1),3,g.m("MULTIPLY",z,.4)),1,2)
    rain=M(out,g.ramp(run,.47,.72),g.ramp(wide,.38,.62,.15,1.)); col=g.tint(col,M(rain,.80),(.52,.49,.42))
    splash=M(out,g.ramp(g.m("ADD",z,g.m("MULTIPLY",mid,-.45)),.30,-.20)); col=g.tint(col,M(splash,.9),(.45,.42,.35))
    thin=g.noise(g.vec(g.m("MULTIPLY",u,30),7,g.m("MULTIPLY",z,.9)),1,4,.15)
    for a,b1,z0 in L:   # 箱や窓の下へたれる筋。両はしほど濃く、下へ行くほど薄い
        c,h=(a+b1)/2,(b1-a)/2; d=g.m("ABSOLUTE",g.m("SUBTRACT",x,c)); fall=g.m("SUBTRACT",z0+.02,z)
        drip=M(out,g.ramp(d,h+.03,h-.02),g.ramp(d,h*.2,h*.95,.45,1.),g.m("GREATER_THAN",fall,0),g.ramp(fall,1.05,.0),g.ramp(thin,.36,.66,.12,1.)); col=g.tint(col,M(drip,.85),(.42,.37,.28))
    v=t.nodes.new("ShaderNodeTexVoronoi"); v.feature="DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value=1.15
    wob=g.m("MULTIPLY",g.m("SUBTRACT",g.noise(P,7,5),.5),.34); g.put(v.inputs["Vector"],g.vec(g.m("ADD",u,wob),0,g.m("ADD",z,wob)))
    crack=M(out,g.ramp(v.outputs[0],.0034,.0008),g.ramp(big,.50,.56)); col=g.tint(col,M(crack,.75),(.28,.25,.21))
    t.links.new(col,f)
    r=b.inputs["Roughness"]
    if not r.is_linked: g.put(r,g.m("MINIMUM",g.m("ADD",r.default_value*.9,g.m("MULTIPLY",fine,r.default_value*.22)),1.))
    return 1
def improve():
    ms=[m for m in bpy.data.materials if m.use_nodes and m.node_tree and any(k in m.name for k in NAMES)]
    bpy.context.view_layer.update(); L=ledges(); return f"{sum(age(m,L) for m in ms)} 種類の壁、雨だれ {len(L)} か所"
