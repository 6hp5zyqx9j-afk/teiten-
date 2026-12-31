"""居間の掃き出し窓に、使った年月を足す。無地の茶色い樹脂に見えていた枠を、日と雨に焼けたブロンズ色のアルミに（白く粉をふいた外の面、点の白さび、横框の上の砂ぼこり、下のすみの水あか、手を掛ける所のすれた地金）。硝子の押さえのゴムには、下ほど濃いかび。きれいすぎた硝子には、外に雨の乾いた跡とふちに残った土ぼこり、内に拭いた時の弧と、背の低い住人が外を見る高さの、額と手のくもり。形、場所、名前は変えず、材質だけを写しに差し替える。戸をすべらせても汚れが付いていくよう、場所は閉じた時の物を頂点に書く"""
import bpy,os,runpy
D=os.path.dirname(os.path.abspath(__file__)); V=runpy.run_path(os.path.join(D,"120_beranda.py")); N=runpy.run_path(os.path.join(D,"240_nagashidai.py")); W,box,pin,fixed=V["W"],V["box"],N["pin"],N["fixed"]      # 道具は、ベランダと流し台の改良と同じ物
BARE,CHALK=(.36,.325,.285),(.325,.275,.235)                         # すれて出た地金、粉をふいた面
GRIP=((.721,1.06),(2.882,1.06),(1.785,1.05))                      # 指掛けと留め金の (x, z)
def soft(s,h,dist):
    """わずかな凹凸"""
    n=s.t.nodes.new("ShaderNodeBump"); n.inputs["Strength"].default_value=.6; n.inputs["Distance"].default_value=dist; s.g.put(n.inputs["Height"],h); i=s.b.inputs["Normal"]
    if i.is_linked: s.t.links.new(i.links[0].from_socket,n.inputs["Normal"])
    s.t.links.new(n.outputs[0],i)
def frame(m,kind,seed):
    """枠。kind は 縦（縦框と柱）、横（横框）、敷（下の枠と水切り）"""
    s=W(m)
    if not s.ok: return 0
    fixed(s); g=s.g; M,sub,add,m_=s.M,s.sub,s.add,g.m; wob=sub(s.mid,.5); out=g.ramp(s.ny,.3,.7); wet=m_("MAXIMUM",out,g.ramp(s.ny,-.3,-.7,0.,.35)); grit=add(M(s.mid,.55),M(s.fine,.45))
    c=.92+.16*((seed*.618)%1.); s.mul(1.,(c,c,c)); u=s.x if kind!="縦" else s.z; v=s.z if kind!="縦" else s.x
    line=g.noise(g.vec(M(v,520),M(s.y,520),M(u,3.)),1,3); patch=g.noise(g.vec(M(v,14),M(s.y,14),M(u,3.2)),1,4,.5)
    s.mul(g.ramp(line,.40,.64,.0,.5),(.70,.67,.64)); s.mul(g.ramp(patch,.38,.62,.0,.9),(.56,.51,.46))                         # 引き抜きの細い筋と、色のむら
    s.mix(M(wet,g.ramp(add(patch,M(wob,.4)),.34,.70),.62),CHALK); s.rough(M(wet,g.ramp(patch,.40,.62)),.80)                    # 日に焼けて、粉をふいた面
    run=g.noise(g.vec(M(s.x,150),M(s.y,150),M(s.z,2.2)),1,3,.1)
    if kind=="縦": s.mul(M(wet,g.ramp(run,.48,.60),.80),(.40,.34,.28)); s.mix(M(wet,g.ramp(run,.36,.26),.22),(.42,.38,.34))     # 雨の流れた筋。黒と、乾いた白
    low=g.ramp(add(s.z,M(wob,.20)),.34,.03); s.mul(M(low,.75),(.46,.39,.32)); s.rough(low,.85)                              # 下ほど、水と土ぼこり
    pit=M(g.ramp(g.noise(s.P,210,3,.2),.620,.670),g.ramp(s.big,.44,.58),add(M(low,.7),M(wet,.6))); s.mix(M(pit,.75),(.47,.45,.42)); s.rough(pit,.95)      # 点の白さび
    if kind!="縦": s.mix(M(s.up,g.ramp(grit,.32,.56,.35,.9),.75),(.285,.255,.210)); s.rough(s.up,.95)                               # 上の面の砂ぼこり
    if kind=="敷": s.mix(M(s.up,g.ramp(g.noise(g.vec(M(s.x,9),M(s.y,60),0),1,4,.4),.48,.62),.8),(.070,.058,.044))                       # 溝にたまった、湿った土
    else:
        for x,z in GRIP:                                                                                                    # 手を掛ける所。手あかの黒ずみの中に、すれた地金
            dx,dz=sub(s.x,x),sub(s.z,z); d=m_("SQRT",add(M(dx,dx),M(dz,dz,.10))); s.mul(M(g.ramp(add(d,M(wob,.03)),.075,.02),.6),(.46,.38,.30)); s.mix(M(g.ramp(add(d,M(wob,.03)),.040,.012),g.ramp(patch,.34,.62),g.ramp(s.ny,.3,-.3,.35,1.),.6),BARE); s.rough(g.ramp(d,.05,.02),.32)
    soft(s,add(M(pit,.6),M(patch,.4)),.0006); return s.end()
