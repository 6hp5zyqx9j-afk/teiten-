"""居間に、ふだん敷いてある布団。掛け布団が青い板のように平らで、白い縁が破れたように突き抜け、枕と敷布団が発泡材の塊に見えたのを、綿の布団にする。掛け布団は、少し余った布が寄ってできるしわを計算し、とじ目のくぼみ、厚みのある縁、白い衿カバーの折り返しを付ける。枕は、頭の跡と耳の立った角。敷布団は、丸いふちとシーツのしわ。足もとのタオル地も掛け直す。物の名前と入れ物、場所はそのまま。寝ている場面の掛け布団（040）も、同じ布の色にそろえる"""
import bpy,os,runpy,math
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); V=runpy.run_path(os.path.join(HERE,"120_beranda.py")); W,box=V["W"],V["box"]
NAME="201｜ふだんの布団"; BX,BY=(2.445,3.435),(.365,2.345); BED=.084; CELL=.245; WAD=.024; FOLD=.25; HEAD=1.930; FOOT=.455; LEFT,RIGHT=2.470,3.545
# ---- 形の計算（部屋の座標、m）
def wave(x,y,seed,k,n=7):
    r=np.random.RandomState(seed); s=0
    for _ in range(n): a=r.uniform(0,2*math.pi); f=k*r.uniform(.6,1.6); s=s+np.sin((x*math.cos(a)+y*math.sin(a))*f+r.uniform(0,6.28))
    return s/math.sqrt(n*1.5)
def soft(P,n):
    for _ in range(n): q=np.pad(P,((1,1),(1,1))+((0,0),)*(P.ndim-2),mode="edge"); P=(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:]+4*P)/8
    return P
def finer(A):
    for ax in(0,1):
        A=np.moveaxis(A,ax,0); p=np.concatenate([2*A[:1]-A[1:2],A,2*A[-1:]-A[-2:-1]]); m=(9*(A[:-1]+A[1:])-p[:-3]-p[3:])/16; B=np.empty((2*len(A)-1,*A.shape[1:])); B[::2]=A; B[1::2]=m; A=np.moveaxis(B,0,ax)
    return A
def normal(P): n=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)); return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
def settle(U,S,P,ground,lim,steps=260,stiff=((3,.16),(5,.12)),seed=3):
    """布を置く。糸の長さは U,S（布の上の位置）で決まり、囲い lim より余った分が、しわになって持ち上がる"""
    a,b=U.shape; C=[]
    for i,j,k,both in[(1,0,.45,1),(0,1,.45,1),(1,1,.20,1),(1,-1,.20,1)]+[(n,0,k,0) for n,k in stiff]+[(0,n,k,0) for n,k in stiff]:
        p=(slice(0,a-i),slice(max(0,-j),b-max(0,j))); q=(slice(i,a),slice(max(0,j),b+min(0,j))); C.append((p,q,np.hypot(U[q]-U[p],S[q]-S[p]),k,both))
    P=P.copy(); P[...,2]=ground(P[...,0],P[...,1])+.012+.010*wave(U,S,seed,11); v=np.zeros_like(P); dt=.012
    for it in range(steps):
        Q=P.copy(); v[...,2]-=9.8*dt; v*=.88; P=P+v*dt
        for _ in range(6):
            D=np.zeros_like(P)
            for p,q,L,k,both in C:
                e=P[q]-P[p]; l=np.sqrt((e*e).sum(-1))+1e-9; f=(l-L)/l; f=f if both else np.minimum(f,0); e*=(f*k)[...,None]; D[p]+=e; D[q]-=e
            P=P+D*.32; np.clip(P[...,0],lim[0],lim[1],out=P[...,0]); np.clip(P[...,1],lim[2],lim[3],out=P[...,1]); np.maximum(P[...,2],ground(P[...,0],P[...,1]),out=P[...,2])
        v=(P-Q)/dt; v[P[...,2]<ground(P[...,0],P[...,1])+.001]*=.35
    return P
