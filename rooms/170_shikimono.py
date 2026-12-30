"""床の布を、使い込んだ形と色にする。台所の足拭きは、厚紙のようにまっすぐだったのを、ふちが波うち、しわが寄って、角が少しめくれた厚手の織物に。居間の座布団は、四角い板だったのを、角がつんと出て、まん中を糸でとじた、へたりぎみの綿入れに。名前、置き場所、上の面の高さ（足とおしりが乗る所）はそのまま。色と汚れは材質の写しに掛ける"""
import bpy,os,runpy,math
import numpy as np
from mathutils import Vector
V=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"120_beranda.py")); W,box=V["W"],V["box"]      # 汚れを重ねる道具は、ベランダの改良と同じ物を使う
KATA="201｜使い込んだ布"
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
    """座布団。top は上の面の高さ。中心からの (x, y) と、上の面、下の面の高さを返す"""
    a,b=2*u-1,2*v-1; m=np.minimum(1-np.abs(a),1-np.abs(b)); k=(np.abs(a)*np.abs(b))**5                              # k は角で 1
    X=a*w/2*(1-.050*(1-b*b)*np.abs(a)**3)*(1+.012*k); Y=b*d/2*(1-.050*(1-a*a)*np.abs(b)**3)*(1+.012*k)                  # 辺は内へ引かれ、角が出る
    X=X+.0028*wave(Y,0*Y,11,26)*np.abs(a)**4; Y=Y+.0028*wave(X,0*X,12,26)*np.abs(b)**4
    seam=.027-.014*k+.0030*wave(X,Y,13,14); full=(1-(1-np.clip(m/.55,0,1))**3.0)**.80
    r=np.hypot(X,Y); an=np.arctan2(Y,X)
    z=seam+(top-seam)*full
    z=z-.0050*full*np.exp(-((X-.03)**2+(Y+.02)**2)/.0125)                                                         # 座るところの、浅いへたり
    z=z-.0190*np.exp(-(r/.017)**2)-.0045*np.exp(-(r/.055)**2)                                                      # とじ糸のくぼみ
    z=z+.0034*np.sin(an*7+1.3*wave(X,Y,14,9))*np.exp(-((r-.065)/.040)**2)                                            # くぼみから走るしわ
    q=np.minimum(1-np.abs(a),1)-np.minimum(1-np.abs(b),1); z=z+.0042*np.cos(q*21)*np.exp(-((np.hypot(1-np.abs(a),1-np.abs(b))-.30)/.17)**2)*full      # 角から走るしわ
    side=np.where(np.abs(a)>np.abs(b),Y,X); z=z+.0030*np.sin(side*105+2.5*wave(X,Y,15,12))*np.exp(-((m-.10)/.075)**2)                             # 縫い目のつれ
    z=z+.0022*wave(X,Y,16,22)*full
    return X,Y,np.maximum(z,seam),seam-(seam-.001)*(1-(1-np.clip(m/.30,0,1))**2)
# ---- 形を作る
def grid(nu,nv): return np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing="ij")
def quads(nu,nv,o=0,flip=False):
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing="ij"); a=(i*nv+j).ravel()+o; q=np.stack([a,a+nv,a+nv+1,a+1],1); return q[:,::-1] if flip else q
def rim(nu,nv): return np.array([i*nv for i in range(nu)]+[(nu-1)*nv+j for j in range(1,nv)]+[i*nv+nv-1 for i in range(nu-2,-1,-1)]+[j for j in range(nv-2,0,-1)])
def put(o,P,Q,UV,mark,mats):
    """物の形だけを差し替える。物の名前と、入れ物と、表示は変えない"""
    old=o.data; me=bpy.data.meshes.new(old.name+"｜使い込み"); I=o.matrix_world.inverted(); I=np.array(I); P=P@I[:3,:3].T+I[:3,3]
    me.from_pydata(P.tolist(),[],[tuple(int(k) for k in q) for q in Q]); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    l=me.uv_layers.new(name=old.uv_layers[0].name if old.uv_layers else "UVMap"); ix=np.empty(len(me.loops),np.int32); me.loops.foreach_get("vertex_index",ix); l.data.foreach_set("uv",UV[ix].astype(np.float32).ravel())
    t=me.attributes.new("布の印","FLOAT","POINT"); t.data.foreach_set("value",mark.astype(np.float32))
    for m in mats: me.materials.append(m)
    me.update(); o.modifiers.clear(); o.data=me
    for s,m in zip(o.material_slots,mats): s.link="DATA"; s.material=m
def sheet(f,w,d,nu,nv,under=.003):
    """上の面と、床すれすれの下の面を、ふちでつないだ布"""
    u,v=grid(nu,nv); X,Y,Z=f(u,v,w,d); n=u.size; R=rim(nu,nv); top=np.stack([X,Y,Z],-1).reshape(-1,3); low=top.copy(); low[:,2]=np.maximum(.0004,low[:,2]-np.maximum(under,.0155*step(np.minimum(np.minimum(u,1-u)*w,np.minimum(v,1-v)*d),0,.012).ravel())); s=np.roll(R,-1)
    Q=np.concatenate([quads(nu,nv),quads(nu,nv,n,True),np.stack([s,R,R+n,s+n],1)]); uv=np.stack([u,v],-1).reshape(-1,2)
    return np.concatenate([top,low]),Q,np.concatenate([uv,uv])
