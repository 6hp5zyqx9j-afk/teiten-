"""線路の足もと。レール（頭、くびれ、底の、本物の断面）、つなぎ目の板、枕木（木とコンクリート）、留め具、砕石の粒。
   座標は線路の中心から: x は進む向き、y は左へ。レールの頭の高さ .1735 と、まん中から .55 は、部屋のモデルの実測なので変えない"""
import math,city,kit,michi,share
from city import R
HEAD=.1735; GA=.55; SITA=.084; UE=.072; PITCH=.62      # 頭の高さ、中心からの横、レールの底、枕木の上の面、枕木の間かく
C={"レール_頭":(.40,.39,.37),"レール_腹":(.092,.058,.042),"枕木_木":(.088,.066,.050),"枕木_石":(.36,.35,.32),"道床":(.235,.215,.19),"道床_粒":(.25,.232,.208)}
_L=[(-.061,SITA),(-.061,SITA+.010),(-.011,SITA+.022),(-.009,.136),(-.032,.144),(-.032,.166),(-.024,HEAD)]
DAN=_L+[(-y,z) for y,z in _L[::-1]]                    # レールの断面。左の底から、頭を越えて、右の底へ
TOKO=[(-1.95,-.12),(-1.47,.05),(-.62,.046),(0,.040),(.62,.046),(1.47,.05),(1.95,-.12)]      # 砕石の山の断面
def sweep(M,t,a,b,Q,name,c=0.,step=8):
    """断面 Q=[(横,高さ)] を、線路に沿って伸ばす。name(i) は i 番目の面の材質"""
    K=michi.stops(t,a,b,step)
    for u,v in zip(K,K[1:]):
        g,h=t.h(u),t.h(v)
        for i,((y,z),(w,k)) in enumerate(zip(Q,Q[1:])):
            m=name(i); M.quad(m,[(*t.at(u,c+y),g+z),(*t.at(v,c+y),h+z),(*t.at(v,c+w),h+k),(*t.at(u,c+w),g+k)]); M.uv.setdefault(m,{})[len(M.f[m])-1]=[(y,1),(y,1),(w,1),(w,1)]
def rails(M,t,a,b):
    top=len(_L)-1
    for c in(-GA,GA): sweep(M,t,a,b,DAN,lambda i:"レール_頭" if i==top else "レール_腹",c)
    q=math.ceil((a-6)/25)*25+6
    while q<b-.4:                                       # 25mごとのつなぎ目。すき間と、両がわの板とボルト
        if q>a+.4:
            P=michi.Way(M,t,q,0)
            for c in(-GA,GA):
                P.box("鉄",-.005,.005,c-.0335,c+.0335,.10,HEAD+.0008)
                for s in(-1,1):
                    P.box("レール_腹",-.28,.28,*sorted((c+s*.010,c+s*.027)),SITA+.020,.139); [P.box("レール_腹",x-.012,x+.012,*sorted((c+s*.027,c+s*.044)),.108,.130) for x in(-.21,-.07,.07,.21)]
        q+=25
def loft(P,m,S):
    """S=[(y,はばの半分,上の高さ)] を長い向きにつなぐ。上の角は少し落とす"""
    f=lambda y,w,z:[(-w-.012,y,-.03),(-w,y,z-.014),(-w+.012,y,z),(w-.012,y,z),(w,y,z-.014),(w+.012,y,-.03)]; T=[f(*s) for s in S]
    for A,B in zip(T,T[1:]): [P.poly(m,[A[i],A[i+1],B[i+1],B[i]]) for i in range(5)]
    P.poly(m,T[0][::-1]); P.poly(m,T[-1])
def wood(P,r):
    """木の枕木。1本ごとに、はばと長さと向きが少しちがう。鉄の板と、犬くぎ"""
    a=r.uniform(-.012,.012); w=r.uniform(.094,.108); l=r.uniform(1.02,1.08); d=r.uniform(-.03,.03)
    f=lambda y,k,z:(y,w*k,z); S=[f(-l+d,r.uniform(.90,1),UE-r.uniform(.006,.02)),f(-l+d+.12,1,UE-.004),f(-.3,1,UE),f(.3,r.uniform(.96,1),UE-.003),f(l+d-.12,1,UE-.003),f(l+d,r.uniform(.90,1),UE-r.uniform(.006,.02))]
    loft(P,"枕木_木",S)
    for c in(-GA,GA):
        P.box("レール_腹",-.08,.08,c-.15,c+.15,.04,SITA)
        for x,s in((-.045,-1),(.045,1),(.045,-1),(-.045,1)): y=c+s*.072; h=SITA+r.uniform(.014,.026); P.box("レール_腹",x-.009,x+.009,y-.009,y+.009,.06,h); P.box("レール_腹",x-.014,x+.014,*sorted((y-s*.024,y+s*.013)),h,h+.010)
