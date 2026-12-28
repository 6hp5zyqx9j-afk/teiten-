"""コンクリートの床に、歩いた跡と雨の跡を足す。外廊下は、すり減った通り道、手すり側の黒ずみと苔、壁ぎわの泥、雨水の乾いた輪、目地、ひびとその補修、手すりの足もとのさび。玄関の土間は靴の砂と隅のほこり、ベランダは排水の側の黒ずみと室外機の水の跡。形と名前は変えず、材質に汚れを掛ける"""
import bpy,os,runpy
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); G=runpy.run_path(os.path.join(HERE,"020_kabe.py"))["G"]; path=runpy.run_path(os.path.join(HERE,"030_yuka.py"))["path"]   # 節をつなぐ道具は、前の改良と同じ物を使う
def box(o):
    q=[o.matrix_world@Vector(b) for b in o.bound_box]; return [min(v[i] for v in q) for i in range(3)],[max(v[i] for v in q) for i in range(3)]
class C:
    """床1つ分の材質。上を向いた面だけに掛ける"""
    def __init__(s,m):
        t=s.t=m.node_tree; s.b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None) if t else None; s.ok=bool(s.b) and not t.nodes.get("土間の年月")
        if not s.ok: return
        g=s.g=G(t); geo=t.nodes.new("ShaderNodeNewGeometry"); geo.name="土間の年月"; s.P=geo.outputs["Position"]; p=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(s.P,p.inputs[0]); s.x,s.y,_=p.outputs
        q=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(geo.outputs["True Normal"],q.inputs[0]); s.up=g.m("GREATER_THAN",q.outputs[2],.7)
        f=s.b.inputs["Base Color"]; s.col=f.links[0].from_socket if f.is_linked else tuple(f.default_value); r=s.b.inputs["Roughness"]; s.r=r.links[0].from_socket if r.is_linked else r.default_value
        s.big=g.noise(s.P,1.5,4,.6); s.mid=g.noise(s.P,6.5,6,.5); s.fine=g.noise(s.P,60,3)
    def M(s,*a): return a[0] if len(a)==1 else s.g.m("MULTIPLY",a[0],s.M(*a[1:]))
    def mul(s,f,c): s.col=s.g.tint(s.col,s.M(s.up,f),c)
    def rag(s,v,k,by=None): return s.g.m("ADD",v,s.M(s.g.m("SUBTRACT",s.mid if by is None else by,.5),k))      # ふちを不規則にする
    def spot(s,x,y,sx=1.,sy=1.):
        """点からの距離。sx、sy で縦長や横長にする"""
        g=s.g; a=s.M(g.m("SUBTRACT",s.x,x),1/sx); b=s.M(g.m("SUBTRACT",s.y,y),1/sy); return g.m("SQRT",g.m("ADD",s.M(a,a),s.M(b,b)))
    def rings(s,f,c):
        """水たまりが乾いた跡。中はうすく、ふちだけ濃い"""
        g=s.g; n=g.noise(s.P,1.9,3,.9); e=g.m("ABSOLUTE",g.m("SUBTRACT",n,.57)); s.mul(s.M(f,g.ramp(n,.565,.60),.45),(.80,.79,.76)); s.mul(s.M(f,g.ramp(e,.012,.002),g.ramp(s.mid,.3,.55,.35,1.),.6),c)
    def crack(s,scale,f,w=.004):
        g=s.g; v=s.t.nodes.new("ShaderNodeTexVoronoi"); v.feature="DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value=scale; k=s.M(g.m("SUBTRACT",s.mid,.5),.30); j=s.M(g.m("SUBTRACT",g.noise(s.P,19,3),.5),.07)
        g.put(v.inputs["Vector"],g.vec(g.m("ADD",s.x,g.m("ADD",k,j)),g.m("SUBTRACT",s.y,g.m("ADD",k,j)),0)); d=v.outputs[0]; s.mul(s.M(f,g.ramp(d,w*4,0),.35),(.62,.59,.54)); s.mul(s.M(f,g.ramp(d,w,w*.3),.9),(.24,.22,.20))
    def grain(s): s.mul(s.g.ramp(s.fine,.60,.72,0,.5),(.62,.59,.54)); s.mul(s.g.ramp(s.big,.36,.66,0,.7),(.80,.77,.71))
    def end(s,shine=None):
        g=s.g; s.t.links.new(s.col,s.b.inputs["Base Color"])
        if shine is not None: g.put(s.b.inputs["Roughness"],g.m("MAXIMUM",g.m("SUBTRACT",s.r,s.M(s.up,shine)),.25))
        return 1
