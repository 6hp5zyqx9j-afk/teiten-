"""冷蔵庫と電子レンジに、長く使った跡を足す。把手とつまみのまわりの手あか、上の面の油ぼこりと缶の輪じみ、扉の下の端のさび、合わせ目の黒ずみ、はねた汁。形と名前は変えず、材質に汚れを掛ける"""
import bpy,os,runpy,math
from mathutils import Vector
G=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"020_kabe.py"))["G"]      # 節をつなぐ道具は、壁の改良と同じ物を使う
FRIDGE="冷蔵庫の薄い生活摩耗"; RANGE="レンジ焼付塗装の拭き艶"; GRIP="手が触れる部分の樹脂"; FACE="抗菌ABS・黄変"
def box(name):
    """物の (下, 上)。無ければ None"""
    o=bpy.data.objects.get(name)
    if not o: return None
    q=[o.matrix_world@Vector(b) for b in o.bound_box]; return [min(v[i] for v in q) for i in range(3)],[max(v[i] for v in q) for i in range(3)]
class W:
    """1つの材質に、汚れを順に掛ける"""
    def __init__(s,m):
        t=s.t=m.node_tree; s.b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None); s.ok=bool(s.b) and not t.nodes.get("家電の年月")
        if not s.ok: return
        g=s.g=G(t); geo=t.nodes.new("ShaderNodeNewGeometry"); geo.name="家電の年月"
        P=geo.outputs["Position"]; N=geo.outputs["True Normal"]; o=bpy.data.objects.get("冷蔵庫扉.002")
        if o and FRIDGE in m.name:   # 開いた扉は、閉じた時の場所に戻して考える。開けても閉めても同じ汚れになる
            h=o.matrix_world.translation; c=bpy.data.objects.get("冷蔵庫扉")
            if c:
                M=c.matrix_world@o.matrix_world.inverted(); a=M.to_euler().z; p=s.xyz(P)
                P2=s.turn(P,a,M.translation); N2=s.turn(N,a,None); f=g.m("MULTIPLY",g.m("MULTIPLY",g.m("LESS_THAN",g.m("SUBTRACT",p[1],p[0]),-3.348),g.m("LESS_THAN",p[1],-2.655)),g.m("MULTIPLY",g.m("GREATER_THAN",p[0],.6075),g.m("LESS_THAN",p[2],.79)))
                P,N=s.pick(f,P,P2),s.pick(f,N,N2)
        s.P=P; s.x,s.y,s.z=s.xyz(P); s.nx,s.ny,s.nz=s.xyz(N); f=s.b.inputs["Base Color"]; s.col=f.links[0].from_socket if f.is_linked else tuple(f.default_value)
        s.up=g.m("GREATER_THAN",s.nz,.6); s.front=g.m("MULTIPLY",g.m("GREATER_THAN",s.nx,.5),g.m("GREATER_THAN",s.x,.608)); s.big=g.noise(P,4.5,4,.6); s.mid=g.noise(P,17,6,.6); s.fine=g.noise(P,85,4,.3); s.wet=0.
    def xyz(s,v):
        n=s.t.nodes.new("ShaderNodeSeparateXYZ"); s.t.links.new(v,n.inputs[0]); return n.outputs
    def turn(s,v,a,d):
        n=s.t.nodes.new("ShaderNodeVectorRotate"); n.rotation_type="Z_AXIS"; s.t.links.new(v,n.inputs["Vector"]); n.inputs["Angle"].default_value=a
        if d is None: return n.outputs[0]
        k=s.t.nodes.new("ShaderNodeVectorMath"); s.t.links.new(n.outputs[0],k.inputs[0]); k.inputs[1].default_value=d; return k.outputs[0]
    def pick(s,f,a,b):
        n=s.t.nodes.new("ShaderNodeMix"); n.data_type="VECTOR"; i=[x for x in n.inputs if x.enabled]; s.g.put(i[0],f); s.t.links.new(a,i[1]); s.t.links.new(b,i[2]); return next(x for x in n.outputs if x.enabled)
    def M(s,*a): return a[0] if len(a)==1 else s.g.m("MULTIPLY",a[0],s.M(*a[1:]))
    def add(s,f,c,rough=0.):
        """汚れの濃さ f、掛ける色 c、ざらつきの増えかた rough"""
        s.col=s.g.tint(s.col,f,c)
        if rough: s.wet=s.g.m("ADD",s.wet,s.g.m("MULTIPLY",f,rough))
    def spot(s,y,z,ry,rz,soft=1.):
        """正面の (y,z) を中心にした、にじんだ楕円"""
        g=s.g; a=g.m("DIVIDE",g.m("SUBTRACT",s.y,y),ry); b=g.m("DIVIDE",g.m("SUBTRACT",s.z,z),rz); d=g.m("SQRT",g.m("ADD",g.m("MULTIPLY",a,a),g.m("MULTIPLY",b,b)))
        return g.ramp(g.m("ADD",d,g.m("MULTIPLY",g.m("SUBTRACT",s.mid,.5),1.1)),1.15,.25*soft)
    def ring(s,x,y,r,gap):
        """缶の底の輪じみ。gap の向きが切れている"""
        g=s.g; a=g.m("SUBTRACT",s.x,x); b=g.m("SUBTRACT",s.y,y); d=g.m("SQRT",g.m("ADD",g.m("MULTIPLY",a,a),g.m("MULTIPLY",b,b))); e=g.m("ABSOLUTE",g.m("SUBTRACT",d,r))
        cut=g.ramp(g.m("ADD",g.m("MULTIPLY",a,math.cos(gap)/r),g.m("MULTIPLY",b,math.sin(gap)/r)),.85,.35); return s.M(g.ramp(e,.0042,.0012),cut,g.ramp(s.mid,.32,.55,.35,1.))
    def rust(s,near):
        """near（0〜1）の所だけ、塗装が浮いて出たさび。まわりは茶色くにじむ"""
        g=s.g; near=g.m("MULTIPLY",near,g.ramp(g.noise(s.P,7.5,2,.3),.50,.64)); q=g.m("ADD",g.m("MULTIPLY",s.mid,.6),g.m("MULTIPLY",s.fine,.4)); v=g.m("ADD",q,g.m("MULTIPLY",near,.22))
        s.add(s.M(near,g.ramp(v,.60,.70)),(.80,.58,.36)); s.add(s.M(near,g.ramp(v,.685,.72)),(.42,.23,.13),.3)
    def end(s):
        s.t.links.new(s.col,s.b.inputs["Base Color"]); r=s.b.inputs["Roughness"]; old=r.links[0].from_socket if r.is_linked else r.default_value
        s.g.put(r,s.g.m("MINIMUM",s.g.m("ADD",old,s.wet),.95)); return 1
