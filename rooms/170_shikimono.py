"""床の布を、使い込んだ形と色にする。台所の足拭きは、厚紙のようにまっすぐだったのを、ふちが波うち、しわが寄って、角が少しめくれた厚手の織物に。居間の座布団は、四角い板だったのを、角がつんと出て、まん中を糸でとじた、へたりぎみの綿入れに。名前、置き場所と向き、上の面の高さ（足とおしりが乗る所）はそのまま。色と汚れは材質の写しに掛ける"""
import bpy,os,runpy,math
import numpy as np
from mathutils import Vector,Matrix
V=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"120_beranda.py")); W,box=V["W"],V["box"]      # 汚れを重ねる道具は、ベランダの改良と同じ物を使う
KATA="201｜使い込んだ布"; FIT=[]
# ---- 形の計算
def step(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def wave(x,y,seed,k):
    """なめらかな、でたらめの波。だいたい -1〜1"""
    r=np.random.RandomState(seed); s=0
    for _ in range(7): a=r.uniform(0,2*math.pi); f=k*r.uniform(.6,1.6); s=s+np.sin((x*math.cos(a)+y*math.sin(a))*f+r.uniform(0,6.28))
    return s/3.2
def mat(u,v,w,d):
    """足拭き。u,v は布の上の位置（0〜1）、w,d は幅と奥行。中心からの (x, y) と、床からの高さを返す"""
    x,y=(u-.5)*w,(v-.5)*d
    ex,ey=np.minimum(u,1-u)*w,np.minimum(v,1-v)*d; e=np.minimum(ex,ey)
    X=x+.0045*wave(y,0*y,3,16)*step(np.abs(x),.05,w/2)+.006*(v-.5); Y=y+.0050*wave(x,0*x,5,18)*step(np.abs(y),.05,d/2)-.010*(u-.5)      # ふちの波と、洗いちぢみのゆがみ
    z=.0155+.0016*wave(x,y,8,24)
    def ruck(ax,ay,bx,by,h,r):
        """a から b へ走る、寄りじわ。はしへ向かって消える"""
        L=math.hypot(bx-ax,by-ay); s=((x-ax)*(bx-ax)+(y-ay)*(by-ay))/L; t=((x-ax)*(by-ay)-(y-ay)*(bx-ax))/L+.010*np.sin(s*17+ax*40); return h*np.exp(-(t/r)**2)*step(s,-.02,.10)*(1-step(s,L-.12,L+.02))
    z=z+ruck(-w*.52,d*.20,w*.16,d*.33,.0125,.013)+ruck(w*.52,-d*.10,-w*.10,-d*.24,.0100,.012)+ruck(-w*.52,-d*.20,-w*.02,-d*.12,.0065,.011)
    z=z*(.34+.66*step(e,0,.012))+.0030*np.exp(-((e-.011)/.004)**2)                                              # ふちは薄く、三つ折りの縫い代だけ少し厚い
    c=(w/2-x)+(y+d/2); z=z+.026*(1-step(c,0,.115))**1.4; X=X-.010*(1-step(c,0,.09)); Y=Y+.010*(1-step(c,0,.09))       # 玄関の側の角が、めくれている
    return X,Y,np.maximum(z,.0035)
def cushion(u,v,w,d,top):
    """座布団。top は上の面の高さ。中心からの (x, y) と、上の面、下の面、縫い目の高さを返す"""
    a,b=2*u-1,2*v-1; m=np.minimum(1-np.abs(a),1-np.abs(b)); k=(np.abs(a)*np.abs(b))**5                              # k は角で 1
    X=a*w/2*(1-.050*(1-b*b)*np.abs(a)**3)*(1+.012*k); Y=b*d/2*(1-.050*(1-a*a)*np.abs(b)**3)*(1+.012*k)                  # 辺は内へ引かれ、角が出る
    X=X+.0028*wave(Y,0*Y,11,26)*np.abs(a)**4; Y=Y+.0028*wave(X,0*X,12,26)*np.abs(b)**4
    seam=.027+.002*k+.0030*wave(X,Y,13,14); full=(1-(1-np.clip(m/.55,0,1))**3.0)**.80
    r=np.hypot(X,Y); an=np.arctan2(Y,X)
    z=seam+(top-seam)*full
    z=z-.0050*full*np.exp(-((X-.03)**2+(Y+.02)**2)/.0125)                                                         # 座るところの、浅いへたり
    z=z-.0125*np.exp(-(r/.021)**2)-.0045*np.exp(-(r/.055)**2)                                                      # とじ糸のくぼみ
    z=z+.0034*np.sin(an*7+1.3*wave(X,Y,14,9))*np.exp(-((r-.065)/.040)**2)                                            # くぼみから走るしわ
    q=np.minimum(1-np.abs(a),1)-np.minimum(1-np.abs(b),1); z=z+.0042*np.cos(q*21)*np.exp(-((np.hypot(1-np.abs(a),1-np.abs(b))-.30)/.17)**2)*full      # 角から走るしわ
    side=np.where(np.abs(a)>np.abs(b),Y,X); z=z+.0030*np.sin(side*105+2.5*wave(X,Y,15,12))*np.exp(-((m-.10)/.075)**2)                             # 縫い目のつれ
    z=z+.0022*wave(X,Y,16,22)*full
    return X,Y,np.maximum(z,seam),seam-(seam-.001)*(1-(1-np.clip(m/.30,0,1))**2),seam
# ---- 形を作る
def grid(nu,nv): return np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing="ij")
def quads(nu,nv,o=0,flip=False):
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing="ij"); a=(i*nv+j).ravel()+o; q=np.stack([a,a+nv,a+nv+1,a+1],1); return q[:,::-1] if flip else q
def rim(nu,nv): return np.array([i*nv for i in range(nu)]+[(nu-1)*nv+j for j in range(1,nv)]+[i*nv+nv-1 for i in range(nu-2,-1,-1)]+[j for j in range(nv-2,0,-1)])
def lay(me,P,UV):
    """もとの布の柄の貼り方（上か下を向いた面の、位置と UV の関係）を、新しい形へ引きつぐ。読めなければ UV をそのまま"""
    if not me.uv_layers: return UV
    l=me.uv_layers.active.data; A=[]; B=[]
    for f in me.polygons:
        if f.normal.z<.6 and not(f.normal.z<-.6 and len(me.polygons)>50): continue
        for i in f.loop_indices: v=me.vertices[me.loops[i].vertex_index].co; A.append((v.x,v.y,1.)); B.append(tuple(l[i].uv))
    if len(A)<4: return UV
    A,B=np.array(A),np.array(B); K,_,rank,_=np.linalg.lstsq(A,B,rcond=None); e=np.abs(A@K-B).max()
    return np.c_[P[:,:2],np.ones(len(P))]@K if rank==3 and e<.08*max(1e-6,np.ptp(B,axis=0).max()) and np.ptp(B,axis=0).min()>1e-4 else UV