def stone(P,r):
    """コンクリートの枕木。まん中が細くて低い。ばねの留め具"""
    loft(P,"枕木_石",[(-1.0,.092,.058),(-.86,.104,.066),(-.70,.106,UE),(-.40,.106,UE),(-.22,.088,.052),(.22,.088,.052),(.40,.106,UE),(.70,.106,UE),(.86,.104,.066),(1.0,.092,.058)])
    for c in(-GA,GA):
        P.box("鉄",-.07,.07,c-.066,c+.066,.06,SITA)
        for s in(-1,1): P.box("レール_腹",-.040,.040,*sorted((c+s*.040,c+s*.118)),SITA-.006,SITA+.017); michi.drum(P,"レール_腹",0,c+s*.088,.017,.017,SITA+.017,SITA+.032,6); michi.drum(P,"レール_腹",0,c+s*.088,.008,.008,SITA+.032,SITA+.046,6)
def chip(P,x,y,z,k,r):
    """割った石1つ。角のある、傾いたかたまり（下の面は無い）"""
    a=r.uniform(0,6.283); e,f=r.gauss(0,.22),r.gauss(0,.22); w,d,h=k*r.uniform(.75,1.15),k*r.uniform(.5,.85),k*r.uniform(.40,.70); c,n=math.cos(a),math.sin(a); Q=[]
    for v,t in((-1,1.),(1,r.uniform(.45,.85))):
        for g,o in((-1,-1),(1,-1),(1,1),(-1,1)): u=g*w*t*r.uniform(.6,1.1); q=o*d*t*r.uniform(.6,1.1); Q.append((x+u*c-q*n,y+u*n+q*c,z+v*h*r.uniform(.75,1.1)+u*e+q*f))
    M=P.M
    for F in((4,5,6),(4,6,7),*((i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4))): P.poly("道床_粒",[Q[i] for i in F]); M.uv.setdefault("道床_粒",{})[len(M.f["道床_粒"])-1]=[(y,1)]*len(F)
def tsubu(P,r):
    """枕木と枕木の間の、砕石の粒。まん中が原点"""
    for i in range(420):
        x,y=r.uniform(-.31,.31),r.uniform(-1.88,1.88); w=abs(y); k=r.uniform(.017,.034)
        if abs(w-GA)<.066+k or(w<1.08 and abs(x)>.185): continue
        chip(P,x,y,(.046 if w<1.47 else .05-(w-1.47)*.354)+k*r.uniform(-.1,.4),k,r)
    for i in range(r.randrange(3)): chip(P,r.choice((-1,1))*r.uniform(.23,.30),r.uniform(-.38,.38),UE+.012,r.uniform(.014,.022),r)      # 枕木に乗った石
def ties(M,t,a,b,no,ki,bare):
    """枕木と石を並べる。no は線の番号、ki=True なら木だけ（ポイントのまわり）、bare は石を置かない区間"""
    n=max(1,round((b-a)/PITCH)); p=(b-a)/n
    for i in range(n):
        q=a+p*(i+.5); r=R("枕木",no,round(q*50)); u=R("枕木の組",no,int(q/43)).random(); pc=not ki and(u>.78 or(u>.38 and i%3==0)); P=michi.Way(M,t,q,0)      # 古い木を、3本に1本ずつコンクリートに替えていく途中の所が多い
        k=r.randrange(1 if pc else 7); share.put(P,("コンクリートの枕木" if pc else "木の枕木")+str(k),lambda Q:(stone if pc else wood)(Q,R("枕木の形",k)),r.uniform(-.012,.012),0,0,(0 if r.random()<.5 else math.pi)+(0 if pc else r.gauss(0,.008)))
        x=q+p/2
        if i<n-1 and not any(c<x<d for c,d in bare): k=r.randrange(6); share.put(michi.Way(M,t,x,0),f"線路の砕石{k}",lambda Q:tsubu(Q,R("砕石の形",k)),0,0,0,0 if r.random()<.5 else math.pi)
