"""舗装の表面。骨材の粒、日に焼けた色のむら、わだち、ひび、油と水のしみ、路肩の砂ぼこり、かすれた白線。形は増やさず、材質だけで作る
   build.mat が、下の PAVE（舗装）、PAINT（白線）、SLAB（コンクリート）の材質に使う。道の面には lane() の値を付けておくと、わだちが道に沿う"""
import math
PAVE={"道":1.0,"道_継ぎ":.35,"道_古い":1.15}; PAINT=("線",); SLAB=("側溝","歩道","土間")                 # 数字は、ひびと色あせの強さ
def lane(w):
    """道の幅から、車の通る列の中心までの横の距離"""
    e=w/2-(3.0 if w>=14 else .5); return e/2 if w>=5.5 else 0
class Net:
    """材質の計算を、式のように書くための小さな道具"""
    def __init__(s,t): s.t=t; s.P=t.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    def put(s,i,v):
        if hasattr(v,"is_output"): s.t.links.new(v,i)
        else: i.default_value=v
    def m(s,op,a,b=0.,c=None):
        x=s.t.nodes.new("ShaderNodeMath"); x.operation=op; s.put(x.inputs[0],a); s.put(x.inputs[1],b); c is None or s.put(x.inputs[2],c); return x.outputs[0]
    def ramp(s,v,a,b,c=0.,d=1.):
        x=s.t.nodes.new("ShaderNodeMapRange"); x.interpolation_type="SMOOTHSTEP"; [s.put(x.inputs[i],q) for i,q in enumerate((v,a,b,c,d))]; return x.outputs[0]
    def noise(s,k,d=2,r=.5,v=None): x=s.t.nodes.new("ShaderNodeTexNoise"); s.t.links.new(v or s.P,x.inputs["Vector"]); x.inputs["Scale"].default_value=k; x.inputs["Detail"].default_value=d; x.inputs["Roughness"].default_value=r; return x
    def cell(s,k,f,v=None): x=s.t.nodes.new("ShaderNodeTexVoronoi"); x.feature=f; x.inputs["Scale"].default_value=k; s.t.links.new(v or s.P,x.inputs["Vector"]); return x
    def bend(s,k,a):
        """位置を、もやもやと曲げる。ひびが、まっすぐな網にならないように"""
        n=s.noise(k,2,.6).outputs[1]; x=s.t.nodes.new("ShaderNodeVectorMath"); x.operation="MULTIPLY_ADD"; s.t.links.new(n,x.inputs[0]); x.inputs[1].default_value=(a,a,0); s.t.links.new(s.P,x.inputs[2]); return x.outputs[0]
    def mix(s,f,a,b):
        x=s.t.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; s.put(x.inputs[0],f); [s.put(x.inputs[i],v if hasattr(v,"is_output") else (*v,1)) for i,v in((6,a),(7,b))]; return x.outputs[2]
    def scale(s,c,k): x=s.t.nodes.new("ShaderNodeVectorMath"); x.operation="SCALE"; s.put(x.inputs[0],c); s.put(x.inputs["Scale"],k); return x.outputs[0]
def cracks(N,k,wear):
    """長いひびと、わだちにできる亀の甲のひび。0 = 無い、1 = ひび"""
    d=N.cell(.27,"DISTANCE_TO_EDGE",N.bend(.9,1.1)).outputs[0]; far=N.m("MULTIPLY",N.ramp(d,.0006,.0030,1,0),N.ramp(N.noise(.16,3).outputs[0],.47,.56))
    d=N.cell(3.6,"DISTANCE_TO_EDGE",N.bend(5,.12)).outputs[0]; g=N.m("ADD",N.noise(.24,4,.6).outputs[0],N.m("MULTIPLY",wear,.07)); net=N.m("MULTIPLY",N.ramp(d,.010,.034,.8,0),N.ramp(g,.60,.67))
    return N.m("MULTIPLY",N.m("MAXIMUM",far,net),min(1,k))
