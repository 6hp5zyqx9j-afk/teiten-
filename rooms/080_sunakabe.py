"""居間の塗り壁に、住んだ年月を出す。鏝のむら、上ほど濃い煤け、窓ぎわの日焼け、柱ぎわのすき間、手や背中のすれ、テレビの上の黒ずみ、暦や額を外した跡、雨漏りの古いしみ、戸口の角から走るひび、床ぎわの砂落ち。形と名前は変えず、材質に汚れを掛ける。台所や外にも同じ材質があるので、居間を向いた面だけに掛ける"""
import bpy,os,runpy
from mathutils import Vector
G=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"020_kabe.py"))["G"]      # 節をつなぐ道具は、壁の改良と同じ物を使う
NAME="聚楽・細砂"
def box(o):
    q=[o.matrix_world@Vector(b) for b in o.bound_box]; return [min(v[i] for v in q) for i in range(3)],[max(v[i] for v in q) for i in range(3)]
def find(n):
    o=bpy.data.objects.get(n); return box(o) if o else None
def age(m):
    t=m.node_tree; b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None)
    if not b or t.nodes.get("砂壁の年月"): return 0
    g=G(t); geo=t.nodes.new("ShaderNodeNewGeometry"); geo.name="砂壁の年月"; P=geo.outputs["Position"]
    def xyz(v): n=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(v,n.inputs[0]); return n.outputs
    x,y,z=xyz(P); nx,ny,nz=xyz(geo.outputs["True Normal"])
    M=lambda *a: a[0] if len(a)==1 else g.m("MULTIPLY",a[0],M(*a[1:])); sub=lambda a,b: g.m("SUBTRACT",a,b); add=lambda a,b: g.m("ADD",a,b); near=lambda v,c: g.m("ABSOLUTE",sub(v,c)); both=lambda v,a,b: M(g.m("GREATER_THAN",v,a),g.m("LESS_THAN",v,b))
    room=M(both(x,-.03,3.63),both(y,-.03,2.73),g.m("LESS_THAN",g.m("ABSOLUTE",nz),.5))
    W=M(room,g.m("GREATER_THAN",nx,.5)); E=M(room,g.m("LESS_THAN",nx,-.5)); N=M(room,g.m("GREATER_THAN",ny,.5)); S=M(room,g.m("LESS_THAN",ny,-.5)); side=add(W,E); u=add(M(side,y),M(sub(1.,side),x))      # W は X=0、E は X=3.6、N は Y=0、S は Y=2.7 の壁。u は壁にそった横の位置
    big=g.noise(P,1.5,4,.7); mid=g.noise(P,7,6,.5); fine=g.noise(P,55,3); streak=g.noise(g.vec(M(u,15),M(sub(nx,ny),4),M(z,1.3)),1,4,.3); trowel=g.noise(g.vec(M(x,3.2),M(y,3.2),M(z,5)),1,2,.6)
    f=b.inputs["Base Color"]; col=f.links[0].from_socket if f.is_linked else tuple(f.default_value)
    def mul(k,c):
        nonlocal col; col=g.tint(col,k,c)
    rag=lambda v,k,by=mid: add(v,M(sub(by,.5),k))
    mul(M(room,g.ramp(trowel,.30,.70)),(.94,.935,.92)); mul(M(room,g.ramp(big,.36,.66)),(.87,.85,.80))                                               # 鏝のむらと、ゆっくりした色むら
    mul(M(room,g.ramp(rag(z,.7,big),.8,2.1),.85),(.72,.67,.57))                                                                                                # 上ほど濃い煤け
    mul(M(room,g.ramp(rag(y,.9,big),1.2,2.6),.8),(1.12,1.11,1.08))                                                                                               # 窓ぎわの日焼け
    # 柱ぎわ。壁がやせてできたすき間と、こぼれた砂の下の明るい土
    es=[q for n in("柱","柱.001","柱.002") for B in[find(n)] if B for q in(B[0][1],B[1][1])]; ex=[v for a,c in(("柱",1),("柱.003",0)) for B in[find(a)] if B for v in[B[c][0]]]
    def edge(v,qs):
        d=None
        for q in qs: e=near(v,q); d=e if d is None else g.m("MINIMUM",d,e)
        return d
    for k,d in((side,edge(y,es)),(add(N,S),edge(x,ex))):
        if d is None: continue
        mul(M(k,g.ramp(d,.13,.01),g.ramp(mid,.32,.6,.35,1.),.7),(.70,.65,.56)); mul(M(k,g.ramp(rag(d,.030),.018,.010),g.ramp(big,.42,.56),.6),(1.25,1.25,1.24)); mul(M(k,g.ramp(d,.0065,.0035),g.ramp(mid,.34,.46),.95),(.17,.14,.10))
    # 手と背中のすれ。身長80cmの手の高さ
    hand=M(g.ramp(z,.22,.42),g.ramp(z,.92,.62)); mul(M(side,hand,g.ramp(edge(y,es) or 1.,.38,.05),g.ramp(mid,.32,.60,.2,1.),.85),(.60,.54,.44))
    mul(M(S,g.ramp(z,.35,.6),g.ramp(z,1.25,.9),g.ramp(rag(x,.22),3.22,2.95),g.ramp(mid,.30,.6,.35,1.),.85),(.60,.54,.44))                                           # カーテンを引く手
    mul(M(E,g.ramp(rag(near(z,.44),.25),.22,.04),g.ramp(rag(near(y,1.98),.4),.50,.12),.8),(.62,.56,.46))                                                           # 枕もとの、もたれた跡
    # 家具のまわり
    T=find("奥絞り筐体")
    if T:
        c,h=(T[0][1]+T[1][1])/2,(T[1][1]-T[0][1])/2; up=sub(z,T[1][2]); mul(M(W,g.ramp(rag(M(near(y,c),g.m("DIVIDE",1.,add(h*.75,M(g.m("MAXIMUM",up,0.),.30)))),.8,streak),1.2,.35),g.ramp(up,.75,.02),g.ramp(up,-.25,-.05),.9),(.46,.43,.39))   # 熱で吸いよせたほこり
    R=find("たわみ棚.009")
    if R:
        k=M(W,g.ramp(y,R[0][1]-.03,R[0][1]+.03),g.ramp(y,R[1][1]+.03,R[1][1]-.03)); up=sub(z,R[1][2]); mul(M(k,g.ramp(rag(up,.12),.13,.0),.75),(.60,.50,.36)); mul(M(k,g.ramp(near(rag(up,.012),.055),.007,.002),g.ramp(mid,.45,.55),.45),(.45,.40,.33))   # 棚の上のほこりと、物がこすれた線
    def ghost(k,a,b1,z0,z1,nail=True):
        """長く掛けてあった物の跡。中は元の色が残り、ふちに煤がたまる"""
        d=g.m("MAXIMUM",sub(near(u,(a+b1)/2),(b1-a)/2),sub(near(z,(z0+z1)/2),(z1-z0)/2)); mul(M(k,g.ramp(d,.004,-.006),.75),(1.13,1.135,1.16)); mul(M(k,g.ramp(near(d,.004),.013,.0),g.ramp(mid,.3,.6,.3,1.),.45),(.74,.69,.60))
        if nail: q=g.m("SQRT",add(M(sub(u,(a+b1)/2),sub(u,(a+b1)/2)),M(sub(z,z1+.02),sub(z,z1+.02)))); mul(M(k,g.ramp(q,.0055,.0035)),(.10,.08,.06)); mul(M(k,g.ramp(near(u,(a+b1)/2),.007,.001),both(z,z1-.06,z1+.02),.5),(.55,.36,.22))
    C=find("カレンダー")
    if C: ghost(W,C[0][1]-.055,C[1][1]+.035,C[0][2]-.10,C[1][2]+.01,False)
    ghost(N,2.08,2.42,1.10,1.52)
    # 雨漏りの古いしみ。中はうすく、ふちが濃い
    def leak(k,c,w,z0):
        e=g.m("SUBTRACT",g.m("DIVIDE",sub(z,z0),2.4-z0),g.m("POWER",g.m("DIVIDE",near(rag(u,.16,big),c),w),2.)); e=rag(rag(e,.55),.35,streak); mul(M(k,g.ramp(e,.0,.10),.6),(.88,.83,.73)); mul(M(k,g.ramp(near(e,.045),.045,.004),.7),(.70,.60,.46)); mul(M(k,g.ramp(near(e,.27),.03,.004),.3),(.76,.67,.53))
    leak(W,2.50,.34,1.06)
    # 戸口の上の角から走るひび
    def crack(k,x0,zt,zb,lean):
        w=add(M(sub(big,.5),.30),M(sub(mid,.5),.10)); d=near(add(sub(x,x0),w),M(sub(zt,z),lean)); r=M(k,g.ramp(z,zt,zt-.05),g.ramp(z,zb,zb+.25)); mul(M(r,g.ramp(d,.020,.002),.45),(.70,.62,.48)); mul(M(r,g.ramp(d,.0042,.0016),.9),(.20,.16,.12))
    crack(N,1.66,2.0,.95,.50)
    low=add(rag(z,.34),-.10); mul(M(room,g.ramp(z,.42,.12),g.ramp(mid,.30,.6,.4,1.),.6),(.68,.63,.54)); mul(M(room,g.ramp(low,.085,.055),.6),(1.25,1.26,1.27))    # 床ぎわの湿り気と、砂が落ちた所
    mul(M(room,g.ramp(fine,.60,.70),.35),(.70,.65,.57))
    t.links.new(col,f); return 1
def improve():
    bpy.context.view_layer.update(); m=bpy.data.materials.get(NAME)
    return f"塗り壁 {age(m) if m and m.use_nodes and m.node_tree else 0}"
