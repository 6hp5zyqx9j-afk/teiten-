"""畳に、住んだ年月を出す。窓ぎわの日焼け、よく歩く所のつぶれと黒ずみ、壁ぎわに残る青み、こぼした跡。台所の板の間は、モデル側にもう通り道の傷みがあるので触らない。日焼けの倍率は、これより強いと夜にまだらに見える"""
import bpy,os,runpy
from mathutils import Vector
G=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"020_kabe.py"))["G"]      # 節をつなぐ道具は、壁の改良と同じ物を使う
def floors():
    """床の材質を、上から線をおろして探す。名前が変わっても見つかる。上に敷いた物（床より高い物）は数えない"""
    S=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); R={"居間":{}}
    for k,(x0,x1,y0,y1) in(("居間",(.1,3.5,.1,2.65)),):
        for i in range(26):
            for j in range(22):
                x,y=x0+(x1-x0)*(i+.5)/26,y0+(y1-y0)*(j+.5)/22; ok,h,n,f,o,_=S.ray_cast(dg,Vector((x,y,.03)),Vector((0,0,-1)),distance=.07)
                if not ok or n.z<.8 or o.type!="MESH": continue
                z=[(o.matrix_world@Vector(b)).z for b in o.bound_box]
                if max(z)>.022 or min(z)>-.001: continue
                try: m=o.evaluated_get(dg).data.polygons[f].material_index; m=o.material_slots[m].material
                except Exception: continue
                if m: R[k][m]=R[k].get(m,0)+1
    return {k:[m for m,c in sorted(v.items(),key=lambda q:-q[1]) if c>=8] for k,v in R.items()}
def base(m):
    t=m.node_tree if m.use_nodes else None; b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None) if t else None
    if not b or t.nodes.get("床の年月"): return None
    g=G(t); geo=t.nodes.new("ShaderNodeNewGeometry"); geo.name="床の年月"; P=geo.outputs["Position"]; p=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(P,p.inputs[0]); x,y,z=p.outputs; q=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(geo.outputs["True Normal"],q.inputs[0])
    f=b.inputs["Base Color"]; col=f.links[0].from_socket if f.is_linked else tuple(f.default_value); M=lambda *a: a[0] if len(a)==1 else g.m("MULTIPLY",a[0],M(*a[1:]))
    top=M(g.m("GREATER_THAN",q.outputs[2],.7),g.m("LESS_THAN",g.m("ABSOLUTE",z),.03)); return t,b,g,P,x,y,z,col,M,top
def path(g,x,y,A,w0,w1):
    """折れ線の道からの近さ。w0 より内がわが 1、w1 より外が 0"""
    best=None
    for (ax,ay),(bx,by) in zip(A,A[1:]):
        dx,dy=bx-ax,by-ay; l=dx*dx+dy*dy; u=g.m("ADD",g.m("MULTIPLY",g.m("SUBTRACT",x,ax),dx/l),g.m("MULTIPLY",g.m("SUBTRACT",y,ay),dy/l)); u=g.m("MINIMUM",g.m("MAXIMUM",u,0.),1.)
        ex=g.m("SUBTRACT",x,g.m("ADD",ax,g.m("MULTIPLY",u,dx))); ey=g.m("SUBTRACT",y,g.m("ADD",ay,g.m("MULTIPLY",u,dy))); d=g.m("SQRT",g.m("ADD",g.m("MULTIPLY",ex,ex),g.m("MULTIPLY",ey,ey))); best=d if best is None else g.m("MINIMUM",best,d)
    return g.ramp(best,w1,w0)
def finish(t,b,g,col,rough):
    t.links.new(col,b.inputs["Base Color"]); r=b.inputs["Roughness"]; old=r.links[0].from_socket if r.is_linked else r.default_value; g.put(r,g.m("MINIMUM",g.m("MAXIMUM",g.m("ADD",old,rough),.05),1.))
def tatami(m):
    k=base(m)
    if not k: return 0
    t,b,g,P,x,y,z,col,M,top=k; big=g.noise(P,1.1,4,.7); mid=g.noise(P,4.6,6,.5); fine=g.noise(P,46,3)
    sun=M(top,g.ramp(g.m("ADD",y,g.m("MULTIPLY",g.m("SUBTRACT",big,.5),1.1)),.35,2.2)); col=g.tint(col,sun,(1.11,1.00,.80))                                  # 窓ぎわほど、白っぽい飴色
    edge=g.m("MINIMUM",g.m("MINIMUM",x,g.m("SUBTRACT",3.6,x)),y); col=g.tint(col,M(top,g.ramp(edge,.62,.12),g.ramp(big,.33,.6,.55,1.)),(.76,.86,.72))         # 物のかげに残った青み
    walk=M(top,path(g,x,y,((1.35,-.1),(1.62,.75),(2.15,1.55),(2.3,2.75)),.10,.44),g.ramp(mid,.28,.62,.35,1.)); col=g.tint(col,M(walk,.75),(.60,.52,.42))        # 歩く道
    sit=M(top,path(g,x,y,((1.55,1.35),(1.75,1.55)),.14,.46),g.ramp(mid,.32,.6)); col=g.tint(col,M(sit,.75),(.63,.55,.43))
    blot=M(top,g.ramp(g.noise(P,2.3,3,1.4),.635,.675),g.ramp(fine,.3,.6,.6,1.)); col=g.tint(col,M(blot,.30),(.66,.55,.40))                                      # しみ
    col=g.tint(col,M(top,g.ramp(edge,.05,.0),.7),(.52,.45,.36)); col=g.tint(col,M(top,g.ramp(fine,.60,.75),.28),(.70,.60,.45))
    finish(t,b,g,col,g.m("MULTIPLY",walk,-.10)); return 1
def improve():
    bpy.context.view_layer.update(); a=[m.name for m in floors()["居間"] if tatami(m)]; return f"畳 {len(a)}（{'、'.join(a)[:200]}）"
