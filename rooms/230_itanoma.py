"""台所の板の間を、古いアパートの細い縁甲板にする。元は幅24cmの一枚板が13枚で、同じ向きの短い白い傷が並んでいた。1枚を8cmの板3本に割り、根太の上で継ぎ、1本ごとに木目と色を変える。流しの前と通り道のニスのはげ、流しぎわの水の黒ずみ、すき間のごみ、床鳴りで沈んだ継ぎ目、向きのばらばらな細い傷、物を落としたへこみ。形と名前は変えず、材質を写しに差し替える"""
import bpy,os,runpy
R=os.path.dirname(os.path.abspath(__file__)); V=runpy.run_path(os.path.join(R,"120_beranda.py")); W,box=V["W"],V["box"]; path=runpy.run_path(os.path.join(R,"030_yuka.py"))["path"]
PALE,DEEP=(.385,.200,.092),(.205,.090,.040)              # ニスの残った板の、明るい木目と濃い木目
WORN,GREY,GAP=(.375,.250,.150),(.190,.140,.098),(.012,.008,.005)   # ニスのはげた木、足の汚れが入った木、すき間のごみ
JOIST=.303                                                # 根太の間かく。板の継ぎ目は、かならず根太の上
def floor(m,y0,p):
    """y0 は板の並びの南のはし、p は細い板の幅"""
    s=W(m)
    if not s.ok: return 0
    t=s.t; g=s.g; M,sub,add=s.M,s.sub,s.add
    def rnd(a,b=0.):
        n=t.nodes.new("ShaderNodeTexWhiteNoise"); n.noise_dimensions="2D"; t.links.new(g.vec(a,b,0),n.inputs["Vector"]); return n.outputs["Value"]
    a=g.m("DIVIDE",sub(y0,s.y),p); i=g.m("FLOOR",a); v=sub(a,i)                                             # i は何本目か、v は板の幅の中の位置
    has=g.m("LESS_THAN",rnd(i,3.7),.62); jx=M(add(1.,g.m("FLOOR",M(rnd(i,9.1),4.999))),JOIST); jx=add(jx,M(sub(1.,has),9.))   # 6割の板に、継ぎ目が1つ
    part=g.m("GREATER_THAN",s.x,jx); one=add(M(i,2.),part); r1,r2,r3=rnd(one,1.3),rnd(one,5.9),rnd(one,8.3)
    # 木目。板ごとに、丸太のちがう所から取った年輪。芯に近い板は山形、遠い板はまっすぐ
    c=add(M(sub(v,.5),p),M(sub(r1,.5),.10)); wave=sub(g.noise(g.vec(M(s.x,1.5),M(one,3.17),0),1,2),.5); deep=add(add(.006,M(r2,.035)),M(wave,.075))
    d=g.m("SQRT",add(M(c,c),M(deep,deep))); d=add(d,M(sub(g.noise(g.vec(M(s.x,5),M(s.y,40),one),1,3),.5),.0035))
    ring=g.noise(g.vec(M(d,300),M(one,1.7),0),1,1); fib=g.noise(g.vec(M(s.x,7),M(s.y,420),one),1,3); pore=g.noise(g.vec(M(s.x,38),M(s.y,900),one),1,2)
    s.col=(*DEEP,1); s.mix(g.ramp(ring,.36,.66),PALE)
    s.mul(g.ramp(fib,.42,.68,.0,.55),(.66,.60,.54)); s.mul(g.ramp(pore,.60,.70,.0,.55),(.45,.38,.32))
    s.mul(r2,(.70,.65,.60)); s.mul(M(r3,.8),(1.34,1.36,1.38)); s.mul(g.ramp(s.big,.36,.66,.0,.5),(.76,.72,.68))           # 1本ごとの色と、床ぜんたいのむら
    # 通り道。玄関 → 流しの前 → 居間の戸口。踏み台の下は通らない
    wob=sub(s.mid,.5); far=sub(s.big,.5); q=g.noise(g.vec(M(s.x,5),M(s.y,16),4.),1,5,.4)
    way=path(g,add(s.x,M(far,.30)),add(s.y,M(far,.30)),((1.42,-3.2),(1.40,-2.5),(1.25,-1.95),(1.55,-1.1),(1.40,0.)),.10,.50)
    k=add(add(M(q,.55),M(fib,.18)),add(M(way,.30),M(sub(r1,.5),.10)))                                          # はげ方も、板ごとに少しちがう
    dull=M(way,g.ramp(k,.44,.62)); bare=M(way,g.ramp(k,.62,.76)); s.mul(M(dull,.55),(.86,.88,.90)); s.mix(M(bare,.62),WORN); s.mix(M(bare,g.ramp(fib,.44,.62),.50),GREY)
    # 流しの下のきわ。水を吸った黒ずみ
    wet=M(g.ramp(add(s.x,M(wob,.22)),.86,.60),g.ramp(s.y,-2.05,-1.80),g.ramp(s.y,-.95,-1.20)); s.mul(M(wet,g.ramp(add(M(s.mid,.6),M(fib,.4)),.36,.58,.25,1.),.85),(.42,.37,.33))
    # すき間と継ぎ目。太さは場所でゆれ、ごみの詰まった所と空いた所がある
    e=M(g.m("MINIMUM",v,sub(1.,v)),p); wide=add(.0006,M(g.ramp(g.noise(g.vec(M(s.x,1.3),i,0),1,2),.35,.65),.0009)); line=g.ramp(sub(e,wide),.0008,.0); butt=g.ramp(g.m("ABSOLUTE",sub(s.x,jx)),.0016,.0006); gap=g.m("MAXIMUM",line,butt)
    ej=g.m("ABSOLUTE",sub(s.x,jx)); rim=g.m("MAXIMUM",g.ramp(e,.0085,.001),g.ramp(ej,.016,.001)); s.mul(M(rim,g.ramp(add(M(s.mid,.6),M(s.fine,.4)),.36,.60,.15,1.),.70),(.46,.40,.34))   # きわに残る汚れ
    nail=g.m("SQRT",add(M(sub(ej,.013),sub(ej,.013)),M(M(sub(g.m("ABSOLUTE",sub(v,.5)),.27),p),M(sub(g.m("ABSOLUTE",sub(v,.5)),.27),p)))); s.mix(M(g.ramp(nail,.0026,.0016),.85),(.030,.022,.017))   # 継ぎ目を後から止めた、頭のつぶれた釘
    # 細い傷。向きも長さもばらばらで、まばら。通り道に多い
    for n,(ang,cut) in enumerate(((.35,.775),(-1.05,.785),(1.9,.79))):
        x=add(M(s.y,1.),M(s.x,ang)); y=sub(s.x,M(s.y,ang)); l=g.noise(g.vec(M(x,170),M(y,1.6+n),11.*n),1,0); s.mix(M(g.ramp(l,cut,cut+.03),g.ramp(s.big,.44,.60),add(.35,M(way,.65)),.34),WORN)
    dent=g.noise(s.P,31,1,.2); pit=M(g.ramp(dent,.745,.775),g.ramp(s.big,.40,.55)); s.mul(M(pit,.7),(.50,.44,.38))                                       # 物を落としたへこみ
    s.mix(M(g.ramp(g.m("MINIMUM",sub(1.98,s.x),add(s.y,3.12)),.07,.0),g.ramp(s.mid,.34,.60),.32),(.150,.128,.100))                                       # 壁ぎわの、掃かれずに残るほこり
    s.mix(M(gap,.94),GAP)
    s.r=add(.36,M(s.mid,.14)); s.rough(M(dull,.8),.58); s.rough(M(bare,.9),.74); s.rough(M(wet,.6),.66); s.rough(gap,.95)
    # でこぼこ。板のふちの丸み、1本ごとの反り、木目の浮き、へこみ
    h=add(M(g.ramp(e,.0,.0045),.0007),M(g.ramp(ej,.0,.004),.0006)); h=sub(h,M(gap,.0012)); h=add(h,M(sub(v,.5),sub(r3,.5),.0012)); h=add(h,add(M(ring,.00007),M(fib,.00006))); h=sub(h,M(pit,.0005))
    b=t.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.75; b.inputs["Distance"].default_value=1.; t.links.new(h,b.inputs["Height"]); t.links.new(b.outputs[0],s.b.inputs["Normal"])
    f=s.b.inputs["Specular IOR Level"]
    for l in list(f.links): t.links.remove(l)
    f.default_value=.42; return s.end()