def posts(lo,hi):
    """床に立つ手すりの足の位置"""
    r=set()
    for o in bpy.data.objects:
        if o.type!="MESH" or not any(k in o.name for k in("手すり","手摺","rail foot","stanchion","支柱")): continue
        a,b=box(o)
        if lo[0]<=a[0] and b[0]<=hi[0] and lo[1]-.15<=a[1] and b[1]<=hi[1]+.15 and abs(a[2]-hi[2])<.12 and b[0]-a[0]<.2 and b[1]-a[1]<.2: r.add((round((a[0]+b[0])/2,1),round((a[1]+b[1])/2,1)))
    return sorted(r)[:10]
def rouka(s,lo,hi):
    g=s.g; out=lo[1]; wall=-4.04; fo=g.m("SUBTRACT",s.y,out); fw=g.m("SUBTRACT",wall,s.y); s.grain()
    lane=g.ramp(s.rag(g.m("ABSOLUTE",g.m("SUBTRACT",s.y,-4.74)),.35,s.big),.46,.16)                                                             # みんなが歩く所
    s.mul(s.M(g.m("SUBTRACT",1.,lane),g.ramp(s.mid,.25,.65,.45,1.),.85),(.60,.57,.50)); s.mul(lane,(1.26,1.24,1.20))
    moss=g.ramp(s.rag(fo,.42),.36,.05); s.mul(s.M(moss,.9),(.44,.44,.35)); s.mul(s.M(g.ramp(s.rag(fo,.22),.13,.02),.8),(.42,.43,.31))              # 雨のかかる手すり側。黒ずみと苔
    s.mul(s.M(g.ramp(s.rag(fw,.16),.17,.0),.85),(.47,.42,.35)); s.mul(s.M(g.ramp(fw,.022,.004),.8),(.38,.35,.30))                                 # 壁ぎわにたまる泥
    n=g.noise(g.vec(s.M(s.x,7),s.M(s.y,1.3),0),1,4,.2); s.mul(s.M(g.ramp(n,.52,.70),g.ramp(fo,1.0,.1),.65),(.62,.60,.54))                            # 外から吹きこんだ雨の筋
    s.rings(g.ramp(fo,1.35,.5),(.48,.45,.39))
    for x in(1.0,-2.6,-6.2): s.mul(s.M(g.ramp(s.rag(s.spot(x,-4.12,1.25,1.),.45),.62,.18),.75),(.58,.53,.45))                                    # 戸口の前は、靴の泥で黒ずむ
    s.mul(s.M(g.ramp(s.rag(s.spot(1.88,-4.12,.7,1.),.30),.42,.06),.8),(.46,.45,.38))                                                              # 雨どいの足もと
    j=g.m("PINGPONG",g.m("ADD",s.x,.18),.9); s.mul(s.M(g.ramp(j,.045,.006),g.ramp(s.mid,.3,.6,.3,1.),.55),(.62,.58,.50)); s.mul(s.M(g.ramp(j,.0065,.004),.92),(.26,.25,.22))   # 1.8mごとの目地
    s.crack(.62,s.M(g.ramp(s.big,.53,.59),.8)); w=s.M(g.m("SUBTRACT",s.mid,.5),.34); d=g.m("ABSOLUTE",g.m("ADD",g.m("SUBTRACT",g.m("ADD",s.x,s.M(s.y,.45)),-2.05),w))
    s.mul(s.M(g.ramp(d,.034,.026),g.ramp(s.y,-5.35,-5.2),g.ramp(s.y,-4.25,-4.4),.9),(1.32,1.30,1.25))                                                 # ひびを埋めた、色の合わない補修
    v=g.noise(s.P,9,1); s.mul(s.M(g.ramp(v,.735,.75),lane,.7),(.40,.38,.35))                                                                         # 踏まれて黒くなった点
    P=posts(lo,hi)
    for x,y in P[:6]: s.mul(s.M(g.ramp(s.rag(s.spot(x,y+.05,.8,1.5),.10),.13,.02),.8),(.60,.36,.21))
    return s.end(s.M(lane,.12)),len(P)
