"""外廊下の竪樋（排水管）、電気メーターの箱、壁の配管、給湯器とガスメーターに、雨ざらしの年月を足す。竪樋は、日の当たる側の白ちゃけと黄ばみ、帯の下へたれたさび水と黒い筋、数か所の塗りはがれ、足もとのはね。メーターの箱は、ひさしの下の黒い筋、ビスのさび、はがした札の跡。細い管は、亜鉛の白さびのむらと、支えと床ぎわの赤さび。形と名前は変えず、材質に掛ける。同じ材質を使うほかの物を汚さないよう、ここだけの写しにする"""
import bpy,os,runpy
V=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"120_beranda.py")); W,box=V["W"],V["box"]      # 汚れを重ねる道具は、ベランダの改良と同じ物を使う
PRE="外廊下｜"
def chips(s,near,bare,cut=.60):
    """塗りはがれ。near が高い所だけ。はがれた中は bare の色、ふちは少し白く浮く"""
    g=s.g; q=s.add(s.add(s.M(s.mid,.70),s.M(s.fine,.30)),s.M(near,.20)); s.mix(s.M(g.ramp(q,cut-.012,cut),near,.45),(.52,.50,.45)); s.mix(s.M(g.ramp(q,cut+.004,cut+.014),g.ramp(near,.05,.25)),bare); s.rough(g.ramp(q,cut,cut+.014),.8)
def pipe(m,lo,hi,rings):
    """塗った竪樋。rings は帯の (下, 上) の高さ"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; M=s.M; wob=s.sub(s.mid,.5); cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
    a=g.m("ARCTAN2",s.sub(s.x,cx),s.sub(cy,s.y))                                                            # 廊下を向いた所が 0。向きで筋を分ける
    side=g.noise(g.vec(M(a,1.1),0,M(s.z,1.5)),1,4,.5); thin=g.noise(g.vec(M(a,3.2),3.,M(s.z,1.6)),1,3,.4)
    s.mul(g.ramp(s.big,.32,.66,.35,1.),(.89,.84,.72)); s.mul(M(g.ramp(s.add(side,M(wob,.35)),.40,.66),.75),(.72,.68,.59))           # 黄ばみと、縦の薄汚れ
    s.mix(M(g.ramp(s.ny,-.55,-.98),g.ramp(s.mid,.40,.62),.30),(.60,.57,.49))                                 # 日と手のあたる所の白ちゃけ
    s.mul(M(g.ramp(s.ny,-.05,.75),.85),(.52,.47,.38))                                                      # 拭けない裏側
    for z0,z1 in rings:
        d=s.sub(z0,s.z); under=M(g.ramp(d,-.004,.004),g.ramp(s.add(d,M(s.sub(thin,.5),.9)),.42,.0))
        s.mul(M(under,g.ramp(thin,.40,.60),1.),(.40,.36,.29)); s.mix(M(under,g.ramp(side,.46,.62),g.ramp(thin,.44,.60),.65),(.25,.125,.065))    # 帯からたれた黒い水とさび水
        u=s.sub(s.z,z1); s.mul(M(g.ramp(u,-.004,.0),g.ramp(s.add(u,M(wob,.04)),.045,.004),.85),(.42,.36,.28))      # 帯の上にたまった泥
    near=g.ramp(s.sub(s.z,lo[2] if lo[2]>0 else 0.),.60,.10,.0,.55)
    for z0,z1 in rings: near=g.m("MAXIMUM",near,g.ramp(g.m("ABSOLUTE",s.sub(s.z,(z0+z1)/2)),.13,.05,.0,.8))
    chips(s,M(near,g.ramp(g.noise(s.P,6.1,2,.3),.50,.62)),(.235,.225,.205),.612)                               # はがれた下は灰色の管
    s.mul(M(g.ramp(s.add(s.z,M(wob,.22)),.24,.0),.9),(.40,.35,.27)); s.rough(g.ramp(side,.40,.62),.62)          # 床からのはね
    return s.end()
def ring(m):
    """帯。さびのむらと、上のふちのほこり"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; s.mix(s.M(g.ramp(s.mid,.44,.60),.75),(.150,.062,.030)); s.mix(s.M(g.ramp(s.fine,.56,.68),g.ramp(s.mid,.46,.60),.7),(.260,.115,.050)); s.mix(s.M(s.up,.6),(.20,.17,.13)); s.rough(1.,.86); return s.end()
