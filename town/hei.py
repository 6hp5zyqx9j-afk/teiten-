"""塀と、波板や板の壁の目地。コンクリートブロックは縦の目地がまっすぐ通る芋目地（中に縦の鉄筋を入れるので、日本の塀はたいていこれ）。
   板は1枚ずつの色の差とすき間、波板（トタン）は細かい波と、重ね目、留めくぎの下の赤いさび"""
import math
BLOCK=("塀_ブロック",); ITA=("板壁",); NAMI=("鉄板_灰","鉄板_緑")
class N:
    def __init__(s,t): s.t=t
    def m(s,op,a,b=None,c=None):
        k=s.t.nodes.new("ShaderNodeMath"); k.operation=op
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): k.inputs[i].default_value=v
            else: s.t.links.new(v,k.inputs[i])
        return k.outputs[0]
    def r(s,v,a,b,c,d):
        k=s.t.nodes.new("ShaderNodeMapRange"); [setattr(k.inputs[i],"default_value",w) for i,w in((1,a),(2,b),(3,c),(4,d))]; s.t.links.new(v,k.inputs[0]); return k.outputs[0]
    def rnd(s,a,b):
        c=s.t.nodes.new("ShaderNodeCombineXYZ"); s.t.links.new(a,c.inputs[0]); s.t.links.new(b,c.inputs[1]); w=s.t.nodes.new("ShaderNodeTexWhiteNoise"); w.noise_dimensions="2D"; s.t.links.new(c.outputs[0],w.inputs[0]); return w.outputs[0]
def yoko(t,g):
    """壁に沿った横の長さ（m）。壁の向きから出すので、斜めの塀でも合う"""
    n=N(t); a,p=t.nodes.new("ShaderNodeSeparateXYZ"),t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(g.outputs["True Normal"],a.inputs[0]); t.links.new(g.outputs["Position"],p.inputs[0]); l=n.m("SQRT",n.m("ADD",n.m("MULTIPLY",a.outputs[0],a.outputs[0]),n.m("ADD",n.m("MULTIPLY",a.outputs[1],a.outputs[1]),1e-6)))
    return n.m("DIVIDE",n.m("SUBTRACT",n.m("MULTIPLY",p.outputs[1],a.outputs[0]),n.m("MULTIPLY",p.outputs[0],a.outputs[1])),l)
def medi(t,b,name,g,up,mul):
    """目地と1個ずつの色むらを、色（mul）と、でこぼこ（Normal）に入れる"""
    n=N(t); u=yoko(t,g)
    if name in BLOCK:
        W,H,J=.40,.20,.010; du=n.m("PINGPONG",u,W/2); dv=n.m("PINGPONG",up,H/2); e=n.m("MINIMUM",du,dv); mul(n.r(e,J*.35,J*.75,.70,1)); mul(n.r(n.rnd(n.m("FLOOR",n.m("DIVIDE",u,W)),n.m("FLOOR",n.m("DIVIDE",up,H))),0,1,.88,1.07)); h=n.r(e,J*.3,J*.9,0,1); k=.004
    elif name in ITA:
        W=.165; du=n.m("PINGPONG",u,W/2); i=n.m("FLOOR",n.m("DIVIDE",u,W)); q=n.rnd(i,n.m("MULTIPLY",i,0)); mul(n.r(du,.0025,.006,.32,1)); mul(n.r(q,0,1,.70,1.18)); s=t.nodes.new("ShaderNodeCombineXYZ"); t.links.new(n.m("ADD",n.m("MULTIPLY",u,55),n.m("MULTIPLY",q,40)),s.inputs[0]); t.links.new(n.m("MULTIPLY",up,1.6),s.inputs[1]); w=t.nodes.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value=1; w.inputs["Detail"].default_value=4; t.links.new(s.outputs[0],w.inputs["Vector"]); mul(n.r(w.outputs[0],.3,.72,.80,1.10)); h=n.m("ADD",n.r(du,.001,.006,0,1),n.m("MULTIPLY",w.outputs[0],.25)); k=.005
    else:
        W=.0635; h=n.m("MULTIPLY_ADD",n.m("SINE",n.m("MULTIPLY",u,math.tau/W)),.5,.5); mul(n.r(h,0,.5,.80,1)); S=.762; ds=n.m("PINGPONG",u,S/2); mul(n.r(ds,.003,.009,.60,1)); i=n.m("FLOOR",n.m("DIVIDE",u,S)); mul(n.r(n.rnd(i,n.m("MULTIPLY",i,0)),0,1,.86,1.08)); k=.009
    q=t.nodes.new("ShaderNodeBump"); q.inputs["Strength"].default_value=1; q.inputs["Distance"].default_value=k; t.links.new(h,q.inputs["Height"]); t.links.new(q.outputs[0],b.inputs["Normal"])
ALL=BLOCK+ITA+NAMI