def gum(m):
    """押さえのゴム。下ほど、かびと白い粉"""
    s=W(m)
    if not s.ok: return 0
    fixed(s); g=s.g; low=g.ramp(s.z,.75,.05,.25,1.); s.mix(s.M(g.ramp(s.fine,.52,.60),low,.55),(.17,.155,.13)); s.mix(s.M(g.ramp(s.mid,.50,.60),low,.8),(.012,.014,.010)); s.r=.9; return s.end()
def track(m):
    """戸車の通るレール。頭は光り、わきは土"""
    s=W(m)
    if not s.ok: return 0
    fixed(s); g=s.g; s.mul(s.M(s.wall,.8),(.40,.33,.26)); s.mix(s.M(s.up,g.ramp(s.mid,.50,.62),.7),(.10,.082,.062)); s.rough(g.ramp(s.mid,.5,.62),.9); return s.end()
def glass(m,a,b,inner):
    """a,b は硝子1枚の箱。もとの硝子の上に、うすい汚れの膜を重ねる。光はもとのまま通す"""
    t=m.node_tree; o=next((n for n in t.nodes if n.type=="OUTPUT_MATERIAL" and n.is_active_output),None)
    if not o or not o.inputs["Surface"].is_linked or t.nodes.get("硝子の年月"): return 0
    s=V["W"].__new__(V["W"]); s.t=t; g=s.g=runpy.run_path(os.path.join(D,"020_kabe.py"))["G"](t); M,sub,add,m_=s.M,s.sub,s.add,g.m; at=t.nodes.new("ShaderNodeAttribute"); at.attribute_name="閉じた場所"; at.name="硝子の年月"
    x=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(at.outputs["Vector"],x.inputs[0]); X,Z=x.outputs[0],x.outputs[2]; P=g.vec(X,Z,inner*3.7)
    big=g.noise(P,2.6,3,.4); mid=g.noise(P,15,4,.4); fine=g.noise(P,110,3,.2); wob=sub(mid,.5); ex=m_("MINIMUM",sub(X,a[0]),sub(b[0],X)); foot,head=sub(Z,a[2]),sub(b[2],Z)
    # 拭き残し。ふちとすみほど濃い。下は雨のはね
    edge=g.ramp(add(ex,M(wob,.05)),.075,.004); base=g.ramp(add(foot,M(wob,.12)),.17,.0); cap=g.ramp(add(head,M(wob,.03)),.05,.0); rim=m_("MAXIMUM",m_("MAXIMUM",M(edge,.65),base),M(cap,.55)); rim=M(rim,g.ramp(fine,.25,.60,.55,1.))
    if a[2]<.3: rim=add(rim,M(g.ramp(add(foot,M(wob,.25)),.55,.05),g.ramp(fine,.50,.62),.45))                                          # 床からはねた、泥の点
    # 雨の乾いた粒の輪と、流れた筋
    v=t.nodes.new("ShaderNodeTexVoronoi"); v.voronoi_dimensions="2D"; g.put(v.inputs["Vector"],P); v.inputs["Scale"].default_value=125; c=t.nodes.new("ShaderNodeSeparateColor"); t.links.new(v.outputs["Color"],c.inputs[0])
    d=add(v.outputs["Distance"],M(sub(fine,.5),.18)); size=add(.14,M(c.outputs[1],.20)); on=g.ramp(c.outputs[0],.60,.64); drop=M(on,add(g.ramp(m_("ABSOLUTE",sub(d,size)),.075,.015),g.ramp(sub(d,size),.0,-.05,0.,.35)),g.ramp(big,.40,.58,.25,1.))
    run=g.noise(g.vec(M(X,85),M(Z,1.3),inner),1,3,.12); some=g.ramp(g.noise(g.vec(M(X,6),inner+2.,0),1,2),.40,.60,.15,1.); run=M(g.ramp(run,.55,.68),some,g.ramp(head,.0,.35,.35,1.))
    # 内から拭いた、ぞうきんの弧
    dx,dz=sub(X,(a[0]+b[0])/2-.22),sub(Z,a[2]-.25); r=m_("SQRT",add(M(dx,dx),M(dz,dz))); arc=M(g.ramp(g.noise(g.vec(M(r,60),M(big,1.2),inner),1,3),.46,.66),g.ramp(big,.42,.60))
    dirt=add(add(M(rim,.42),M(drop,.17)),add(M(run,.21),add(M(arc,.075),M(g.ramp(big,.32,.66),.045))))
    # 外をながめる高さ（身長80cm）の、額と手のくもり
    if a[2]<.76:
        for i,(px,pz,w,h) in enumerate(((.62,.60,.060,.050),(.42,.44,.040,.048),(.79,.43,.040,.050))):
            qx,qz=M(sub(X,a[0]+(b[0]-a[0])*px),1/w),M(sub(Z,pz),1/h); q=add(m_("SQRT",add(M(qx,qx),M(qz,qz))),M(wob,1.1)); dirt=add(dirt,M(g.ramp(q,1.1,.55),g.ramp(mid,.30,.60,.45,1.),.17))
    dirt=m_("MINIMUM",dirt,.62)
    df=t.nodes.new("ShaderNodeBsdfDiffuse"); tr=t.nodes.new("ShaderNodeBsdfTranslucent"); two=t.nodes.new("ShaderNodeMixShader"); two.inputs[0].default_value=.45
    for n in(df,tr): n.inputs["Color"].default_value=(.47,.435,.37,1)
    t.links.new(df.outputs[0],two.inputs[1]); t.links.new(tr.outputs[0],two.inputs[2]); mix=t.nodes.new("ShaderNodeMixShader"); g.put(mix.inputs[0],dirt); t.links.new(o.inputs["Surface"].links[0].from_socket,mix.inputs[1]); t.links.new(two.outputs[0],mix.inputs[2]); t.links.new(mix.outputs[0],o.inputs["Surface"]); return 1
