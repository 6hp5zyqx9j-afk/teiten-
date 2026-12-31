"""台所の流し台と吊り戸棚に、使った年月を足す。無地の灰白の扉を、黄ばんだ生成りの化粧板にする。角ではがれて芯の木くず板が出た縁のテープ、把手の下の手あか、天板からたれた水の筋、流しの下の扉のすその水ぶくれ、つま先の当たった跡、はがしたシールの跡。黒い石に見えていた天板は、横に磨いた跡のあるステンレスに。形と名前は変えず、材質を写しに差し替える。色は、物の側に付いた材質（material_slots）で直す。データの側（o.data.materials）は「アルミ」「天井」のままで、写真に出ない"""
import bpy,os,runpy
V=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"120_beranda.py")); W,box=V["W"],V["box"]      # 汚れを重ねる道具は、ベランダの改良と同じ物
CORE,WETCORE,TAPE=(.300,.190,.105),(.105,.062,.034),(.250,.165,.095)              # 芯の木くず板、水を吸った芯、縁のテープ
def pin(o):
    """今の（閉じた）場所を頂点に書く。戸を開けても、汚れが一緒に動く"""
    if o.data.users>1: o.data=o.data.copy()
    a=o.data.attributes.get("閉じた場所") or o.data.attributes.new("閉じた場所","FLOAT_VECTOR","POINT")
    for i,v in enumerate(o.data.vertices): a.data[i].vector=o.matrix_world@v.co
def fixed(s):
    """場所を読む節を、世界の位置から、頂点に書いた場所へつなぎ替える"""
    n=s.t.nodes.new("ShaderNodeAttribute"); n.attribute_name="閉じた場所"
    for l in list(s.P.links): s.t.links.new(n.outputs["Vector"],l.to_socket)
    s.P=n.outputs["Vector"]
def cut(s,*names):
    for k in names:
        f=s.b.inputs.get(k)
        for l in list(f.links) if f else (): s.t.links.remove(l)
