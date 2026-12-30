"""居間のこたつの掛け布団。薄い布が星の形に張り、すそが畳から浮いて、柄が伸びていたのを、綿の入った厚い布団にする。1枚の布を天板の下からたらして落ち方を計算し、角のだぶつきと、畳に着くすそを作る。綿の厚み、とじ目のくぼみ、丸いすそ、織りの格子柄、使った年月も付ける。物の名前と入れ物、大きさと場所はそのまま。すそから赤い光を漏らしていた灯は、布団の中へ入れる"""
import bpy,os,runpy,math
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); V=runpy.run_path(os.path.join(HERE,"120_beranda.py")); W,box=V["W"],V["box"]
NAME="201｜綿入れのこたつ掛け"; HALF=.69; FLAT=.392; TOP=.2985; EDGE=.283; REST=.026; CELL=.235; ROUND=.30; EASE=.50; WAD=.0255
# ---- 形の計算（部屋の座標から、こたつの真ん中を引いた位置で考える）
def wave(x,y,seed,k):
    r=np.random.RandomState(seed); s=0
    for _ in range(7): a=r.uniform(0,2*math.pi); f=k*r.uniform(.6,1.6); s=s+np.sin((x*math.cos(a)+y*math.sin(a))*f+r.uniform(0,6.28))
    return s/3.2
def cloth(N):
    """角の丸い、正方形の布の上の位置"""
    g=np.linspace(-HALF,HALF,N); U,T=np.meshgrid(g,g,indexing="ij"); R=ROUND; c=HALF-R; q=[np.maximum(np.abs(k)-c,0) for k in(U,T)]; d=np.hypot(*q); k=np.where(d>1e-9,np.maximum(*q)/np.maximum(d,1e-9),1)
    return [np.sign(a)*np.where(np.abs(a)>c,c+b*k,np.abs(a)) for a,b in zip((U,T),q)]
def keep(P):
    """まわりの物の手前で止める。テレビ台、空き瓶、屑籠、座布団"""
    x,y=P[...,0],P[...,1]; g=.024
    np.clip(x,-.548+g,.560-g,out=x); np.clip(y,-.565+g,.565-g,out=y)
    k=(x<-.465+g)&(y>.38-g); a=k&((-.465+g-x)<(y-.38+g)); x[a]=-.465+g; y[k&~a]=.38-g
    k=(x<-.375+g)&(y<-.50+g); a=k&((-.375+g-x)<(-.50+g-y)); x[a]=-.375+g; y[k&~a]=-.50+g
    k=(x<-.17)&(y>.525-g); y[k]=.525-g
    k=(x>.503-g)&(np.abs(y)<.285); x[k]=.503-g
def ease(A,B):
    """2点のあいだの布の長さ。角では、綿の入った布がぐるりの向きに縮んで馴染むので、その向きだけ短くする"""
    d=(B-A)[...,:2]; m=(A+B)[...,:2]/2; q=np.maximum(np.abs(m)-FLAT+.03,0)*np.sign(m); r=np.hypot(q[...,0],q[...,1]); on=np.clip(np.minimum(np.abs(q[...,0]),np.abs(q[...,1]))/.05,0,1); e=q/np.maximum(r,1e-6)[...,None]; along=(d*e).sum(-1); across=d[...,1]*e[...,0]-d[...,0]*e[...,1]
    return np.sqrt(along**2+(across*(1-(1-EASE)*on))**2)
