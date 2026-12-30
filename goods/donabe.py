"""洗って乾かす一人用の土鍋。電子レンジの上の、たたんだふきんの上。鍋をした次の日からの6日間を、2日ごとに3段階で。
   1 伏せて底を乾かす（素焼きの底は水を吸うので、1日では乾かない）。ふたは無く、流しの方にある
   2 起こして、ふたを裏返して重ねる（中に風を通す）
   3 ふたを戻して、しまうのを待つ
   灰色の地に白い花を押した、昔からよくある柄。底は火に当たって黒く、ふちに吹きこぼれの筋、釉薬に細いひび。
   色は頂点ごとに塗る。24日ごと（みかんの皮は12日ごと、カイロの山は24日ごとで、重ならない）。1月は、白菜が減っていく3日間と重なる"""
import math,random

RULES=[{"type":"prop","name":"PROP_土鍋_1","stages":[f"PROP_土鍋_{k}" for k in range(1,4)],"stage_days":2,"season":"冬","cycle":[24,6],"start":"2026-12-28"},
       {"type":"prop","name":"PROP_土鍋の本体","season":"冬","cycle":[24,4],"start":"2026-12-30"},       # 起こした鍋は2と3で同じ。1は伏せた鍋、2と3はふただけ
       {"type":"prop","name":"PROP_土鍋のふきん","season":"冬","cycle":[24,6],"start":"2026-12-28"}]
TRY=[("2027-01-21","c4_empty_day",240,""),("2027-01-23","c4_empty_day",240,""),("2027-01-25","c2_empty_lit",410,"")]
CX,CY,TOP=.492,-2.448,1.5141; CLOTH=.0052                                   # 置く中心、天板の高さ、たたんだふきんの厚み
RIM=.088; H=.078                                                         # 鍋の口の半径と高さ

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
GREY=(.215,.205,.180); SLIP=(.56,.53,.45); BROWN=(.080,.040,.020); CLAY=(.33,.215,.130); SOOT=(.022,.018,.015); CREAM=(.50,.45,.35); STAIN=(.24,.165,.085)

def noise(seed):
    r=random.Random(seed); W=[(r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1),r.uniform(0,6.28)) for _ in range(9)]
    def f(x,y,z,k): return sum(math.sin(k*(a*x+b*y+c*z)*(1+.35*i)+p+1.3*math.sin(k*.6*(b*x-a*z)+p)) for i,(a,b,c,p) in enumerate(W))/9*1.6
    return f
N=noise(4)
def revolve(P,paint,seg=128,wob=0):
    """(半径, 高さ, 印) の並びを回し、点ごとに塗る"""
    v=[]; c=[]
    for r,z,tag in P:
        for j in range(seg):
            a=2*math.pi*j/seg; q=r*(1+wob*math.sin(2*a+.7)+wob*.6*math.sin(3*a+2)); x,y=q*math.cos(a),q*math.sin(a); v.append((x,y,z)); c.append(paint(x,y,z,a,r,tag))
    f=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(len(P)-1) for j in range(seg)]
    return v,f,c
