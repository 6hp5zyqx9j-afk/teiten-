"""白菜と長ネギ。踏み台の端に新聞紙を敷いて、1個、半分、4分の1と3日で減っていく。ネギも一緒に減る。
   色は頂点ごとに塗り、葉の重なりと切り口の層まで形にしている"""
import math,random

RULES=[{"type":"prop","name":"PROP_白菜_1","stages":["PROP_白菜_1","PROP_白菜_2","PROP_白菜_3"],"stage_days":1,"season":"冬","cycle":[15,3]}]
TRY=[("2027-01-06","c2_empty_day",240,""),("2027-01-07","c2_empty_lit",410,""),("2027-01-08","c2_empty_day",240,"")]
TOP=.4502; SHEET=TOP+.0045            # 踏み台の上、新聞紙の上

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def grid(n,m,close=False): return [(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]
WHITE=(.74,.76,.64); PALE=(.50,.60,.26); GREEN=(.17,.31,.07); DEEP=(.085,.19,.04); YELLOW=(.70,.62,.17)

def radius(u):
    """胴の太さ。根もとが細く、上のほうで丸く閉じる"""
    P=((0,.036),(.08,.052),(.3,.069),(.6,.079),(.82,.074),(.94,.056),(1,.034)); u=max(0,min(1,u))
    for (a,p),(b,q) in zip(P,P[1:]):
        if u<=b: return p+(q-p)*step(a,b,u)
def cabbage(seed,a0,a1,at,turn=0,L=.268):
    """a0〜a1（度。0 が真上、右まわり）の部分だけの白菜。まるごとなら 0〜360"""
    r=random.Random(seed); out=[]; whole=a1-a0>=359; lo,hi=math.radians(a0),math.radians(a1); X,Y,Z=at; c,s=math.cos(math.radians(turn)),math.sin(math.radians(turn))
    def P(u,t,k): x=(u-.5)*L; y=k*math.sin(t); return (X+x*c-y*s,Y+x*s+y*c,max(SHEET+.0006,Z+k*math.cos(t)))      # 重みで下がつぶれる
    def clip(t): return t if whole else max(lo,min(hi,t))
    # 芯の側。すき間から見える内がわの葉
    n,m=20,36; v=[]; col=[]
    for i in range(n+1):
        for j in range(m+1):
            u=i/n; t=lo+(hi-lo)*j/m; k=(radius(u)-.0045)*(1+.03*math.sin(7*t+9*u)*step(.5,1,u)) if i<n else .002; v.append(P(u*.985,t,k)); col.append(lerp(WHITE,lerp(PALE,YELLOW,.5),step(.3,.8,u)))
    out.append(("白菜の芯",v,grid(n,m),col,True)); 
    # 外の葉。根もとの白い軸が幅広く、上へ行くほど緑で、ふちが波うつ
    N=12
    for q in range(N):
        o=q/N; mid=r.uniform(-.2,.2)+q*2.39996+.7; wide=r.uniform(.78,1.05); end=r.uniform(.90,1.0)+.035*o; f=[r.uniform(0,6.28) for _ in range(5)]; loose=.004+.016*max(0,o-.55)/.45*r.uniform(.6,1.3); n,m=26,18; v=[]; col=[]
        for i in range(n+1):
            for j in range(m+1):
                u=i/n; w=2*j/m-1; W=wide*(.72+.28*step(0,.35,u))*(math.sqrt(max(0,1-((u-.72)/.285)**2)) if u>.72 else 1)
                t=mid+W*w; z=u*end; rib=max(0,1-abs(w)/(.62-.50*step(.1,.85,u)))      # 白い軸
                k=radius(min(1,z))+.0012+.0022*q/1.6+.0030*abs(w)**3*step(.05,.3,u)+.0035*rib**.7*(1-.7*u)+loose*step(.55,1,u)*(.4+.6*abs(w))
                fr=step(.35,1,u)*(.25+.75*abs(w)**1.5); k+=fr*(.0042*math.sin(13*u+5*w+f[0])+.0032*math.sin(23*w+7*u+f[1])+.002*math.sin(41*u+f[2]+9*w)); k+=.0010*math.sin(26*(u-.45*abs(w))+f[3])*step(.2,.5,u)
                v.append(P(z,clip(t+.02*math.sin(17*u+f[4])*fr),k))
                vein=.5+.5*math.cos(34*(u-.42*abs(w))); g=step(.24,.74,u+.30*abs(w)-.10); C=lerp(WHITE,lerp(PALE,GREEN,.25+.55*o),g); C=lerp(C,DEEP,.5*step(.72,1.05,u+.25*abs(w)-.1)*(.4+.6*o)); C=lerp(C,WHITE,.75*step(.25,.8,rib)*(1-.45*u)); C=lerp(C,PALE,.35*vein**6*g)
                C=lerp(C,(.30,.36,.16),.55*step(.80,1,abs(w))*(1-step(.3,.7,u)))          # 葉のふちの影
                col.append(C)
        out.append(("白菜の葉",v,grid(n,m),col,True))
    # 根もとの切り口。少し茶色い
    n,m=4,24; v=[]; col=[]
    for i in range(n+1):
        for j in range(m+1): t=lo+(hi-lo)*j/m; k=.0365*i/n; v.append(P(-.012+.010*(i/n)**3,t,k)); col.append(lerp((.60,.50,.30),(.45,.33,.17),abs(math.sin(5*i+3*t))*.6+.2*i/n))
    out.append(("白菜の根もと",v,grid(n,m),col,True))
    n,m=3,24; v=[]; col=[]
    for i in range(n+1):
        for j in range(m+1): t=lo+(hi-lo)*j/m; v.append(P(-.002+.05*i/n,t,.0365+.012*i/n)); col.append(lerp((.62,.55,.38),WHITE,i/n))
    out.append(("白菜の根もと",v,grid(n,m),col,True))
    # 切った面。葉が何重にも重なって見える
    if not whole:
        for e,t in((0,lo),(1,hi)):
            n,m=52,60; v=[]; col=[]; bend=(1,-1)[e]
            for i in range(n+1):
                for j in range(m+1):
                    u=i/n; d=j/m; k=d*(radius(u)+.006); y=6.6*d+.55*math.sin(9*u+4*d+e)*step(.25,.8,u)+.28*math.sin(31*u+11*d)*step(.45,.9,u); z=y-math.floor(y); edge=min(z,1-z)*2; heart=1-step(.10,.30,u+.16*d*2.2)
                    thick=1-step(.15,.75,u+.1*d); line=step(.03,.42-.2*thick,edge); C=lerp(lerp(YELLOW,(.74,.70,.36),1-d),WHITE,thick); C=lerp(C,lerp(PALE,GREEN,.6),step(.70,.94,d)*step(.2,.6,u)); C=lerp(lerp(C,(.26,.30,.08),.80),C,max(line,heart)); C=lerp(C,(.80,.80,.70),heart)
                    b=.0022*(line-.5)*(1-heart)*step(0,.08,d); v.append(P(u*.985,t+bend*b/max(k,.012),k)); col.append(C)
            f=grid(n,m); out.append(("白菜の切り口",v,f,col,True))
    return out

def leek(seed,x0,x1,y0,y1,cut=0):
    """長ネギ。白い所はまるくて張りがあり、緑の所は平たく分かれて折れる"""
    r=random.Random(seed); out=[]; L=math.hypot(x1-x0,y1-y0); dx,dy=(x1-x0)/L,(y1-y0)/L; R0=.0112; n,m=26,14; v=[]; col=[]; E=.62*L
    def P(a,b,h): return (x0+dx*a-dy*b,y0+dy*a+dx*b,SHEET+h)
    for i in range(n+1):
        for j in range(m+1):
            u=i/n; t=2*math.pi*j/m; k=R0*(1.10-.12*step(0,.08,u)+.05*step(.7,1,u))*(1 if i else .55); C=lerp((.80,.79,.68),(.62,.70,.38),step(.55,.85,u)); C=lerp(C,(.27,.42,.15),step(.82,1.02,u)); C=lerp(C,(.66,.62,.46),.35*max(0,math.sin(9*t+3*u))**4); v.append(P(u*E,k*math.sin(t),R0+k*math.cos(t))); col.append(C)
    out.append(("長ネギ",v,grid(n,m),col,True))
    for q,(side,end,lift) in enumerate(((-.55,1.0,.004),(.6,.93,.010),(.05,.84,.017))):       # 緑の葉
        n,m=26,10; v=[]; col=[]; bend=r.uniform(-.012,.012); fold=r.uniform(.6,.8); f=r.uniform(0,6)
        if cut: end=.72+.02*q
        for i in range(n+1):
            for j in range(m+1):
                u=i/n; t=2*math.pi*j/m; a=E*.93+(L*end-E*.93)*u; w=R0*(.95+.35*step(0,.4,u))*(1-.75*step(.72,1,u) if not cut else 1); h=R0*(.95-.70*step(.05,.45,u)); b=side*.017*step(0,.8,u)+bend*u*u; z=R0+(lift-R0*.75)*step(0,.5,u)+.005*math.sin(3*u+f)*step(.3,1,u)-.004*step(fold,1,u)
                C=lerp((.27,.42,.15),lerp((.07,.19,.07),(.12,.27,.09),r.random()*.3+.35*q),step(0,.35,u)); C=lerp(C,(.42,.40,.17),.7*step(.93,1,u)); v.append(P(a,b+w*math.sin(t),max(.0016,z+h*math.cos(t)))); col.append(C)
        out.append(("長ネギの葉",v,grid(n,m),col,True))
    for i in range(26):                                                                       # ひげ根
        a=r.uniform(0,6.28); d=r.uniform(.2,1)*R0*.6; l=r.uniform(.008,.017); p=P(.001,d*math.sin(a),R0+d*math.cos(a)); q=P(-l,d*math.sin(a)*2+r.uniform(-.004,.004),max(.001,R0*.6+d*math.cos(a)*1.4-l*.25)); w=.0005; out.append(("ひげ根",[p,(p[0],p[1]+w*2,p[2]),(q[0],q[1]+w,q[2]),q],[(0,1,2,3)],[(.62,.55,.40)]*4,False))
    return out

def paper(seed,x0,x1,y0,y1,turn):
    """新聞紙。文字は読めない灰色の段だけ。端が少し浮く"""
    r=random.Random(seed); out=[]; cx,cy=(x0+x1)/2,(y0+y1)/2; c,s=math.cos(math.radians(turn)),math.sin(math.radians(turn))
    for k,(g,z) in enumerate(((.006,.0008),(0,.0030))):
        n,m=((16,10),(84,56))[k]; v=[]; col=[]; B=[(r.uniform(.05,.8),r.uniform(.05,.75),r.uniform(.09,.24),r.uniform(.05,.26),r.uniform(.05,.17)) for _ in range(7)]
        for i in range(n+1):
            for j in range(m+1):
                a,b=i/n,j/m; x=(a-.5)*(x1-x0)+g; y=(b-.5)*(y1-y0)-g*.7; e=max(0,abs(a-.5)*2-.86)/.14; h=z+.0050*e*e*(.5+.5*math.sin(5*b+k+2*(a>.5)))+.0006*math.sin(11*a+4*b+k)+.0016*max(0,1-abs(a-.52)/.02)
                q=.55-.05*k; row=(b*7)%1; C=(.43,.41,.345)
                if .03<a<.97 and .03<b<.97 and row>.10: C=(.235,.228,.205) if k and (i%2 and (i*7+j*13)%5) else (.34,.328,.285)
                for u,w,p,o,d in B:
                    if u<a<u+p and w<b<w+o: C=(d,d*.99,d*.95)
                v.append((cx+x*c-y*s,cy+x*s+y*c,TOP+h)); col.append(C)
        out.append(("新聞紙",v,grid(n,m),col,True))
    return out

def parts():
    """置く物の全部。3日分"""
    P=lambda k: paper(20+k,.678,1.112,-1.692,-1.428,(-1.2,-1.2,-1.2)[k]); D={}
    D["PROP_白菜_1"]=P(0)+cabbage(3,0,360,(.888,-1.517,SHEET+.083),4)+leek(5,.690,1.108,-1.660,-1.640)+leek(8,.700,1.104,-1.632,-1.668+.055)
    D["PROP_白菜_2"]=P(0)+cabbage(3,97,277,(.888,-1.522,SHEET+.082),4)+leek(5,.690,1.108,-1.660,-1.640)
    D["PROP_白菜_3"]=P(0)+cabbage(3,112,202,(.888,-1.535,SHEET+.081),4)+leek(5,.690,1.030,-1.655,-1.640,1)
    return D

def build():
    import bpy,fittings as F
    def paint(n,rough,wax=0):
        m=F.mat("白菜｜"+n,(.5,.5,.4),rough,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if not b.inputs["Base Color"].links: a=T.nodes.new("ShaderNodeAttribute"); a.attribute_name="色"; T.links.new(a.outputs["Color"],b.inputs["Base Color"])
        if wax and "Subsurface Weight" in b.inputs: b.inputs["Subsurface Weight"].default_value=wax; b.inputs["Subsurface Radius"].default_value=(.006,.007,.002); b.inputs["Subsurface Scale"].default_value=1
        return m
    for k,L in parts().items():
        c=F.coll(k)
        for n,v,f,col,smooth in L:
            me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); at=me.color_attributes.new("色","FLOAT_COLOR","POINT")
            for i,q in enumerate(col): at.data[i].color=(*q,1)
            F.put(n,me,paint("紙",.88) if n=="新聞紙" else paint("ネギ",.34,.12) if "ネギ" in n else paint("葉",.42,.12),c,smooth)