def grips(names):
    """把手の (y の中心, z の中心, z の半分)。見つかった物だけ"""
    return [((a[1]+b[1])/2,(a[2]+b[2])/2,(b[2]-a[2])/2) for a,b in filter(None,map(box,names))]
def fridge(m):
    s=W(m); B=box("冷蔵庫"); D=[d for d in(box("冷蔵庫扉"),box("冷蔵庫扉.001")) if d]
    if not s.ok or not B or not D: return 0
    g=s.g; lo,hi=B; y0,y1=lo[1],hi[1]
    s.add(g.ramp(s.big,.34,.68,.15,.8),(.95,.90,.78))                                                              # 全体の黄ばみ
    for y,z,h in grips(("把手.005","把手.006")):                                                                    # 把手のまわりの手あか。指の当たる側へ広がる
        s.add(s.M(s.front,s.spot(y-.03,z,.17,h+.10),.7),(.84,.76,.62),.10); s.add(s.M(s.front,s.spot(y-.02,z-.01,.065,h+.015),g.ramp(s.fine,.25,.65,.7,1.),.6),(.70,.60,.46),.12)
    for a,b in D:
        e=g.m("MINIMUM",g.m("SUBTRACT",s.y,a[1]),g.m("SUBTRACT",b[1],s.y)); foot=g.m("SUBTRACT",s.z,a[2]); inz=s.M(g.m("GREATER_THAN",foot,-.004),g.m("LESS_THAN",s.z,b[2]+.004),g.m("GREATER_THAN",s.x,a[0]-.002))
        s.rust(s.M(inz,g.m("MAXIMUM",g.ramp(foot,.045,.004),s.M(g.ramp(foot,.13,.01),g.ramp(e,.07,.01)))))          # 扉の下の端と角
        s.add(s.M(inz,g.ramp(g.m("MINIMUM",foot,g.m("SUBTRACT",b[2],s.z)),.022,.0),g.ramp(s.mid,.3,.6,.4,1.),.6),(.55,.47,.37))   # 合わせ目にたまる黒ずみ
    run=g.noise(g.vec(g.m("MULTIPLY",s.y,42),2,g.m("MULTIPLY",s.z,2.6)),1,3,.1); s.add(s.M(s.front,g.ramp(run,.62,.70),g.ramp(s.big,.45,.60),.5),(.72,.58,.40))   # たれた汁
    s.add(s.M(s.front,g.ramp(s.fine,.665,.70),g.ramp(s.big,.44,.60),.7),(.58,.42,.26))                                  # はねた点
    s.add(s.M(s.front,g.ramp(s.z,.42,.08),g.ramp(s.mid,.30,.66),.65),(.66,.59,.49),.08)                                 # 床からのほこり
    side=s.M(g.m("GREATER_THAN",g.m("ABSOLUTE",s.ny),.5),g.m("LESS_THAN",s.x,hi[0]+.004)); s.add(s.M(side,g.ramp(s.z,.65,.05),g.ramp(s.mid,.28,.66),.8),(.58,.51,.42),.08)
    s.add(s.M(side,g.ramp(s.z,hi[2]-.16,hi[2]),g.ramp(s.big,.3,.62,.3,1.),.6),(.70,.60,.44)); s.rust(s.M(side,g.ramp(s.z,lo[2]+.07,lo[2]+.005)))
    top=s.M(s.up,g.m("GREATER_THAN",s.z,hi[2]-.02)); s.add(s.M(top,g.ramp(s.mid,.22,.6,.45,1.),.85),(.60,.51,.38),.22)  # 上の面の油ぼこり
    return s.end()
