"""水につけた豆苗。台所の踏み台の端に、豆腐の空き容器と、浅い保存容器で2株。根もとを切った残りが、日ごとに伸びる。
   窓（+Y）の方へ傾き、伸びきると外がわが倒れる。片方は遅く切ったので、少し短い。
   白菜（12-22 から15日ごとの3日間）と同じ場所なので、30日ごとの別の10日間に出す（start で4日ずらす）。TRY もその日に合わせる。
   監視カメラ（CAM02）では、緑のかたまりの高さで日が進んだのが分かる"""
import math,random

RULES=[{"type":"prop","name":"PROP_豆苗_1","stages":[f"PROP_豆苗_{k}" for k in range(1,6)],"stage_days":2,"cycle":[30,10],"start":"2026-12-26"}]
TRY=[("2026-12-28","c2_empty_day",240,""),("2027-01-01","c2_empty_lit",410,""),("2027-01-04","c2_empty_day",240,"")]
TOP=.4502                                                              # 踏み台の上の面

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def grid(n,m): return [(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]
STEM=(.40,.52,.20); PALE=(.62,.64,.40); LEAF=(.10,.27,.045); YOUNG=(.25,.44,.09); DRY=(.42,.36,.18)

def ring(a,w,d,r):
    """角の丸い四角の上の点。a は 0〜1"""
    t=2*math.pi*a; c,s=math.cos(t),math.sin(t); e=2/r; return w*abs(c)**e*(1 if c>0 else -1),d*abs(s)**e*(1 if s>0 else -1)

def tray(W,D,H,col,rib,put):
    """薄い容器。外がわ、折り返したふち、内がわ、底、水"""
    m=64; out=[]; v=[]; cl=[]
    P=[(-.0,.80),(.0,.86),(.004,.885),(H*.5,.935),(H-.002,.985),(H-.001,1.075),(H+.0012,1.08),(H+.0012,.985),(H*.5,.915),(.004,.865),(.0025,.80)]
    for i,(z,k) in enumerate(P):
        for j in range(m+1):
            x,y=ring((j%m)/m,W*k,D*k,5.5); g=1-(rib*.012*(math.cos(2*math.pi*j/m*16)>0) if i in(3,8) else 0); v.append(put(x*g,y*g,z)); cl.append(lerp(col,(.36,.33,.24),.30*(i in(0,1,2))))
    f=grid(len(P)-1,m); a=len(v); v.append(put(0,0,.0025)); cl.append(col); q=(len(P)-1)*(m+1); f+=[(q+j,q+j+1,a) for j in range(m)]
    out.append(("豆苗の容器",v,f,cl,True))
    v=[put(0,0,H*.52)]; cl=[(.16,.17,.10)]                              # にごった水
    for j in range(m+1): x,y=ring((j%m)/m,W*.915,D*.915,5.5); v.append(put(x,y,H*.52)); cl.append((.26,.27,.17))
    out.append(("豆苗の水",v,[(0,j,j+1) for j in range(1,m+1)],cl,False)); return out

def leaf(v,f,cl,o,d,up,L,c,fold):
    """まん中の筋で少し折れた、丸い葉"""
    n=math.sqrt(sum(q*q for q in d)) or 1; d=[q/n for q in d]; s=(d[1]*up[2]-d[2]*up[1],d[2]*up[0]-d[0]*up[2],d[0]*up[1]-d[1]*up[0]); n=math.sqrt(sum(q*q for q in s)) or 1; s=[q/n for q in s]; a=len(v)
    def p(t,w,h): return tuple(o[i]+d[i]*L*t+s[i]*L*w+(h*L if i==2 else 0) for i in range(3))
    v+=[p(0,0,0),p(.28,.29,fold),p(.68,.27,fold*.8),p(1,0,-.10),p(.68,-.27,fold*.8),p(.28,-.29,fold),p(.5,0,.02)]; cl+=[lerp(c,PALE,.35),c,c,lerp(c,DRY,.12),c,c,lerp(c,PALE,.22)]; f+=[(a+6,a+i,a+(i+1)%6) for i in range(6)]

def bunch(seed,w,d,base,grow,put,N):
    """1株。grow は伸びた長さ（m）"""
    r=random.Random(seed); out=[]; H=.040
    # 根と豆のかたまり
    n,m=8,72; v=[]; cl=[]; f0=[r.uniform(0,6.28) for _ in range(4)]
    for i in range(n+1):
        for j in range(m+1):
            z=H*min(1,i/5); k=1 if i<=5 else (n-i)/3*.98; t=2*math.pi*(j%m)/m; x,y=ring((j%m)/m,w*k,d*k,4); q=1+.022*math.sin(9*t+f0[0]+i*1.7)+.018*math.sin(17*t+f0[1]-i*2.3); v.append(put(x*q,y*q,base+z+(.002*math.sin(5*t+f0[2]) if i>4 else 0))); cl.append(lerp((.50,.46,.31),(.15,.12,.055),.75*r.random()**1.3+.25*(i>5)))
    out.append(("豆苗の根",v,grid(n,m),cl,True)); v=[]; f=[]; cl=[]
    for _ in range(95):                                                   # 豆。半分うまっている
        x,y=r.uniform(-.93,.93)*w,r.uniform(-.93,.93)*d; R=r.uniform(.0033,.0043); a=len(v); c=lerp((.30,.34,.09),(.33,.21,.07),r.random()**1.5)
        for i in range(4):
            for j in range(6): t=math.pi*(i/3)*.62; u=2*math.pi*j/6; v.append(put(x+R*math.sin(t)*math.cos(u),y+R*math.sin(t)*math.sin(u),base+H+.0012+R*math.cos(t))); cl.append(c)
        f+=[(a+i*6+j,a+(i+1)*6+j,a+(i+1)*6+(j+1)%6,a+i*6+(j+1)%6) for i in range(3) for j in range(6)]
    out.append(("豆苗の豆",v,f,cl,True)); v=[]; f=[]; cl=[]; lv=[]; lf=[]; lc=[]
    def stem(P,R,c0,c1):
        a=len(v); K=len(P)
        for i,p in enumerate(P):
            for j in range(3): u=2.094*j; q=R*(1-.35*i/(K-1)); v.append((p[0]+q*math.cos(u),p[1]+q*math.sin(u),p[2])); cl.append(lerp(c0,c1,i/(K-1)))
        f.extend([(a+i*3+j,a+i*3+(j+1)%3,a+(i+1)*3+(j+1)%3,a+(i+1)*3+j) for i in range(K-1) for j in range(3)]); f.append((a+K*3-3,a+K*3-2,a+K*3-1))
    for q in range(N):
        x,y=r.uniform(-.92,.92)*w,r.uniform(-.90,.90)*d; cut=r.gauss(.024,.005); tx,ty=r.gauss(0,.10),r.gauss(0,.10); z0=base+H-.002
        o=put(x,y,z0); e=(o[0]+tx*cut,o[1]+ty*cut,o[2]+cut); stem([o,e],.00125,PALE,lerp(STEM,DRY,.35*r.random()))      # 切られた古い茎
        if r.random()<.14: continue                                       # 伸びない豆もある
        L=grow*max(.18,r.gauss(.86,.17)); h=r.uniform(.25,.85)*cut; s=(o[0]+tx*h,o[1]+ty*h,o[2]+h)
        edge=max(abs(x)/w,abs(y)/d); lean=.10+.20*r.random(); g=step(.10,.20,L)*edge**3*r.uniform(.1,.9); ox,oy=(x/w,y/d); az=math.atan2(ty,tx)+r.uniform(-1,1); wob=r.uniform(-.12,.12)
        def at(t):
            z=L*t; b=t*t*L; X=.10*math.cos(az)*z+wob*L*math.sin(3*t)*.35+ox*g*b*.75; Y=.10*math.sin(az)*z+lean*b+oy*g*b*.6; return s[0]+X,s[1]+Y,s[2]+z*(1-.28*g*t)
        K=5 if L>.06 else 3; stem([at(i/K) for i in range(K+1)],r.uniform(.0009,.0013),lerp(PALE,STEM,.6),lerp(STEM,YOUNG,.6))
        nodes=max(1,int(round(L/.038))); a0=r.uniform(0,6.28)
        for k in range(nodes):                                             # 節ごとに葉が2枚。上ほど大きく、先は若くて閉じぎみ
            t=1-(k*.85)/max(1,nodes) if nodes>1 else 1; p=at(t); a=a0+k*math.pi*.9; top=k==0; S=(.012+.011*step(.02,.12,L))*r.uniform(.8,1.2)*(1-.14*k if k else .88)
            c=lerp(YOUNG if top else LEAF,(.16,.33,.06),r.random()*.6); c=lerp(c,DRY,.5*(r.random()<.03))
            for sg in(-1,1):
                b=a+sg*r.uniform(.55,.95); el=r.uniform(.45,1.0) if top else r.uniform(.0,.45); leaf(lv,lf,lc,p,(math.cos(b)*math.cos(el),math.sin(b)*math.cos(el),math.sin(el)),(0,0,1),S,c,r.uniform(.05,.16))
    out.append(("豆苗の茎",v,f,cl,True)); out.append(("豆苗の葉",lv,lf,lc,True)); return out

def parts():
    D={}
    def P(x0,y0,deg):
        c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg)); return lambda x,y,z:(x0+x*c-y*s,y0+x*s+y*c,TOP+z)
    A,B=P(.785,-1.548,4),P(1.012,-1.566,-7)
    for k,(a,b) in enumerate(((.022,.006),(.060,.028),(.105,.066),(.150,.108),(.190,.150))):
        D[f"PROP_豆苗_{k+1}"]=tray(.083,.056,.044,(.66,.66,.60),1,A)+bunch(4,.066,.042,.0035,a,A,150)+tray(.086,.058,.038,(.20,.33,.42),0,B)+bunch(9,.068,.043,.0035,b,B,140)
    return D

def build():
    import bpy,fittings as F
    def paint(n,rough,wax=0):
        m=F.mat("豆苗｜"+n,(.3,.4,.2),rough,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if not b.inputs["Base Color"].links: a=T.nodes.new("ShaderNodeAttribute"); a.attribute_name="色"; T.links.new(a.outputs["Color"],b.inputs["Base Color"])
        if wax and "Subsurface Weight" in b.inputs: b.inputs["Subsurface Weight"].default_value=wax; b.inputs["Subsurface Radius"].default_value=(.003,.004,.001); b.inputs["Subsurface Scale"].default_value=1
        return m
    M={"豆苗の水":("水",.06,0),"豆苗の容器":("容器",.38,.10),"豆苗の葉":("葉",.48,.15),"豆苗の茎":("茎",.45,.15)}
    for k,L in parts().items():
        c=F.coll(k)
        for n,v,f,col,smooth in L:
            me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); at=me.color_attributes.new("色","FLOAT_COLOR","POINT")
            for i,q in enumerate(col): at.data[i].color=(*q,1)
            F.put(n,me,paint(*M.get(n,("根",.85,0))),c,smooth)
