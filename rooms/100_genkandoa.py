"""玄関の鉄扉の両面に、長く使った跡を足す。握り玉のまわりの手あか、扉のふちと足もとの塗りはがれとさび、靴で蹴った黒い跡、郵便受けの下の筋、はがした貼り紙の跡、塗り直した刷毛目。形と名前は変えず、材質に掛ける。開いた扉にも、同じ位置に同じ跡が付く"""
import bpy,os,runpy
import numpy as np
K=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"090_furodo.py")); W,AT=K["W"],K["AT"]      # 汚れを重ねる道具は、折戸と同じ物を使う
def base(o): return o.name.split(".")[0]
def mark(o,T):
    """閉じた時の世界の位置を、頂点に書いておく。開いた扉は T で閉じた位置へもどす"""
    if o.data.users>1: o.data=o.data.copy()
    a=o.data.attributes.get(AT) or o.data.attributes.new(AT,"FLOAT_VECTOR","POINT"); M=T@o.matrix_world; a.data.foreach_set("vector",np.array([M@v.co for v in o.data.vertices],np.float32).ravel())
def door(m,lo,hi,knob,post):
    s=W(m)
    if not s.ok: return 0
    # W の spot と streak は横を y で見るので、扉では x を横にする
    g=s.g; x,z=s.x,s.z; inn=g.m("GREATER_THAN",s.y,(lo[1]+hi[1])/2); out=s.sub(1.,inn); s.y=x; M=s.M
    ex=g.m("MINIMUM",s.sub(x,lo[0]),s.sub(hi[0],x)); foot=s.sub(z,lo[2]); kx,kz=knob; a,b,p0,p1=post
    wob=s.sub(s.mid,.5); side=g.m("ADD",M(inn,7.),3.)                                                     # 表と裏で、むらの形を変える
    # 塗り: 日焼けの白ちゃけ、縦の刷毛目、2度塗りのむら
    s.mul(M(out,g.ramp(g.m("ADD",z,M(s.sub(s.big,.5),1.3)),.5,1.7),.60),(1.30,1.24,1.18)); s.mul(M(inn,g.ramp(s.big,.36,.66),.55),(.86,.84,.74))
    brush=g.noise(g.vec(M(x,95),side,M(z,1.6)),1,3,.1); s.mul(M(g.ramp(brush,.42,.66),.45),(.80,.83,.82)); s.mul(M(g.ramp(brush,.44,.30),.40),(1.20,1.18,1.14))
    tide=g.noise(g.vec(M(x,2.6),side,M(z,1.1)),1,3,.6); s.mul(M(g.ramp(tide,.50,.62),.5),(.84,.86,.82))
    # 雨と結露の筋。上から下へ細く
    run=g.noise(g.vec(M(x,24),side,M(z,.8)),1,4,.2); s.mul(M(g.ramp(run,.53,.68),g.ramp(s.big,.40,.60,.15,1.),.55),(.62,.61,.54))
    # 郵便受けの下へたれる、ほこりとさびの筋。両はしほど濃い
    c,h=(a+b)/2,(b-a)/2; d=g.m("ABSOLUTE",s.sub(x,c)); fall=s.sub(p0+.01,z); th=g.noise(g.vec(M(x,48),side,M(z,1.4)),1,4,.15)
    drip=M(g.ramp(d,h+.012,h-.012),g.ramp(d,h*.45,h*.97,.35,1.),g.m("GREATER_THAN",fall,0.),g.ramp(fall,.62,.02),g.ramp(th,.38,.62,.10,1.)); s.mul(M(drip,.95),(.34,.26,.18))
    dx=g.m("SUBTRACT",d,h); dz=g.m("MAXIMUM",s.sub(p0,z),s.sub(z,p1)); s.mul(M(g.ramp(g.m("ADD",g.m("MAXIMUM",dx,dz),M(wob,.03)),.045,.002),.65),(.48,.44,.35))   # 投入口のまわりのすす
    # 手あか: 握り玉と錠、押して開ける所、郵便受けの上
    for px,pz,rx,rz,k,f in((kx+.05,kz+.03,.15,.23,.85,1.),(kx+.13,kz+.30,.11,.17,.45,inn),(c+.02,p1+.05,.15,.08,.45,1.)):
        q=M(s.spot(px,pz,rx,rz),k,f); s.mul(q,(.50,.43,.31)); s.rough(q,.34)
    # 足もと: はねと靴の黒い跡
    s.mul(M(g.ramp(g.m("ADD",foot,M(wob,.30)),.30,.0),.85),(.50,.46,.38))
    sc=g.noise(g.vec(g.m("ADD",M(x,5.),M(z,6.)),side,g.m("SUBTRACT",M(z,62.),M(x,9.))),1,3,.3); s.mul(M(g.ramp(sc,.60,.66),g.ramp(foot,.40,.26),g.ramp(foot,.02,.10),g.ramp(x,lo[0]+.75,lo[0]+.30),g.ramp(s.big,.36,.54),.80),(.20,.20,.19))
    # はがした貼り紙の跡: 四角く残った塗りの色と、すみのテープののり
    def rect(x0,x1,z0,z1,e=.003): return M(g.ramp(x,x0-e,x0+e),g.ramp(x,x1+e,x1-e),g.ramp(z,z0-e,z0+e),g.ramp(z,z1+e,z1-e))
    s.mul(M(out,rect(.79,.86,1.50,1.60),g.ramp(s.mid,.40,.50),.85),(2.1,1.95,1.75)); s.mul(M(out,rect(.785,.865,1.495,1.605,.006),s.sub(1.,rect(.79,.86,1.50,1.60)),.7),(.42,.40,.33))   # 表: 紙の残った小さなシール
    s.mul(M(inn,rect(.86,1.07,1.06,1.35),.55),(1.22,1.22,1.26))
    for tx,tz in((.875,1.335),(1.055,1.33),(.87,1.075)): s.mul(M(inn,rect(tx-.024,tx+.024,tz-.009,tz+.009,.002),g.ramp(s.fine,.30,.55,.5,1.),.8),(.62,.50,.28))                          # 裏: 黄ばんだテープ
    # 塗りはがれ: ふち、足もと、握り玉のわき。下塗りの白っぽい輪の中に、さび
    some=g.ramp(g.noise(g.vec(M(x,1.5),side,M(z,2.3)),1,2),.47,.60)                                             # ふちの全部には出さず、数か所に寄せる
    near=g.m("MAXIMUM",M(g.m("MAXIMUM",M(g.ramp(ex,.045,.004),some),M(g.ramp(foot,.13,.01),g.m("ADD",M(some,.5),.5))),s.sub(1.,M(inn,.22))),M(s.spot(kx+.02,kz-.13,.07,.12),.75))
    ch=g.m("ADD",g.m("ADD",M(g.noise(g.vec(M(x,1.),side,M(z,.75)),24,5,.5),.8),M(s.big,.30)),M(near,.150))
    chip=g.ramp(ch,.722,.734); core=g.ramp(ch,.734,.748); below=g.noise(g.vec(M(x,40),side,M(z,2.2)),1,3,.1)
    s.mul(M(g.ramp(ch,.66,.725),.45),(.66,.52,.36)); s.mul(M(g.ramp(below,.55,.66),g.ramp(foot,.34,.05),.6),(.62,.42,.25))        # さびのにじみ
    s.mix(M(chip,.8),(.30,.29,.25)); s.mix(M(core,.92),(.075,.036,.021)); s.mix(M(core,g.ramp(s.fine,.52,.64),.7),(.135,.060,.028)); s.rough(chip,.88)
    return s.end()
