"""流しとガス台のまわりに、長く煮炊きした跡を足す。タイルの目地の黄ばみと黒ずみ、ガス台の上の油の膜とたれ、はねた点、流しの上の水あか、1枚ごとの色のちがい、ガス台の焼けつき。形と名前は変えず、材質に汚れを掛ける"""
import bpy,os,runpy
import numpy as np
from mathutils import Vector
G=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"020_kabe.py"))["G"]      # 節をつなぐ道具は、壁の改良と同じ物を使う
P=.15   # タイル1枚の幅
def box(n):
    o=bpy.data.objects.get(n)
    if not o: return None
    q=[o.matrix_world@Vector(b) for b in o.bound_box]; return [min(v[i] for v in q) for i in range(3)],[max(v[i] for v in q) for i in range(3)]
def lines(o,m,im):
    """目地が通る (y, z) のずれと、目地と見なす明るさ。貼った絵を読んで決める"""
    w,h=im.size; a=np.empty(w*h*im.channels,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,-1)[...,:3].mean(2); me=o.data; uv=me.uv_layers.active.data
    s=[i for i,q in enumerate(me.materials) if q==m]; f=max((p for p in me.polygons if p.material_index in s and (o.matrix_world.to_3x3()@p.normal).x>.9),key=lambda p:p.area)
    A=[[*(o.matrix_world@me.vertices[me.loops[l].vertex_index].co)[1:],1] for l in f.loop_indices]; M=np.linalg.lstsq(np.array(A),np.array([uv[l].uv[:] for l in f.loop_indices]),rcond=None)[0]
    lo,hi=np.min(A,0),np.max(A,0); y=np.arange(lo[0]+.02,hi[0]-.02,.0015); z=np.arange(lo[1]+.02,hi[1]-.02,.0015); Y,Z=np.meshgrid(y,z); U=np.stack([Y,Z,np.ones_like(Y)],-1)@M
    v=a[(U[...,1]%1*h).astype(int)%h,(U[...,0]%1*w).astype(int)%w]; r=[]
    for t,g in((y,v.mean(0)),(z,v.mean(1))):
        k=((t%P)/P*50).astype(int)%50; c=np.array([g[k==i].mean() if (k==i).any() else 9 for i in range(50)]); r.append((int(c.argmin())+.5)/50*P)
    joint=np.minimum(abs((Y-r[0]+P/2)%P-P/2),abs((Z-r[1]+P/2)%P-P/2)); dark,face=np.median(v[joint<.0015]),np.median(v[joint>.02]); return r[0],r[1],float(dark),float(face)
class W:
    def __init__(s,m):
        t=s.t=m.node_tree; s.b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None); s.ok=bool(s.b) and not t.nodes.get("水まわりの年月")
        if not s.ok: return
        s.g=G(t); geo=t.nodes.new("ShaderNodeNewGeometry"); geo.name="水まわりの年月"; s.P=geo.outputs["Position"]; s.x,s.y,s.z=s.xyz(s.P); s.nx,s.ny,s.nz=s.xyz(geo.outputs["True Normal"])
        f=s.b.inputs["Base Color"]; s.col=f.links[0].from_socket if f.is_linked else tuple(f.default_value); r=s.b.inputs["Roughness"]; s.r=r.links[0].from_socket if r.is_linked else r.default_value
        s.big=s.g.noise(s.P,3.6,3,.8); s.mid=s.g.noise(s.P,15,5,.6); s.fine=s.g.noise(s.P,85,3,.3)
    def xyz(s,v):
        n=s.t.nodes.new("ShaderNodeSeparateXYZ"); s.t.links.new(v,n.inputs[0]); return n.outputs
    def M(s,*a): return a[0] if len(a)==1 else s.g.m("MULTIPLY",a[0],s.M(*a[1:]))
    def sub(s,a,b): return s.g.m("SUBTRACT",a,b)
    def mul(s,f,c): s.col=s.g.tint(s.col,f,c)
    def mix(s,f,c):
        """色 c を、濃さ f で上に重ねる"""
        n=s.t.nodes.new("ShaderNodeMix"); n.data_type="RGBA"; i=[x for x in n.inputs if x.enabled]; s.g.put(i[0],f); s.g.put(i[1],s.col); s.g.put(i[2],(*c,1)); s.col=next(x for x in n.outputs if x.enabled)
    def rough(s,f,to): s.r=s.g.m("ADD",s.M(s.r,s.sub(1.,f)),s.M(f,to))
    def near(s,v,c,a,b):
        """c のまわり a までは 1、b で 0"""
        return s.g.ramp(s.g.m("ABSOLUTE",s.sub(v,c)),b,a)
    def end(s): s.t.links.new(s.col,s.b.inputs["Base Color"]); s.g.put(s.b.inputs["Roughness"],s.g.m("MINIMUM",s.g.m("MAXIMUM",s.r,.08),.95)); return 1
