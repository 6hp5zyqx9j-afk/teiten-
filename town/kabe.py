"""家の外壁の張り物。昭和の終わりから、塗り壁に代わって家をおおうようになった板（窯業サイディング）と、平成の半ばからの金属の縦の板。
   れんが調、石積み調、横の筋、縦の波。1枚は高さ45.5cm、横303cmで、縦のつなぎ目にはゴムの帯が入る。塗り壁（壁_○○）は、つなぎ目が無く、細かい粒と細いひび"""
import math
from hei import N,yoko
C={"外壁_白横":(.61,.60,.57),"外壁_灰横":(.30,.30,.30),"外壁_緑灰横":(.36,.40,.35),"外壁_クリームれんが":(.52,.44,.32),"外壁_茶れんが":(.27,.155,.105),"外壁_桃れんが":(.47,.31,.24),"外壁_ベージュ石":(.46,.40,.31),"外壁_灰石":(.33,.32,.30),
"外壁_紺縦":(.045,.06,.088),"外壁_黒縦":(.032,.032,.034),"外壁_銀縦":(.40,.41,.42)}
def erabu(y,q):
    """建った年ごとの張り物。None は塗り壁のまま"""
    if y<1986: return None
    if y<2003: return q.choice((None,None,None,"外壁_クリームれんが","外壁_クリームれんが","外壁_ベージュ石","外壁_桃れんが","外壁_白横","外壁_茶れんが") if y>=1993 else (None,None,None,None,"外壁_白横","外壁_クリームれんが","外壁_ベージュ石"))
    return q.choice((None,"外壁_白横","外壁_白横","外壁_白横","外壁_灰横","外壁_緑灰横","外壁_ベージュ石","外壁_灰石","外壁_クリームれんが","外壁_紺縦","外壁_黒縦","外壁_銀縦"))
def shita(y,q,wl):
    """1階だけの張り分け"""
    return q.choice([m for m in (("外壁_茶れんが","外壁_桃れんが","外壁_ベージュ石","外壁_灰石") if y<2008 else ("外壁_灰横","外壁_黒縦","外壁_紺縦","外壁_灰石","外壁_茶れんが")) if m!=wl])
def hari(t,b,name,g,up,mul):
    n=N(t); u=yoko(t,g); f=lambda v:n.m("FLOOR",v); add=lambda a,b:n.m("ADD",a,b); H=.455
    if name.endswith("縦"):                                                 # 金属。はぜの山が26cmごと。つやがある
        W=.26; d=n.m("PINGPONG",u,W/2); mul(n.r(d,.004,.012,.55,1)); h=n.r(d,.004,.014,1,0); k=.018; b.inputs["Roughness"].default_value=.42
    else:
        if name.endswith("横"):
            d=n.m("PINGPONG",up,.0758); mul(n.r(d,.002,.005,.78,1)); h=n.r(d,.001,.006,0,1); k=.004; mul(n.r(n.rnd(f(n.m("DIVIDE",up,.1517)),f(n.m("DIVIDE",u,3.03))),0,1,.965,1.02))
        else:
            a,c,J=(.0758,.227,.0045) if "れんが" in name or name=="煉瓦壁" else (.1517,.303,.006); i=f(n.m("DIVIDE",up,a)); s=n.m("MULTIPLY",n.m("MODULO",i,2),c/2) if "れんが" in name or name=="煉瓦壁" else n.m("MULTIPLY",n.rnd(i,n.m("MULTIPLY",i,0)),c); v=add(u,s); e=n.m("MINIMUM",n.m("PINGPONG",v,c/2),n.m("PINGPONG",up,a/2))
            mul(n.r(n.rnd(f(n.m("DIVIDE",v,c)),i),0,1,.80,1.13) if "れんが" in name or name=="煉瓦壁" else n.r(n.rnd(f(n.m("DIVIDE",v,c)),i),0,1,.86,1.10)); mul(n.r(e,J*.6,J*1.3,.74,1)); h=n.r(e,J*.5,J*1.6,0,1); k=.006
        if name=="煉瓦壁": mul(n.r(n.rnd(i,f(n.m("DIVIDE",v,c))),.0,.12,.62,1)); H=99.                      # 焼きの強い、黒いれんが
        else: j=n.m("PINGPONG",u,1.515); mul(n.r(j,.0045,.0065,.80,1))              # 縦のつなぎ目のゴム。張ってから10年ほどで黒ずむ
        w=n.m("PINGPONG",up,H/2); mul(n.r(w,.0010,.0022,.80,1))
    q=t.nodes.new("ShaderNodeBump"); q.inputs["Strength"].default_value=1; q.inputs["Distance"].default_value=k; t.links.new(h,q.inputs["Height"]); t.links.new(q.outputs[0],b.inputs["Normal"])
def nuri(t,b,g,mul):
    """塗り壁。吹き付けの粒と、窓の角などから走る細いひび"""
    from hosou import Net
    M=Net(t); d=M.cell(.42,"DISTANCE_TO_EDGE",M.bend(3.1,.16)).outputs[0]; c=M.m("MULTIPLY",M.ramp(d,.0003,.0012,1,0),M.ramp(M.noise(.33,3).outputs[0],.56,.66)); mul(M.ramp(c,0,1,1,.68))
    h=M.noise(170,3,.7).outputs[0]; q=t.nodes.new("ShaderNodeBump"); q.inputs["Strength"].default_value=.55; q.inputs["Distance"].default_value=.003; t.links.new(h,q.inputs["Height"]); t.links.new(q.outputs[0],b.inputs["Normal"])