def door(m,a,b,seed,grip,wet,oil):
    """a,b は扉の箱。grip は把手の (y, z, 幅の半分)、wet は流しの下か、oil は吊り戸棚の油"""
    s=W(m)
    if not s.ok: return 0
    fixed(s); g=s.g; M,sub,add=s.M,s.sub,s.add; wob=sub(s.mid,.5); foot=sub(s.z,a[2]); fall=sub(b[2],s.z); ey=g.m("MINIMUM",sub(s.y,a[1]),sub(b[1],s.y)); e=g.m("MINIMUM",ey,g.m("MINIMUM",foot,fall))
    s.col=(.560,.515,.405,1.); c=.93+.10*((seed*.618)%1.); s.mul(1.,(c,c,c*(1.-.05*(seed%2))))                                # 黄ばんだ生成り。扉ごとに少しちがう
    s.mul(g.ramp(s.big,.34,.66,.0,.7),(.90,.84,.70)); s.mul(M(g.ramp(ey,.10,.0),.35),(.80,.70,.52))                            # 日と湯気の黄ばみ。端ほど濃い
    grit=add(M(s.mid,.6),M(s.fine,.4))
    if grip:
        gy,gz,gw=grip; dy=g.m("MAXIMUM",sub(g.m("ABSOLUTE",sub(s.y,gy)),gw*.55),0.); dz=sub(gz,s.z); d=g.m("SQRT",add(M(dy,dy),M(dz,dz,.55))); d=add(d,M(wob,.05))
        s.mul(M(g.ramp(d,.150,.025),.75),(.74,.60,.42)); s.mul(M(g.ramp(d,.060,.012),g.ramp(grit,.34,.60,.45,1.),.75),(.50,.38,.26))   # 把手を握る指の当たる所
    run=g.noise(g.vec(M(s.y,48),seed,M(s.z,1.5)),1,3,.12); some=g.ramp(g.noise(g.vec(M(s.y,7),seed+4.,0),1,2),.42,.60,.25,1.)
    s.mul(M(g.ramp(run,.50,.64),some,g.ramp(fall,.62,.02,.15,1.),.50 if wet or oil else .28),(.62,.48,.30))                       # 上からたれた筋
    s.mul(M(g.ramp(s.fine,.64,.68),g.ramp(s.big,.42,.58),.45),(.50,.36,.22))                                                 # はねた点
    if oil: s.mul(M(g.ramp(foot,.34,.0),g.ramp(s.mid,.28,.62,.55,1.),.85),(.72,.55,.32))                                       # 湯気と油は、下の端から
    else:
        s.mul(M(g.ramp(add(foot,M(wob,.10)),.20,.0),.70),(.60,.50,.38))                                                      # 床からの水と、ほこり
        toe=g.noise(g.vec(M(s.y,16),seed+9.,M(s.z,95)),1,2,.6); s.mix(M(g.ramp(toe,.66,.71),g.ramp(g.m("ABSOLUTE",sub(foot,.10)),.075,.03),.55),(.075,.062,.050))   # つま先がこすった、横長の黒い跡
    # 縁。茶色のテープ。角と下の端では、はがれて芯が見える
    s.mix(M(g.ramp(e,.0042,.0026),.75),TAPE)
    corner=add(ey,g.m("MINIMUM",foot,fall)); chip=add(add(M(s.mid,.55),M(s.fine,.25)),add(M(g.ramp(corner,.075,.010),.20),M(g.ramp(e,.016,.0),.22)))
    peel=M(g.ramp(chip,.690,.710),g.ramp(e,.030,.014)); s.mix(M(peel,.95),CORE)
    swell=0.
    if wet:                                                                                                                      # 流しの下。すそが水を吸ってふくれ、表の紙がめくれる
        line=add(add(foot,M(sub(s.big,.5),.16)),M(wob,.075)); swell=g.ramp(line,.085,.030); s.mul(M(g.ramp(line,.12,.04),.65),(.62,.46,.29)); s.mix(M(g.ramp(line,.030,.024),.95),CORE); s.mix(M(g.ramp(line,.018,.004),.85),WETCORE); peel=g.m("MAXIMUM",peel,g.ramp(line,.030,.024))
    if seed==2:                                                                                                                  # はがしたシールの、四角い糊の跡
        q=g.m("MAXIMUM",M(g.m("ABSOLUTE",sub(s.y,a[1]+.27)),1.),M(g.m("ABSOLUTE",sub(s.z,a[2]+.43)),1.25)); q=add(q,M(sub(s.fine,.5),.004)); s.mul(M(g.ramp(q,.0385,.036),g.ramp(s.mid,.36,.54,.25,1.),.60),(.58,.47,.33)); s.mix(M(g.ramp(q,.026,.022),g.ramp(s.fine,.44,.50),g.ramp(s.mid,.46,.52),.7),(.60,.57,.50))
    s.r=add(.33,M(s.mid,.20)); s.rough(peel,.92); s.rough(M(g.ramp(foot,.16,.0),.6),.62)
    cut(s,"Metallic","Normal","Specular IOR Level"); s.b.inputs["Metallic"].default_value=0.; s.b.inputs["Specular IOR Level"].default_value=.42
    h=sub(M(swell,.0035),M(peel,.0010)) if wet else M(peel,-.0010); h=add(h,M(sub(s.big,.5),.0016)); n=s.t.nodes.new("ShaderNodeBump"); n.inputs["Strength"].default_value=.7; n.inputs["Distance"].default_value=1.
    s.t.links.new(h,n.inputs["Height"]); s.t.links.new(n.outputs[0],s.b.inputs["Normal"]); return s.end()