def fall(N=69,steps=750,turn=.020,off=(-.006,-.016),seed=5):
    U,T=cloth(N); c,s=math.cos(turn),math.sin(turn); P=np.stack([U*c-T*s+off[0],U*s+T*c+off[1],np.full_like(U,EDGE)],-1); P0=P.copy(); pin=np.maximum(np.abs(P[...,0]),np.abs(P[...,1]))<FLAT; P[...,2]+=np.where(pin,0,.004*wave(U,T,seed,9)); C=[]
    for i,j,k,both in((1,0,.42,1),(0,1,.42,1),(1,1,.22,1),(1,-1,.22,1),(3,0,.10,0),(0,3,.10,0),(6,0,.10,0),(0,6,.10,0),(3,3,.06,0),(3,-3,.06,0)):      # 縦横と斜めの糸。長い組は、縮むときだけ突っぱる綿の張り
        a=(slice(0,N-i),slice(max(0,-j),N-max(0,j))); b=(slice(i,N),slice(max(0,j),N+min(0,j))); C.append((a,b,ease(P0[a],P0[b]),k,both))
    w=(~pin)[...,None].astype(float); v=np.zeros_like(P); dt=.012
    for it in range(steps):
        Q=P.copy(); v[...,2]-=9.8*dt; v*=.90; h=P[...,:2]*(np.abs(P[...,:2])>FLAT-.03); v[...,:2]+=h/np.maximum(np.hypot(h[...,0],h[...,1]),.1)[...,None]*dt*9.*max(0.,1-it/(steps*.7))      # 人が、すそを外へ引いて広げる
        P=P+v*dt*w
        for _ in range(8):
            D=np.zeros_like(P)
            for a,b,L,k,both in C:
                e=P[b]-P[a]; l=np.sqrt((e*e).sum(-1))+1e-9; f=(l-L)/l; f=f if both else np.minimum(f,0); e*=(f*k)[...,None]; D[a]+=e; D[b]-=e
            P=P+D*w*.30; x,y,z=P[...,0],P[...,1],P[...,2]; np.maximum(z,REST,out=z); r=np.maximum(np.abs(x),np.abs(y)); m=(r<FLAT+.004)&(z<EDGE)&~pin; k=np.where(m,(FLAT+.004)/np.maximum(r,1e-6),1); h=np.abs(x)>=np.abs(y); x*=np.where(h,k,1); y*=np.where(h,1,k); keep(P); P[pin]=P0[pin]
        v=(P-Q)/dt; v[P[...,2]<REST+.001]*=.40
    return P
def finer(A):
    """升目を2倍に細かくする。なめらかな曲線でつなぐ"""
    for ax in(0,1):
        A=np.moveaxis(A,ax,0); p=np.concatenate([2*A[:1]-A[1:2],A,2*A[-1:]-A[-2:-1]]); m=(9*(A[:-1]+A[1:])-p[:-3]-p[3:])/16; B=np.empty((2*len(A)-1,*A.shape[1:])); B[::2]=A; B[1::2]=m; A=np.moveaxis(B,0,ax)
    return A
def soft(P,n):
    for _ in range(n): q=np.pad(P,((1,1),(1,1),(0,0)),mode="edge"); s=(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:]+4*P)/8; s[0],s[-1],s[:,0],s[:,-1]=P[0],P[-1],P[:,0],P[:,-1]; P=s
    return P
def normal(P): a=np.gradient(P,axis=0); b=np.gradient(P,axis=1); n=np.cross(a,b); return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
def stitch(U,T):
    """とじ目までの長さ。縦と横のとじ目を、布の上に入れる"""
    return np.minimum(*[np.abs((k/CELL+.5)%1-.5)*CELL for k in(U+.13,T+.13)])
