"""ベランダの鉄の手すりと室外機に、雨ざらしの年月を足す。手すりは、上の面の白ちゃけ、もたれる所の手ずれ、格子の付け根のさびと塗りはがれ、下へたれるさび水。室外機は、天板の砂ぼこりと雨のしみ、上のふちから下へ流れた黒い筋、足もとのはね、角のさび、日に焼けた黄ばみ。形と名前は変えず、材質に掛ける。同じ材質を使うほかの物を汚さないよう、ここだけの写しにする"""
import bpy,os,runpy
from mathutils import Vector
G=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"020_kabe.py"))["G"]      # 節をつなぐ道具は、壁の改良と同じ物を使う
HOME=("EXTERIOR","EMPTY_ROOM","外｜建物","外｜道と駐車場")      # いつも置いてある物の入れ物。季節や天気の物には触らない
def box(o):
    q=[o.matrix_world@Vector(b) for b in o.bound_box]; return [min(v[i] for v in q) for i in range(3)],[max(v[i] for v in q) for i in range(3)]
class W:
    """1つの材質に、世界の位置で汚れを重ねる"""
    def __init__(s,m):
        t=s.t=m.node_tree; s.b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None); s.ok=bool(s.b) and not t.nodes.get("ベランダの年月")
        if not s.ok: return
        g=s.g=G(t); geo=t.nodes.new("ShaderNodeNewGeometry"); geo.name="ベランダの年月"; s.P=geo.outputs["Position"]
        def xyz(v): n=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(v,n.inputs[0]); return n.outputs
        s.x,s.y,s.z=xyz(s.P); s.nx,s.ny,s.nz=xyz(geo.outputs["True Normal"]); s.up=g.ramp(s.nz,.35,.8); s.wall=g.m("LESS_THAN",g.m("ABSOLUTE",s.nz),.6)
        f=s.b.inputs["Base Color"]; s.col=f.links[0].from_socket if f.is_linked else tuple(f.default_value); r=s.b.inputs["Roughness"]; s.r=r.links[0].from_socket if r.is_linked else r.default_value
        s.big=g.noise(s.P,3.1,4,.5); s.mid=g.noise(s.P,17,5,.5); s.fine=g.noise(s.P,95,4,.3)
    def M(s,*a): return a[0] if len(a)==1 else s.g.m("MULTIPLY",a[0],s.M(*a[1:]))
    def sub(s,a,b): return s.g.m("SUBTRACT",a,b)
    def add(s,a,b): return s.g.m("ADD",a,b)
    def mul(s,f,c): s.col=s.g.tint(s.col,f,c)
    def mix(s,f,c):
        """塗りつぶす色。下の色が濃くても、同じ色になる"""
        n=s.t.nodes.new("ShaderNodeMix"); n.data_type="RGBA"; i=[x for x in n.inputs if x.enabled]; s.g.put(i[0],f); s.g.put(i[1],s.col); s.g.put(i[2],(*c,1)); s.col=next(x for x in n.outputs if x.enabled)
    def rough(s,f,to): s.r=s.add(s.M(s.r,s.sub(1.,f)),s.M(f,to))
    def end(s): s.t.links.new(s.col,s.b.inputs["Base Color"]); s.g.put(s.b.inputs["Roughness"],s.r); return 1