def edge(x,y): return np.minimum(np.minimum(x-BX[0],BX[1]-x),np.minimum(y-BY[0],BY[1]-y))      # 敷布団のふちまで。外は負
def bedtop(x,y): e=np.clip((edge(x,y)+.012)/.035,0,1); return .004+(BED-.004)*np.sqrt(1-(1-e)**2)
def lay():
    """掛け布団の真ん中の面。1つめの向きが足から頭、2つめが横"""
    n,m=78,60; s=np.linspace(0,1.568,n); u=np.linspace(0,1.164,m); S,U=np.meshgrid(s,u,indexing="ij"); x=LEFT+.012+U*(RIGHT-LEFT-.02)/1.164; y=FOOT+.01+S*(HEAD-FOOT-.02)/1.568
    skew=lambda x: .030*(x-2.95)+.012*np.sin(5.3*x)                                                                  # 朝、足で押しやったままの、わずかな斜め
    P=np.stack([x+.007*wave(U,S,8,5),y,x*0],-1); P=settle(U,S,P,lambda x,y: bedtop(x,y)+WAD,(LEFT,RIGHT,FOOT-.03,HEAD+.06)); P[...,1]+=skew(P[...,0])*np.clip((P[...,1]-FOOT)/1.2,0,1); P[...,2]+=.038*np.clip(wave(P[...,0],P[...,1],17,5.5),-.4,1.6)*np.clip((edge(P[...,0],P[...,1])-.02)/.15,0,1); return U,S,P
def tack(U,S): return np.hypot((U/CELL+.42)%1-.5,(S/CELL+.27)%1-.5)*CELL                                             # とじ糸までの長さ
def crease(U,S,seed):
    """布の面の細いしわ。山が細く、所々で切れる"""
    w=wave(U,S,seed,7); a=U*math.cos(.5)+S*math.sin(.5); b=S*math.cos(.35)-U*math.sin(.35); r=0
    for q,k in((a,46),(b,57)): r=r+np.maximum(0,1-np.abs(np.sin(q*k+3.4*w))*2.2)**1.5*np.clip(wave(U,S,seed+int(k),6)*1.2-.15,0,1)
    return r
def shell(P,t,U,S,ends):
    """真ん中の面に厚みを付けて、表と裏の面にする。ふちは丸く閉じる"""
    n=normal(P); e=np.minimum(U-U.min(),U.max()-U); e=np.minimum(e,np.minimum(S-S.min(),S.max()-S) if ends else e); h=np.clip(e/.028,0,1); t=t*np.sqrt(np.maximum(1-(1-h)**2,.004)); return P+n*t[...,None],P-n*t[...,None]
def quilt():
    U,S,P=lay(); P=soft(P,1); L=S.max(); k=round(FOLD/(S[1,0]-S[0,0]))
    # 折り返し。下の層を頭の側から逆にたどり、面の向きへ持ち上げて重ねる
    Q=soft(P,7); j=len(P); w=np.clip((np.arange(j)-(j-14))/10,0,1)[:,None,None]; P=P*(1-w)+Q*w; N=normal(Q); g=2*WAD+.009; d=np.arange(0,k+1); idx=j-1-d; d=d[:,None]/k
    up=Q[idx]+N[idx]*g; up[...,2]+=.007*np.clip(wave(U[idx],S[idx],31,13),-.3,2)*np.clip(d*4,0,1); up[...,1]+=(.030*np.sin(4.1*U[0]+.7)+.012*np.sin(11*U[0]))[None]*d
    turn=[(P[-1]+up[0])/2+N[-1]*g/2*math.sin(q)+np.array([0,1.15,0])*g/2*math.cos(q) for q in np.radians([-60,-30,0,30,60])]; a=np.concatenate([P,np.array(turn),up]); s=np.concatenate([S[:,0],L+g*1.6*np.arange(1,6)/6,L+g*1.6+d[:,0]*k*(S[1,0]-S[0,0])])
    P=finer(a); U,S=[finer(q[...,None])[...,0] for q in np.broadcast_arrays(U[:1],s[:,None])]
    puff=1-np.exp(-(tack(U,S)/.066)**2); t=WAD*(.14+.94*puff)*(1+.07*wave(U,S,21,17))*(1-.28*np.exp(-((S-L-.04)/.05)**2)); A,B=shell(P,t,U,S,1); n=normal(P); c=crease(U,S,40)*np.where(S>L,.015,.0105)*(.35+.65*puff)*(1-np.exp(-((S-L-.04)/.07)**2)); A+=n*c[...,None]; B-=n*c[...,None]*.6; return A,B,U,S,L