def beranda(s,lo,hi):
    g=s.g; fo=g.m("SUBTRACT",3.95,s.y); fi=g.m("SUBTRACT",s.y,2.83); s.grain()
    s.mul(s.M(g.ramp(s.rag(fo,.50),.52,.06),.85),(.56,.55,.50)); s.mul(s.M(g.ramp(s.rag(fo,.20),.15,.02),.8),(.50,.52,.46)); s.mul(s.M(g.ramp(s.rag(fi,.14),.12,.0),.75),(.52,.47,.39))
    n=g.noise(g.vec(s.M(s.x,8),s.M(s.y,1.2),0),1,4,.2); s.mul(s.M(g.ramp(n,.50,.68),g.ramp(fi,.15,.9),.65),(.62,.59,.52))                              # 排水の側へ流れた筋
    lane=path(g,s.x,s.y,((.7,3.30),(1.5,3.25),(2.4,3.35)),.10,.36); s.mul(s.M(lane,.8),(1.08,1.07,1.04))
    w=path(g,s.x,s.y,((2.66,3.05),(2.60,3.40),(2.52,3.95)),.02,.12); s.mul(s.M(w,g.ramp(s.mid,.25,.55,.4,1.),.8),(.52,.50,.43))                      # 室外機の水が流れた跡
    s.rings(.9,(.56,.52,.45)); s.crack(.9,s.M(g.ramp(s.big,.55,.61),.7),.003); return s.end(),0
def doma(s,lo,hi):
    g=s.g; e=g.m("MINIMUM",g.m("MINIMUM",g.m("SUBTRACT",s.x,lo[0]),g.m("SUBTRACT",hi[0],s.x)),g.m("MINIMUM",g.m("SUBTRACT",s.y,lo[1]),g.m("SUBTRACT",hi[1],s.y))); s.grain()
    s.mul(s.M(g.ramp(s.rag(e,.16),.20,.0),.85),(.50,.44,.36)); lane=path(g,s.x,s.y,((1.0,-4.0),(1.05,-3.6),(1.1,-3.1)),.12,.42)
    s.mul(s.M(lane,g.ramp(s.mid,.28,.60,.2,1.),.75),(.62,.57,.49)); s.mul(s.M(g.ramp(s.fine,.62,.68),.6),(1.25,1.18,1.02)); s.rings(.6,(.55,.50,.42)); s.crack(1.1,s.M(g.ramp(s.big,.55,.61),.7),.003); return s.end(s.M(lane,.10)),0
def improve():
    bpy.context.view_layer.update(); out=[]
    for name,f in(("共用廊下",rouka),("ベランダ",beranda),("三和土",doma)):
        o=bpy.data.objects.get(name)
        if not o or o.type!="MESH" or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].node_tree: out.append(name+" 0"); continue
        m=o.data.materials[0].copy(); m.name=name+"｜"+o.data.materials[0].name; s=C(m)       # ほかの物にも使われている材質なので、床だけの写しにする
        if not s.ok: out.append(name+" 0"); continue
        n,p=f(s,*box(o))
        if o.data.users>1: o.data=o.data.copy()
        o.data.materials[0]=m; out.append(f"{name} {n}"+(f"（手すりの足 {p}）" if p else ""))
    return "、".join(out)
