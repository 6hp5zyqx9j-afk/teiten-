"""北の外階段と、2階の外廊下の鉄の柵に、雨ざらしの年月を足す。踏み板は、まん中を歩く所の塗りがすれて鉄が光り、両はしと奥に泥とさびがたまる。桁、手すり、柱は、日に焼けた塗り、継ぎ目と足もとのさび、そこから下へたれるさび水。廊下の柵は、ベランダの柵と同じ直し方。形と名前は変えず、材質に掛ける。同じ材質を使うほかの物を汚さないよう、ここだけの写しにする。さびの進み方は、段ごとに変える"""
import bpy,os,runpy
V=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"120_beranda.py")); W,box,rail=V["W"],V["box"],V["rail"]      # 汚れを重ねる道具は、ベランダの改良と同じ物を使う
STAIR,IRON="外｜鉄階段とポスト","酸化した鉄"
RUST,DARK,LIGHT=(.125,.052,.026),(.060,.030,.019),(.215,.095,.042)
def base(m):
    """塗りの日焼け。青い塗りを、灰色へ寄せる"""
    s=W(m)
    if not s.ok: return None
    g=s.g; s.wob=s.sub(s.mid,.5); s.oi=s.t.nodes.new("ShaderNodeObjectInfo").outputs["Random"]
    tc=s.t.nodes.new("ShaderNodeTexCoord"); n=s.t.nodes.new("ShaderNodeSeparateXYZ"); s.t.links.new(tc.outputs["Generated"],n.inputs[0]); s.u,s.d,s.l=n.outputs
    s.mix(.30,(.235,.225,.200)); s.mul(g.ramp(s.big,.30,.68,.0,.8),(.70,.68,.62)); s.mix(s.M(s.up,g.ramp(s.mid,.44,.66),.30),(.36,.35,.32))      # むらと、上を向いた面の白い粉
    return s
def rust(s,near,cut=.60,most=1.):
    """near の高い所ほど、塗りがふくれてはがれ、中からさびが出る。広いむらを掛けて、数か所に集める"""
    g=s.g; M=s.M; q=s.add(s.add(M(s.mid,.62),M(s.fine,.38)),s.add(M(near,.24),M(s.sub(s.big,.5),.45)))
    halo,chip,core=(M(g.ramp(q,cut+a,cut+b),most) for a,b in((-.05,.05),(.02,.045),(.055,.09)))
    s.mul(M(halo,.7),(.86,.62,.42)); s.mix(M(chip,.85),RUST); s.mix(M(core,g.ramp(s.fine,.42,.62),.75),LIGHT); s.mix(M(core,g.ramp(s.fine,.50,.36),.8),DARK); s.rough(chip,.92)
def tread(m,front):
    """踏み板。u は横（0 と 1 が両はし）、f は 0 が奥、1 が先"""
    s=base(m)
    if not s: return 0
    g=s.g; M=s.M; f=s.d if front else s.sub(1.,s.d); side=g.m("MULTIPLY",g.m("ABSOLUTE",s.sub(s.u,.5)),2.)      # 0 がまん中、1 がはし
    walk=M(g.ramp(s.add(side,M(s.add(s.wob,s.sub(s.big,.5)),.7)),.78,.28),g.ramp(s.add(f,M(s.wob,.5)),.10,.45)); s.mul(M(s.up,s.sub(1.,walk),.8),(.60,.54,.45))      # 歩かない所の泥ぐもり
    s.mul(M(s.up,g.ramp(s.add(f,M(s.wob,.5)),.30,.02),.85),(.45,.38,.29)); s.mul(M(s.up,g.ramp(s.add(side,M(s.wob,.35)),.80,1.),.85),(.46,.38,.28))                # 奥とはしにたまった泥
    bare=M(s.up,walk,g.ramp(s.add(M(s.mid,.6),s.add(M(s.fine,.4),M(f,.10))),.47,.57)); s.mix(M(bare,.9),(.105,.088,.074)); s.rough(M(bare,.8),.40)                      # すれて出た鉄。茶ばんで光る
    rust(s,M(g.m("MAXIMUM",g.ramp(side,.72,.97),g.m("MAXIMUM",M(g.ramp(f,.86,1.),s.add(.25,M(s.up,.5))),g.ramp(f,.20,.0))),s.add(.70,M(s.oi,.60))),.595)     # 段ごとに、さびの進み方がちがう
    return s.end()