def quilt():
    P=finer(soft(fall(),2)); N=len(P); g=[finer(k[...,None])[...,0] for k in cloth((N+1)//2)]; U,T=g; n=normal(P); r=np.maximum(np.abs(P[...,0]),np.abs(P[...,1])); q=np.maximum(np.abs(U)-(HALF-ROUND),0),np.maximum(np.abs(T)-(HALF-ROUND),0)
    e=np.where((q[0]>0)&(q[1]>0),ROUND-np.hypot(*q),HALF-np.maximum(np.abs(U),np.abs(T))); e=np.maximum(e,0)                         # 布のふちまでの長さ
    puff=1-np.exp(-(stitch(U,T)/.030)**2); t=WAD*(.46+.54*puff)*(1+.10*wave(U,T,21,15)); hem=np.clip(e/.026,0,1); t=t*np.sqrt(np.maximum(0,1-(1-hem)**2)); out=np.clip((r-FLAT)/.045,0,1); out=out*out*(3-2*out); t=.0004+t*np.where(P[...,2]<EDGE-.012,np.maximum(out,.6),out)
    P=P.copy(); lift=np.clip((FLAT-.004-r)/.035,0,1); P[...,2]+=(TOP-EDGE)*lift*lift*(3-2*lift); a,b=P+n*t[...,None],P-n*t[...,None]*.92; under=r<FLAT-.002
    for k in(a,b): k[...,2]=np.maximum(k[...,2],.0012); k[...,2]=np.where(under,np.minimum(k[...,2],.2988),k[...,2])
    return a,b,U,T,e,P
def rim(N): return np.array([i*N for i in range(N)]+[(N-1)*N+j for j in range(1,N)]+[i*N+N-1 for i in range(N-2,-1,-1)]+[j for j in range(N-2,0,-1)])
# ---- 色と年月
def dye(m,c):
    """織りの格子。緑がかった藍の地に、紺の太い帯と、生成と小豆色の細い筋。布の上の位置（m）で決めるので、ひだに沿って曲がる"""
    s=W(m)
    if not s.ok: return 0
    g=s.g; M,sub,add=s.M,s.sub,s.add; uv=s.t.nodes.new("ShaderNodeUVMap"); uv.uv_map="布"; p=s.t.nodes.new("ShaderNodeSeparateXYZ"); s.t.links.new(uv.outputs[0],p.inputs[0]); u,v=p.outputs[0],p.outputs[1]; Q=g.vec(u,v,0.); wob=sub(s.mid,.5)
    def bar(a,at,w): return g.ramp(g.m("ABSOLUTE",sub(g.m("MODULO",add(a,10.),.195),at)),w+.0012,w-.0012)
    twill=g.m("GREATER_THAN",g.m("SINE",M(add(u,v),1500.)),0.)                                                                 # 縦糸と横糸が、かわるがわる表に出る
    s.col=(.060,.135,.128,1)
    for a,on in((u,twill),(v,sub(1.,twill))):
        on=add(M(on,.55),.22)
        for at,w,k in((.050,.028,(.020,.036,.062)),(.128,.0032,(.46,.42,.31)),(.143,.0032,(.46,.42,.31)),(.172,.0065,(.23,.050,.042))): s.mix(M(bar(a,at,w),on),k)
    slub=g.noise(g.vec(M(u,16.),M(v,520.),0.),1,2); slub2=g.noise(g.vec(M(u,520.),M(v,16.),4.),1,2); s.mul(g.ramp(slub,.40,.66,.0,.5),(.74,.76,.78)); s.mul(g.ramp(slub2,.42,.66,.0,.5),(1.28,1.25,1.20))      # 糸の太さのむら
    x,y=sub(s.x,c[0]),sub(s.y,c[1]); r=g.m("MAXIMUM",g.m("ABSOLUTE",x),g.m("ABSOLUTE",y)); far=sub(s.big,.5)
    s.mul(M(g.ramp(add(r,M(far,.05)),.475,.40),.75),(1.42,1.36,1.26))                                                        # 天板のきわの、すれて白っぽい所
    sit=M(g.ramp(add(x,M(far,.10)),.36,.47),g.ramp(g.m("ABSOLUTE",y),.34,.10)); s.mul(M(sit,.7),(1.30,1.25,1.16))                    # いつも足を入れる側
    s.mul(M(g.ramp(add(s.z,M(wob,.03)),.055,.004),.65),(.62,.58,.52))                                                         # すそのほこり
    s.mul(M(g.ramp(s.big,.40,.66),.45),(.84,.82,.76)); s.mul(M(g.ramp(s.up,.4,1.),.18),(1.20,1.18,1.14))
    b=s.t.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.30; b.inputs["Distance"].default_value=.0009; g.put(b.inputs["Height"],add(M(slub,.8),M(g.noise(Q,260,2),.6))); s.t.links.new(b.outputs[0],s.b.inputs["Normal"])
    s.b.inputs["Specular IOR Level"].default_value=.25; s.b.inputs["Sheen Weight"].default_value=.10; s.r=.88; return s.end()
def improve():
    bpy.context.view_layer.update(); C=bpy.data.collections.get("SEASON_WINTER"); o=next((o for o in C.all_objects if o.type=="MESH" and o.name.split(".")[0]=="こたつ布団"),None) if C else None; core=next((k for k in bpy.data.objects if k.name.split(".")[0]=="こたつ・天板芯"),None)
    if not o or not core or NAME in bpy.data.meshes: return 0
    a,b=box(core); c=np.array([(a[0]+b[0])/2,(a[1]+b[1])/2,0]); f=a[2]-.299
    if max(abs(c[0]-1.04),abs(c[1]-.91),abs(f))>.02: return f"こたつの場所が変わりました {c} {f:.3f}"                                      # まわりの物との間合いが、変わってしまう
    A,B,U,T,e,mid=quilt(); N=len(A); n=N*N; R=rim(N); I=np.array(o.matrix_world.inverted()); P=np.concatenate([A.reshape(-1,3),B.reshape(-1,3)])+c; P=P@I[:3,:3].T+I[:3,3]
    i,j=np.meshgrid(np.arange(N-1),np.arange(N-1),indexing="ij"); q=(i*N+j).ravel(); q=np.stack([q,q+N,q+N+1,q+1],1); s=np.roll(R,-1); F=np.concatenate([q,q[:,::-1]+n,np.stack([s,R,R+n,s+n],1)])
    old=o.data; me=bpy.data.meshes.new(NAME); me.from_pydata(P.tolist(),[],F.tolist()); me.polygons.foreach_set("use_smooth",[True]*len(F)); l=me.uv_layers.new(name="布"); ix=np.empty(len(me.loops),np.int32); me.loops.foreach_get("vertex_index",ix); l.data.foreach_set("uv",np.stack([U,T],-1).reshape(-1,2)[ix%n].astype(np.float32).ravel())
    m=old.materials[0]; k=m.copy(); k.name=NAME+"｜"+m.name; ok=dye(k,c); me.materials.append(k if ok else m); me.update(); o.modifiers.clear(); o.data=me; o.material_slots[0].link="DATA"; o.material_slots[0].material=me.materials[0]
    t=0; line=((A+B)/2).reshape(-1,3)[R]+c                                                                                  # ふちの玉縁を、新しいすそへ沿わせる
    for h in C.all_objects:
        if h.type!="CURVE" or h.name.split(".")[0]!="布団の玉縁": continue
        d=h.data.copy(); d.name=NAME+"｜玉縁"; d.splines.clear(); s=d.splines.new("POLY"); s.points.add(len(line)-1); J=np.array(h.matrix_world.inverted()); L=line@J[:3,:3].T+J[:3,3]; s.points.foreach_set("co",np.c_[L,np.ones(len(L))].astype(np.float32).ravel()); s.use_cyclic_u=True; d.bevel_depth=min(d.bevel_depth or .004,.0045); h.data=d; t+=1
    n=0                                                                                                                      # 前の布団のすき間から赤い光を漏らしていた灯。すそが畳に着いたので、布団の中へ入れる
    for h in bpy.data.objects:
        if h.type=="LIGHT" and h.name.split(".")[0]=="裾の透過":
            w=h.matrix_world.copy(); w.translation.x=c[0]+(w.translation.x-c[0])*.55; w.translation.y=c[1]+(w.translation.y-c[1])*.55; h.matrix_world=w; n+=1
    lo,hi=P.min(0),P.max(0); return f"掛け布団 1（柄 {ok}）、玉縁 {t}、中へ入れた灯 {n}、範囲 {np.round(lo,3).tolist()}〜{np.round(hi,3).tolist()}"