def curve(K,n):
    """折れ線を、なめらかに n 点へ（Catmull-Rom）。印は近い方"""
    L=[0]
    for a,b in zip(K,K[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    out=[]
    for i in range(n+1):
        s=L[-1]*i/n; k=max(q for q in range(len(K)-1) if L[q]<=s+1e-12); t=(s-L[k])/((L[k+1]-L[k]) or 1); p=[K[max(0,min(len(K)-1,k+q))] for q in(-1,0,1,2)]
        g=lambda d:.5*(2*p[1][d]+(p[2][d]-p[0][d])*t+(2*p[0][d]-5*p[1][d]+4*p[2][d]-p[3][d])*t*t+(3*p[1][d]-p[0][d]-3*p[2][d]+p[3][d])*t**3)
        out.append((max(0,g(0)),g(1),p[1][2] if t<.5 else p[2][2]))
    return out

def pot_paint(x,y,z,a,r,tag):
    g=N(x,y,z,60); f=N(x,y,z,260)
    if tag=="in":                                                        # 中。飴色がかった白、湯の線と煮汁のしみ
        c=lerp(CREAM,STAIN,.22+.25*g+.45*math.exp(-((z-.052)/.004)**2)+.30*(1-step(.008,.03,z)))
        return tuple(q*(1+.05*f) for q in c)
    low=step(.026,.034,z+.0025*g)                                        # 釉薬の切れ目。下は素焼き
    c=lerp(CLAY,SOOT,(1-step(.012,.034,z+.010*g+.004*f))*(.80+.25*g)+.10)
    if tag=="bottom":                                                    # 火の当たった底。まん中ほど白く焼け、輪に黒い
        d=r/.062; c=lerp(CLAY,SOOT,.42+.50*math.exp(-((d-.72+.10*g)/.30)**2)+.22*g); c=lerp(c,(.34,.27,.20),.42*(1-step(.12,.46,d+.10*g)))
        c=lerp(c,(.42,.34,.26),.5*max(0,f-.35))
    if low:
        k=lerp(GREY,(.155,.140,.115),.35+.4*g); k=lerp(k,BROWN,step(.0735,.0755,z+.0006*g))                      # 口の茶色い帯
        for q,wd,ln in((.9,.05,.036),(1.25,.025,.022),(3.6,.06,.030),(5.1,.03,.040)):      # 吹きこぼれが乾いた筋
            d=abs((a-q+math.pi)%(2*math.pi)-math.pi+.02*math.sin(z*160)); t=(H-z)/ln; k=lerp(k,(.36,.28,.17),(.55 if t<1 else 0)*(1-step(wd*.5,wd,d))*(.6+.4*step(.6,1,t)))
        c=lerp(c,k,low)
    return tuple(max(.004,q*(1+.07*f)) for q in c)
def pot():
    """口を上に、底の下が z=0"""
    K=[(0,.0045,"bottom"),(.030,.0045,"bottom"),(.050,.0035,"bottom"),(.0565,0,"bottom"),(.0625,.0012,"bottom"),(.072,.010,"out"),(.0825,.026,"out"),(.0885,.045,"out"),(.0900,.060,"out"),(.0895,.072,"out"),(.0915,.0765,"out"),(.0908,.0785,"out"),(.0880,.0785,"out"),(.0845,.0765,"out"),(.0835,.071,"in"),(.0835,.058,"in"),(.0815,.043,"in"),(.074,.026,"in"),(.060,.013,"in"),(.040,.0088,"in"),(0,.0080,"in")]
    out=[("鍋",)+revolve(curve(K,88),pot_paint,wob=.004)]
    for g in(0,math.pi): out.append(("耳",)+ear(g))
    return out
def ear(g):
    """両わきの耳。粘土の板をつまんで付けた形"""
    n,m=26,18; v=[]; c=[]
    for i in range(n+1):
        t=i/n*2-1; a=g+t*.31; out=.0895+.0190*(1-abs(t)**2.6)**.7; mid=.0615+.0025*(1-t*t)
        for j in range(m):
            b=2*math.pi*j/m; R0=.084; e=math.cos(b); s=math.sin(b); r=R0+(out-R0)*(.5+.5*e); z=mid+(.0066-.0012*e)*s*(.55+.45*(1-abs(t)**4))+.0035*(.5+.5*e)
            x,y=r*math.cos(a),r*math.sin(a); v.append((x,y,z)); k=lerp(BROWN,(.16,.095,.05),.35*(.5+.5*e)*(.5+.5*s)+.25*N(x,y,z,90)); c.append(k)
    return v,[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)]+[tuple(range(m)),tuple(n*m+j for j in range(m))[::-1]],c

HOLE=(.034,1.9)                                                          # ふたの湯気の穴（中心からの離れ、向き）
def lid_paint(x,y,z,a,r,tag):
    g=N(x+.3,y,z,60); f=N(x,y+.2,z,260)
    if tag=="in":
        c=lerp(CREAM,STAIN,.16+.22*g+.35*step(.066,.080,r)); d=math.hypot(x-HOLE[0]*math.cos(HOLE[1]),y-HOLE[0]*math.sin(HOLE[1])); c=lerp(c,SOOT,1-step(.0030,.0042,d)); return tuple(q*(1+.05*f) for q in c)
    if tag=="knob": return lerp(BROWN,(.17,.10,.052),.30+.5*g)
    if tag=="ring": return lerp(CLAY,STAIN,.35+.3*g)
    c=lerp(GREY,(.155,.140,.115),.25+.4*g); c=lerp(c,BROWN,step(.0785,.0800,r+.0004*g))
    d=math.hypot(x-HOLE[0]*math.cos(HOLE[1]),y-HOLE[0]*math.sin(HOLE[1])); c=lerp(c,STAIN,.55*(1-step(.004,.013,d+.002*g))); c=lerp(c,SOOT,1-step(.0030,.0042,d))
    return tuple(max(.004,q*(1+.07*f)) for q in c)
def lid():
    """ふちの下が z=0、つまみが上"""
    K=[(0,.0235,"in"),(.030,.0215,"in"),(.055,.0145,"in"),(.0735,.0050,"in"),(.0785,.0004,"in"),(.0810,0,"out"),(.0828,.0016,"out"),(.0822,.0044,"out"),(.0770,.0085,"out"),(.062,.0175,"out"),(.045,.0245,"out"),(.030,.0285,"out"),(.0215,.0302,"out"),(.0195,.0325,"knob"),(.0190,.0370,"knob"),(.0215,.0430,"knob"),(.0235,.0462,"knob"),(.0230,.0480,"knob"),(.0205,.0484,"ring"),(.0180,.0468,"knob"),(.0140,.0400,"knob"),(0,.0385,"knob")]
    return [("ふた",)+revolve(curve(K,100),lid_paint,wob=.003)]

def cloth():
    """四つにたたんだ、さらしのふきん。藍の刺し子の線、洗いざらしの黄ばみ"""
    out=[]; r=random.Random(8); W,D=.196,.168; n,m=92,80; ph=[r.uniform(0,6.28) for _ in range(6)]
    for lay in range(4):
        n,m=(92,80) if lay==3 else (46,40)
        v=[]; c=[]; dx,dy=.0016*math.sin(lay*2.1+1),.0018*math.sin(lay*1.7); tw=.012*math.sin(lay*2.6)
        for i in range(n+1):
            for j in range(m+1):
                u,w=(i/n-.5)*W,(j/m-.5)*D; e=min(i,n-i)/n*W; h=min(j,m-j)/m*D; q=min(e,h); lift=.0022*math.sin(19*u+ph[0]+lay)*math.sin(23*w+ph[1])*(1-step(.012,.036,q))
                x=u*(1-.012*math.sin(26*w+ph[2]+lay))+dx; y=w*(1-.014*math.sin(24*u+ph[3]))+dy; x,y=x-tw*y,y+tw*x
                z=.0002+.0013*(lay+1)-.0010*(1-step(0,.004,q))+max(0,lift)*(.35+.3*lay)
                v.append((x,y,z)); k=lerp((.50,.48,.42),(.40,.345,.25),.30+.25*N(u,w,.1*lay,22)); k=tuple(1.05*a for a in k)                   # 天板の色にまぎれない明るさ
                k=lerp(k,(.30,.23,.14),.45*(1-step(.012,.026,math.hypot(u-.066,w+.052)+.003*N(u,w,0,120)))); c.append(k)
        org=[((i/n-.5)*W,(j/m-.5)*D,1) for i in range(n+1) for j in range(m+1)]; out.append(("ふきん",v,[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(n) for j in range(m)],c,org))
    return out

def move(L,turn,z,flip=False,tilt=0,at=(0,0),thick=0):
    """回して置く。flip は上下を返す（x軸まわりに半回転、z=thick が下になる）"""
    c,s=math.cos(turn),math.sin(turn); out=[]
    for n,v,f,col,*org in L:
        q=[]
        for x,y,h in v:
            if flip: y,h=-y,thick-h
            x,h=x*math.cos(tilt)-h*math.sin(tilt),h*math.cos(tilt)+x*math.sin(tilt)
            q.append((CX+at[0]+x*c-y*s,CY+at[1]+x*s+y*c,TOP+z+h))
        out.append((n,q,f,col,org[0] if org else v))                                         # 最後は、動かす前の座標（柄を描くのに使う）
    return out
def parts():
    P=pot(); L=lid(); z=CLOTH+.0002; seat=.0785                             # ふたのふちは、鍋の口の内がわに落ちて止まる
    return {"PROP_土鍋_1":move(P,.62,z,True,0,(0,0),.0786),
            "PROP_土鍋の本体":move(P,.95,z,at=(.002,.001)),"PROP_土鍋_2":move(L,.4,z+seat-.0040,True,.030,(.004,.0),.0040),
            "PROP_土鍋_3":move(L,2.2,z+seat-.0010,at=(.002,.001)),
            "PROP_土鍋のふきん":move(cloth(),.20,0)}

RINGS={"鍋":("z",((.0555,20,.0098,RIM,0),),((.0427,.0011),(.0683,.0011),(.0397,.0007),(.0713,.0007))),      # 花の輪（高さか半径、数、花の大きさ、輪の半径、ずれ）と、線（所、太さの半分）
       "ふた":("r",((.0635,16,.0112,.0635,0),(.0405,10,.0104,.0405,.31)),((.0510,.0011),(.0538,.0007),(.0290,.0009),(.0752,.0011)))}
def calc(T):
    def m(op,a,b=0,c=None):
        q=T.nodes.new("ShaderNodeMath"); q.operation=op
        for i,x in enumerate((a,b)+((c,) if c is not None else ())):
            if isinstance(x,(int,float)): q.inputs[i].default_value=x
            else: T.links.new(x,q.inputs[i])
        return q.outputs[0]
    return m
def stitch(T):
    """刺し子。ななめの格子に、間をあけて縫った藍の糸と、ふちの一周"""
    m=calc(T); A=T.nodes.new("ShaderNodeAttribute"); A.attribute_name="元"; X=T.nodes.new("ShaderNodeSeparateXYZ"); T.links.new(A.outputs["Vector"],X.inputs[0]); x,y,_=X.outputs; p=m("MULTIPLY",m("ADD",x,y),32); q=m("MULTIPLY",m("SUBTRACT",x,y),32)
    line=lambda v,w: m("LESS_THAN",m("ABSOLUTE",m("WRAP",v,.5,-.5)),w); run=lambda v,k: m("LESS_THAN",m("FRACT",m("MULTIPLY",v,k)),.62)
    out=m("MAXIMUM",m("MULTIPLY",line(p,.020),run(q,5)),m("MULTIPLY",line(q,.020),run(p,5))); ex=m("SUBTRACT",.098,m("ABSOLUTE",x)); ey=m("SUBTRACT",.084,m("ABSOLUTE",y)); e=m("LESS_THAN",m("ABSOLUTE",m("SUBTRACT",m("MINIMUM",ex,ey),.009)),.0007)
    return m("MAXIMUM",m("MULTIPLY",out,m("GREATER_THAN",m("MINIMUM",ex,ey),.010)),m("MULTIPLY",e,run(m("ADD",x,y),150)))
def pattern(T,n):
    """白い土を押しこんだ花と線。近くで見てもぼけないように、形は材質の計算で出す。濃さ 0〜1 を返す"""
    N=T.nodes.new; m=calc(T)
    A=N("ShaderNodeAttribute"); A.attribute_name="元"; X=N("ShaderNodeSeparateXYZ"); T.links.new(A.outputs["Vector"],X.inputs[0]); x,y,z=X.outputs; O=N("ShaderNodeAttribute"); O.attribute_name="表"; ang=m("ARCTAN2",y,x); r=m("SQRT",m("ADD",m("MULTIPLY",x,x),m("MULTIPLY",y,y)))
    kind,rings,lines=RINGS[n]; h=z if kind=="z" else r; soft=lambda v,w: m("SUBTRACT",1,m("MINIMUM",m("MAXIMUM",m("DIVIDE",m("ADD",v,w),2*w),0),1))      # v<0 で 1
    out=0
    for at,k,R,rad,off in rings:
        q=2*math.pi/k; u=m("MULTIPLY",m("WRAP",m("SUBTRACT",ang,off),q/2,-q/2),rad/R); v=m("DIVIDE",m("SUBTRACT",h,at),R); d=m("SQRT",m("ADD",m("MULTIPLY",u,u),m("MULTIPLY",v,v))); e=m("ADD",.62,m("MULTIPLY",.38,m("ABSOLUTE",m("COSINE",m("MULTIPLY",2.5,m("ARCTAN2",v,u))))))
        petal=m("MULTIPLY",soft(m("SUBTRACT",d,e),.05),soft(m("SUBTRACT",.36,d),.05)); out=m("MAXIMUM",out,m("MAXIMUM",petal,soft(m("SUBTRACT",d,.20),.05)))
    for at,w in lines: out=m("MAXIMUM",out,soft(m("SUBTRACT",m("ABSOLUTE",m("SUBTRACT",h,at)),w),.0003))
    return m("MULTIPLY",out,O.outputs["Fac"])

def build():
    import bpy,fittings as F
    def paint(n):
        m=F.mat("土鍋｜"+n,(.3,.28,.24),.92 if n=="ふきん" else .38,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if b.inputs["Base Color"].links: return m
        N=T.nodes.new; L=T.links.new; a=N("ShaderNodeAttribute"); a.attribute_name="色"; col=a.outputs["Color"]
        def mix(kind,f,p,q):
            k=N("ShaderNodeMix"); k.data_type="RGBA"; k.blend_type=kind
            for i,x in((0,f),(6,p),(7,q)):
                if hasattr(x,"links"): L(x,k.inputs[i])
                else: k.inputs[i].default_value=x
            return k.outputs[2]
        if n!="ふきん":
            L(a.outputs["Alpha"],b.inputs["Roughness"]); g=N("ShaderNodeAttribute"); g.attribute_name="元"; g=g.outputs["Vector"]      # つやは釉薬だけ。素焼きと煤は、点ごとの値でざらざらに
            x=N("ShaderNodeTexNoise"); x.inputs["Scale"].default_value=420; L(g,x.inputs["Vector"]); u=N("ShaderNodeBump"); u.inputs["Strength"].default_value=.10; u.inputs["Distance"].default_value=.0006; L(x.outputs[0],u.inputs["Height"]); L(u.outputs["Normal"],b.inputs["Normal"])
            if n in RINGS:
                f=N("ShaderNodeMath"); f.operation="MULTIPLY"; f.inputs[1].default_value=.86; L(pattern(T,n),f.inputs[0]); w=N("ShaderNodeMapRange"); w.inputs["From Min"].default_value=.35; w.inputs["From Max"].default_value=.7; w.inputs["To Min"].default_value=.82; L(x.outputs[0],w.inputs["Value"]); col=mix("MIX",f.outputs[0],col,mix("MULTIPLY",1,(*SLIP,1),w.outputs[0]))
            q=N("ShaderNodeTexVoronoi"); q.feature="DISTANCE_TO_EDGE"; q.inputs["Scale"].default_value=120; L(g,q.inputs["Vector"]); w=N("ShaderNodeMapRange"); w.inputs["From Max"].default_value=.022; w.inputs["To Min"].default_value=.72; L(q.outputs["Distance"],w.inputs["Value"]); col=mix("MULTIPLY",1,col,w.outputs[0])      # 釉薬の細いひび（貫入）
        else: f=N("ShaderNodeMath"); f.operation="MULTIPLY"; f.inputs[1].default_value=.82; L(stitch(T),f.inputs[0]); col=mix("MIX",f.outputs[0],col,(.035,.060,.140,1))
        L(col,b.inputs["Base Color"]); return m
    for k,L in parts().items():
        c=F.coll(k)
        for n in dict.fromkeys(p[0] for p in L):
            V,Q,C,E=[],[],[],[]
            for m,v,f,col,org in L:
                if m==n: b=len(V); V+=v; C+=col; E+=org; Q+=[tuple(b+q for q in p) for p in f]
            me=bpy.data.meshes.new(n); me.from_pydata(V,[],Q); at=me.color_attributes.new("色","FLOAT_COLOR","POINT"); org=me.attributes.new("元","FLOAT_VECTOR","POINT"); front=me.attributes.new("表","FLOAT","POINT")
            for i,(q,e) in enumerate(zip(C,E)):
                rr=math.hypot(e[0],e[1]); dry=n=="鍋" and (e[2]<.006 or e[2]<.031 and rr>.058+.72*e[2])      # 釉薬の無い、素焼きと煤の所
                at.data[i].color=(*q,.93 if dry else .34); org.data[i].vector=e; front.data[i].value=float(rr>.0835 and e[2]>.034 if n=="鍋" else e[2]>.0285-(rr-.030)*.47)      # 表は、鍋の外がわと、ふたの上の面
            F.put(n,me,paint(n),c,True)