def nose(m):
    """踏み板の先の、灰色の滑り止め。まん中は踏まれて黒ずみ、はしに泥が残る"""
    s=base(m)
    if not s: return 0
    g=s.g; M=s.M; side=M(g.m("ABSOLUTE",s.sub(s.u,.5)),2.); s.mul(g.ramp(s.add(side,M(s.wob,.9)),.75,.25,.0,.75),(.50,.46,.41)); s.mul(M(g.ramp(s.add(side,M(s.wob,.4)),.80,1.),.8),(.45,.37,.27))
    lost=g.ramp(s.add(M(s.mid,.6),s.add(M(s.fine,.4),M(s.sub(s.big,.5),.4))),.585,.61); s.mix(M(lost,.9),(.120,.075,.050))                                      # 欠けて、下の鉄が見える所
    return s.end()
def bar(m,post):
    """手すり、縦棒、柱、桁。post は、下から上へ立つ棒"""
    s=base(m)
    if not s: return 0
    g=s.g; M=s.M; foot=g.ramp(s.sub(s.z,-3.),.75,.05)
    near=foot
    if post: near=g.m("MAXIMUM",foot,g.m("MAXIMUM",g.ramp(s.l,.17,.0),g.ramp(s.l,.90,.99)))
    else: near=g.m("MAXIMUM",foot,g.ramp(s.nz,.1,-.8,.0,.75))                                                                                          # 拭けない裏側
    rust(s,near,.63)
    run=g.noise(g.vec(M(s.x,38),M(s.y,38),M(s.z,1.6)),1,3,.1); s.mix(M(s.wall,g.ramp(run,.54,.68),g.ramp(s.big,.40,.60),.45),(.200,.088,.044))            # たれたさび水
    s.mul(M(s.up,g.ramp(s.mid,.40,.62),.35),(.62,.56,.48))
    return s.end()
def deck(m,lo,hi):
    """踊り場と、廊下へ渡る縞板"""
    s=base(m)
    if not s: return 0
    g=s.g; M=s.M; ed=g.m("MINIMUM",g.m("MINIMUM",s.sub(s.x,lo[0]),s.sub(hi[0],s.x)),g.m("MINIMUM",s.sub(s.y,lo[1]),s.sub(hi[1],s.y))); e=s.add(ed,M(s.wob,.25))
    s.mul(M(s.up,g.ramp(e,.42,.04),.85),(.46,.39,.30)); bare=M(s.up,g.ramp(e,.22,.46),g.ramp(s.add(M(s.mid,.6),M(s.fine,.4)),.47,.58)); s.mix(M(bare,.85),(.105,.088,.074)); s.rough(M(bare,.8),.45)
    rust(s,M(g.ramp(ed,.12,.0),s.add(.45,M(s.up,.55))),.60)
    return s.end()
def improve():
    bpy.context.view_layer.update(); new={}; n={}
    def put(o,want,key,f):
        for sl in o.material_slots:
            m=sl.material
            if not m or not m.node_tree or want not in m.name or m.name.startswith("外階段｜"): continue
            k=(m.name,key)
            if k not in new: c=m.copy(); c.name="外階段｜"+m.name; new[k]=c if f(c) else m
            sl.link="OBJECT"; sl.material=new[k]; n[key[0]]=n.get(key[0],0)+(new[k] is not m)
    c=bpy.data.collections.get(STAIR)
    for o in list(c.all_objects) if c else []:
        if o.type not in("MESH","CURVE") or not o.material_slots: continue
        a,b=box(o); w=[b[i]-a[i] for i in range(3)]
        if (a[1]+b[1])/2>-3.9 or "通路" in o.name: continue                                                              # 裏の通路と縁石は、同じ材質でもコンクリート
        if "段板" in o.name: front=o.matrix_world[0][1]>0; put(o,IRON,("踏み板",front),lambda m:tread(m,front))
        elif "段鼻" in o.name: put(o,"洗い出し",("段鼻",),nose)
        elif "西の踊り場" in o.name or "鉄縞板" in o.name: put(o,IRON,("踊り場",o.name),lambda m:deck(m,a,b))
        elif w[2]>.6 and w[0]<.2 and w[1]<.2: put(o,IRON,("縦",),lambda m:bar(m,True))
        else: put(o,IRON,("桁と手すり",),lambda m:bar(m,False))
    E=bpy.data.collections.get("EMPTY_ROOM"); R=[]
    for o in list(E.all_objects) if E else []:
        if o.type in("MESH","CURVE") and any(sl.material and "赤錆" in sl.material.name for sl in o.material_slots):
            a,b=box(o)
            if a[1]>-5.75 and b[1]<-5.30 and a[2]>-.30 and b[2]<1.40: R.append((o,a,b))
    bars=sorted((a[2],b[2]) for o,a,b in R if b[2]-a[2]>.6)
    if bars:
        z0,z1=bars[len(bars)//2]
        for o,a,b in R: put(o,"赤錆",("廊下の柵",),lambda m:rail(m,z0,z1))
    return f"{n}、柵の縦 {len(bars)}、材質 {len(new)}"