def plate(m,lo,hi):
    """郵便受けの金物: くもり、角の黒ずみ、上の面のほこり、下のさび"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; M=s.M; e=g.m("MINIMUM",g.m("MINIMUM",s.sub(s.x,lo[0]),s.sub(hi[0],s.x)),g.m("MINIMUM",s.sub(s.z,lo[2]),s.sub(hi[2],s.z)))
    s.mul(g.ramp(s.mid,.34,.66,.15,.8),(.78,.74,.64)); s.mul(M(g.ramp(g.m("ADD",e,M(s.sub(s.mid,.5),.03)),.030,.002),.75),(.42,.37,.28))
    s.mul(M(g.ramp(s.z,lo[2]+.07,lo[2]),g.ramp(s.fine,.44,.58),.8),(.55,.32,.17)); s.y=s.x; q=M(s.spot((lo[0]+hi[0])/2,hi[2]-.03,.11,.05),.6); s.mul(q,(.55,.48,.36)); s.rough(M(g.ramp(s.mid,.34,.62),.7),.68); return s.end()
def improve():
    from mathutils import Matrix
    bpy.context.view_layer.update(); D=bpy.data; A,B=[D.collections.get("玄関ドア・"+k) for k in("閉","開")]
    if not A: return 0
    find=lambda c:next((o for o in c.all_objects if base(o)=="玄関扉" and o.type=="MESH"),None) if c else None
    d0,d1=find(A),find(B)
    if not d0: return 0
    def box(o): q=np.array([o.matrix_world@v.co for v in o.data.vertices]); return q.min(0).tolist(),q.max(0).tolist()
    lo,hi=box(d0); one=lambda n,f:next((box(o) for o in A.all_objects if base(o)==n and o.type=="MESH"),f)
    k=one("取手",([.623,0,.853],[.717,0,.947])); p=one("郵便受け",([.84,0,.628],[1.18,0,.752])); knob=((k[0][0]+k[1][0])/2,(k[0][2]+k[1][2])/2); post=(p[0][0],p[1][0],p[0][2],p[1][2]); new={}; n=[0,0]; names=set()
    jobs=[(A,Matrix())]+([(B,d0.matrix_world@d1.matrix_world.inverted())] if d1 else [])
    for c,T in jobs:
        for o in list(c.all_objects):
            dr=base(o)=="玄関扉"; pl=base(o)=="郵便受け" or "受け箱" in o.name
            if o.type!="MESH" or not(dr or pl): continue
            mark(o,T); q=None
            if pl: v=np.array([T@o.matrix_world@v.co for v in o.data.vertices]); q=(v.min(0).tolist(),v.max(0).tolist())
            for sl in o.material_slots:
                m=sl.material
                if not m or not m.node_tree or "墨" in m.name: continue
                key=(m.name,None if dr else tuple(round(t,2) for t in q[0]+q[1]))
                if key not in new:                                                             # 同じ材質を使うほかの物を汚さないよう、分ける
                    x=m.copy(); x.name=("玄関扉｜" if dr else "郵便受け｜")+m.name; new[key]=x; names.add(m.name); n[not dr]+=door(x,lo,hi,knob,post) if dr else plate(x,*q)
                sl.material=new[key]
    return f"扉 {n[0]}、郵便受け {n[1]}、開いた扉 {1 if d1 else 0}、元の材質 {sorted(names)}、形のちがい {round(float(np.abs(np.array(d0.dimensions)-np.array(d1.dimensions)).max()),3) if d1 else '-'}"