def grid_of(A):
    """上の面の高さを、升目に写す"""
    X=np.linspace(LEFT-.1,RIGHT+.1,130); Y=np.linspace(FOOT-.1,1.2,90); H=bedtop(*np.meshgrid(X,Y,indexing="ij")); F=A.reshape(-1,3); i=np.round((F[:,0]-X[0])/(X[1]-X[0])).astype(int); j=np.round((F[:,1]-Y[0])/(Y[1]-Y[0])).astype(int); ok=(i>=0)&(i<130)&(j>=0)&(j<90); np.maximum.at(H,(i[ok],j[ok]),F[ok,2]); H=np.maximum(soft(H,2),H)
    def f(x,y):
        a=np.clip((x-X[0])/(X[1]-X[0]),0,128.99); b=np.clip((y-Y[0])/(Y[1]-Y[0]),0,88.99); i,j=a.astype(int),b.astype(int); a,b=a-i,b-j; return (H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b
    return f
def towel(top):
    n,m=30,58; S,U=np.meshgrid(np.linspace(0,.475,n),np.linspace(0,.985,m),indexing="ij"); P=np.stack([2.476+U*.945/.985,.535+S*.445/.475+.055*(U-.5)+.008*np.sin(9*U),U*0],-1); P=settle(U,S,P,lambda x,y: top(x,y)+.013,(2.465,3.44,.50,1.03),200,((2,.12),(3,.08)),12); P=finer(soft(P,1)); U,S=[finer(q[...,None])[...,0] for q in(U,S)]; A,B=shell(P,np.full(U.shape,.0032),U,S,1); return A,B,U,S
def slab(z0,z1,seed):
    """敷布団。丸いふちと、わずかに波うつ輪郭"""
    n,m=120,64; v=np.linspace(-1,1,n); u=np.linspace(-1,1,m); f=lambda q: np.sin(q*math.pi/2)*.35+q*.65; T,U=np.meshgrid(f(v),f(u),indexing="ij"); cx,cy,hx,hy=sum(BX)/2,sum(BY)/2,(BX[1]-BX[0])/2,(BY[1]-BY[0])/2; x,y=U*hx,T*hy; R=.055; ax,ay=np.maximum(np.abs(x)-hx+R,0),np.maximum(np.abs(y)-hy+R,0); d=np.hypot(ax,ay); k=np.where(d>1e-9,np.maximum(ax,ay)/np.maximum(d,1e-9),1); x=np.where(np.abs(x)>hx-R,np.sign(x)*(hx-R+ax*k),x); y=np.where(np.abs(y)>hy-R,np.sign(y)*(hy-R+ay*k),y)
    e=np.where((ax>0)&(ay>0),R-np.maximum(ax,ay),np.minimum(hx-np.abs(x),hy-np.abs(y))); out=1-np.clip(e/.05,0,1); w=.006*wave(x,y,seed,14)*out; x,y=x*(1+w/hx)-np.sign(x)*.004,y*(1+w/hy)-np.sign(y)*.004
    h=np.clip(e/.030,0,1); h=np.sqrt(np.maximum(1-(1-h)**2,0)); c=(z0+z1)/2; H=(z1-z0)/2; px,py=x+cx,y+cy
    pull=np.arctan2(px-2.98,py-2.187); far=np.hypot((px-2.98)/1.7,py-2.187); s=np.maximum(0,np.sin(17*pull+2.2*wave(px,py,seed+1,6)))**2*np.exp(-((far-.23)/.09)**2)*.0050      # 枕から広がる、シーツの引きつれ
    top=c+H*h+(s+crease(x,y,seed+5)*.0035+.0022*wave(x,y,seed+2,12))*h; bot=c-H*h; return np.stack([px,py,top],-1),np.stack([px,py,bot],-1),x,y
def pillow():
    n,m=60,96; g=lambda k: np.sin(np.linspace(-1,1,k)*math.pi/2)*.55+np.linspace(-1,1,k)*.45; V_,U=np.meshgrid(g(n),g(m),indexing="ij"); a,b=.250,.143
    x=U*a*(1-.055*(1-V_**2)*np.abs(U)**3-.0); y=V_*b*(1-.085*(1-np.abs(U)**2.2)*np.abs(V_)**3)                              # 辺は内へ引かれ、角は耳のように残る
    f=(np.maximum(1-np.abs(U)**2.6,0)*np.maximum(1-np.abs(V_)**2.3,0))**.50; lump=.0038*wave(x,y,71,26)+.0030*wave(x,y,72,48)
    dent=np.exp(-((x+.015)/.105)**2-((y+.012)/.082)**2); e=np.minimum((1-np.abs(U))*a,(1-np.abs(V_))*b); q=np.where((1-np.abs(U))*a<(1-np.abs(V_))*b,y,x)
    pleat=np.maximum(0,np.sin(q*118+2.4*wave(x,y,73,20)))**1.5*np.exp(-((e-.020)/.017)**2)*.0052                                   # 縫い目から出る、短いひだ
    t=.064*f; top=t+(lump-.026*dent+pleat+crease(x,y,77)*.004)*np.clip(f*1.6,0,1); r=np.radians(-4.); X,Y=x*math.cos(r)-y*math.sin(r)+2.98,x*math.sin(r)+y*math.cos(r)+2.187; c=BED+.050+.004*np.sin(6*x); low=np.maximum(c-.046*f**.7,BED+.001); return np.stack([X,Y,c+np.maximum(top,0)*1.0+.0006],-1),np.stack([X,Y,low],-1),x,y
def ring(a,b): return np.array([i*b for i in range(a)]+[(a-1)*b+j for j in range(1,b)]+[i*b+b-1 for i in range(a-2,-1,-1)]+[j for j in range(b-2,0,-1)])
def build(name,A,B,U,S,mats,pick=None):
    a,b=U.shape; n=a*b; i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing="ij"); q=(i*b+j).ravel(); q=np.stack([q,q+1,q+b+1,q+b],1)
    R=ring(a,b); s=np.roll(R,-1); F=np.concatenate([q,q[:,::-1]+n,np.stack([R,s,s+n,R+n],1)]); P=np.concatenate([A.reshape(-1,3),B.reshape(-1,3)]); me=bpy.data.meshes.new(name); me.from_pydata(P.tolist(),[],F.tolist()); me.polygons.foreach_set("use_smooth",[True]*len(F)); l=me.uv_layers.new(name="布"); ix=np.empty(len(me.loops),np.int32); me.loops.foreach_get("vertex_index",ix); l.data.foreach_set("uv",np.stack([U,S],-1).reshape(-1,2)[ix%n].astype(np.float32).ravel())
    for m in mats: me.materials.append(m)
    if pick is not None: me.polygons.foreach_set("material_index",pick(S.ravel()[F%n].mean(1),np.arange(len(F))).astype(np.int32))
    me.update(); return me,((A+B)/2).reshape(-1,3)[R]