# ---- 材質
def surface(t,b,n,c):
    from hosou import Net
    N=Net(t); N.put(b.inputs["Roughness"],.9); b.inputs["Specular IOR Level"].default_value=.25
    if n=="レール_頭":                                    # 車輪でみがかれた筋。ふちに薄いさび
        g=N.noise(1.3,3).outputs[0]; t.links.new(N.mix(N.ramp(g,.45,.75,0,.35),c,(.23,.17,.13)),b.inputs["Base Color"]); b.inputs["Metallic"].default_value=.85; N.put(b.inputs["Roughness"],N.ramp(g,.3,.7,.22,.42)); return
    if n=="レール_腹":
        s=N.m("MULTIPLY",N.ramp(N.noise(3.1,5,.65).outputs[0],.3,.7,.72,1.35),N.ramp(N.noise(90,2).outputs[0],.3,.7,.8,1.2)); t.links.new(N.scale(c,s),b.inputs["Base Color"]); return
    o=t.nodes.new("ShaderNodeObjectInfo").outputs["Random"]
    if n.startswith("枕木"):
        v=t.nodes.new("ShaderNodeTexCoord").outputs["Object"]; q=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(v,q.inputs[0]); y=N.m("ABSOLUTE",q.outputs[1]); rust=N.m("MULTIPLY",N.ramp(N.m("ABSOLUTE",N.m("SUBTRACT",y,GA)),.10,.30,1,0),N.ramp(N.noise(7,3).outputs[0],.35,.65,.25,1))
        if n=="枕木_木":                                 # 長い木目、割れ、白っぽく枯れた面。1本ごとに色がちがう
            w=t.nodes.new("ShaderNodeCombineXYZ"); N.put(w.inputs[0],N.m("MULTIPLY",q.outputs[0],1.)); N.put(w.inputs[1],N.m("MULTIPLY",q.outputs[1],.045)); N.put(w.inputs[2],N.m("MULTIPLY",o,37.)); g=N.noise(62,4,.6,w.outputs[0]).outputs[0]; k=N.ramp(N.noise(24,3,.5,w.outputs[0]).outputs[0],.60,.66)
            s=N.m("MULTIPLY",N.ramp(g,.3,.7,.62,1.45),N.ramp(o,0,1,.72,1.5)); col=N.mix(N.m("MULTIPLY",N.ramp(N.noise(2.6,3).outputs[0],.40,.66),.55),N.scale(c,s),N.scale((.19,.168,.145),s)); col=N.mix(N.m("MULTIPLY",k,.85),col,(.018,.014,.011))
            p=t.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value=.6; p.inputs["Distance"].default_value=.006; t.links.new(N.m("SUBTRACT",g,k),p.inputs["Height"]); t.links.new(p.outputs[0],b.inputs["Normal"])
        else: s=N.m("MULTIPLY",N.ramp(N.noise(3.4,5,.65).outputs[0],.3,.7,.70,1.14),N.ramp(o,0,1,.86,1.1)); col=N.scale(c,N.m("MULTIPLY",s,N.ramp(N.noise(120,2).outputs[0],.3,.7,.86,1.1)))
        t.links.new(N.mix(N.m("MULTIPLY",rust,.62),col,(.095,.056,.038)),b.inputs["Base Color"]); return
    u=t.nodes.new("ShaderNodeUVMap"); u.uv_map="道"; q=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(u.outputs[0],q.inputs[0]); y=N.m("ABSOLUTE",q.outputs[0])      # 砕石。y = 線路の中心からの横
    if n=="道床_粒": e=t.nodes.new("ShaderNodeNewGeometry").outputs["Random Per Island"]; s=N.ramp(e,0,1,.55,1.45); warm=N.m("FRACT",N.m("MULTIPLY",e,17.3))
    else:
        g=N.cell(25,"F1",N.bend(31,.045)); w=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(g.outputs[1],w.inputs[0]); s=N.m("MULTIPLY",N.ramp(w.outputs[0],0,1,.55,1.40),N.ramp(g.outputs[0],.42,.80,1.,.28)); warm=w.outputs[1]
        p=t.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value=1.; p.inputs["Distance"].default_value=.016; t.links.new(N.m("ADD",N.ramp(g.outputs[0],.32,.72,1,0),N.m("MULTIPLY",N.noise(48,2).outputs[0],.9)),p.inputs["Height"]); t.links.new(p.outputs[0],b.inputs["Normal"])
    big=N.noise(.5,4,.6).outputs[0]; col=N.mix(N.m("MULTIPLY",warm,.5),N.scale(c,s),N.scale((.25,.19,.14),s))
    col=N.mix(N.m("MULTIPLY",N.ramp(N.m("ABSOLUTE",N.m("SUBTRACT",y,GA)),.05,.42,1,0),N.ramp(big,.30,.60,.35,.72)),col,N.scale((.135,.085,.058),s))      # レールのわきは、鉄の粉で赤茶
    col=N.mix(N.m("MULTIPLY",N.ramp(y,1.45,1.95),.6),col,N.scale((.13,.115,.075),s)); t.links.new(col,b.inputs["Base Color"])                         # すそは、土と草の色へ