def surface(t,b,n,c):
    N=Net(t); k=PAVE.get(n,1); u=t.nodes.new("ShaderNodeUVMap"); u.uv_map="道"; q=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(u.outputs[0],q.inputs[0]); a=N.m("ABSOLUTE",q.outputs[0]); has=N.m("GREATER_THAN",q.outputs[1],.5); l=N.m("SUBTRACT",a,N.m("SUBTRACT",q.outputs[1],1.))      # l = 列の中心からの横の距離
    side=N.m("ABSOLUTE",l); soft=N.noise(.55,3).outputs[0]; rut=N.m("MULTIPLY",has,N.ramp(N.m("ABSOLUTE",N.m("SUBTRACT",side,.74)),.08,.46,1,0)); oil=N.m("MULTIPLY",has,N.m("MULTIPLY",N.ramp(side,.05,.42,1,0),N.ramp(soft,.40,.66)))
    stone=N.cell(105,"F1").outputs[1]; w=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(stone,w.inputs[0]); s=N.ramp(w.outputs[0],.0,1.,.62,1.30); light=N.ramp(w.outputs[1],.90,.96,0,.5)                       # 粒。明るい石が、ときどき混じる
    age=N.ramp(N.noise(.045,2,.62).outputs[0],.36,.64); tone=N.m("MULTIPLY",N.ramp(age,0,1,.92,1+.55*k),N.ramp(N.noise(1.1,4,.68).outputs[0],.30,.70,.84,1.12)); tone=N.m("MULTIPLY",tone,N.m("SUBTRACT",1.,N.m("ADD",N.m("MULTIPLY",rut,.27),N.m("MULTIPLY",oil,.22)))); tone=N.m("MULTIPLY",tone,s)
    col=N.scale((c[0]*1.06,c[1]*1.02,c[2]*.95),tone); col=N.mix(light,col,(.27,.26,.24))
    dust=N.m("MULTIPLY",N.m("MULTIPLY",has,N.ramp(l,1.0,1.9)),N.ramp(N.noise(1.7,3,.7).outputs[0],.36,.68)); col=N.mix(N.m("MULTIPLY",dust,.42),col,(.20,.175,.14))
    spot=N.ramp(N.cell(.62,"F1").outputs[0],.05,.17,1,0); spot=N.m("MULTIPLY",spot,N.ramp(N.noise(.31,2).outputs[0],.53,.60)); col=N.mix(N.m("MULTIPLY",spot,.55),col,(.032,.031,.030))                  # 油のしみ
    f=cracks(N,k,rut); col=N.mix(N.m("MULTIPLY",f,.80),col,(.020,.019,.017)); t.links.new(col,b.inputs["Base Color"])
    N.put(b.inputs["Roughness"],N.m("SUBTRACT",.93,N.m("ADD",N.m("MULTIPLY",rut,.10),N.m("MULTIPLY",spot,.25)))); b.inputs["Specular IOR Level"].default_value=.35
    p=t.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value=.55; p.inputs["Distance"].default_value=.004; t.links.new(stone,p.inputs["Height"])      # 凹凸は粒だけ。ひびまで入れると、3回ずつ計算して撮影が重くなる
    t.links.new(p.outputs[0],b.inputs["Normal"])