def thread(path,r,sides=5):
    """糸や房。点の列にそった細い管"""
    P=[Vector(p) for p in path]; V_=[]; Q=[]
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); a=t.orthogonal().normalized(); b=t.cross(a); V_+=[p+(a*math.cos(k*2*math.pi/sides)+b*math.sin(k*2*math.pi/sides))*r for k in range(sides)]
        if i: Q+=[((i-1)*sides+k,(i-1)*sides+(k+1)%sides,i*sides+(k+1)%sides,i*sides+k) for k in range(sides)]
    Q+=[tuple(range(sides))[::-1],tuple(range((len(P)-1)*sides,len(P)*sides))]; return np.array([tuple(q) for q in V_]),Q
def zabuton(w,d,top,N=97):
    """上の面（とじ糸と四隅の房つき）と、下の面"""
    e=np.linspace(0,1,N); e=.5-.5*np.cos(e*math.pi)*(.35)-.65*(.5-e); u,v=np.meshgrid(e,e,indexing="ij"); X,Y,Z,B=cushion(u,v,w,d,top); uv=np.stack([u,v],-1).reshape(-1,2)
    P=[np.stack([X,Y,Z],-1).reshape(-1,3)]; Q=quads(N,N).tolist(); M=[np.zeros(N*N)]; U=[uv]; n=N*N; c=Z[N//2,N//2]
    def add(path,r):
        nonlocal n
        p,q=thread(path,r); P.append(p); Q.extend([[k+n for k in f] for f in q]); M.append(np.ones(len(p))); U.append(np.full((len(p),2),.5)); n+=len(p)
    for a in(.5,2.05): s=np.linspace(-1,1,7); add([(math.cos(a)*.016*t,math.sin(a)*.016*t,c+.0030+.0085*t*t) for t in s],.0016)      # 十文字のとじ糸
    for i,(a,b) in enumerate(((.7,.0165),(3.4,.021),(5.0,.013))): add([(math.cos(a+.25*t)*b*t*1.5,math.sin(a+.25*t)*b*t*1.5,c+.0035+.0140*t-.004*t*t) for t in np.linspace(0,1,6)],.0011)
    R=np.random.RandomState(4)
    for i,j in((0,0),(0,N-1),(N-1,0),(N-1,N-1)):
        x,y,z=X[i,j],Y[i,j],Z[i,j]; a0=math.atan2(y,x)
        for _ in range(7): a=a0+R.uniform(-.55,.55); L=R.uniform(.026,.038); add([(x+math.cos(a+.5*t*(a-a0))*L*t-.004*math.cos(a0),y+math.sin(a+.5*t*(a-a0))*L*t-.004*math.sin(a0),max(.0022,z*(1-t)**1.5+.002)) for t in np.linspace(0,1,6)],.0015)
    return (np.concatenate(P),Q,np.concatenate(U),np.concatenate(M)),(np.stack([X,Y,B],-1).reshape(-1,3),quads(N,N,0,True).tolist(),uv,np.zeros(N*N))
# ---- 色と汚れ
def bump(s,h,k,dist):
    """布の織り目。もとの凹凸があれば、その上に重ねる"""
    n=s.t.nodes.new("ShaderNodeBump"); n.inputs["Strength"].default_value=k; n.inputs["Distance"].default_value=dist; s.t.links.new(h,n.inputs["Height"]); i=s.b.inputs["Normal"]
    if i.is_linked: s.t.links.new(i.links[0].from_socket,n.inputs["Normal"])
    s.t.links.new(n.outputs[0],i)
def dye(m,c,size,kind):
    """c は中心、size は幅と奥行。kind は 足拭き、柄、座布団"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; M,sub,add=s.M,s.sub,s.add; x,y=sub(s.x,c[0]),sub(s.y,c[1]); dot=lambda a,b,r: g.m("SQRT",add(M(sub(x,a),sub(x,a),1/r[0]**2),M(sub(y,b),sub(y,b),1/r[1]**2))); wob=sub(s.mid,.5); far=sub(s.big,.5)
    at=s.t.nodes.new("ShaderNodeAttribute"); at.attribute_name="布の印"; mark=at.outputs["Fac"]
    ex=sub(size[0]/2,g.m("ABSOLUTE",x)); ey=sub(size[1]/2,g.m("ABSOLUTE",y)); edge=g.m("MINIMUM",ex,ey)
    if kind=="座布団":
        weave=add(M(g.m("SINE",M(x,2100.)),.5),M(g.m("SINE",M(y,2100.)),.5)); slub=g.noise(g.vec(M(s.x,14),M(s.y,420),0.),1,2); slub2=g.noise(g.vec(M(s.x,420),M(s.y,14),5.),1,2)
        s.mul(g.ramp(slub,.40,.66,.0,.55),(.74,.76,.80)); s.mul(g.ramp(slub2,.42,.66,.0,.55),(1.26,1.22,1.16))                    # 糸の太さのむら
        sit=g.ramp(add(dot(.03,-.02,(.19,.17)),M(far,.9)),1.15,.35); s.mul(M(sit,.85),(1.34,1.26,1.12))                          # 座ってすれ、白っぽくなった所
        s.mul(M(g.ramp(add(edge,M(wob,.03)),.030,.004),.7),(1.42,1.32,1.16))                                                       # 縫い目のすれ
        s.mul(M(g.ramp(add(dot(0,0,(.030,.030)),M(wob,.3)),1.,.2),.7),(.50,.50,.54))                                             # とじ目にたまったほこりと影
        s.mul(M(g.ramp(add(dot(-.13,.11,(.045,.034)),M(wob,.9)),1.15,.60),.28),(.66,.62,.58))                                      # 茶のしみ
        s.mul(g.ramp(s.big,.36,.66,.0,.6),(.82,.84,.90)); s.mix(M(mark,.9),(.60,.56,.47)); bump(s,add(M(weave,.4),M(slub,.8)),.25,.0008); s.rough(.7,.95); return s.end()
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
def material(o,c,size,kind):
    r=[]
    for sl in o.material_slots:
        m=sl.material
        if not m or not m.node_tree: continue
        n=f"{KATA}｜{kind}｜{m.name}"; k=bpy.data.materials.get(n)
        if not k:
            k=m.copy(); k.name=n
            if not dye(k,c,size,kind): bpy.data.materials.remove(k); k=m
        r.append(k)
    return r
def improve():
    bpy.context.view_layer.update(); F=bpy.data.collections.get("FURNITURE")
    if not F: return 0
    L=[(o,)+tuple(box(o)) for o in F.all_objects if o.type=="MESH" and o.material_slots]; got=[]; low=lambda b: b[2]<.12
    T=next(((o,a,b) for o,a,b in L if o.name.split(".")[0]=="足拭き" and low(b) and .3<b[0]-a[0]<.9),None)
    if T:
        o,a,b=T; w,d=b[0]-a[0],b[1]-a[1]; c=((a[0]+b[0])/2,(a[1]+b[1])/2,a[2]); base=np.array([c[0],c[1],0.]); lift=max(0.,a[2])
        P,Q,U=sheet(mat,w,d,104,132); P=P+base+[0,0,lift]; put(o,P,Q,U,np.zeros(len(P)),material(o,c,(w,d),"足拭き")); n=0
        for s,p,q in L:
            if s.name.split(".")[0]!="織柄" or p[0]<a[0]-.03 or q[0]>b[0]+.03 or p[1]<a[1]-.03 or q[1]>b[1]+.03 or not low(q): continue
            u0,u1=[min(1,max(0,(k-a[0])/w)) for k in(p[0],q[0])]; tilt=0.
            me=s.data; X=np.array([tuple(s.matrix_world@k.co) for k in me.vertices]); hi=X[X[:,1]>X[:,1].mean()]; lo_=X[X[:,1]<=X[:,1].mean()]
            m0,m1=lo_[:,0].min(),lo_[:,0].max(); n0,n1=hi[:,0].min(),hi[:,0].max()                                         # 帯は少し斜め。はしごとの幅をそのまま使う
            u,v=grid(7,132); xx=(m0*(1-v)+n0*v)*(1-u)+(m1*(1-v)+n1*v)*u; uu=np.clip((xx-a[0])/w,0,1); x,y,z=mat(uu,v,w,d); z=z+.0007+.00012*n
            P=np.stack([x,y,z],-1).reshape(-1,3)+base+[0,0,lift]; put(s,P,quads(7,132),np.stack([u,v],-1).reshape(-1,2),np.zeros(len(P)),material(s,c,(w,d),"柄")); n+=1
        got.append(f"足拭き 1 柄 {n}")
    Z=sorted([(o,a,b) for o,a,b in L if o.name.split(".")[0]=="座布団" and low(b) and .4<b[0]-a[0]<.8],key=lambda q:-q[2][2])
    if len(Z)==2:
        a=[min(q[1][i] for q in Z) for i in range(3)]; b=[max(q[2][i] for q in Z) for i in range(3)]; w,d=b[0]-a[0],b[1]-a[1]; c=((a[0]+b[0])/2,(a[1]+b[1])/2,a[2]); t=math.radians(2.5); R=np.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]])
        for (o,_,_),(P,Q,U,K) in zip(Z,zabuton(w,d,b[2]-a[2])): put(o,P@R.T+np.array(c),Q,U,K,material(o,c,(w,d),"座布団"))
        got.append("座布団 2")
    return "、".join(got) or 0
