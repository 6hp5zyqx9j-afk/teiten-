"""割った鏡餅が、おかきになるまで。台所の踏み台の端。居間の鏡餅（1月7日まで、幅22cm）の、その後。
   2日ごとに5段階。金づちで割った大きなかけら → 小さく欠いて新聞紙に広げる → 乾いて縮み、黄ばんでひびが入る → 揚げて鉢に山もり → 底に数個。
   最初の形は、丸い餅を本当に平らな面で切り分けて作る。割れた面はざらつき、外の皮は粉をふく。
   360日ごとの10日間（2027-01-11 から）。360 は白菜の15日と豆苗の30日の倍数なので、何年たっても同じ場所で重ならない。
   見えるのは CAM02。白いかけらと、柄の赤い金づちが沈まないように、新聞紙は暗い黄ばみにする"""
import math,random

RULES=[{"type":"prop","name":"PROP_おかき_1","stages":[f"PROP_おかき_{k}" for k in range(1,6)],"stage_days":2,"cycle":[360,10],"start":"2027-01-11"},{"type":"prop","name":"PROP_おかきの新聞","cycle":[360,10],"start":"2027-01-11"}]
TRY=[("2027-01-11","c2_empty_day",240,""),("2027-01-15","c2_empty_day",240,""),("2027-01-17","c2_empty_lit",410,"")]
TOP=.4502; PAPER=TOP+.0012; CX,CY=.895,-1.560                          # 踏み台の上の面、新聞紙の面、まん中
SKIN=(.66,.62,.52); INNER=(.56,.51,.40); DRY=(.52,.40,.20); GOLD=(.40,.175,.045); BROWN=(.22,.090,.026)

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def grid(n,m): return [(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]

def paper(seed):
    """折り目のついた新聞紙。字は読めない細い筋の段組み"""
    r=random.Random(seed); n,m=176,104; W,D=.436,.262; v=[]; col=[]; ph=[r.uniform(0,6) for _ in range(6)]; ca,sa=math.cos(.02),math.sin(.02); dark=[r.random() for _ in range(400)]
    for i in range(n+1):
        for j in range(m+1):
            u,w=i/n,j/m; x,y=(u-.5)*W,(w-.5)*D; e=min(u,1-u)*W; q=min(w,1-w)*D
            z=.0002+.0011*(1-step(0,.012,abs(x+.004)))+.0016*step(.05,0,e)*(.5+.5*math.sin(9*w+ph[0]))+.0012*step(.04,0,q)*(.5+.5*math.sin(11*u+ph[1]))+.010*step(.07,0,math.hypot(W/2-x,D/2-y))
            c=lerp((.225,.185,.115),(.19,.145,.08),step(.05,0,min(e,q))); band=int(w*5); k=int(u*4); p=(w*5)%1; s=(u*4)%1
            if .05<p<.93 and .05<s<.95:
                t=dark[(band*7+k*13)%400]
                if t<.17: c=lerp(c,(.085,.080,.075),.55+.35*math.sin(40*u+ph[2])*math.sin(33*w+ph[3]))              # 写真
                elif t<.30 and p>.60: c=lerp(c,(.05,.05,.05),.85*(math.sin(i*1.9+band)>-.2))                          # 見出し
                else: c=lerp(c,(.10,.095,.085),.62*(i%2)*(.6+.4*dark[(i*3+j)%400])*(dark[(i*5+band*31)%400]>.06))
            v.append((CX+x*ca-y*sa,CY+x*sa+y*ca,TOP+.0004+z)); col.append((*c,0))
    return v,grid(n,m),col

def hammer(add):
    """使い込んだ金づち。頭は新聞紙に寝て、柄の先が紙につく"""
    import mathutils as M
    a=M.Vector((1.052,-1.655,PAPER+.0145)); b=M.Vector((1.078,-1.447,PAPER+.0115)); d=(b-a).normalized(); s=d.cross(M.Vector((0,0,1))).normalized(); up=s.cross(d)
    def loop(name,o,ax,p,q,prof,colf,seg=24):
        v=[];col=[]
        for h,rx,ry in prof:
            for j in range(seg+1): t=2*math.pi*j/seg; v.append(tuple(o+ax*h+p*(rx*math.cos(t))+q*(ry*math.sin(t)))); col.append((*colf(h,t),0))
        add(name,v,grid(len(prof)-1,seg),col)
    L=(b-a).length
    wood=lambda h,t: lerp(lerp((.23,.115,.045),(.14,.065,.025),.5+.5*math.sin(6*t+3*math.sin(38*h))),(.36,.030,.018),step(.128,.122,h)*step(-.75,-.35,math.sin(3*t+70*h)+.4*math.sin(190*h)+.3))
    loop("おかきの木",a,d,s,up,[(0,.0,.0),(0,.0085,.0100),(.002,.0100,.0115),(.05,.0105,.0120),(.10,.0088,.0100),(.16,.0072,.0088),(L,.0065,.0088),(L+.015,.0062,.0085),(L+.0152,0,0)],wood)
    steel=lambda h,t: lerp((.060,.058,.056),(.13,.050,.020),.55*step(.35,.9,.5+.3*math.sin(5*t+90*h)+.25*math.sin(210*h+2*t)))
    o=b-d*.004+M.Vector((0,0,.0018)); loop("おかきの鉄",o,s,d,up,[(-.043,0,0),(-.043,.0105,.0105),(-.0415,.0130,.0130),(-.032,.0130,.0130),(-.029,.0105,.0105),(.012,.0110,.0110),(.030,.0125,.0100),(.042,.0125,.0040),(.0425,0,0)],steel)

def bowl(add):
    """ふちの青いほうろうの鉢。内がわに、油のしみた紙"""
    prof=[(0,.0012),(.046,.0012),(.050,0),(.053,.0015),(.060,.006),(.078,.022),(.092,.044),(.100,.064),(.1045,.0668),(.1052,.0685),(.1035,.0697),(.0995,.0680),(.090,.045),(.076,.024),(.058,.0085),(.040,.0045),(0,.0042)]; m=96; v=[]; col=[]; chips=((.7,.10),(3.95,.16),(5.2,.07))
    for i,(d,z) in enumerate(prof):
        for j in range(m+1):
            t=2*math.pi*j/m; c=lerp((.50,.475,.40),(.40,.35,.25),.35*(.5+.5*math.sin(3*t+i)))
            if 7<=i<=11: c=(.035,.075,.17)
            if any(abs(t-a)<w for a,w in chips) and 8<=i<=10: c=(.055,.035,.028)
            v.append((CX+d*math.cos(t),CY+d*math.sin(t),PAPER+.0010+z)); col.append((*c,0))
    add("おかきの鉢",v,grid(len(prof)-1,m),col)
    n,m=22,96; v=[]; col=[]
    for i in range(n+1):
        for j in range(m+1):
            t=2*math.pi*j/m; k=i/n; edge=.086+.020*max(abs(math.cos(2*t+.5)),.25)**.8; d=k*edge; z=.0062+.0665*max(0,(d-.040)/.062)**1.35; f=step(.25,1,k); z+=.0034*f*(.5+.5*math.sin(17*t+3*math.sin(2*t))); d-=.0040*f
            c=lerp((.60,.57,.48),(.36,.26,.115),.75*step(1.0,.40,k+.13*math.sin(5*t+1)+.08*math.sin(11*t))); v.append((CX+d*math.cos(t),CY+d*math.sin(t),PAPER+.0010+z)); col.append((*c,0))
    add("おかきの敷き紙",v,grid(n,m),col)

def build():
    import bpy,bmesh,fittings as F
    from mathutils import Vector,Matrix,noise
    def paint(n,rough,metal=0,grain=0,crack=0,wax=0):
        m=F.mat("おかき｜"+n,(.5,.45,.35),rough,metal,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if b.inputs["Base Color"].links: return m
        N=T.nodes.new; K=T.links.new; a=N("ShaderNodeAttribute"); a.attribute_name="色"; out=a.outputs["Color"]
        if grain or crack:
            x=N("ShaderNodeTexCoord").outputs["Object"]; g=N("ShaderNodeTexNoise"); g.inputs["Scale"].default_value=420; g.inputs["Detail"].default_value=3; K(x,g.inputs["Vector"]); h=g.outputs[0]
            if crack:                                                      # 乾いたひび。色の4つ目の値が大きい所だけに出る
                w=N("ShaderNodeTexVoronoi"); w.feature="DISTANCE_TO_EDGE"; w.inputs["Scale"].default_value=crack; wn=N("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value=crack*1.3; wn.inputs["Detail"].default_value=4; K(x,wn.inputs["Vector"]); wa=N("ShaderNodeVectorMath"); wa.operation="MULTIPLY_ADD"; K(wn.outputs["Color"],wa.inputs[0]); wa.inputs[1].default_value=(1.1/crack,)*3; K(x,wa.inputs[2]); K(wa.outputs[0],w.inputs["Vector"]); r=N("ShaderNodeMapRange"); r.inputs[1].default_value,r.inputs[2].default_value,r.inputs[3].default_value,r.inputs[4].default_value=.004,.026,1,0; K(w.outputs[0],r.inputs[0]); q=N("ShaderNodeMath"); q.operation="MULTIPLY"; K(r.outputs[0],q.inputs[0]); K(a.outputs["Alpha"],q.inputs[1])
                y=N("ShaderNodeMix"); y.data_type="RGBA"; K(q.outputs[0],y.inputs[0]); K(out,y.inputs[6]); y.inputs[7].default_value=(.17,.105,.045,1); out=y.outputs[2]
            if grain: z=N("ShaderNodeBump"); z.inputs["Strength"].default_value=grain; z.inputs["Distance"].default_value=.0010; K(h,z.inputs["Height"]); K(z.outputs[0],b.inputs["Normal"])
        K(out,b.inputs["Base Color"])
        if wax: b.inputs["Subsurface Weight"].default_value=wax; b.inputs["Subsurface Radius"].default_value=(.006,.004,.002); b.inputs["Subsurface Scale"].default_value=1
        return m
    M={"おかきの紙":(.92,),"おかきの木":(.6,),"おかきの鉄":(.38,.75),"おかきの鉢":(.16,),"おかきの敷き紙":(.7,),"おかきの餅":(.80,0,.55,26,.12),"おかきの欠き餅":(.72,0,.45,70,.10),"おかきの揚げ餅":(.72,0,.9)}
    def adder(c):
        def add(n,v,f,col,smooth=True):
            me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); at=me.color_attributes.new("色","FLOAT_COLOR","POINT")
            for i,q in enumerate(col): at.data[i].color=q
            F.put(n,me,paint(n[3:],*M[n]),c,smooth)
        return add
    def facets(bm,colf,B):
        """面ごとに点を分けて、角を立てたまま色を塗る"""
        v,f,col=B
        for p in bm.faces:
            a=len(v); q=[x.co.copy() for x in p.verts]; v+=[tuple(x) for x in q]; col+=[colf(x,p) for x in q]; f.append(tuple(range(a,a+len(q))))
    def settle(bm,z):
        k=min(x.co.z for x in bm.verts); bmesh.ops.translate(bm,verts=bm.verts,vec=(0,0,z-k))

    def broken(B,seed=5):
        """丸い餅を、中心の近くを通る面で割って、少し離す。割れた面は細かく波うつ"""
        r=random.Random(seed); R,H=.098,.080; cuts=[]
        for a in(.35,1.62,2.75,4.05,5.15): cuts.append(a+r.uniform(-.08,.08))
        for k,a in enumerate(cuts):
            b=cuts[(k+1)%5]+(6.2832 if k==4 else 0); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=56,v_segments=30,radius=1)
            for x in bm.verts:
                p=x.co; z=p.z; d=math.hypot(p.x,p.y); s=(1-abs(z)**2.5)**.42 if abs(z)<1 else 0; t=math.atan2(p.y,p.x); q=R*s*(1+.02*math.sin(2*t+1)); x.co=(q*math.cos(t),q*math.sin(t),H*.5*(z+1)*(1-.10*(z>0)*(d<.4)))
            bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0002)
            c0=Vector((.010,-.006,0)); tilt=r.uniform(-.18,.18),r.uniform(-.18,.18)
            for ang,sg,tl in((a,1,tilts[k]),(b,-1,tilts[(k+1)%5])):
                nrm=Vector((math.sin(ang)*sg,-math.cos(ang)*sg,tl*sg)).normalized()
                g=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=c0+Vector((0,0,H/2)),plane_no=nrm,clear_outer=True); E=[e for e in g["geom_cut"] if isinstance(e,bmesh.types.BMEdge)]
                if E: bmesh.ops.holes_fill(bm,edges=E)
            old=set(bm.faces); big=[p for p in bm.faces if p.calc_area()>.0009]; bmesh.ops.triangulate(bm,faces=big); cutf=[p for p in bm.faces if p.calc_area()>.00008 or p not in old]
            for _ in range(5):
                E=list({e for e in bm.edges if e.calc_length()>.0056})
                if not E: break
                bmesh.ops.subdivide_edges(bm,edges=E,cuts=1); bmesh.ops.triangulate(bm,faces=[p for p in bm.faces if len(p.verts)>3])
            def skin(p):                                                   # 皮までの近さ。割れた面の中ほどは 0
                d=math.hypot(p.x,p.y); z=2*p.z/H-1; s=(1-min(1,abs(z))**2.5)**.42; return 1-step(.0015,.0050,min(R*s-d if s>0 else 0,p.z,H*.97-p.z))
            bm.normal_update(); info={}
            for x in bm.verts: info[x]=skin(x.co)
            for x in bm.verts:
                k_=1-info[x]; n=noise.noise(x.co*85+Vector((k*3,0,0)))*.0042+noise.noise(x.co*260)*.0016; x.co+=x.normal*n*(.18+.82*k_)
            mid=(a+b)/2; w=info; V=[(x,w[x]) for x in bm.verts]; gap=.015+.009*r.random(); topple=k==1
            C=[]
            for x,s in V: q=x.co; c=lerp(INNER,SKIN,s); c=lerp(c,(.70,.67,.59),.45*s*step(-.1,.4,noise.noise(q*60))); c=lerp(c,DRY,.22*(1-s)*step(0,.5,noise.noise(q*45))); C.append((*c,.85*s*step(-.05,.35,noise.noise(q*26+Vector((9,k,0))))))
            if topple: bmesh.ops.rotate(bm,verts=bm.verts,cent=c0,matrix=Matrix.Rotation(1.02,3,Vector((math.sin(mid),-math.cos(mid),0))))
            bmesh.ops.rotate(bm,verts=bm.verts,cent=(math.cos(mid)*.05,math.sin(mid)*.05,0),matrix=Matrix.Rotation(r.uniform(-.13,.13),3,"Z"))
            bmesh.ops.translate(bm,verts=bm.verts,vec=(CX-.080+math.cos(mid)*gap,CY+math.sin(mid)*gap*.8,0)); settle(bm,PAPER); v,f,col=B; o=len(v); bm.verts.index_update(); v+=[tuple(x.co) for x in bm.verts]; col+=C; f+=[tuple(o+x.index for x in p.verts) for p in bm.faces]; bm.free()
    tilts=[.12,-.20,.16,-.10,.22]

    def nugget(r,s,flat=.7,cut=9):
        """欠いた餅の、角ばった小さなかけら"""
        bm=bmesh.new()
        for i in range(8+cut//4):
            d=Vector([(1 if i>>b&1 else -1)*r.uniform(.48,1) for b in range(3)]) if i<8 else Vector([r.uniform(-1,1) for _ in range(3)]); bm.verts.new((d.x*s*.56,d.y*s*.46,d.z*s*.46*flat))
        g=bmesh.ops.convex_hull(bm,input=bm.verts[:]); bmesh.ops.delete(bm,geom=[x for x in g["geom_interior"] if isinstance(x,bmesh.types.BMVert)],context="VERTS"); bmesh.ops.dissolve_limit(bm,angle_limit=.30,verts=bm.verts,edges=bm.edges); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=s*.045,segments=2,affect="EDGES",clamp_overlap=True); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); return bm
    def emit(bm,colf,B): v,f,col=B; o=len(v); bm.verts.index_update(); col+=[colf(x) for x in bm.verts]; v+=[tuple(x.co) for x in bm.verts]; f+=[tuple(o+x.index for x in p.verts) for p in bm.faces]; bm.free()

    def spread(B,dry,seed=21):
        """新聞紙に、重ならないように広げる。乾くと縮んで、黄ばんで、少し反る"""
        r=random.Random(seed); P=[]
        for _ in range(9000):
            s=r.uniform(.036,.054); x,y=r.uniform(-.192,.196),r.uniform(-.106,.106)
            if len(P)<34 and all(math.hypot(x-a,y-b)>(s+q)*.56 for a,b,q in P): P.append((x,y,s))
        for i,(x,y,s) in enumerate(P):
            q=random.Random(seed*100+i); bm=nugget(q,s*(1-.13*dry),q.uniform(.48,.80)); t=q.uniform(0,6.28); side=q.random(); tone=q.random()
            C={k:k.co.copy() for k in bm.verts}
            bmesh.ops.rotate(bm,verts=bm.verts,cent=(0,0,0),matrix=Matrix.Rotation(t+.25*dry*q.uniform(-1,1),3,"Z")); bmesh.ops.translate(bm,verts=bm.verts,vec=(CX+x,CY+y,0)); settle(bm,PAPER+.0003)
            def c(k):
                p=C[k]; e=max(0,p.x/s*(1 if side>.5 else -1)); a=lerp(INNER,SKIN,step(.05,.35,e)); a=lerp(a,DRY,dry*(.22+.45*tone)+.05*tone); a=lerp(a,(.30,.17,.06),dry*.55*step(.40,.62,p.length/s)); return (*a,(.25+.75*dry)*step(-.2,.3,noise.noise(p*70+Vector((i,0,0))))*(dry>.5 or tone>.7))
            emit(bm,c,B)
        for _ in range(130): crumb(B,r,CX+r.uniform(-.20,.20),CY+r.uniform(-.115,.115),lerp(SKIN,DRY,.6*dry))
    def crumb(B,r,x,y,c,z=None):
        v,f,col=B; a=len(v); s=r.uniform(.0007,.0022); z=PAPER+.0002 if z is None else z; v+=[(x+s*r.uniform(-1,1),y+s*r.uniform(-1,1),z) for _ in range(3)]+[(x,y,z+s*1.1)]; col+=[(*c,0)]*4; f+=[(a,a+1,a+3),(a+1,a+2,a+3),(a+2,a,a+3)]

    def fried(B,N,seed=33):
        """揚げてふくらんだおかき。鉢の中に、下から積む"""
        r=random.Random(seed); H={}; h=.004
        floor=lambda d:.0085+.0665*max(0,(d-.040)/.062)**1.35
        for i in range(N):
            s=r.uniform(.027,.041); best=None
            for _ in range(26):                                             # いちばん低く落ち着く所を選ぶ
                a,d=r.uniform(0,6.28),.076*math.sqrt(r.random()); x,y=d*math.cos(a),d*math.sin(a); R=s*.42; z=max(max(floor(math.hypot(x+R*math.cos(t),y+R*math.sin(t)))-.002 for t in(0,1.05,2.1,3.14,4.2,5.24)),max((H.get((int((x+R*u)//h),int((y+R*w)//h)),0) for u in(-.8,-.4,0,.4,.8) for w in(-.8,-.4,0,.4,.8)),default=0)-.0035)
                if best is None or z+.10*d<best[0]: best=(z+.10*d,x,y,z)
            _,x,y,z=best; q=random.Random(seed*100+i); bm=nugget(q,s,q.uniform(.6,.9),7); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.007],cuts=2,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.normal_update(); off=Vector((i*2.7,seed,0)); C={}; tone=q.random()
            for k in bm.verts: n=noise.noise(k.co*95+off); C[k]=(n,k.co.length/s,k.co.copy()); 
            for k in bm.verts: k.co+=k.normal*(.0032*C[k][0]+.0012*noise.noise(k.co*300+off))+k.co*.05
            bmesh.ops.rotate(bm,verts=bm.verts,cent=(0,0,0),matrix=Matrix.Rotation(q.uniform(0,6.28),3,"Z")@Matrix.Rotation(q.uniform(-.55,.55),3,"X")@Matrix.Rotation(q.uniform(-.4,.4),3,"Y")); bmesh.ops.translate(bm,verts=bm.verts,vec=(CX+x,CY+y,0)); settle(bm,PAPER+.0010+z)
            for k in bm.verts:
                g=(int((k.co.x-CX)//h),int((k.co.y-CY)//h)); H[g]=max(H.get(g,0),k.co.z-PAPER-.0010)
            def c(k): n,e,p=C[k]; a=lerp((.52,.31,.115),GOLD,.25+.6*tone+.5*n); a=lerp(a,BROWN,.75*step(.44,.66,e+.12*n)); a=lerp(a,(.74,.68,.55),.5*(noise.noise(p*900+off)>.40)); return (*a,0)
            emit(bm,c,B)
        for _ in range(26 if N>20 else 60): a,d=r.uniform(0,6.28),.045*math.sqrt(r.random()); crumb(B,r,CX+d*math.cos(a),CY+d*math.sin(a),lerp(GOLD,BROWN,r.random()*.6),PAPER+.0082+(.0 if d<.04 else .002))
        for _ in range(14): crumb(B,r,CX+r.choice((-1,1))*r.uniform(.12,.19),CY+r.uniform(-.10,.10),GOLD)

    adder(F.coll("PROP_おかきの新聞"))("おかきの紙",*paper(3))
    for k in range(1,6):
        add=adder(F.coll(f"PROP_おかき_{k}")); B=([],[],[])
        if k==1:
            hammer(add); broken(B); r=random.Random(9)
            for i in range(9):
                q=random.Random(700+i); bm=nugget(q,q.uniform(.012,.026)); a=q.uniform(-1.3,1.3); d=q.uniform(.128,.165); bmesh.ops.translate(bm,verts=bm.verts,vec=(CX-.080+d*math.cos(a),CY+max(-.11,min(.11,d*math.sin(a)*.8)),0)); settle(bm,PAPER+.0003); emit(bm,lambda p:(*INNER,0),B)
            for _ in range(170): a,d=r.uniform(0,6.28),r.uniform(.03,.17); crumb(B,r,CX-.070+d*math.cos(a)*(1 if math.cos(a)>0 else .7),CY+.7*d*math.sin(a),SKIN)
            add("おかきの餅",*B,False)
        elif k<4: spread(B,k-2); add("おかきの欠き餅",*B,False)
        else: bowl(add); fried(B,38 if k==4 else 6); add("おかきの揚げ餅",*B,True)