def case(m,lo,hi,screws,body):
    """壁に付いた箱。body はビスのあるメーターの箱。給湯器とガスメーターは、弱めに同じ汚れ"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; M=s.M; wob=s.sub(s.mid,.5); foot=s.sub(s.z,lo[2]); fall=s.sub(hi[2],s.z); side=g.m("GREATER_THAN",g.m("ABSOLUTE",s.nx),.5); u=s.add(M(side,s.y),M(s.sub(1.,side),s.x)); k=1. if body else .7
    ex=g.m("MINIMUM",s.sub(s.x,lo[0]),s.sub(hi[0],s.x)); edge=g.m("MINIMUM",ex,g.m("MINIMUM",foot,fall))
    s.mul(g.ramp(s.big,.30,.64,.35,1.),(.90,.83,.67)); s.mul(M(g.ramp(s.add(edge,M(wob,.045)),.050,.004),.75*k),(.50,.44,.34))     # 黄ばみと、ふちの黒ずみ
    run=g.noise(g.vec(M(u,24),side,M(s.z,3.)),1,4,.35); wide=g.noise(g.vec(M(u,11),side,2.),1,2)
    s.mul(M(s.wall,g.ramp(run,.46,.68),g.ramp(wide,.40,.60,.1,1.),g.ramp(fall,.32,.01,.15,1.),.75*k),(.50,.46,.39))                 # 上のふちから流れた筋
    s.mix(M(s.up,g.ramp(s.add(s.big,M(wob,.6)),.30,.62,.35,.80)),(.27,.245,.20)); s.rough(M(s.up,.9),.9)                         # ひさしの上の土ぼこり
    for x,z in screws:
        dx,dz=g.m("ABSOLUTE",s.sub(s.x,x)),s.sub(z,s.z); s.mix(M(s.wall,g.ramp(g.m("SQRT",s.add(M(dx,dx),M(dz,dz))),.019,.008),.75),(.20,.090,.042))
        s.mix(M(s.wall,g.ramp(s.add(dx,M(s.sub(s.fine,.5),.006)),.0075,.001),g.ramp(dz,.0,.006),g.ramp(s.add(dz,M(wob,.06)),.12,.01),.62),(.27,.125,.060))   # ビスのさびと、そのたれ
    if body:
        w=hi[0]-lo[0]; x0,x1,z0,z1=lo[0]+w*.63,lo[0]+w*.87,lo[2]+.060,lo[2]+.108; q=g.m("MAXIMUM",s.sub(g.m("ABSOLUTE",s.sub(s.x,(x0+x1)/2)),(x1-x0)/2),s.sub(g.m("ABSOLUTE",s.sub(s.z,(z0+z1)/2)),(z1-z0)/2)); face=M(s.wall,s.sub(1.,side))
        s.mix(M(face,g.ramp(q,.0015,-.0005),g.ramp(s.add(s.mid,M(s.fine,.4)),.56,.68,.15,.85)),(.56,.54,.49)); s.mul(M(face,g.ramp(g.m("ABSOLUTE",q),.0035,.0005),.7),(.45,.38,.28))   # はがした札の、残った紙と糊
    near=M(g.m("MAXIMUM",g.ramp(foot,.045,.004),M(g.ramp(edge,.016,.002),.8)),g.ramp(g.noise(s.P,9.,2,.3),.50,.62)); q=s.add(s.add(M(s.mid,.6),M(s.fine,.4)),M(near,.22))
    s.mul(M(near,g.ramp(q,.55,.66),.9),(.76,.50,.30)); s.mix(M(near,g.ramp(q,.645,.680),.95*k),(.150,.062,.028)); s.rough(M(near,g.ramp(q,.645,.68)),.9); return s.end()
def tube(m,lo,hi,zinc):
    """細い管。zinc は亜鉛びきの地肌。被覆の管は、ほこりと日焼けだけ"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; M=s.M; wob=s.sub(s.mid,.5); n=g.noise(g.vec(M(s.x,30),M(s.y,30),M(s.z,9)),1,4,.4)
    if zinc:
        s.mix(M(g.ramp(n,.40,.60),.55),(.245,.247,.240)); s.mix(M(g.ramp(s.mid,.44,.66),.45),(.165,.165,.158)); s.rough(g.ramp(n,.36,.60,.5,1.),.72)
        t=s.b.inputs["Metallic"]
        if not t.is_linked: t.default_value=min(t.default_value,.35)                                         # 白さびの粉で、光らなくなった亜鉛
        rust=g.m("MAXIMUM",g.ramp(s.add(s.sub(s.z,max(lo[2],0.)),M(wob,.20)),.20,.02),g.ramp(s.add(g.m("ABSOLUTE",s.sub(s.z,hi[2])),M(wob,.10)),.10,.01)); s.mix(M(rust,g.ramp(n,.38,.56),.85),(.165,.070,.034))
    else: s.mix(M(g.ramp(s.add(s.big,M(wob,.7)),.34,.64),.45),(.20,.185,.155)); s.rough(.8,.8)
    s.mix(M(s.up,.5),(.24,.215,.175)); return s.end()