def put(o,P,Q,UV,mats):
    """物の形だけを差し替える。物の名前と、入れ物と、表示は変えない"""
    old=o.data; me=bpy.data.meshes.new(old.name+"｜使い込み"); I=o.matrix_world.inverted(); I=np.array(I); P=P@I[:3,:3].T+I[:3,3]; U=lay(old,P,UV); FIT.append(U is not UV); UV=U
    me.from_pydata(P.tolist(),[],[tuple(int(k) for k in q) for q in Q]); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    l=me.uv_layers.new(name=old.uv_layers[0].name if old.uv_layers else "UVMap"); ix=np.empty(len(me.loops),np.int32); me.loops.foreach_get("vertex_index",ix); l.data.foreach_set("uv",UV[ix].astype(np.float32).ravel())
    for m in mats: me.materials.append(m)
    me.update(); o.modifiers.clear(); o.data=me
    for s,m in zip(o.material_slots,mats): s.link="DATA"; s.material=m
def sheet(f,w,d,nu,nv,under=.003):
    """上の面と、床すれすれの下の面を、ふちでつないだ布"""
    u,v=grid(nu,nv); X,Y,Z=f(u,v,w,d); n=u.size; R=rim(nu,nv); top=np.stack([X,Y,Z],-1).reshape(-1,3); low=top.copy(); low[:,2]=np.maximum(.0004,low[:,2]-np.maximum(under,.0155*step(np.minimum(np.minimum(u,1-u)*w,np.minimum(v,1-v)*d),0,.012).ravel())); s=np.roll(R,-1)
    Q=np.concatenate([quads(nu,nv),quads(nu,nv,n,True),np.stack([s,R,R+n,s+n],1)]); uv=np.stack([u,v],-1).reshape(-1,2)
    return np.concatenate([top,low]),Q,np.concatenate([uv,uv])