# ---- 布の色と年月
def cotton(m,kind):
    s=W(m)
    if not s.ok: return 0
    g=s.g; M,sub,add=s.M,s.sub,s.add; uv=s.t.nodes.new("ShaderNodeUVMap"); uv.uv_map="布"; p=s.t.nodes.new("ShaderNodeSeparateXYZ"); s.t.links.new(uv.outputs[0],p.inputs[0]); u,v=p.outputs[0],p.outputs[1]
    if kind=="青":
        s.col=(.158,.222,.275,1); w=g.m("ABSOLUTE",sub(g.m("MODULO",add(u,10.),.062),.031)); s.mul(g.ramp(w,.0165,.0150,.0,.55),(.80,.83,.87)); s.mul(g.ramp(g.m("ABSOLUTE",sub(w,.0215)),.0016,.0006,.0,.42),(1.6,1.48,1.34))      # 織りの縞。濃い帯と、生成りの細い筋
        s.mul(M(g.ramp(s.big,.36,.66),.85),(1.36,1.30,1.20)); s.mul(M(g.ramp(s.up,.5,1.),g.ramp(s.y,1.0,1.9),.45),(1.22,1.17,1.10))                    # 窓の側の日焼け
    elif kind=="白": s.col=(.60,.585,.535,1); s.mul(M(g.ramp(s.big,.42,.66),.6),(.90,.86,.76)); s.mul(M(g.ramp(s.mid,.52,.70),.35),(.88,.83,.72))                    # 衿とシーツの、洗いざらしの黄ばみ
    elif kind=="枕":
        s.col=(.58,.560,.500,1); x,y=sub(s.x,2.965),sub(s.y,2.175); d=add(g.m("SQRT",add(M(x,x),M(M(y,y),1.6))),M(sub(s.mid,.5),.05)); s.mul(M(g.ramp(d,.17,.05),.75),(.88,.80,.66))                                                  # 頭のあたる所の、うすい汗じみ
    else: s.col=(.47,.375,.255,1); s.mul(g.ramp(g.m("ABSOLUTE",sub(g.m("MODULO",add(v,9.975),.475),.2375)),.190,.194,.0,.7),(.66,.60,.55)); s.mul(M(g.ramp(s.big,.40,.66),.5),(1.18,1.16,1.12))      # タオル地。両端に濃い帯
    slub=g.noise(g.vec(M(u,14.),M(v,420.),0.),1,2); slub2=g.noise(g.vec(M(u,420.),M(v,14.),4.),1,2); s.mul(g.ramp(slub,.42,.66,.0,.35),(.82,.83,.84)); s.mul(g.ramp(slub2,.44,.66,.0,.35),(1.16,1.14,1.12))
    s.mul(M(g.ramp(s.z,.045,.004),.5),(.70,.66,.58)); fine=g.noise(g.vec(u,v,0.),700 if kind!="タオル" else 260,2); b=s.t.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.35; b.inputs["Distance"].default_value=.0008 if kind!="タオル" else .0022
    g.put(b.inputs["Height"],add(M(slub,.5),fine)); s.t.links.new(b.outputs[0],s.b.inputs["Normal"]); s.b.inputs["Specular IOR Level"].default_value=.22; s.b.inputs["Sheen Weight"].default_value=.08; s.r=.90; return s.end()