def tiles():
    o=bpy.data.objects.get("油染タイル"); st=box("ガス台"); sk=box("シンク"); top=box("天板")
    if not o or not st or not sk or not top: return "なし"
    out=[]; front={p.material_index for p in o.data.polygons if (o.matrix_world.to_3x3()@p.normal).x>.9}; users=[m for i,m in enumerate(o.data.materials) if i in front and m and m.node_tree]   # 正面に貼った材質だけ
    for m in users:
        ims=[n for n in m.node_tree.nodes if n.type=="TEX_IMAGE" and n.image]; s=W(m)
        if not s.ok or not ims: continue
        g=s.g
        try: y0,z0,dark,face=lines(o,m,ims[0].image)
        except Exception as e: out.append(m.name[:8]+" 目地を読めない "+type(e).__name__); continue
        out.append(f"{m.name[:8]} ずれ {y0:.3f} {z0:.3f} 明るさ {dark:.2f}/{face:.2f}")
        a=g.m("DIVIDE",s.sub(s.y,y0),P); b=g.m("DIVIDE",s.sub(s.z,z0),P); n=s.t.nodes.new("ShaderNodeTexWhiteNoise"); n.noise_dimensions="2D"; s.t.links.new(g.vec(g.m("FLOOR",a),g.m("FLOOR",b),0),n.inputs["Vector"]); one=n.outputs["Value"]
        e=g.m("MINIMUM",g.m("PINGPONG",a,.5),g.m("PINGPONG",b,.5)); joint=g.ramp(e,.022,.012); rim=g.ramp(e,.10,.015)   # 目地と、そのきわ
        cy=(st[0][1]+st[1][1])/2; zt=st[1][2]; up=s.sub(s.z,zt)
        wide=g.m("ADD",.50,g.m("MULTIPLY",g.m("MAXIMUM",up,0.),.45)); d=g.m("DIVIDE",g.m("ABSOLUTE",s.sub(s.y,cy)),wide)
        oil=g.ramp(g.m("ADD",d,s.M(s.sub(s.big,.5),.9)),1.35,.35)                                                        # ガス台から上へ広がる油の膜
        wiped=g.ramp(g.noise(g.vec(g.m("MULTIPLY",s.y,4),g.m("MULTIPLY",g.m("ADD",s.z,s.M(s.y,.5)),13),0),1,4,1.),.36,.62,.45,1.)
        sy=(sk[0][1]+sk[1][1])/2; wet=s.M(s.near(s.y,sy,.22,.55),g.ramp(s.sub(s.z,top[1][2]),.42,.02))                   # 流しの水がはねる所
        low=g.ramp(s.sub(s.z,top[1][2]),.16,.0)
        s.mul(g.ramp(one,0,1,0,.55),(.90,.87,.78)); s.mul(g.ramp(one,.90,.93),(.97,.93,.84))                              # 1枚ごとの色のちがい
        s.mul(g.ramp(s.big,.36,.66,.15,.6),(.95,.91,.80))
        s.mul(s.M(oil,wiped,.9),(.86,.77,.57)); s.mul(s.M(oil,rim,g.ramp(s.mid,.3,.6,.4,1.),.75),(.74,.61,.42))          # 拭いても、目地のきわには油が残る
        run=g.noise(g.vec(g.m("MULTIPLY",s.y,46),3,g.m("MULTIPLY",s.z,2.2)),1,3,.15); s.mul(s.M(oil,g.ramp(run,.58,.68),g.ramp(s.big,.40,.58),.75),(.70,.55,.35))   # たれた油
        s.mul(s.M(g.ramp(d,1.25,.5),g.ramp(up,.60,.06),g.ramp(s.fine,.615,.66),.8),(.48,.36,.23))                       # はねた点
        s.mul(s.M(joint,g.ramp(s.mid,.28,.62,.45,1.),.75),(.66,.56,.42)); s.mul(s.M(joint,oil,.8),(.50,.39,.26))         # 目地
        s.mul(s.M(joint,g.m("MAXIMUM",wet,low),g.ramp(s.mid,.38,.58),.9),(.27,.27,.24))                                  # 流しの上の目地の黒かび
        scale=g.noise(g.vec(g.m("MULTIPLY",s.y,30),7,g.m("MULTIPLY",s.z,3.)),1,4,.3); s.mix(s.M(wet,g.ramp(scale,.48,.66),s.sub(1.,joint),.38),(.86,.86,.82))   # 水あかの白い筋
        s.mul(s.M(low,g.ramp(s.mid,.25,.6,.4,1.),.75),(.62,.52,.38)); s.mul(g.ramp(s.sub(s.z,top[1][2]),.012,.003),(.35,.31,.26))   # 天板との合わせ目
        s.mul(s.M(g.ramp(s.y,-1.95,-2.15),g.ramp(s.big,.3,.6,.4,1.),.55),(.84,.76,.62))                                  # 冷蔵庫の裏手は、拭かれずにほこりが付く
        s.rough(s.M(oil,wiped,.7),.42); s.rough(s.M(wet,g.ramp(scale,.48,.66),.7),.6); s.end()
    return "、".join(out)
