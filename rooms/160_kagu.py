"""木の家具に、使った年月を足す。台所の板組みの台と踏み板、こたつの天板、靴箱の天板、テレビ台と本棚の横板（台所の2つを強く、居間と玄関は控えめに）。角の塗りがすれて出た白木、1枚ごとの色のちがい、板の合わせ目の黒ずみ、細い傷、湯のみと鍋の輪じみ、足で踏む所の塗りはがれ、脚の足もとの水じみ。形と名前は変えず、材質に掛ける。同じ材質を使うほかの物を汚さないよう、ここだけの写しにする"""
import bpy,os,runpy
V=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"120_beranda.py")); W,box=V["W"],V["box"]      # 汚れを重ねる道具は、ベランダの改良と同じ物を使う
BARE,PALE=(.270,.150,.078),(.400,.262,.150)                       # すれて出た木。角ほど白い
def wood(m,a,b,kind,rings=(),seed=0.):
    """a,b は箱の下と上の角。kind は 台、踏板、天板、棚、脚。rings は輪じみの (x, y, 半径, 濃さ)"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; M=s.M; sub,add=s.sub,s.add; w=[b[i]-a[i] for i in range(3)]; long_y=w[1]>=w[0]; u,v=(s.y,s.x) if long_y else (s.x,s.y); lo,hi=(a[1],b[1]) if long_y else (a[0],b[0])
    wob=sub(s.mid,.5); far=sub(s.big,.5)
    if kind=="脚":
        foot=sub(s.z,a[2]); s.mul(g.ramp(add(foot,M(wob,.10)),.13,.01,.0,.85),(.50,.44,.38))                                   # 床をふいた水を吸った足もと
        e=add(g.m("MINIMUM",sub(s.x,a[0]),sub(b[0],s.x)),g.m("MINIMUM",sub(s.y,a[1]),sub(b[1],s.y)))                                 # 縦の角からの近さ
        q=add(M(s.mid,.55),M(s.fine,.45)); s.mix(M(g.ramp(e,.009,.001),g.ramp(q,.46,.56),g.ramp(foot,.36,.10,.35,1.),.85),BARE); return s.end()
    grain=g.noise(g.vec(M(v,85),M(u,2.6),seed),1,4,.35); broad=g.noise(g.vec(M(v,17),M(u,.9),seed+3.),1,3,.6)
    ex=g.m("MINIMUM",sub(s.x,a[0]),sub(b[0],s.x)); ey=g.m("MINIMUM",sub(s.y,a[1]),sub(b[1],s.y)); edge=g.m("MINIMUM",ex,ey); end=g.m("MINIMUM",sub(u,lo),sub(hi,u))
    if kind in("台","踏板"):
        t=(seed*.618)%1.; c=.86+.42*t; s.mul(1.,(c*1.04,c,c*(1.02-.14*t)))                                                       # 1枚ごとの色のちがい
        s.mul(g.ramp(grain,.44,.62,.0,.55),(.58,.52,.47)); s.mul(g.ramp(broad,.40,.66,.0,.8),(1.38,1.32,1.22))                       # 木目
    # 塗りが薄くなった所。広いむらで集め、木目にそってすれる
    if kind=="踏板": mid=M(g.ramp(g.m("ABSOLUTE",add(sub(u,(lo+hi)/2),M(far,.30))),.36,.14),g.ramp(add(edge,M(wob,.04)),.0,.05,.55,1.)); wear=mid; k=.80
    elif kind=="台": wear=g.ramp(add(s.big,M(wob,.35)),.50,.68); k=.55
    elif kind=="天板": wear=g.ramp(add(s.big,M(wob,.35)),.53,.70); k=.18
    else: wear=g.ramp(s.big,.52,.72); k=.18
    s.mix(M(s.up,wear,g.ramp(add(M(grain,.55),M(s.mid,.45)),.40,.60),k),BARE); s.rough(M(s.up,wear,k),.72)
    # 角。塗りがすれて白木が出る。途切れ途切れに
    q=add(add(M(s.mid,.40),M(s.fine,.22)),M(s.big,.38)); near=g.ramp(edge,.012 if kind!="棚" else .006,.0); q=add(q,M(near,.16))
    s.mix(M(near,g.ramp(q,.575,.64),.80),BARE); s.mix(M(near,g.ramp(q,.65,.72),.75),PALE); s.rough(M(near,g.ramp(q,.56,.63)),.8)
    if kind in("台","踏板"): s.mul(M(s.up,g.ramp(add(end,M(wob,.05)),.055,.0),.55),(.55,.48,.40))                                    # 木口から吸った汚れ
    if kind=="台": s.mul(M(g.ramp(ex,.0045,.0012),.8),(.28,.22,.17))                                                             # 板の合わせ目に詰まった黒ずみ
    # 細い傷。向きの少しちがう2組
    n={"台":.42,"踏板":.42,"天板":.20,"棚":.10}[kind]
    for i,(p,r,cut) in enumerate(((.21,210,.735),(-.38,190,.745),(1.4,200,.755))):
        x=add(M(v,1.),M(u,p)); y=sub(u,M(v,p)); l=g.noise(g.vec(M(x,r),M(y,2.4),seed+7.*i),1,0); s.mix(M(s.up,g.ramp(l,cut,cut+.03),g.ramp(s.big,.42,.58),n),PALE)
    # 輪じみ。欠けのある細い輪と、中のうすい曇り
    for i,(x,y,r,k) in enumerate(rings):
        dx,dy=sub(s.x,x),sub(s.y,y); d=add(g.m("SQRT",add(M(dx,dx),M(dy,dy))),M(wob,.006)); gap=g.ramp(g.noise(s.P,23,2,.3),.36,.56,.15,1.); line=g.ramp(g.m("ABSOLUTE",sub(d,r)),.0042,.0010)
        if k>0: s.mul(M(s.up,line,gap,k),(.34,.27,.22)); s.mul(M(s.up,g.ramp(d,r,r*.6),k*.35),(.72,.66,.60))
        else: s.mix(M(s.up,line,gap,-k),(.46,.36,.28)); s.mix(M(s.up,g.ramp(d,r,r*.7),-k*.22),(.46,.36,.28))                          # 熱い湯のみの、白い輪
    if kind=="台": s.mul(M(s.up,g.ramp(add(s.big,M(wob,.6)),.42,.26),.55),(.62,.55,.46))                                           # 油と水のくすみ
    return s.end()
def improve():
    bpy.context.view_layer.update(); n={}; H=("FURNITURE","踏み台","SEASON_WINTER"); L=[]
    for o in bpy.data.objects:
        if o.type!="MESH" or not o.material_slots or not any(c.name in H for c in o.users_collection): continue
        home={c.name for c in o.users_collection}; t=o.name.split(".")[0]; a,b=box(o)
        if "踏み台" in home: kind={"足場板":"台","踏板":"踏板","脚":"脚","貫":"脚"}.get(t) or ("脚" if b[2]-a[2]>.03 else None)
        else: kind={"冬・縁付き天板":"天板","こたつ・天板芯":"天板","下駄箱天板":"天板","たわみ棚":"棚"}.get(t)
        if kind: L.append((o,a,b,kind,t))
    B=[(a,b) for o,a,b,k,t in L if k=="台"]; spots=[]
    if B:      # 台の輪じみ。鍋を1つ、湯のみを3つ。食べ物や鉢を置く手前の端は、よける
        x0,x1,y0,y1=min(a[0] for a,b in B),max(b[0] for a,b in B),min(a[1] for a,b in B),max(b[1] for a,b in B); w,d=x1-x0,y1-y0; spots=[(x0+w*.36,y0+d*.70,.088,.75),(x0+w*.74,y0+d*.47,.036,.80),(x0+w*.83,y0+d*.52,.036,.55),(x0+w*.24,y0+d*.42,.040,-.32)]
    for i,(o,a,b,kind,t) in enumerate(sorted(L,key=lambda q:(q[4],q[1][0],q[1][1],q[1][2]))):
        rings=spots if kind=="台" else ()
        if kind=="天板" and "下駄箱" not in t: c,d=a,[b[j]-a[j] for j in range(3)]; rings=[(c[0]+d[0]*.30,c[1]+d[1]*.72,.034,.55),(c[0]+d[0]*.36,c[1]+d[1]*.66,.034,.40),(c[0]+d[0]*.80,c[1]+d[1]*.40,.038,-.22)]
        for sl in o.material_slots:
            m=sl.material
            if not m or not m.node_tree or m.name.startswith("家具｜") or not("木" in m.name): continue
            c=m.copy(); c.name="家具｜"+m.name
            if wood(c,a,b,kind,rings,float(i%7)+1.): sl.link="OBJECT"; sl.material=c; n[kind]=n.get(kind,0)+1
            else: bpy.data.materials.remove(c)
    return f"{n}"