def body(m):
    """扉のすき間から見える胴。暗い生成り"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; s.col=(.300,.245,.165,1.); s.mul(g.ramp(s.mid,.32,.62,.2,.9),(.55,.46,.35)); s.mul(g.ramp(s.z,.22,.0),(.42,.34,.26)); cut(s,"Metallic"); s.b.inputs["Metallic"].default_value=0.; s.r=.6; return s.end()
def top(m,a,b,sink,stove):
    """ステンレスの天板。横に磨いた細い筋、鍋の底のすり傷、流しのまわりの水あか、ガス台のわきの油、壁ぎわの黒ずみ"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; M,sub,add=s.M,s.sub,s.add; wob=sub(s.mid,.5); hair=g.noise(g.vec(M(s.x,620),M(s.y,5),M(s.z,620)),1,3); worn=g.noise(g.vec(M(s.x,9),M(s.y,3),0),1,4,.5)
    s.col=(.560,.555,.530,1.); s.mul(g.ramp(hair,.38,.66,.0,.5),(.76,.76,.75)); s.mul(g.ramp(worn,.36,.66,.0,.55),(.82,.80,.76))
    s.r=add(.27,add(M(hair,.13),M(worn,.12))); arc=0.
    for i,(x,y) in enumerate(((.45,-1.05),(.36,-1.86),(.52,-.98))):                                                               # 鍋やボウルを引きずった、弓なりの傷
        dx,dy=sub(s.x,x-.35),sub(s.y,y); r=g.m("SQRT",add(M(dx,dx),M(dy,dy))); n=g.noise(g.vec(M(r,520),i*3.,M(s.y,2.)),1,1); arc=g.m("MAXIMUM",arc,M(g.ramp(n,.66,.71),g.ramp(g.m("ABSOLUTE",dy),.16,.04)))
    s.mix(M(arc,s.up,.35),(.70,.69,.66)); s.rough(M(arc,s.up,.7),.55)
    if sink:
        lo,hi=sink; dx=g.m("MAXIMUM",g.m("MAXIMUM",sub(lo[0],s.x),sub(s.x,hi[0])),0.); dy=g.m("MAXIMUM",g.m("MAXIMUM",sub(lo[1],s.y),sub(s.y,hi[1])),0.); d=g.m("SQRT",add(M(dx,dx),M(dy,dy)))
        scale=M(s.up,g.ramp(add(d,M(wob,.10)),.13,.01),g.ramp(s.fine,.36,.60,.3,1.)); s.mix(M(scale,.42),(.62,.61,.57)); s.rough(M(scale,.8),.62)                    # 白くかわいた水あか
        s.mul(M(s.up,g.ramp(d,.010,.002),.65),(.34,.31,.26))                                                               # 流しの合わせ目
    if stove:
        q=M(s.up,g.ramp(add(s.y,M(wob,.12)),stove[0][1]-.17,stove[0][1]-.01),g.ramp(s.mid,.32,.60,.35,1.)); s.mul(M(q,.75),(.60,.44,.24)); s.rough(M(q,.7),.52)   # 油の膜
    s.mul(M(s.up,g.ramp(add(s.x,M(wob,.03)),a[0]+.085,a[0]+.040),.85),(.42,.34,.24)); s.rough(M(s.up,g.ramp(s.x,a[0]+.08,a[0]+.04),.8),.8)   # 壁ぎわ
    lip=M(sub(1.,s.up),g.ramp(s.x,b[0]-.03,b[0]-.01)); run=g.noise(g.vec(1.,M(s.y,30),M(s.z,3)),1,3); s.mul(M(lip,g.ramp(run,.50,.66),.25),(.56,.48,.37)); s.mul(M(lip,g.ramp(s.z,a[2]+.010,a[2]),.7),(.35,.29,.22))   # 前のふち
    cut(s,"Metallic","Specular IOR Level"); s.b.inputs["Metallic"].default_value=.92; return s.end()
def improve():
    bpy.context.view_layer.update(); n={}
    def home(o): return o.type=="MESH" and o.material_slots and any(c.name=="EMPTY_ROOM" for c in o.users_collection)
    def get(k): o=bpy.data.objects.get(k); return o if o and home(o) else None
    def put(o,kind,f):
        for sl in o.material_slots:
            m=sl.material
            if not m or not m.node_tree or m.name.startswith("流し台｜"): continue
            c=m.copy(); c.name="流し台｜"+m.name
            if f(c): sl.link="OBJECT"; sl.material=c; n[kind]=n.get(kind,0)+1
            else: bpy.data.materials.remove(c)
    base,plate=get("流し台"),get("天板")
    if not base or not plate: return "0（流し台が見つからない）"
    B=box(base); sk,st=[box(o) if o else None for o in(get("シンク"),get("ガス台"))]; G=[box(o) for o in bpy.data.objects if o.name.split(".")[0]=="把手" and home(o)]; D=[]
    for o in bpy.data.objects:
        if o.name.split(".")[0]!="扉" or not home(o): continue
        a,b=box(o)
        if b[0]-a[0]<.06 and .3<b[1]-a[1]<.6 and b[0]<.75 and a[1]>B[0][1]-.05 and b[1]<B[1][1]+.05: D.append((a[2]>1.5,a[1],o,a,b))
    for i,(high,_,o,a,b) in enumerate(sorted(D,key=lambda q:q[:2])):
        grip=next((((p[1]+q[1])/2,(p[2]+q[2])/2,(q[1]-p[1])/2) for p,q in G if a[1]<(p[1]+q[1])/2<b[1] and a[2]<(p[2]+q[2])/2<b[2] and abs(p[0]-b[0])<.05),None)
        wet=bool(sk) and not high and min(b[1],sk[1][1])-max(a[1],sk[0][1])>.1; pin(o); put(o,"吊り戸" if high else "扉",lambda m:door(m,a,b,float(i),grip,wet,high))
    put(base,"胴",body); put(plate,"天板",lambda m:top(m,*box(plate),sk,st)); return f"{n}"