def improve():
    bpy.context.view_layer.update(); L=[]
    for o in bpy.data.objects:
        if o.type!="MESH" or o.name.split(".")[0]!="板間" or not o.material_slots or not any(c.name=="EMPTY_ROOM" for c in o.users_collection): continue
        a,b=box(o)
        if b[0]-a[0]>1.5 and .20<b[1]-a[1]<.28 and abs(b[2])<.01: L.append((o,a,b))
    if not L: return "0（板間が見つからない）"
    y0=max(b[1] for o,a,b in L)+.001; done={}; n=0
    for o,a,b in L:
        for sl in o.material_slots:
            m=sl.material
            if not m or not m.node_tree or m.name.startswith("板の間｜"): continue
            if m.name not in done:
                c=m.copy(); c.name="板の間｜"+m.name; done[m.name]=c if floor(c,y0,.08) else None
                if not done[m.name]: bpy.data.materials.remove(c)
            if done[m.name]: sl.link="OBJECT"; sl.material=done[m.name]; n+=1
    # 床から浮いた、同じ向きの短い白い線（擦れ）を外す。すれた跡は、材質の方で描いた
    x0,x1,s0=min(a[0] for o,a,b in L),max(b[0] for o,a,b in L),min(a[1] for o,a,b in L); k=0
    for o in list(bpy.data.objects):
        if o.type!="CURVE" or o.name.split(".")[0]!="擦れ" or not any(c.name=="EMPTY_ROOM" for c in o.users_collection): continue
        a,b=box(o)
        if a[0]>x0 and b[0]<x1 and a[1]>s0 and b[1]<y0 and abs(a[2])<.01 and abs(b[2])<.01 and n: bpy.data.objects.remove(o,do_unlink=True); k+=1
    return f"板 {n} 枚を細い板 {n*3} 本に、外した線 {k}"