def improve():
    bpy.context.view_layer.update(); D=bpy.data; C=D.collections.get("掛布団・通常"); base=lambda o: o.name.split(".")[0]
    if not C or any(m.name.startswith(NAME) for m in D.meshes): return 0
    top=[o for o in C.all_objects if o.type=="MESH" and base(o)=="掛布"]; pil=[o for o in C.all_objects if o.type=="MESH" and base(o)=="枕"]; collar=next((o for o in C.all_objects if base(o)=="裏返り"),None); mat=[o for o in D.objects if o.type=="MESH" and base(o)=="敷布団" and any(c.name=="FURNITURE" for c in o.users_collection)]
    top.sort(key=lambda o:box(o)[0][1]-box(o)[1][1]); pil.sort(key=lambda o:-box(o)[1][2]); mat.sort(key=lambda o:-box(o)[1][2])
    if len(top)!=2 or len(pil)!=2 or len(mat)!=2: return f"布団の作りが変わりました 掛け{len(top)} 枕{len(pil)} 敷き{len(mat)}"
    a,b=box(mat[0]); a1=box(top[0])
    if max(abs(a[0]-BX[0]),abs(b[0]-BX[1]),abs(a[1]-BY[0]),abs(b[1]-BY[1]),abs(b[2]-BED),abs(a1[0][1]-.504))>.03: return f"布団の場所が変わりました {a} {b}"
    M={}
    for k,o in(("青",top[0]),("白",mat[0]),("枕",pil[0]),("タオル",top[1])):
        m=o.material_slots[0].material.copy(); m.name=NAME+"｜"+k; M[k]=m
        if not cotton(m,k): return "材質の作りが変わりました"
    def put(o,me):
        I=np.array(o.matrix_world.inverted()); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)@I[:3,:3].T+I[:3,3]; me.vertices.foreach_set("co",v.astype(np.float32).ravel()); me.update(); o.modifiers.clear(); o.data=me
        for s,m in zip(o.material_slots,me.materials): s.link="DATA"
    A,B,U,S,L=quilt(); put(top[0],build(NAME+"｜掛け",A,B,U,S,[M["青"],M["白"]],lambda s,i: s>L-.17)[0]); f=grid_of(A)
    A2,B2,U2,S2=towel(f); put(top[1],build(NAME+"｜タオル地",A2,B2,U2,S2,[M["タオル"]])[0]); q=pillow(); me,pr=build(NAME+"｜枕",*q,[M["枕"]]); put(pil[0],me); rim={}
    for o,z0,z1,k in((mat[0],.040,BED,51),(mat[1],.0,.044,61)): me,rim[k]=build(NAME+f"｜敷き{k}",*slab(z0,z1,k),[M["白"]]); put(o,me)
    def line(h,L,r):
        d=h.data.copy(); d.splines.clear(); s=d.splines.new("POLY"); s.points.add(len(L)-1); J=np.array(h.matrix_world.inverted()); L=L@J[:3,:3].T+J[:3,3]; s.points.foreach_set("co",np.c_[L,np.ones(len(L))].astype(np.float32).ravel()); s.use_cyclic_u=True; d.bevel_depth=min(d.bevel_depth or r,r); h.data=d
    n=0
    for o in list(C.all_objects):                                                                                          # 前の形に沿っていた飾りの線と、突き抜けていた白い縁は、集まりから外す
        if base(o)=="割り縫い": line(o,pr,.0016); continue
        if o is pil[1] or o is collar or base(o) in("パイピング","キルティング"):
            for c in list(o.users_collection): c.objects.unlink(o)
            o.use_fake_user=True; n+=1
    for o in list(D.collections["FURNITURE"].all_objects):
        a,b=box(o) if o.type=="CURVE" else (None,None)
        if a and base(o)=="割り縫い" and abs(a[0]-2.442)<.03 and abs(b[1]-2.348)<.03: line(o,rim[51],.0018)
        elif a and(base(o)=="キルティング" or base(o) in("折返し口","織端") and a[0]>2.4 and b[1]<2.5):
            for c in list(o.users_collection): c.objects.unlink(o)
            o.use_fake_user=True; n+=1
    h=0
    for o in D.objects:                                                                                                    # 布団に落ちている種を、新しい面へ下ろす
        if o.name.startswith("暦｜一粒") and any(c.name=="PROP_種" for c in o.users_collection):
            a,b=box(o); x,y=(a[0]+b[0])/2,(a[1]+b[1])/2; F=A.reshape(-1,3); near=np.hypot(F[:,0]-x,F[:,1]-y)<.016
            if near.any() and .2<a[2]<.3: w=o.matrix_world.copy(); w.translation.z+=float(F[near,2].max())-a[2]-.003; o.matrix_world=w; h+=1
    z=D.objects.get("掛布団｜体に沿う形"); same=0
    if z and z.data.uv_layers.active:                                                                                        # 寝ている間の掛け布団も、同じ布に
        l=z.data.uv_layers.active; e=np.empty(len(l.data)*2,np.float32); l.data.foreach_get("uv",e); a,b=box(z); e=e.reshape(-1,2)*np.array([b[0]-a[0],b[1]-a[1]],np.float32); t=z.data.uv_layers.new(name="布"); t.data.foreach_set("uv",e.ravel())
        for i,m in enumerate((M["青"],M["白"])):
            if i<len(z.data.materials): z.data.materials[i]=m; same+=1
    return f"掛け 1、タオル地 1、枕 1、敷き 2、外した線など {n}、種 {h}、寝る場面の布 {same}、高さ {A[...,2].max():.3f}、横 {A[...,0].min():.3f}〜{A[...,0].max():.3f}"
