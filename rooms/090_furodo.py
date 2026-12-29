"""浴室のすりガラスの折戸に、長く湯気と水をかぶった跡を足す。乾いた水あかの筋と粒、押さえのゴムぎわの黒ずみ、引手と折れ目の手あか、アルミ枠の白さび、下の板のはね。形と名前は変えず、材質に汚れを掛ける。戸をたたんでも、汚れは戸と一緒に動く。内側の折戸には掛けない"""
import bpy,os,runpy
import numpy as np
G=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"020_kabe.py"))["G"]      # 節をつなぐ道具は、壁の改良と同じ物を使う
AT="戸の位置"
def box(o):
    q=np.array([o.matrix_world@v.co for v in o.data.vertices]); return q.min(0),q.max(0)
def mark(o):
    """閉じた時の世界の位置を、頂点に書いておく"""
    if o.data.users>1: o.data=o.data.copy()
    a=o.data.attributes.get(AT) or o.data.attributes.new(AT,"FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",np.array([o.matrix_world@v.co for v in o.data.vertices],np.float32).ravel())
class W:
    """1つの材質に、汚れを順に重ねる"""
    def __init__(s,m):
        t=s.t=m.node_tree; s.b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None); s.ok=bool(s.b) and not t.nodes.get("戸の年月")
        if not s.ok: return
        g=s.g=G(t); a=t.nodes.new("ShaderNodeAttribute"); a.name="戸の年月"; a.attribute_name=AT; s.P=a.outputs["Vector"]; p=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(s.P,p.inputs[0]); s.x,s.y,s.z=p.outputs
        f=s.b.inputs["Base Color"]; s.col=f.links[0].from_socket if f.is_linked else tuple(f.default_value); r=s.b.inputs["Roughness"]; s.r=r.links[0].from_socket if r.is_linked else r.default_value
        s.big=g.noise(s.P,3.4,3,.7); s.mid=g.noise(s.P,16,5,.5); s.fine=g.noise(s.P,95,3,.3)
    def M(s,*a): return a[0] if len(a)==1 else s.g.m("MULTIPLY",a[0],s.M(*a[1:]))
    def sub(s,a,b): return s.g.m("SUBTRACT",a,b)
    def mul(s,f,c): s.col=s.g.tint(s.col,f,c)
    def mix(s,f,c):
        n=s.t.nodes.new("ShaderNodeMix"); n.data_type="RGBA"; i=[x for x in n.inputs if x.enabled]; s.g.put(i[0],f); s.g.put(i[1],s.col); s.g.put(i[2],(*c,1)); s.col=next(x for x in n.outputs if x.enabled)
    def rough(s,f,to): s.r=s.g.m("ADD",s.M(s.r,s.sub(1.,f)),s.M(f,to))
    def spot(s,y,z,ry,rz):
        """(y,z) を中心にした、ふちの乱れた楕円"""
        g=s.g; a=g.m("DIVIDE",s.sub(s.y,y),ry); b=g.m("DIVIDE",s.sub(s.z,z),rz); d=g.m("SQRT",g.m("ADD",s.M(a,a),s.M(b,b))); return g.ramp(g.m("ADD",d,s.M(s.sub(s.mid,.5),1.2)),1.15,.2)
    def streak(s,w,h,k,dist=.2):
        """下へたれる細い筋の模様。w は横の細かさ、h は縦の細かさ"""
        return s.g.noise(s.g.vec(s.M(s.y,w),k,s.M(s.z,h)),1,4,dist)
    def end(s): s.t.links.new(s.col,s.b.inputs["Base Color"]); s.g.put(s.b.inputs["Roughness"],s.g.m("MINIMUM",s.g.m("MAXIMUM",s.r,.05),.95)); return 1