def zabuton(w,d,top,N=97):
    """上の面と下の面。ふちほど細かい升目。3つめは縫い目の線、4つめは、まん中と四隅の点"""
    e=np.linspace(0,1,N); e=.5-.5*np.cos(e*math.pi)*(.35)-.65*(.5-e); u,v=np.meshgrid(e,e,indexing="ij"); X,Y,Z,B,S=cushion(u,v,w,d,top); uv=np.stack([u,v],-1).reshape(-1,2)
    T=np.stack([X,Y,Z],-1).reshape(-1,3); L=np.stack([X,Y,S],-1).reshape(-1,3)[rim(N,N)]; k=N-1
    return (T,quads(N,N).tolist(),uv),(np.stack([X,Y,B],-1).reshape(-1,3),quads(N,N,0,True).tolist(),uv),L,(T[(N//2)*N+N//2],T[[0,k,k*N,k*N+k]])
def follow(L,c,line,mid,corners):
    """もとからある縫い目の線、とじ糸、四隅の房を、新しい形へ沿わせる"""
    n=[0,0,0]
    for o,a,b in L:
        t=o.name.split(".")[0]; m=((a[0]+b[0])/2,(a[1]+b[1])/2)
        if b[2]>.12 or max(abs(m[0]-c[0]),abs(m[1]-c[1]))>.36: continue
        if t=="割り縫い" and b[0]-a[0]>.4 and b[1]-a[1]>.4:
            old=o.data; k=old.copy(); k.name=old.name+"｜使い込み"; k.splines.clear(); q=k.splines.new("POLY"); q.points.add(len(line)-1); I=o.matrix_world.inverted()
            for g,x in zip(q.points,line): g.co=(*(I@Vector((x[0]*1.002+c[0],x[1]*1.002+c[1],x[2]+c[2]))),1)
            q.use_cyclic_u=True; o.data=k; n[0]+=1
        elif t=="三方綴じ": o.matrix_world=Matrix.Translation((0,0,c[2]+mid[2]+.0015-a[2]))@o.matrix_world; n[1]+=1
        elif t=="房":
            j=min(corners,key=lambda q:math.hypot(q[0]+c[0]-m[0],q[1]+c[1]-m[1])); e=[min((a[i],b[i]),key=lambda v:abs(v-c[i])) for i in(0,1)]                        # e は布に付いている側のはし
            o.matrix_world=Matrix.Translation((c[0]+j[0]*.988-e[0],c[1]+j[1]*.988-e[1],0))@Matrix.Diagonal((1,1,min(1.,(j[2]+.002)/max(.01,b[2])),1))@o.matrix_world; n[2]+=1
    return n
# ---- 色と汚れ
def bump(s,h,k,dist):
    """布の織り目。もとの凹凸があれば、その上に重ねる"""
    n=s.t.nodes.new("ShaderNodeBump"); n.inputs["Strength"].default_value=k; n.inputs["Distance"].default_value=dist; s.t.links.new(h,n.inputs["Height"]); i=s.b.inputs["Normal"]
    if i.is_linked: s.t.links.new(i.links[0].from_socket,n.inputs["Normal"])
    s.t.links.new(n.outputs[0],i)
def dye(m,c,size,kind,turn=0.):
    """c は中心、size は幅と奥行、turn は置いた向き。kind は 足拭き、柄、座布団"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; M,sub,add=s.M,s.sub,s.add; x,y=sub(s.x,c[0]),sub(s.y,c[1]); C,D=math.cos(turn),math.sin(turn); x,y=add(M(x,C),M(y,D)),sub(M(y,C),M(x,D)); dot=lambda a,b,r: g.m("SQRT",add(M(sub(x,a),sub(x,a),1/r[0]**2),M(sub(y,b),sub(y,b),1/r[1]**2))); wob=sub(s.mid,.5); far=sub(s.big,.5)
    ex=sub(size[0]/2,g.m("ABSOLUTE",x)); ey=sub(size[1]/2,g.m("ABSOLUTE",y)); edge=g.m("MINIMUM",ex,ey)
    if kind=="座布団":
        weave=add(M(g.m("SINE",M(x,2100.)),.5),M(g.m("SINE",M(y,2100.)),.5)); slub=g.noise(g.vec(M(s.x,14),M(s.y,420),0.),1,2); slub2=g.noise(g.vec(M(s.x,420),M(s.y,14),5.),1,2)
        s.mul(g.ramp(slub,.40,.66,.0,.55),(.74,.76,.80)); s.mul(g.ramp(slub2,.42,.66,.0,.55),(1.26,1.22,1.16))                    # 糸の太さのむら
        sit=g.ramp(add(dot(.03,-.02,(.19,.17)),M(far,.9)),1.15,.35); s.mul(M(sit,.85),(1.34,1.26,1.12))                          # 座ってすれ、白っぽくなった所
        s.mul(M(g.ramp(add(edge,M(wob,.03)),.030,.004),.7),(1.42,1.32,1.16))                                                       # 縫い目のすれ
        s.mul(M(g.ramp(add(dot(0,0,(.030,.030)),M(wob,.3)),1.,.2),.7),(.50,.50,.54))                                             # とじ目にたまったほこりと影
        s.mul(M(g.ramp(add(dot(-.13,.11,(.045,.034)),M(wob,.9)),1.15,.60),.28),(.66,.62,.58))                                      # 茶のしみ
        s.mul(g.ramp(s.big,.36,.66,.0,.6),(.82,.84,.90)); bump(s,add(M(weave,.4),M(slub,.8)),.25,.0008); s.rough(.7,.95); return s.end()
    rib=g.m("SINE",M(add(y,M(wob,.004)),900.)); loop=g.noise(g.vec(M(s.x,330),M(s.y,200),0.),1,2)                                  # 太い糸の畝
    s.mul(g.ramp(loop,.38,.64,.65,.0),(.70,.69,.66)); s.mul(g.ramp(rib,-.2,-.95,.0,.45),(.66,.65,.62))
    tread=g.ramp(add(dot(.02,.03,(.17,.23)),M(far,1.3)),1.20,.35)
    s.mul(M(tread,.75),(.74,.71,.66)); s.mul(M(tread,g.ramp(s.mid,.40,.70),.45),(.76,.73,.68))                                       # 足で踏む所の、灰色の汚れ
    s.mul(M(g.ramp(s.big,.44,.68),.7),(.86,.82,.72))                                                                              # 洗っても落ちない黄ばみ
    for a,b,r,k in((-.13,-.17,(.040,.052),.55),(.12,.21,(.030,.026),.50),(-.05,.24,(.018,.015),.6)):
        d=add(dot(a,b,r),M(wob,.9)); s.mul(M(g.ramp(d,1.05,.85),k*.6),(.70,.60,.46)); s.mul(M(g.ramp(g.m("ABSOLUTE",sub(d,.98)),.13,.02),k),(.66,.55,.42))      # 乾いたしみと、ふちの輪
    s.mul(M(g.ramp(add(edge,M(wob,.012)),.014,.003),.65),(.62,.57,.49)); s.mul(M(g.ramp(g.m("ABSOLUTE",sub(edge,.0215)),.0022,.0006),.55),(.60,.58,.54))          # すそのすれた汚れと、縫い目
    if kind=="柄": s.mul(g.ramp(s.mid,.36,.66,.35,1.),(1.75,1.55,1.32))                                                             # 洗いざらしの藍
    bump(s,add(M(loop,1.),M(rib,.35)),.55,.0022); s.rough(.8,.97); return s.end()
def material(o,c,size,kind,turn=0.):
    r=[]
    for sl in o.material_slots:
        m=sl.material
        if not m or not m.node_tree: continue
        n=f"{KATA}｜{kind}｜{m.name}"; k=bpy.data.materials.get(n)
        if not k:
            k=m.copy(); k.name=n
            if not dye(k,c,size,kind,turn): bpy.data.materials.remove(k); k=m
        r.append(k)
    return r
def improve():
    bpy.context.view_layer.update(); F=bpy.data.collections.get("FURNITURE")
    if not F: return 0
    L=[(o,)+tuple(box(o)) for o in F.all_objects if o.type=="MESH" and o.material_slots]; got=[]; low=lambda b: b[2]<.12
    T=next(((o,a,b) for o,a,b in L if o.name.split(".")[0]=="足拭き" and low(b) and .3<b[0]-a[0]<.9),None)
    if T:
        o,a,b=T; c=((a[0]+b[0])/2,(a[1]+b[1])/2,a[2]); w,d=o.dimensions.x,o.dimensions.y; e=o.matrix_world.to_euler().z; R=np.array([[math.cos(e),-math.sin(e),0],[math.sin(e),math.cos(e),0],[0,0,1]]); base=np.array([c[0],c[1],max(0.,a[2])])      # 少し斜めに置いてある。その向きのまま
        P,Q,U=sheet(mat,w,d,104,132); put(o,P@R.T+base,Q,U,material(o,c,(w,d),"足拭き",e)); n=0
        for s,p,q in L:
            if s.name.split(".")[0]!="織柄" or p[0]<a[0]-.03 or q[0]>b[0]+.03 or p[1]<a[1]-.03 or q[1]>b[1]+.03 or not low(q): continue
            X=(np.array([tuple(s.matrix_world@k.co) for k in s.data.vertices])-base)@R; x0,x1=X[:,0].min(),X[:,0].max()                 # 布の向きから見た、帯の左右
            u,v=grid(5,132); x,y,z=mat(np.clip((x0+(x1-x0)*u)/w+.5,0,1),.004+.992*v,w,d)
            P=np.stack([x,y,z+.0008],-1).reshape(-1,3); put(s,P@R.T+base,quads(5,132),np.stack([u,v],-1).reshape(-1,2),material(s,c,(w,d),"柄",e)); n+=1
        got.append(f"足拭き 1 柄 {n}")
    Z=sorted([(o,a,b) for o,a,b in L if o.name.split(".")[0]=="座布団" and low(b) and .4<b[0]-a[0]<.8],key=lambda q:-q[2][2])
    if len(Z)==2:
        a=[min(q[1][i] for q in Z) for i in range(3)]; b=[max(q[2][i] for q in Z) for i in range(3)]; w,d=b[0]-a[0],b[1]-a[1]; c=((a[0]+b[0])/2,(a[1]+b[1])/2,a[2]); up,un,line,(mid,corners)=zabuton(w,d,b[2]-a[2])
        for (o,_,_),(P,Q,U) in zip(Z,(up,un)): put(o,P+np.array(c),Q,U,material(o,c,(w,d),"座布団"))
        n=follow([(o,)+tuple(box(o)) for o in F.all_objects if o.type in("CURVE","MESH")],c,line,mid,corners); got.append("座布団 2 縫い目 %d とじ糸 %d 房 %d"%tuple(n))
    return "、".join(got+[f"柄を引きついだ {sum(FIT)}/{len(FIT)}"]) if got else 0
