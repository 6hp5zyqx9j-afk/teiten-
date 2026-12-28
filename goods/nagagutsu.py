"""干した長靴。ベランダの室外機の上に、梨の足に合う小さなゴム長が1足。口に丸めた新聞紙を詰めてある。
   片方は胴がくたびれて傾いている。色は頂点ごとに塗る（色あせた赤、乾いた泥はね、すれた爪先）。
   出るのは 2026-12-22 から11日ごとの、晴れた日（1-13、1-24、2-4 など）。TRY もその日に合わせる。
   はじめの黄色は、日なたで白く飛んで室外機に溶けた。昼のベランダには濃い色を使う。
   晴れた日の夜も出たままになる。
   手前（X2.69〜3.14）は、ベランダの猫が香箱で座る場所。長靴は奥の X3.15〜3.43 に置く。X3.435 から先は配管"""
import math,random

RULES=[{"type":"prop","name":"PROP_干した長靴","weather":"晴れ","cycle":[11,1]}]
TRY=[("2027-01-13","c3_empty_day",240,""),("2027-01-24","c3_empty_day",200,""),("2027-02-04","c3_empty_lit",410,"")]
TOP=.6712; H=.196                                                     # 室外機の上の面、長靴の高さ
RUB=(.225,.016,.013); SUN=(.27,.045,.032); SOLE=(.23,.17,.10); MUD=(.25,.18,.115); LINE=(.55,.50,.40)

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def grid(n,m): return [(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]
def curve(K,z):
    """点の並び K=[(z, 値)] をなめらかにつなぐ"""
    for i in range(len(K)-1):
        if z<=K[i+1][0]:
            g=lambda q:(K[min(len(K)-1,q+1)][1]-K[max(0,q-1)][1])/(K[min(len(K)-1,q+1)][0]-K[max(0,q-1)][0]); a,b=K[i],K[i+1]; h=b[0]-a[0]; t=max(0,(z-a[0])/h); return a[1]*(2*t**3-3*t*t+1)+g(i)*h*(t**3-2*t*t+t)+b[1]*(3*t*t-2*t**3)+g(i+1)*h*(t**3-t*t)
    return K[-1][1]
FRONT=[(0,.098),(.012,.101),(.024,.100),(.036,.092),(.046,.076),(.054,.056),(.064,.040),(.080,.031),(.110,.029),(.196,.036)]      # かかとの軸から前へ
BACK=[(0,.045),(.012,.047),(.035,.045),(.060,.040),(.085,.038),(.120,.041),(.196,.046)]
WIDE=[(0,.035),(.012,.037),(.030,.036),(.050,.033),(.070,.032),(.100,.033),(.196,.040)]

def boot(seed,x,y,turn,side,slump):
    r=random.Random(seed); f=[r.uniform(0,6.28) for _ in range(9)]; m=112; out=[]; ct,st=math.cos(turn),math.sin(turn)
    spots=[(r.uniform(-math.pi,math.pi),.012+.085*r.random()**1.7,r.uniform(.0014,.0040)) for _ in range(34)]
    def shape(a,z,grow=0):
        c,s=math.cos(a),math.sin(a); F,B,W=curve(FRONT,z)+grow,curve(BACK,z)+grow,curve(WIDE,z)+grow
        foot=1-step(.045,.075,z); Y=(F if c>0 else B)*c; w=W*(1-(.10*step(0,.8,-c)-.10*math.sin(math.pi*max(0,c)))*foot); X=w*(abs(s)**.86)*(1 if s>0 else -1)+side*foot*.010*max(0,c)**2      # 爪先は内がわへ寄る
        k=step(.055,.075,z)*(1-step(.105,.135,z)); q=.0030*k*(math.sin(z*330+1.4*math.sin(a+f[0]))*(.55+.45*math.cos(a*1.0+f[1])))      # 足首のしわ
        q+=.0016*step(.09,.196,z)*math.sin(2*a+f[2])+.0007*math.sin(3*a+f[3]+40*z); e=math.hypot(X,Y) or 1; X+=X/e*q; Y+=Y/e*q
        t=step(.075,.196,z)*(z-.075); return X+slump[0]*t*1.0,Y+slump[1]*t,z-(abs(slump[0])+abs(slump[1]))*.35*t*max(0,(X*slump[0]+Y*slump[1])/.04)
    def world(p): return x+p[0]*ct-p[1]*st,y+p[0]*st+p[1]*ct,TOP+p[2]
    def paint(a,z):
        c=lerp(RUB,SUN,.30+.25*math.sin(a+f[4])+.35*step(.10,.196,z)); c=lerp(c,(.09,.010,.010),.35*step(.055,.08,z)*(1-step(.10,.13,z))*(.5+.5*math.sin(z*330+1.4*math.sin(a+f[0])+2.6)))      # しわの谷の黒ずみ
        c=lerp(c,(.40,.16,.11),.55*step(.75,1,math.cos(a))*step(.012,.02,z)*(1-step(.036,.05,z)))                    # すれて白けた爪先
        edge=.019+.007*math.sin(2*a+f[5])+.004*math.sin(7*a+f[6])+.002*math.sin(19*a+f[7]); c=lerp(c,MUD,.80*(1-step(edge-.005,edge+.006,z)))
        for b,h,w in spots:
            g=abs((a-b+math.pi)%(2*math.pi)-math.pi)*.042; d=math.hypot(g,(z-h)*.75)
            if d<w: c=lerp(c,MUD,.75*(1-step(w*.6,w,d)))
        return tuple(q*(.95+.08*r.random()) for q in c)
    # 胴。外がわ、丸めた口、内がわの布
    n=110; v=[]; col=[]
    for i in range(n+1):
        z=.009+(H-.009)*i/n; g=.0012*step(.186,.189,z)+.0010*(step(.150,.152,z)-step(.158,.160,z))
        for j in range(m+1): a=2*math.pi*j/m; v.append(world(shape(a,z,g))); k=paint(a,z); col.append(lerp(k,(.13,.012,.012),.45*(z>.186))) 
    out.append(("長靴のゴム",v,grid(n,m),col,True)); v=[]; col=[]
    for i in range(7):
        b=math.pi*i/6
        for j in range(m+1): a=2*math.pi*j/m; p=shape(a,H,.0012-.0021*(1-math.cos(b))); v.append(world((p[0],p[1],p[2]+.0021*math.sin(b)))); col.append(lerp(SUN,(.13,.012,.012),.35))
    out.append(("長靴のゴム",v,grid(6,m),col,True)); v=[]; col=[]
    for i in range(21):
        z=H-.120*i/20
        for j in range(m+1): a=2*math.pi*j/m; v.append(world(shape(a,z,-.0030))); col.append(lerp(LINE,(.20,.17,.13),.25+.6*i/20))
    out.append(("長靴の布",v,[q[::-1] for q in grid(20,m)],col,True))
    # 底。少し張り出した厚い底と、かかとの段
    v=[]; col=[]; Z=[(0,-.004),(0,.0012),(.0012,.0024),(.0085,.0026),(.0102,.0014),(.0104,-.003)]
    for z,g in Z:
        for j in range(m+1): a=2*math.pi*j/m; p=shape(a,.010,g); lift=.0035*step(.055,.105,p[1])+(.0022 if z<.001 and -.012<p[1]<.018 else 0); v.append(world((p[0],p[1],z+lift))); col.append(lerp(SOLE,MUD,.45+.35*math.sin(3*a+f[8])*r.random()+.2*r.random()))
    out.append(("長靴のゴム",v,grid(len(Z)-1,m)+[tuple(range(m-1,-1,-1))],col,False))
    # 詰めた新聞紙。しわくちゃの玉。口から少しはみ出す
    p0=shape(0,H); p1=shape(math.pi,H); cx,cy=slump[0]*(H-.075),(p0[1]+p1[1])/2
    for k in range(3):
        n,mm=44,72; R=(.031,.021,.019)[k]; ox,oy,oz=((0,0,-.008),(.011*side,.014,.011),(-.012*side,-.012,.010))[k]; D=[]
        for _ in range(22): u=r.uniform(-1,1); a=r.uniform(0,6.28); q=math.sqrt(1-u*u); D.append((q*math.cos(a),q*math.sin(a),u,r.uniform(.66,1.0)))
        v=[]; col=[]; ta=r.uniform(0,6.28)
        for i in range(n+1):
            t=math.pi*i/n
            for j in range(mm+1):
                a=2*math.pi*(j%mm)/mm; d=(math.sin(t)*math.cos(a),math.sin(t)*math.sin(a),math.cos(t)); L=sorted(h/max(.05,sum(d[q]*N[q] for q in range(3))) if sum(d[q]*N[q] for q in range(3))>.05 else 9 for *N,h in D); e=min(1.12,L[0]); g=L[1]-L[0]      # 平らな面で切った玉。面の境が折り目
                e*=1+.06*math.sin(11*d[0]+7*d[1]+k)*math.sin(9*d[2]+5*d[1]); v.append(world((cx+ox+R*e*d[0],cy+oy+R*e*d[1]*1.05,H+oz+R*e*d[2]*.85)))
                w=d[0]*math.cos(ta)+d[1]*math.sin(ta); F0=min(range(len(D)),key=lambda q:D[q][3]/max(.05,sum(d[h]*D[q][h] for h in range(3)))); w=d[0]*math.cos(F0*1.7)+d[1]*math.sin(F0*1.7)+d[2]*math.cos(F0*2.9); ink=step(-.1,.4,math.sin(w*30)) if F0%4 else 1.1*(math.sin(w*9)>.1); c=lerp((.33,.30,.22),(.07,.068,.062),.62*ink+.10*r.random()); col.append(lerp(c,(.40,.37,.28),.5*(1-step(0,.035,g))))      # 面ごとに向きの違う刷り。4面に1つは写真の黒
        out.append(("新聞紙",v,grid(n,mm),col,False))
    return out

def parts(): return {"PROP_干した長靴":boot(3,3.206,2.985,math.radians(28),1,(.02,-.05))+boot(9,3.386,3.075,math.radians(8),-1,(-.10,.30))}

def build():
    import bpy,fittings as F
    def paint(n,rough):
        m=F.mat("長靴｜"+n,(.3,.1,.1),rough,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if not b.inputs["Base Color"].links: a=T.nodes.new("ShaderNodeAttribute"); a.attribute_name="色"; T.links.new(a.outputs["Color"],b.inputs["Base Color"])
        return m
    for k,L in parts().items():
        c=F.coll(k)
        for n,v,f,col,smooth in L:
            me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); at=me.color_attributes.new("色","FLOAT_COLOR","POINT")
            for i,q in enumerate(col): at.data[i].color=(*q,1)
            F.put(n,me,paint("ゴム",.40) if "ゴム" in n else paint("布",.9),c,smooth)
