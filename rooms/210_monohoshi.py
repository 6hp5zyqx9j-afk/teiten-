"""ベランダの物干し竿に、雨ざらしの年月を足す。薄いステンレスを巻いた鉄の竿。巻いた板の合わせ目、引き抜きの細い筋、上の面の砂ぼこりと乾いた雨粒の輪、掛け鉤のすれた輪の跡、合わせ目からのさび、受け金具に当たる所のさび、わずかなへこみ。位置、太さ、名前は変えず、材質だけを、この竿の写しにする。暗い部屋の側が映り込んでもさびが読めるよう、地金は曇らせてある"""
import bpy,os,runpy
V=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"120_beranda.py")); W,box=V["W"],V["box"]      # 汚れを重ねる道具は、ベランダの改良と同じ物を使う
SEAM=2.02                                                          # 合わせ目の向き（ラジアン。0 が線路の側、1.57 が真上、3.14 が部屋の側）
def pole(m,a,b):
    s=W(m)
    if not s.ok: return 0
    g=s.g; M=s.M; sub,add,m_=s.sub,s.add,g.m; cy,cz=(a[1]+b[1])/2,(a[2]+b[2])/2; r=(b[2]-a[2])/2
    dy,dz=sub(s.y,cy),sub(s.z,cz); t=m_("ARCTAN2",dz,dy); top=g.ramp(dz,r*.10,r*.95); low=g.ramp(dz,-r*.55,-r*.98); wob=sub(s.mid,.5)
    metal=s.b.inputs["Metallic"]; k=metal.links[0].from_socket if metal.is_linked else metal.default_value; k=M(k,g.ramp(s.big,.36,.62,.62,.34))                      # くもって、鏡のようには映らない
    ring=lambda f,seed,d=1: g.noise(g.vec(M(s.x,f),seed,0),1,d)                                                    # 竿をぐるりと回る跡。長さの向きだけで変わる
    long=g.noise(g.vec(M(s.x,1.6),M(s.y,420),M(s.z,420)),1,3); blot=g.noise(g.vec(M(s.x,5.5),M(s.y,22),M(s.z,22)),1,4,.4)
    s.mul(1.,(.86,.85,.83)); s.mul(g.ramp(long,.40,.64,.0,.55),(.66,.65,.64)); s.mul(g.ramp(blot,.38,.64,.0,.75),(.62,.60,.57)); s.rough(g.ramp(blot,.36,.66,.25,.85),.56)   # くもった肌と、細い筋
    # 掛け鉤のすれた跡。洗濯物を掛ける X1.0 から先に多い
    use=g.ramp(add(s.x,M(sub(s.big,.5),.5)),.75,1.15,.45,1.); slant=add(s.x,M(dy,.10)); hook=g.noise(g.vec(M(slant,150),5.,0),1,1); s.mix(M(top,g.ramp(hook,.60,.66),use,g.ramp(s.fine,.36,.56),.85),(.74,.73,.71))
    # 上の面の砂ぼこり。鉤がすべった所だけ、うすい
    n=add(M(blot,.6),M(s.mid,.4)); dust=M(top,g.ramp(n,.36,.60,.20,.90),sub(1.,M(g.ramp(ring(38,9.),.56,.66),use,.75)))
    s.mix(M(dust,.62),(.235,.215,.185)); s.rough(dust,.92); k=M(k,sub(1.,M(dust,.75)))
    # 乾いた雨粒の輪。白いふちと、うすい中
    v=s.t.nodes.new("ShaderNodeTexVoronoi"); g.put(v.inputs["Vector"],s.P); v.inputs["Scale"].default_value=120; v.inputs["Randomness"].default_value=1.; d=add(v.outputs["Distance"],M(sub(s.fine,.5),.22)); pick=v.outputs["Color"]
    c=s.t.nodes.new("ShaderNodeSeparateColor"); s.t.links.new(pick,c.inputs[0]); on=g.ramp(c.outputs[0],.74,.78); size=add(.16,M(c.outputs[1],.18)); e=m_("ABSOLUTE",sub(d,size))
    s.mix(M(on,g.ramp(e,.075,.015),g.ramp(dz,-r*.4,r*.3),g.ramp(s.mid,.40,.60),.34),(.60,.58,.54)); s.mul(M(on,g.ramp(sub(d,size),.0,-.06),top,.5),(.72,.70,.67))
    # 合わせ目。細い影と、折り返しの光るふち
    q=M(sub(t,add(SEAM,M(sub(ring(2.1,2.),.5),.05))),r); near=g.ramp(m_("ABSOLUTE",q),.0085,.0006); s.mix(M(g.ramp(m_("ABSOLUTE",q),.0010,.0004),.90),(.035,.028,.022)); s.mix(M(g.ramp(m_("ABSOLUTE",sub(q,.0017)),.0009,.0002),.55),(.72,.71,.69))
    # さび。合わせ目から、数か所だけ。下へ回って流れる
    some=g.ramp(ring(7.5,4.,2),.47,.55); p=add(add(M(s.mid,.55),M(s.fine,.45)),M(near,.20)); halo=M(some,g.ramp(q,-.0010,.0002),g.ramp(q,.026,.002),g.ramp(g.noise(g.vec(M(s.x,170),2.,M(q,14)),1,2),.42,.62))
    s.mix(M(halo,.72),(.330,.165,.080)); core=M(some,near,g.ramp(p,.52,.60)); s.mix(M(core,.95),(.200,.074,.030)); s.mix(M(core,g.ramp(s.fine,.50,.62),.7),(.360,.150,.058))
    pit=M(g.ramp(s.fine,.650,.690),g.ramp(s.big,.42,.56)); s.mix(M(pit,.85),(.210,.085,.038))                                 # 点のさび
    hold=g.ramp(add(m_("MINIMUM",m_("ABSOLUTE",sub(s.x,a[0]+.072)),m_("ABSOLUTE",sub(b[0]-.072,s.x))),M(wob,.03)),.030,.012); s.mix(M(hold,g.ramp(p,.40,.56),.85),(.150,.062,.030))   # 受け金具に当たる所
    s.mix(M(low,g.ramp(blot,.40,.60),.6),(.120,.095,.070))                                                          # 下の面に残った、しずくの汚れ
    rust=m_("MINIMUM",add(add(M(halo,.6),core),add(pit,hold)),1.); s.rough(rust,.92); g.put(metal,M(k,sub(1.,M(rust,.95))))
    # わずかなへこみ。まっすぐだった光の筋が、所々でゆれる
    B=s.t.nodes.new("ShaderNodeBump"); B.inputs["Strength"].default_value=1.; B.inputs["Distance"].default_value=.0014; g.put(B.inputs["Height"],g.noise(g.vec(M(s.x,13),M(s.y,26),M(s.z,26)),1,1)); i=s.b.inputs["Normal"]
    if i.is_linked: s.t.links.new(i.links[0].from_socket,B.inputs["Normal"])
    s.t.links.new(B.outputs[0],i); return s.end()
def improve():
    bpy.context.view_layer.update(); n=0
    for o in bpy.data.objects:
        if o.type!="MESH" or o.name.split(".")[0]!="竿" or not o.material_slots: continue
        a,b=box(o)
        if not(b[0]-a[0]>2.5 and 3.4<a[1]<4. and b[1]-a[1]<.08 and 1.6<a[2]<2.3): continue                             # 外の竿だけ。窓の内がわと、しまった竿は別の物
        for sl in o.material_slots:
            m=sl.material
            if not m or not m.node_tree: continue
            c=m.copy(); c.name="物干し竿｜"+m.name
            if pole(c,a,b): sl.link="OBJECT"; sl.material=c; n+=1                                                       # 同じアルミを使うほかの物は、そのまま
            else: bpy.data.materials.remove(c)
    return f"竿 {n}"