def oven(m):
    s=W(m); B=box("電子レンジ")
    if not s.ok or not B: return 0
    g=s.g; lo,hi=B; cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2; s.add(g.ramp(s.big,.34,.66,.2,.85),(.94,.87,.71))
    wall=g.m("LESS_THAN",g.m("ABSOLUTE",s.nz),.5); wipe=g.ramp(g.noise(g.vec(g.m("MULTIPLY",s.x,5),g.m("MULTIPLY",s.y,22),0),1,4,.8),.36,.64)
    e=g.m("MINIMUM",g.m("MINIMUM",g.m("SUBTRACT",s.x,lo[0]),g.m("SUBTRACT",hi[0],s.x)),g.m("MINIMUM",g.m("SUBTRACT",s.y,lo[1]),g.m("SUBTRACT",hi[1],s.y)))
    back=g.ramp(g.m("ADD",s.x,g.m("MULTIPLY",g.m("SUBTRACT",s.big,.5),.35)),hi[0]-.12,lo[0]+.06)                       # 手のとどかない奥ほど、ほこりが残る
    s.add(s.M(s.up,g.m("MAXIMUM",back,g.m("MULTIPLY",wipe,.45)),g.ramp(s.fine,.25,.6,.6,1.),.85),(.66,.57,.43),.22)
    s.add(s.M(s.up,g.ramp(e,.030,.004),g.ramp(s.mid,.3,.58,.35,1.),.6),(.62,.52,.38),.1)
    for x,y,r,a in((lo[0]+.29,cy-.15,.033,.9),(lo[0]+.355,cy-.035,.033,1.5),(lo[0]+.25,cy+.13,.041,4.4)): s.add(s.M(s.up,s.ring(x,y,r,a),.45),(.50,.36,.22))   # 缶と湯のみの輪じみ
    s.add(s.M(s.up,g.ramp(s.fine,.67,.70),g.ramp(s.big,.45,.6),.7),(.55,.40,.25))
    s.add(s.M(wall,g.ramp(s.z,hi[2]-.03,lo[2]),g.ramp(s.mid,.3,.65,.2,1.),.6),(.68,.59,.45),.08); s.rust(s.M(wall,g.ramp(s.z,lo[2]+.035,lo[2]+.003))); s.rust(s.M(s.up,g.ramp(e,.012,.002)))
    return s.end()
def face(m):
    """レンジの正面（つまみの板と扉の枠）。同じ材質の、離れた所の物には掛けない"""
    s=W(m); B=box("電子レンジ")
    if not s.ok or not B: return 0
    g=s.g; lo,hi=B; here=s.M(g.m("GREATER_THAN",s.x,hi[0]-.03),g.m("LESS_THAN",s.x,hi[0]+.05),g.m("GREATER_THAN",s.y,lo[1]-.01),g.m("LESS_THAN",s.y,hi[1]+.01),g.m("GREATER_THAN",s.z,lo[2]-.01),g.m("LESS_THAN",s.z,hi[2]+.02))
    s.add(s.M(here,g.ramp(s.big,.34,.66,.2,.8)),(.95,.88,.73))
    for a,b in filter(None,(box("ダイヤル"),box("ダイヤル.001"))): s.add(s.M(here,s.spot((a[1]+b[1])/2,(a[2]+b[2])/2,.052,.052),.8),(.66,.53,.36),.1)
    h=box("把手受"); k=box("把手受.001")
    if h and k: s.add(s.M(here,s.spot((h[0][1]+h[1][1])/2,(h[0][2]+k[1][2])/2,.045,.13),.8),(.66,.54,.37),.1)
    s.add(s.M(here,g.ramp(s.z,lo[2]+.07,lo[2]+.01),g.ramp(s.mid,.3,.6,.3,1.),.7),(.60,.49,.34)); s.add(s.M(here,g.ramp(s.fine,.655,.69),.7),(.55,.38,.22)); return s.end()
def grip(m):
    s=W(m)
    if not s.ok: return 0
    s.add(s.g.ramp(s.mid,.28,.66,.25,.85),(.74,.63,.46),.06); return s.end()
def improve():
    bpy.context.view_layer.update(); r={}
    for k,key,f in(("冷蔵庫",FRIDGE,fridge),("レンジ",RANGE,oven),("レンジの正面",FACE,face),("把手",GRIP,grip)):
        r[k]=sum(f(m) for m in list(bpy.data.materials) if key in m.name and m.use_nodes and m.node_tree)
    return "、".join(f"{k} {v}" for k,v in r.items())