def improve():
    bpy.context.view_layer.update(); L=[]
    for o in bpy.data.objects:
        if o.type not in("MESH","CURVE") or not o.material_slots: continue
        a,b=box(o)
        if -4.42<a[1]<-4.05 and b[1]<-3.80 and a[2]>-.40 and b[2]<2.60: L.append((o,a,b))
    pick=lambda *w: [(o,a,b) for o,a,b in L if any(o.name.startswith(x) if x[0]!="~" else x[1:] in o.name for x in w)]
    bands=pick("継ぎ手"); screws=pick("ビス"); n={}; made={}
    def put(key,A,f,mats=None):
        for o,a,b in A:
            for sl in o.material_slots:
                m=sl.material
                if not m or not m.node_tree or m.name.startswith(PRE) or(mats and not any(x in m.name for x in mats)): continue
                k=(m.name,o.name if f.__code__.co_argcount>1 else key)
                if k not in made: c=m.copy(); c.name=PRE+key+"｜"+m.name; made[k]=c if(f(c,a,b) if f.__code__.co_argcount>1 else f(c)) else m
                sl.link="OBJECT"; sl.material=made[k]; n[key]=n.get(key,0)+(made[k] is not m)
    inside=lambda q,a,b,r=.03: all(a[i]-r<(q[1][i]+q[2][i])/2<b[i]+r for i in(0,1))
    put("竪樋",pick("排水管"),lambda m,a,b: pipe(m,a,b,[(q[1][2],q[2][2]) for q in bands if inside(q,a,b)]),("象牙",))
    put("帯",bands,ring)
    put("箱",pick("メーター箱"),lambda m,a,b: case(m,a,b,[((q[1][0]+q[2][0])/2,(q[1][2]+q[2][2])/2) for q in screws if inside(q,a,b)],True),("象牙",))
    put("機器",pick("~屋外給湯器","~給湯器｜屋外筐体","~屋外のガスメータ"),lambda m,a,b: case(m,a,b,[],False),("亜鉛引板",))
    put("管",pick("配管","~管支持"),lambda m,a,b: tube(m,a,b,True),("アルミ",))
    put("被覆",pick("~電力量計から分電盤","~給湯器のガス口","~給湯器の給水入口"),lambda m: tube(m,(0,0,0),(0,0,9),False))
    return f"{n}、帯 {len(bands)}、ビス {len(screws)}、材質 {len(made)}"