def improve():
    bpy.context.view_layer.update(); n={}; new={}
    for o in list(bpy.data.objects):
        if o.type!="MESH" or not o.material_slots or not any(c.name=="EMPTY_ROOM" for c in o.users_collection): continue
        a,b=box(o)
        if a[0]<.6 or b[0]>3. or a[1]<2.62 or b[1]>2.85 or a[2]<-.06 or b[2]>2.05: continue                                    # 掃き出し窓の中の物だけ
        w=[b[i]-a[i] for i in range(3)]; done=False
        for sl in o.material_slots:
            m=sl.material
            if not m or not m.node_tree or "｜年月" in m.name: continue
            if m.name.startswith("窓ガラス"): kind,f="硝子",lambda c:glass(c,a,b,float(round(a[0]*3+a[2]*2)))
            elif "ブロンズアルマイト" in m.name: k="縦" if w[2]>.5 else "敷" if b[2]<.06 else "横"; kind,f="枠"+k,lambda c:frame(c,k,float(len(new)))
            elif "気密ゴム" in m.name: kind,f="ゴム",gum
            elif "擦れた軌道" in m.name: kind,f="レール",track
            else: continue
            if not done: pin(o); done=True
            key=(m.name,kind,o.name if kind=="硝子" else 0)
            if key not in new:
                c=m.copy(); c.name=m.name+"｜年月"                                                                      # 名前の頭は残す（影を落とさない硝子の目印）
                if f(c): new[key]=c
                else: bpy.data.materials.remove(c); continue
            sl.link="OBJECT"; sl.material=new[key]; n[kind]=n.get(kind,0)+1
    return f"{n}、材質 {len(new)}" if n else "0（窓が見つからない）"