def paint(t,b,n,c):
    """白線。粒の高い所から順にはげて、下の舗装が見える。ひびも通る"""
    N=Net(t); w=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(N.cell(105,"F1").outputs[1],w.inputs[0]); g=N.m("ADD",N.m("MULTIPLY",w.outputs[0],.20),N.noise(9,5,.72).outputs[0]); old=N.ramp(N.noise(.23,3,.6).outputs[0],.34,.66,.80,.50); off=N.ramp(N.m("SUBTRACT",g,old),-.03,.05)
    f=cracks(N,1,0.); off=N.m("MAXIMUM",N.m("MULTIPLY",off,.88),N.m("MULTIPLY",f,.85)); tone=N.ramp(N.noise(2.3,5,.65).outputs[0],.3,.7,.74,1.05); t.links.new(N.mix(off,N.scale(c,tone),(.098,.095,.090)),b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.7
def old(t,b,n,c):
    """古い階段のコンクリートと、塗りのはげた手すり"""
    N=Net(t)
    if n=="手すり":
        tone=N.ramp(N.noise(5,4,.7).outputs[0],.3,.7,.8,1.12); col=N.scale(c,tone); rust=N.ramp(N.m("ADD",N.m("MULTIPLY",N.noise(2.3,3).outputs[0],.55),N.m("MULTIPLY",N.noise(34,4,.75).outputs[0],.45)),.525,.565); col=N.mix(N.m("MULTIPLY",rust,.9),col,N.scale((.135,.058,.026),tone)); t.links.new(col,b.inputs["Base Color"]); N.put(b.inputs["Roughness"],N.ramp(rust,0,1,.5,.95)); return
    w=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(N.cell(120,"F1").outputs[1],w.inputs[0]); tone=N.m("MULTIPLY",N.ramp(w.outputs[0],0,1,.74,1.2),N.ramp(N.noise(1.1,5,.7).outputs[0],.3,.7,.70,1.15)); col=N.scale(c,tone); damp=N.ramp(N.noise(2.4,4,.72).outputs[0],.44,.66); col=N.mix(N.m("MULTIPLY",damp,.55),col,N.scale((.075,.070,.056),tone))
    moss=N.m("MULTIPLY",N.ramp(N.noise(.7,4,.65).outputs[0],.47,.62),N.ramp(N.noise(9,4,.75).outputs[0],.42,.60)); col=N.mix(N.m("MULTIPLY",moss,.62 if n=="蹴上" else .34),col,N.scale((.078,.094,.036),tone)); f=cracks(N,.8,0.); col=N.mix(N.m("MULTIPLY",f,.75),col,(.035,.033,.028)); t.links.new(col,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.94; b.inputs["Specular IOR Level"].default_value=.2
def grime(N,t,col):
    """塀や敷地の際にたまる泥と苔。面に付けた値（u=際からの距離、v=1 なら際がある）で決まる。広い所と、ほとんど無い所がある"""
    u=t.nodes.new("ShaderNodeUVMap"); u.uv_map="道"; q=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(u.outputs[0],q.inputs[0]); has=N.m("GREATER_THAN",q.outputs[1],.5); wide=N.ramp(N.noise(.33,3,.6).outputs[0],.30,.64,.03,.30); rag=N.m("MULTIPLY",N.m("SUBTRACT",N.noise(13,5,.75).outputs[0],.5),.16); d=N.m("ADD",q.outputs[0],rag)
    edge=N.m("MULTIPLY",has,N.m("SUBTRACT",1.,N.ramp(N.m("DIVIDE",d,wide),.30,1.35))); fine=N.ramp(N.noise(46,4,.8).outputs[0],.3,.7,.6,1.35); mud=N.mix(N.m("MULTIPLY",N.ramp(N.noise(1.5,4,.7).outputs[0],.50,.62),.8),(.074,.060,.042),(.050,.062,.024)); return N.mix(N.m("MULTIPLY",edge,.86),col,N.scale(mud,fine))
def slab(t,b,n,c):
    """側溝のふたと歩道。砂粒、雨でできた黒ずみ、細いひび"""
    N=Net(t); w=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(N.cell(160,"F1").outputs[1],w.inputs[0]); tone=N.m("MULTIPLY",N.ramp(w.outputs[0],0,1,.86,1.10),N.ramp(N.noise(.9,4,.7).outputs[0],.30,.70,.74,1.14)); col=N.scale(c,tone)
    dark=N.ramp(N.noise(3.1,3,.72).outputs[0],.50,.72); col=N.mix(N.m("MULTIPLY",dark,.42),col,(.095,.088,.072)); col=grime(N,t,col); f=cracks(N,.7,0.); col=N.mix(N.m("MULTIPLY",f,.7),col,(.04,.038,.033)); t.links.new(col,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.9
