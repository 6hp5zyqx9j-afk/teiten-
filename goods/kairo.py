"""使い終わったカイロの山。電子レンジの上の、藍色の塗りがはげた小さなブリキの盆に、2日ごとに 1、3、5、8 個とたまり、9日目にまとめて捨てられる。
   使ったあとの中身は固まって、でこぼこになる。袋のふちは平たく押さえてあり、下の物の形に沿って少し垂れる。
   表は朱色の絵（文字なし）、裏は無地。貼る型の裏には、のりの帯が3本残る。色は頂点ごとに塗る。
   出るのは 2027-01-06 から24日ごとの8日間。みかんの皮（12日ごとの3日間）とは重ならない。
   天板の本当の高さは 1.514。これより低いと、盆の底が消える"""
import math,random

RULES=[{"type":"prop","name":"PROP_カイロ_1","stages":[f"PROP_カイロ_{k}" for k in range(1,5)],"stage_days":2,"season":"冬","cycle":[24,8],"start":"2026-12-13"}]
TRY=[("2027-01-08","c4_empty_day",240,""),("2027-01-12","c4_empty_day",240,""),("2027-01-13","c2_empty_lit",410,"")]
CX,CY,TOP=.50,-2.44,1.5141; R=.099; COUNT=(1,3,5,8)
#    横、奥、回転（度）、種類（0 貼らない・表、1 貼らない・裏、2 貼る型・裏、3 小さい型・表）
PILE=((-.012,.010,14,0),(.020,-.016,-38,2),(-.014,-.020,71,0),(.016,.022,8,1),(-.030,.014,-62,3),(.012,-.010,33,0),(.032,.010,-80,3),(-.012,.004,-17,0))

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def grid(n,m): return [(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]
CLOTH=(.52,.49,.42); POWDER=(.27,.255,.235); RUST=(.27,.125,.045); RED=(.43,.038,.016); PEACH=(.52,.17,.06); GLUE=(.43,.37,.25)

class Ground:
    """積もっている物の上の面の高さ（2.5mm の目）。置くたびに高くなる"""
    def __init__(s):
        import numpy as np
        s.np=np; s.h=.0025; s.n=112; a=(np.arange(s.n)-s.n/2)*s.h; X,Y=np.meshgrid(a,a,indexing="ij"); d=np.hypot(X,Y); s.H=np.where(d<R+.002,.0012,0.)+np.where(abs(d-R)<.003,.0085,0.)
    def soft(s,x,y,c,n,A,B):
        """袋の下の面。中身が固まっているので、ほぼ平らな板のまま傾いて乗り、ふちだけ少し垂れる"""
        np=s.np; G=s.H.copy()
        for _ in range(5): P=np.pad(G,1,mode="edge"); G=np.maximum.reduce([P[1:-1,1:-1],P[2:,1:-1],P[:-2,1:-1],P[1:-1,2:],P[1:-1,:-2]])
        for _ in range(110): P=np.pad(G,1,mode="edge"); G=(P[1:-1,1:-1]*2+P[2:,1:-1]+P[:-2,1:-1]+P[1:-1,2:]+P[1:-1,:-2])/6
        a=(np.arange(s.n)-s.n/2)*s.h; X,Y=np.meshgrid(a,a,indexing="ij"); U,V=(X-x)*c+(Y-y)*n,-(X-x)*n+(Y-y)*c; q=(abs(U)<A)&(abs(V)<B); M=np.stack([X[q],Y[q],np.ones(q.sum())],1); k=np.linalg.lstsq(M,s.H[q],rcond=None)[0]; L=k[0]*.8*X+k[1]*.8*Y
        L=L+np.quantile(s.H[q]-L[q],.93); return np.maximum(s.H,L*.72+G*.28)
    def at(s,G,x,y):
        i=min(max(x/s.h+s.n/2,0),s.n-1.001); j=min(max(y/s.h+s.n/2,0),s.n-1.001); a,b=int(i),int(j); u,v=i-a,j-b
        return float((G[a,b]*(1-u)+G[a+1,b]*u)*(1-v)+(G[a,b+1]*(1-u)+G[a+1,b+1]*u)*v)
    def pile(s,x,y,z):
        a,b=x/s.h+s.n/2,y/s.h+s.n/2
        for i in(int(a),int(a)+1):
            for j in(int(b),int(b)+1):
                if 0<=i<s.n and 0<=j<s.n: s.H[i,j]=max(s.H[i,j],z)

def pack(g,seed,x,y,turn,kind):
    r=random.Random(seed*7+3); f=[r.uniform(0,6.28) for _ in range(8)]; small=kind==3; A,B=(.046,.034) if small else (.063,.046); hem=.0055; n,m=(44,32) if small else (62,46); c,s=math.cos(math.radians(turn)),math.sin(math.radians(turn)); G=g.soft(x,y,c,s,A,B)
    lumps=[(r.uniform(-.75,.75)*A,r.uniform(-.7,.7)*B,r.uniform(.005,.010),r.uniform(.0022,.0050)) for _ in range(20)]; lean=r.uniform(-.35,.35),r.uniform(-.35,.35)      # 中身のかたより
    stain=[(r.choice((-1,1))*A*r.uniform(.55,.95),r.uniform(-.9,.9)*B,r.uniform(.006,.015)) for _ in range(2)]; age=r.uniform(.1,.9)
    def P(i,j):
        U,V=2*i/n-1,2*j/m-1; X=U*A*(1-.018*(1-V*V)*abs(U)); Y=V*B*(1-.022*(1-U*U)*abs(V))                                                 # ふくらんだ分、辺がへこむ
        X+=.0007*math.sin(9*V+f[0]); Y+=.0008*math.sin(11*U+f[1]); return X,Y,x+X*c-Y*s,y+X*s+Y*c
    def fill(X,Y):
        """中身の厚み。ふちの押さえた所は 0"""
        e=min(A-hem-abs(X),B-hem-abs(Y)); k=step(0,.010,e)**.7; t=.0062*(1+lean[0]*X/A+lean[1]*Y/B)
        t+=sum(h*math.exp(-((X-a)**2+(Y-b)**2)/(w*w)) for a,b,w,h in lumps); t+=.0006*math.sin(260*X+f[2]+90*Y)*math.sin(240*Y+f[3]); return max(0,t)*k*(.8 if small else 1),e
    k_=lambda e:step(.001,.006,e)
    def color(X,Y,t,e,face):
        col=lerp(CLOTH,POWDER,.08+.62*step(.0065,.0125,t)*(.7+.3*math.sin(300*X+170*Y+f[4]))+.16*k_(e))                                          # 黒い粉が布ごしに透ける
        U,V=X/A,Y/B
        if face==2 and abs(V)<.80:
            on=max(1-step(.10,.13,abs(U-a)) for a in(-.58,0,.58)); col=lerp(col,lerp(GLUE,(.20,.18,.16),.5*(.5+.5*math.sin(330*Y+f[6]))),.75*on)   # のりの帯。毛ぼこりで黒ずむ
        for a,b,w in stain: col=lerp(col,RUST,.62*age*math.exp(-((X-a)**2+(Y-b)**2)/(w*w))*(.7+.3*math.sin(700*X+500*Y)))
        col=lerp(col,(.30,.22,.14),.40*math.exp(-(e/.0022)**2)); return col if e>-.0006 else tuple(v*(.93+.07*math.cos(1500*(X+Y))) for v in col)   # ふちの押さえの筋
    def ink(X,Y):
        """朱色の丸い四角と、白く抜いた湯気の線。0.5 より上が刷った所。境目は材質でくっきりさせる"""
        if kind not in(0,3): return 0
        U,V=X/A,Y/B; e=.055*(1-(abs(U)/.72)**4-(abs(V)/.60)**4)
        for a in(-.32,0,.32): e=min(e,math.hypot(max(0,abs(V)-.36)*B,(U-a-.07*math.sin(7*V))*A)-.0042)
        return max(0,min(1,.5+e*50))
    v=[]; col=[]; new=[]; edge={}
    for i in range(n+1):
        for j in range(m+1):
            X,Y,a,b=P(i,j); t,e=fill(X,Y); rim=.0014*step(.012,-.004,e) if e>0 else .0014; z=g.at(G,a,b)+rim+t*.96+.0006+.0007*math.sin(14*(X/A)+f[7])*(e<0)
            v.append((CX+a,CY+b,TOP+z)); new.append((a,b,z)); col.append((*color(X,Y,t,e,kind),ink(X,Y)));
            if i in(0,n) or j in(0,m): edge[i,j]=z
    F=grid(n,m); k0=len(v); N,M=n//2,m//2                                       # 下の面は半分の細かさ
    for i in range(N+1):
        for j in range(M+1):
            X,Y,a,b=P(2*i,2*j); t,e=fill(X,Y); z=edge[2*i,2*j]-.0005 if (2*i,2*j) in edge else g.at(G,a,b)+.0004+.0010*(1-step(0,.012,e)); v.append((CX+a,CY+b,TOP+z)); col.append(lerp(CLOTH,POWDER,.25))
    F+=[tuple(k0+q for q in reversed(p)) for p in grid(N,M)]
    B_=[(i,0) for i in range(0,n,2)]+[(n,j) for j in range(0,m,2)]+[(i,m) for i in range(n,0,-2)]+[(0,j) for j in range(m,0,-2)]
    top=lambda p:p[0]*(m+1)+p[1]; low=lambda p:k0+p[0]//2*(M+1)+p[1]//2
    for p,q in zip(B_,B_[1:]+B_[:1]): h=((p[0]+q[0])//2,(p[1]+q[1])//2); F.append((top(p),low(p),low(q),top(q),top(h)))                         # ふちの厚み
    for a,b,z in new: g.pile(a,b,z)
    return "カイロ小" if small else "カイロ",v,F,col,True

def lid():
    """小さなブリキの盆。藍色の塗りがふちからはげて、さびている"""
    r=random.Random(2); prof=[(.0005,.0010),(.03,.0010),(.06,.0010),(.080,.0010),(.088,.0011),(.0925,.0016),(.0950,.0032),(.0962,.0062),(.0968,.0092),(.0980,.0103),(.0994,.0100),(.0998,.0088),(.0994,.0060),(.0984,.0030),(.0968,.0006),(.0940,.0001)]; m=112; v=[]; col=[]
    for i,(d,z) in enumerate(prof):
        for j in range(m+1):
            a=2*math.pi*j/m; q=d*(1+.004*math.cos(2*a+.6)+.003*math.exp(-((a-3.9)/.10)**2)*-6*(i>5)); w=.5+.28*math.sin(3*a+1)+.22*math.sin(11*a+2.2)+.12*math.sin(29*a); C=lerp((.030,.062,.115),(.050,.085,.125),.5+.5*math.sin(5*a+60*d))
            if i in(8,9,10): C=lerp(C,(.33,.30,.25),step(.25,.6,w))
            C=lerp(C,RUST,step(.62,.92,w)*(.85 if i in(5,6,9,10,13,14) else .55 if i>4 else 0)); v.append((CX+q*math.cos(a),CY+q*math.sin(a),TOP+z)); col.append(tuple(k*r.uniform(.92,1.05) for k in C))
    return "ブリキの盆",v,grid(len(prof)-1,m),col,True

def parts():
    D={}
    for k,n in enumerate(COUNT): g=Ground(); D[f"PROP_カイロ_{k+1}"]=[lid()]+[pack(g,i,*p) for i,p in enumerate(PILE[:n])]
    return D

def build():
    import bpy,fittings as F
    def paint(n,rough,metal=0):
        m=F.mat("カイロ｜"+n,(.5,.5,.45),rough,metal,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if not b.inputs["Base Color"].links:
            a=T.nodes.new("ShaderNodeAttribute"); a.attribute_name="色"; T.links.new(a.outputs["Color"],b.inputs["Base Color"])
            if n.startswith("布"):                                          # しるしが 0.5 より上なら、朱色を重ねる。古びて少しかすれる
                e=T.nodes.new("ShaderNodeMapRange"); e.inputs[1].default_value,e.inputs[2].default_value,e.inputs[4].default_value=.48,.53,.90; T.links.new(a.outputs["Alpha"],e.inputs[0]); w=T.nodes.new("ShaderNodeMix"); w.data_type="RGBA"; T.links.new(e.outputs[0],w.inputs[0]); T.links.new(a.outputs["Color"],w.inputs[6]); w.inputs[7].default_value=(*(PEACH if "小" in n else RED),1); T.links.new(w.outputs[2],b.inputs["Base Color"])
        return m
    for k,L in parts().items():
        c=F.coll(k)
        for n,v,f,col,smooth in L:
            me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); at=me.color_attributes.new("色","FLOAT_COLOR","POINT")
            for i,q in enumerate(col): at.data[i].color=(*q,0)[:4]
            F.put(n,me,paint("布"+n[3:],.88) if n[:3]=="カイロ" else paint("缶",.42,.35),c,smooth)