def glass(m,panes,pull,fold):
    s=W(m)
    if not s.ok: return 0
    g=s.g; z0=min(a[2] for a,b in panes); z1=max(b[2] for a,b in panes); mid=(panes[0][0][1]+panes[-1][1][1])/2
    e=1.
    for a,b in panes: ey=g.m("MINIMUM",s.sub(s.y,a[1]),s.sub(b[1],s.y)); e=ey if e==1. else g.m("MAXIMUM",e,ey)       # 横のふちまでの近さ（ガラスの外では負）
    foot=s.sub(s.z,z0); head=s.sub(z1,s.z); e=g.m("MINIMUM",e,g.m("MINIMUM",foot,head)); wob=s.M(s.sub(s.mid,.5),.03)
    s.mul(g.ramp(s.big,.34,.68,.1,.75),(.80,.86,.80)); s.mul(g.ramp(s.y,mid-.02,mid+.02,.0,.35),(.86,.92,.90))              # 向こうの暗がりのむらと、2枚の色のちがい
    s.mul(.45,(1.,.95,.84))                                                                                            # 全体の黄ばみ
    # 水あかは、元の色より何割明るいかで決める。ガラスの色が変わっても、効き方が同じになる
    level=g.ramp(g.m("ADD",foot,s.M(s.sub(s.big,.5),.8)),1.05,.05)                                                     # 水あかは下ほど濃い
    film=s.M(level,g.ramp(s.mid,.30,.66,.25,1.)); s.mul(s.M(film,.55),(1.62,1.38,1.28))
    run=s.streak(30,1.3,3,.35); s.mul(s.M(g.ramp(run,.54,.66),g.ramp(foot,1.35,.25),g.ramp(s.big,.44,.62,.0,1.),.45),(1.70,1.46,1.38))   # 乾いた筋
    run2=s.streak(75,2.4,9,.1); s.mul(s.M(g.ramp(run2,.60,.68),g.ramp(s.big,.62,.42),g.ramp(foot,1.5,.3),.38),(.62,.60,.48))        # 汚れを流した筋
    v=s.t.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=62; s.t.links.new(s.P,v.inputs["Vector"]); d=v.outputs["Distance"]
    s.mul(s.M(g.ramp(d,.34,.26),g.ramp(d,.10,.22,.25,1.),level,g.ramp(s.fine,.48,.60),.50),(1.75,1.55,1.45))                # 水の粒が乾いた輪
    for y,z,ry,rz,k in((pull,.98,.10,.20,.55),(fold,.72,.09,.26,.45)): q=s.M(s.spot(y,z,ry,rz),k); s.mul(q,(.70,.64,.50)); s.rough(q,.30)   # 引手と折れ目の手あか
    s.mul(s.M(g.ramp(g.m("ADD",e,wob),.040,.004),.75),(.60,.56,.44)); s.mul(s.M(g.ramp(g.m("ADD",e,s.M(wob,.35)),.011,.002),g.ramp(s.mid,.30,.52,.45,1.),.92),(.16,.16,.13))   # ゴムぎわのくもりと黒ずみ
    low=s.M(g.ramp(foot,.085,.006),g.ramp(s.fine,.50,.60),g.ramp(s.mid,.40,.58)); s.mul(s.M(low,.8),(.24,.24,.19))      # 下のすみの黒い点々
    s.rough(s.M(film,.6),.62); return s.end()
def frame(m,panes,pull):
    s=W(m)
    if not s.ok: return 0
    g=s.g; z0=min(a[2] for a,b in panes); e=9.
    for a,b in panes:
        dy=g.m("MAXIMUM",s.sub(a[1],s.y),s.sub(s.y,b[1])); dz=g.m("MAXIMUM",s.sub(a[2],s.z),s.sub(s.z,b[2])); d=g.m("MAXIMUM",dy,dz); e=d if e==9. else g.m("MINIMUM",e,d)
    s.mul(g.ramp(s.big,.32,.66,.1,.7),(.86,.80,.68)); s.mul(s.M(g.ramp(e,.012,.001),g.ramp(s.mid,.28,.55,.4,1.),.8),(.34,.31,.24))   # 黄ばみと、ガラスとの合わせ目
    s.mul(s.M(s.spot(pull+.02,.98,.09,.22),.75),(.56,.48,.36)); s.mul(s.M(g.ramp(s.z,.30,.02),g.ramp(s.mid,.28,.60,.3,1.),.8),(.50,.44,.34))   # 手あかと、足もとの汚れ
    run=s.streak(60,2.2,5,.1); s.mul(s.M(g.ramp(run,.54,.66),g.ramp(s.big,.44,.60),g.ramp(s.z,z0-.20,z0-.03),.40),(.60,.54,.42))                 # 下の板へたれた筋
    s.mix(s.M(g.ramp(s.fine,.60,.68),g.ramp(s.z,.75,.05),g.ramp(s.big,.46,.62),.5),(.66,.66,.61)); s.rough(s.M(g.ramp(s.mid,.36,.64),.5),.62); return s.end()   # アルミの白さび
def improve():
    bpy.context.view_layer.update(); O=[o for o in bpy.data.objects if o.type=="MESH" and "浴室" in o.name and ("外折戸" in o.name or "外戸の枠" in o.name or "外戸上枠" in o.name) and o.data.vertices and o.data.materials]
    pane=sorted([o for o in O if "ガラス" in o.name],key=lambda o:box(o)[0][1])
    if not pane: return 0
    P=[box(o) for o in pane]; h=next((o for o in O if "引手の縁" in o.name),None); pull=float(sum(b[1] for b in box(h))/2) if h else float(P[-1][1][1]-.04); fold=float((P[0][1][1]+P[-1][0][1])/2) if len(P)>1 else pull; new={}; n=[0,0]
    for o in O: mark(o)
    for o in O:
        gl=o in pane
        if not gl and ("引手" in o.name or "凹部" in o.name): continue
        for i,m in enumerate(o.data.materials):
            if not m or not m.node_tree: continue
            k=(m.name,gl)
            if k not in new:                                                            # 内側の戸も同じ材質なので、外の戸だけの材質に分ける
                c=m.copy(); c.name=("すりガラス｜" if gl else "折戸の枠｜")+m.name; new[k]=c; n[not gl]+=glass(c,P,pull,fold) if gl else frame(c,P,pull)
            o.data.materials[i]=new[k]
    return f"ガラス {n[0]}、枠と板 {n[1]}、物 {len(O)}"
