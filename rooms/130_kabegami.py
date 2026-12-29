"""台所と玄関の白い壁紙に、住んだ年月を出す。上ほど濃い煮炊きの油やけ、すみの煤け、継ぎ目の口あきと糊のしみ、冷蔵庫の上の黒ずみ、戸口とスイッチの手あか、暦を外した跡、玄関のすみの湿気の黒かび、傘と鞄のすれ、下駄箱の上のこすれ。020 が付けた床ぎわの汚れの上に重ねる。形と名前は変えず、部屋の内を向いた面だけに掛ける"""
import bpy,os,runpy
from mathutils import Vector
G=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"020_kabe.py"))["G"]      # 節をつなぐ道具は、壁の改良と同じ物を使う
NAME="薄い塗装"
def find(n):
    o=bpy.data.objects.get(n)
    if not o: return None
    q=[o.matrix_world@Vector(b) for b in o.bound_box]; return [min(v[i] for v in q) for i in range(3)],[max(v[i] for v in q) for i in range(3)]
def age(m):
    t=m.node_tree; b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None)
    if not b or t.nodes.get("壁紙の年月"): return 0
    g=G(t); geo=t.nodes.new("ShaderNodeNewGeometry"); geo.name="壁紙の年月"; P=geo.outputs["Position"]
    def xyz(v): n=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(v,n.inputs[0]); return n.outputs
    x,y,z=xyz(P); nx,ny,nz=xyz(geo.outputs["True Normal"])
    M=lambda *a: a[0] if len(a)==1 else g.m("MULTIPLY",a[0],M(*a[1:])); sub=lambda a,b: g.m("SUBTRACT",a,b); add=lambda a,b: g.m("ADD",a,b); near=lambda v,c: g.m("ABSOLUTE",sub(v,c)); both=lambda v,a,b: M(g.m("GREATER_THAN",v,a),g.m("LESS_THAN",v,b))
    room=M(both(x,-.02,1.98),both(y,-3.97,-.10),g.m("LESS_THAN",g.m("ABSOLUTE",nz),.5))
    W=M(room,g.m("GREATER_THAN",nx,.5)); E=M(room,g.m("LESS_THAN",nx,-.5)); N=M(room,g.m("GREATER_THAN",ny,.5)); S=M(room,g.m("LESS_THAN",ny,-.5)); side=add(W,E); u=add(M(side,y),M(sub(1.,side),x))      # W は X=0（冷蔵庫の側）、E は X=1.95（風呂の側）、N は玄関扉の壁、S は居間との境
    big=g.noise(P,1.7,4,.6); mid=g.noise(P,8,6,.5); fine=g.noise(P,70,3); streak=g.noise(g.vec(M(u,9),M(sub(nx,ny),4),M(z,1.4)),1,4,.25)
    f=b.inputs["Base Color"]; col=f.links[0].from_socket if f.is_linked else tuple(f.default_value)
    def mul(k,c):
        nonlocal col; col=g.tint(col,k,c)
    rag=lambda v,k,by=mid: add(v,M(sub(by,.5),k))
    dot=lambda cu,cz,r0,r1,k=.0,by=mid: g.ramp(rag(g.m("SQRT",add(M(sub(u,cu),sub(u,cu)),M(sub(z,cz),sub(z,cz)))),k,by),r1,r0)      # (cu,cz) を中心に、r0 まで濃く r1 で消える
    # 煮炊きの油やけ。上ほど、台所の奥ほど濃い。下へ細くたれる
    cook=g.ramp(y,-3.6,-.5,.55,1.); mul(M(room,g.ramp(rag(rag(z,.8,big),.12,streak),.75,2.15),cook),(.83,.765,.64))
    mul(M(room,g.ramp(streak,.50,.68),g.ramp(z,.9,1.9),cook,.30),(.82,.75,.63)); mul(M(room,g.ramp(big,.40,.64),.7),(.91,.885,.83))
    # 四すみ。風の通らない所に煤がたまる
    corner=g.m("MINIMUM",g.m("MINIMUM",near(y,-3.945),near(y,-.12)),9.); c2=g.m("MINIMUM",near(x,0.),near(x,1.95)); d=add(M(side,corner),M(sub(1.,side),c2))
    mul(M(room,g.ramp(rag(d,.10),.17,.0),g.ramp(big,.30,.6,.45,1.),.75),(.74,.68,.58)); mul(M(room,g.ramp(d,.007,.002),g.ramp(mid,.34,.5),.8),(.30,.25,.19))
    # 継ぎ目。92cm ごと（020 と同じ場所）。糊のしみと、口のあいた所
    w=g.m("PINGPONG",add(u,.31),.46); gap=g.ramp(g.noise(g.vec(M(u,1.1),M(sub(nx,ny),3),M(z,2.6)),1,3),.46,.60)
    mul(M(room,g.ramp(rag(w,.030),.042,.004),g.ramp(streak,.30,.6,.45,1.),.6),(.84,.75,.60)); mul(M(room,g.ramp(near(rag(w,.004),.0075),.0065,.001),gap,.8),(1.16,1.16,1.15)); mul(M(room,g.ramp(sub(w,M(gap,.0014)),.0012,.0004),.8),(.34,.28,.21))
    # 冷蔵庫とレンジの上。暖まった空気が運んだほこり
    R=find("冷蔵庫")
    if R:
        c,h=(R[0][1]+R[1][1])/2,(R[1][1]-R[0][1])/2; up=sub(z,R[1][2]); mul(M(W,g.ramp(rag(near(y,c),.30,streak),h+.16,h-.12),g.ramp(up,.95,.15),g.ramp(up,-.5,-.1),.85),(.60,.54,.44))
    # 差し込みのまわりの黒ずみ
    for n in("201 家電配線｜化粧枠",):
        B=find(n)
        if B: mul(M(W,dot((B[0][1]+B[1][1])/2,(B[0][2]+B[1][2])/2,.05,.17,.10),.8),(.62,.54,.42))
    # 手あか。風呂の戸の両わき、玄関の戸口、スイッチ
    door=g.m("MINIMUM",near(y,-2.10),near(y,-3.18)); hand=M(g.ramp(z,.38,.62),g.ramp(z,1.42,1.05)); mul(M(E,hand,g.ramp(rag(door,.16),.24,.03),g.ramp(mid,.32,.58,.3,1.),.75),(.68,.60,.48))
    mul(M(N,hand,g.ramp(rag(g.m("MINIMUM",near(x,.52),near(x,1.50)),.12),.17,.02),g.ramp(mid,.32,.58,.3,1.),.7),(.68,.60,.48))
    B=find("スイッチ")
    if B: mul(M(S,dot((B[0][0]+B[1][0])/2,(B[0][2]+B[1][2])/2-.03,.05,.19,.12),.8),(.64,.55,.42))
    # 前の住人の暦を外した跡。中は元の白さが残り、ふちに煤、上に画びょうの穴
    a,b1,z0,z1=-3.60,-3.24,1.16,1.67; q=g.m("MAXIMUM",sub(near(y,(a+b1)/2),(b1-a)/2),sub(near(z,(z0+z1)/2),(z1-z0)/2)); mul(M(W,g.ramp(q,.004,-.005),.85),(1.07,1.085,1.12)); mul(M(W,g.ramp(near(q,.005),.016,.0),g.ramp(mid,.3,.6,.35,1.),.4),(.74,.68,.57)); mul(M(W,dot((a+b1)/2,z1-.014,.0035,.0055)),(.12,.09,.07))
    # 玄関のすみの湿気。外の壁に近い低い所に、点々と黒かび
    damp=M(g.ramp(rag(z,.6,big),.80,.05),add(M(side,g.ramp(rag(y,.30),-3.45,-3.90)),M(N,g.ramp(rag(c2,.25),.42,.05)))); mul(M(room,damp,.8),(.74,.68,.55)); mul(M(room,g.ramp(damp,.15,.7),g.ramp(fine,.54,.66),g.ramp(mid,.40,.58),.85),(.27,.26,.22))
    # 物のすれ。鞄掛けの下と、下駄箱の上
    B=find("鞄掛け")
    if B: c=(B[0][1]+B[1][1])/2; mul(M(E,g.ramp(rag(near(y,c),.10),.17,.04),g.ramp(z,B[0][2]-.42,B[0][2]-.30),g.ramp(z,B[1][2]+.02,B[0][2]-.06),g.ramp(streak,.34,.6,.35,1.),.85),(.66,.58,.46))
    B=find("下駄箱天板")
    if B:
        up=sub(z,B[1][2]); k=M(W,g.ramp(y,B[0][1]-.03,B[0][1]+.03),g.ramp(y,B[1][1]+.03,B[1][1]-.03)); mul(M(k,g.ramp(rag(up,.10),.13,.0),.8),(.60,.51,.38)); mul(M(k,g.ramp(near(rag(up,.02),.075),.006,.002),g.ramp(mid,.46,.55),.55),(.42,.36,.29))
    t.links.new(col,f); return 1
def improve():
    bpy.context.view_layer.update(); m=bpy.data.materials.get(NAME)
    return f"壁紙 {age(m) if m and m.use_nodes and m.node_tree else 0}、目印 {[n for n in('冷蔵庫','201 家電配線｜化粧枠','スイッチ','鞄掛け','下駄箱天板') if find(n)]}"