def stove():
    """ガス台だけの材質にしてから、火口のまわりの焼けつき、煮こぼれ、縁の油を足す"""
    o=bpy.data.objects.get("ガス台"); B=box("ガス台"); F=[f for f in(box("火口"),box("火口.001")) if f]
    if not o or not F or not o.data.materials or not o.data.materials[0]: return 0
    m=o.data.materials[0].copy(); m.name="ガス台｜"+o.data.materials[0].name; s=W(m)
    if not s.ok: return 0
    o.data=o.data.copy(); o.data.materials[0]=m; g=s.g; lo,hi=B; up=g.m("GREATER_THAN",s.nz,.6)
    s.mix(s.M(up,g.ramp(s.big,.3,.65,.1,.5),g.ramp(s.fine,.2,.7,.6,1.)),(.085,.068,.048)); s.rough(s.M(up,.6),.38)
    for a,b in F:
        dx=s.sub(s.x,(a[0]+b[0])/2); dy=s.sub(s.y,(a[1]+b[1])/2); d=g.m("ADD",g.m("SQRT",g.m("ADD",s.M(dx,dx),s.M(dy,dy))),s.M(s.sub(s.mid,.5),.10))
        s.mix(s.M(up,g.ramp(d,.17,.12),g.ramp(d,.06,.10),g.ramp(s.mid,.36,.56),.8),(.115,.075,.045)); s.mix(s.M(up,g.ramp(d,.21,.13),g.ramp(s.fine,.60,.64),.8),(.20,.15,.10))   # 焼けついた輪と、はねた点
    side=s.M(g.m("LESS_THAN",s.nz,.6),g.ramp(s.z,hi[2]-.09,hi[2])); run=g.noise(g.vec(g.m("MULTIPLY",g.m("ADD",s.y,s.x),50),3,g.m("MULTIPLY",s.z,4)),1,3,.1); s.mix(s.M(side,g.ramp(run,.52,.66),.8),(.11,.078,.048))
    e=g.m("MINIMUM",g.m("MINIMUM",s.sub(s.y,lo[1]),s.sub(hi[1],s.y)),g.m("MINIMUM",s.sub(s.x,lo[0]),s.sub(hi[0],s.x))); s.mix(s.M(up,g.ramp(e,.03,.004),g.ramp(s.mid,.35,.6),.7),(.13,.10,.066)); return s.end()
def counter():
    """天板の、ガス台のわきの油と、水が乾いた跡"""
    B=box("天板"); st=box("ガス台"); sk=box("シンク"); o=bpy.data.objects.get("天板"); n=0
    if not o or not st or not sk: return 0
    for i,m in enumerate(list(o.data.materials)):
        if not m or not m.node_tree: continue
        c=m.copy(); c.name="天板｜"+m.name; s=W(c)
        if not s.ok: continue
        if not n: o.data=o.data.copy()
        o.data.materials[i]=c; g=s.g; up=g.m("GREATER_THAN",s.nz,.6); q=s.M(up,g.ramp(s.y,st[0][1]-.20,st[0][1]-.01),g.ramp(s.mid,.34,.6,.2,1.)); s.mul(s.M(q,.8),(.66,.50,.30)); s.rough(s.M(q,.6),.55)
        w=s.M(up,g.ramp(s.y,sk[0][1]-.14,sk[0][1]),g.ramp(s.y,sk[1][1]+.14,sk[1][1])); s.mix(s.M(w,g.ramp(g.m("ABSOLUTE",s.sub(s.mid,.52)),.028,.008),.22),(.72,.72,.68)); s.rough(s.M(w,g.ramp(s.mid,.4,.6),.6),.6)
        s.mul(s.M(up,g.ramp(s.x,B[0][0]+.085,B[0][0]+.045),g.ramp(s.mid,.3,.6,.4,1.),.85),(.48,.40,.29)); n+=s.end()       # 壁ぎわにたまる汚れ
    return n
def improve():
    bpy.context.view_layer.update(); return f"タイル [{tiles()}]、ガス台 {stove()}、天板 {counter()}"
