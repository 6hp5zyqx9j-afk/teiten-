"""居間の柱、長押、鴨居に、木の年輪と住んだ年月を足す。丸太から挽いた年輪の線、日に焼けた飴色、手の高さの黒光り、角のすれ、足もとの掃除機の跡、画びょうの穴、細い乾き割れ、長押の上のほこり。形と名前は変えず、材質だけを物ごとに分ける"""
import bpy,os,runpy
V=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"120_beranda.py")); W,box=V["W"],V["box"]      # 汚れを重ねる道具は、ベランダの改良と同じ物を使う
BARE,PALE,DARK=(.300,.178,.095),(.430,.295,.175),(.030,.016,.010)      # すれて出た木、角の白木、手あか
def wood(m,a,b,seed,pins):
    s=W(m)
    if not s.ok: return 0
    g=s.g; M=s.M; sub,add=s.sub,s.add; w=[b[i]-a[i] for i in range(3)]; ax=w.index(max(w)); post=ax==2; P=(s.x,s.y,s.z); i,j=[k for k in range(3) if k!=ax]; u=P[ax]
    c=lambda k: (a[k]+b[k])/2
    wob=sub(s.mid,.5); far=sub(s.big,.5)
    # 年輪。芯からの遠さで決まるので、面のまん中は山形の板目、はしは細い柾目になる
    slow=g.noise(g.vec(M(u,.8),seed*3.1,0),1,2); slow2=g.noise(g.vec(M(u,.8),seed*3.1,9.),1,2); off=(seed*.618)%1.-.5
    p=add(sub(P[i],c(i)+off*.05),M(sub(slow,.5),.060)); q=add(sub(P[j],c(j)-off*.04),M(sub(slow2,.5),.060)); d=add(g.m("SQRT",add(M(p,p),M(q,q))),M(sub(g.noise(g.vec(M(P[i],9),M(P[j],9),M(u,2.2)) if post else s.P,1,3),.5),.012))
    ring=g.noise(g.vec(M(d,230),seed,0),1,1); band=g.noise(g.vec(M(d,60),seed+4.,0),1,1)
    fib=g.noise(g.vec(*[M(P[k],3.2 if k==ax else 190) for k in range(3)]),1,3)
    s.mul(1.,(1.24,1.17,1.10) if seed%2 else (1.36,1.24,1.12))                                                    # 1本ごとの色のちがい
    s.mul(g.ramp(ring,.42,.64,.0,.85),(.50,.43,.37)); s.mul(g.ramp(band,.40,.62,.0,.7),(1.45,1.38,1.28)); s.mul(g.ramp(fib,.45,.66,.0,.5),(.62,.56,.50))
    s.mul(g.ramp(s.big,.35,.66,.0,.6),(.76,.70,.64))
    s.mul(g.ramp(add(s.y,M(far,.9)),1.7,2.7,.0,.75),(1.34,1.27,1.16))                                              # 窓ぎわの日焼け
    e=g.m("MAXIMUM",g.m("MINIMUM",sub(P[i],a[i]),sub(b[i],P[i])),g.m("MINIMUM",sub(P[j],a[j]),sub(b[j],P[j])))   # 角からの遠さ
    n=add(add(M(s.mid,.45),M(s.fine,.25)),M(s.big,.30))
    if post:
        z=add(s.z,M(wob,.25)); hand=M(g.ramp(z,.18,.42),g.ramp(z,1.02,.62)); grip=M(hand,g.ramp(s.mid,.30,.58,.35,1.))
        s.mix(M(grip,.50),DARK); s.rough(M(grip,.8),.30)                                                         # 80cmの住人がさわる高さは、黒く光る
        near=M(g.ramp(e,.0075,.0010),g.ramp(s.z,1.45,.75,.30,1.)); k=add(n,M(near,.12))
        s.mix(M(near,g.ramp(k,.55,.63),.80),BARE); s.mix(M(near,g.ramp(k,.63,.70),.70),PALE)                        # 角のすれ
        low=g.ramp(add(s.z,M(wob,.06)),.115,.02); s.mix(M(low,g.ramp(g.noise(g.vec(M(s.x,22),M(s.y,22),M(s.z,130)),1,2),.52,.62),.60),PALE); s.mul(M(g.ramp(s.z,.030,.0),.8),(.35,.30,.26))   # 掃除機の当たった横の傷
        t=add(sub(P[i],P[j]),M(sub(slow,.5),.050)); cr=M(g.ramp(g.m("ABSOLUTE",sub(t,c(i)-c(j)+off*.03)),.0016,.0006),g.ramp(s.z,.75,.95),g.ramp(s.z,2.1,1.7)); s.mix(M(cr,.9),(.010,.006,.004))   # 乾き割れ
        for x,y,h in pins:
            r=g.m("SQRT",add(add(M(sub(s.x,x),sub(s.x,x)),M(sub(s.y,y),sub(s.y,y))),M(sub(s.z,h),sub(s.z,h)))); s.mix(g.ramp(r,.0036,.0026,.0,.55),BARE); s.mix(g.ramp(r,.0024,.0014),(.006,.004,.003))   # 画びょうの穴
    else:
        s.mix(M(s.up,g.ramp(s.mid,.25,.60,.15,.50)),(.170,.140,.108)); s.rough(s.up,.95)                            # 上の面のほこり
        s.mix(M(g.ramp(e,.0060,.0010),g.ramp(n,.52,.60),.55),BARE)
        s.mul(M(s.wall,g.ramp(sub(b[2],s.z),.020,.002),.6),(.45,.39,.33))                                          # 上から落ちたほこりのすじ
    return s.end()
def improve():
    bpy.context.view_layer.update(); n={}; L=[]
    for o in bpy.data.objects:
        t=o.name.split(".")[0]
        if o.type!="MESH" or t not in("柱","長押","鴨居") or not o.material_slots or not any(c.name=="EMPTY_ROOM" for c in o.users_collection): continue
        a,b=box(o)
        if a[0]<-.1 or b[0]>3.7 or a[1]<-.1 or b[1]>2.8: continue                                                 # 居間の物だけ。外廊下の柱は鉄
        L.append((o,a,b,t))
    for i,(o,a,b,t) in enumerate(sorted(L,key=lambda q:q[0].name)):
        x=b[0] if (a[0]+b[0])/2<1.8 else a[0]; y=(a[1]+b[1])/2; pins=[(x,y-.012,1.13),(x,y+.018,1.15),(x,y+.004,1.31)] if t=="柱" and i%2 else [(x,y+.02,1.22)]
        done={}
        for sl in o.material_slots:
            m=sl.material
            if not m or not m.node_tree or m.name.startswith("柱｜"): continue
            c=m.copy(); c.name="柱｜"+m.name
            if wood(c,a,b,float(i)+1.,pins): sl.link="OBJECT"; sl.material=c; n[t]=n.get(t,0)+1
            else: bpy.data.materials.remove(c)
    return f"{n}"