def rail(m,z0,z1):
    """z0 は格子の下の付け根、z1 は上の付け根"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; M=s.M; wob=s.sub(s.mid,.5); low=s.sub(s.z,z0); top=s.sub(z1,s.z)
    bar=g.noise(g.vec(M(s.x,6.3),0,M(s.z,.25)),1,2); some=g.ramp(bar,.44,.60)                                    # 傷みの進み方は、格子ごとにちがう
    s.mul(g.ramp(s.big,.34,.66,.0,.8),(1.42,1.36,1.32)); s.mul(M(g.ramp(s.mid,.45,.65),.6),(.70,.68,.66))         # 日に焼けた塗りのむら
    hand=M(s.up,g.ramp(s.z,z1-.01,z1+.03)); lean=g.ramp(g.m("ABSOLUTE",s.sub(s.x,1.7)),.75,.25)
    s.mix(M(hand,g.ramp(s.add(s.big,M(wob,.6)),.30,.62,.25,.75),s.sub(1.,M(lean,.7))),(.30,.235,.20)); s.rough(M(hand,s.sub(1.,lean)),.85)   # 上の面は白い粉をふく
    s.mul(M(hand,lean,.6),(.62,.55,.48)); s.rough(M(hand,lean),.34)                                               # もたれる所は、手ずれで黒く光る
    near=g.m("MAXIMUM",M(g.ramp(low,.17,.0),s.add(M(some,.65),.35)),M(g.ramp(g.m("ABSOLUTE",top),.075,.0),some))   # 水のたまる付け根
    q=s.sub(s.add(s.add(M(s.mid,.62),M(s.fine,.38)),M(near,.34)),.07); halo=g.ramp(q,.56,.66); chip=g.ramp(q,.625,.650); core=g.ramp(q,.655,.690)
    s.mul(M(halo,.6),(.92,.70,.52)); s.mix(M(chip,.75),(.25,.20,.165)); s.mix(M(core,.92),(.130,.054,.026)); s.mix(M(core,g.ramp(s.fine,.50,.64),.7),(.195,.085,.038)); s.rough(core,.92)
    run=g.noise(g.vec(M(s.x,60),M(s.y,60),M(s.z,1.7)),1,3,.1); s.mix(M(s.wall,g.ramp(run,.52,.66),g.ramp(top,.55,.03),g.ramp(top,-.01,.01),some,.55),(.22,.095,.045))   # 上の付け根からたれるさび水
    return s.end()
def unit(m,lo,hi,body):
    """室外機。body は塗った胴。ほかは格子や金具"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; M=s.M; wob=s.sub(s.mid,.5); foot=s.sub(s.z,lo[2]); fall=s.sub(hi[2],s.z); side=g.m("GREATER_THAN",g.m("ABSOLUTE",s.nx),.5); u=s.add(M(side,s.y),M(s.sub(1.,side),s.x))
    ex=g.m("MINIMUM",s.sub(s.x,lo[0]),s.sub(hi[0],s.x)); ey=g.m("MINIMUM",s.sub(s.y,lo[1]),s.sub(hi[1],s.y)); edge=g.m("MINIMUM",ex,ey)
    s.mul(g.ramp(s.big,.30,.66,.35,.95),(.90,.83,.68))                                                             # 日に焼けた黄ばみ
    if body:
        s.mul(M(s.up,g.ramp(s.add(s.big,M(wob,.5)),.28,.72,.45,.85)),(.66,.61,.52)); s.rough(M(s.up,.8),.85)                    # 天板の砂ぼこり
        e=g.m("ABSOLUTE",s.sub(g.noise(s.P,6.5,3,.8),.55)); s.mul(M(s.up,g.ramp(e,.020,.002),g.ramp(s.big,.48,.60),.35),(.52,.45,.34))   # 水たまりの乾いたふち
        s.mul(M(s.up,g.ramp(s.add(edge,M(wob,.03)),.035,.004),.75),(.46,.41,.32))                                         # 天板のふちの黒ずみ
    run=g.noise(g.vec(M(u,34),side,M(s.z,1.5)),1,4,.15); wide=g.noise(g.vec(M(u,7),side,2.),1,2)
    s.mul(M(s.wall,g.ramp(run,.46,.64),g.ramp(wide,.36,.60,.15,1.),g.ramp(fall,.62,.02,.12,1.),.75),(.45,.41,.33))             # 上のふちから流れた黒い筋
    s.mul(M(s.wall,g.ramp(s.add(foot,M(wob,.16)),.20,.0),.85),(.50,.43,.33))                                           # 床からのはね
    if body:
        near=M(g.m("MAXIMUM",g.ramp(foot,.07,.004),M(g.ramp(edge,.022,.003),g.ramp(fall,.05,.004))),g.ramp(g.noise(s.P,5.2,2,.3),.46,.60)); q=s.add(s.add(M(s.mid,.6),M(s.fine,.4)),M(near,.22))
        s.mul(M(near,g.ramp(q,.56,.68),.9),(.78,.50,.28)); s.mix(M(near,g.ramp(q,.66,.70),.9),(.17,.070,.030)); s.rough(M(near,g.ramp(q,.66,.70)),.9)   # 足もとと角のさび
    return s.end()
def swap(o,new,key,f):
    n=0
    for sl in o.material_slots:
        m=sl.material
        if not m or not m.node_tree: continue
        k=(m.name,key)
        if k not in new:
            c=m.copy(); c.name="ベランダ｜"+m.name; new[k]=c if f(c) else m
        sl.link="OBJECT"; sl.material=new[k]; n+=1                                                                  # 形を分け合う、ほかの場所の物には移らない
    return n
def improve():
    bpy.context.view_layer.update(); A=[]; B=[]
    for o in bpy.data.objects:
        if o.type not in("MESH","CURVE") or not o.material_slots or not any(c.name in HOME for c in o.users_collection): continue
        a,b=box(o)
        if a[1]>3.80 and b[1]<4.15 and a[2]>-.30 and b[2]<1.30 and b[0]>-4.2 and a[0]<7.8 and any(sl.material and "赤錆" in sl.material.name for sl in o.material_slots): A.append((o,a,b))
        elif a[0]>2.55 and b[0]<3.65 and a[1]>2.80 and b[1]<3.40 and a[2]>-.06 and b[2]<.80: B.append((o,a,b))
    new={}; n=[0,0]; bars=[(a[2],b[2]) for o,a,b in A if b[2]-a[2]>.6]
    if bars:
        z0,z1=sorted(x[0] for x in bars)[len(bars)//2],sorted(x[1] for x in bars)[len(bars)//2]
        for o,a,b in A: n[0]+=swap(o,new,"手すり",lambda m:rail(m,z0,z1))
    big=next(((a,b) for o,a,b in B if "室外機" in o.name),None)
    if big:
        for o,a,b in B: k="象牙" in o.material_slots[0].name; n[1]+=swap(o,new,"胴" if k else "金具",lambda m:unit(m,*big,k))
    return f"手すり {n[0]}（格子 {len(bars)}）、室外機 {n[1]} {sorted({o.name.split('.')[0] for o,a,b in B})}、材質 {len(new)}"
