"""居間の緑のカーテンとレースに、掛けっぱなしの年月を出す。日の当たるひだの山と合わせ目の端が褪せ、谷に元の緑が残る。すそは結露を吸ったしみと、ほこりの黒ずみ。引く手の高さに手あか。レースは黄ばみと、すその黒かび。形と名前は変えず、材質に色を掛ける。201号室だけが使う材質なので、開いた形も閉じた形も同じように変わる。褪せた色は、緑だけを残すと黄緑の新品に見えるので、赤と青も一緒に上げて灰色へ寄せる"""
import bpy,os,runpy
G=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"020_kabe.py"))["G"]      # 節をつなぐ道具は、壁の改良と同じ物を使う
CLOTH={"201 厚地｜室内側の織り":(0,0),"201 厚地｜屋外側の退色した裏":(0,1),"201 薄布｜室内側の織り":(1,0),"201 薄布｜屋外側の退色した裏":(1,1)}   # (レースか, 窓の側か)
MID=1.8   # 左右の布の合わせ目
def age(m,lace,back):
    t=m.node_tree; ends=[n.inputs["Base Color"] for n in t.nodes if n.type=="BSDF_PRINCIPLED"]+[n.inputs["Color"] for n in t.nodes if n.type=="BSDF_TRANSLUCENT"]   # 表の色と、日が透ける色の両方
    if not ends or t.nodes.get("カーテンの年月"): return 0
    g=G(t); geo=t.nodes.new("ShaderNodeNewGeometry"); geo.name="カーテンの年月"; P=geo.outputs["Position"]; tc=t.nodes.new("ShaderNodeTexCoord")
    def xyz(v): n=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(v,n.inputs[0]); return n.outputs
    x,y,z=xyz(P); u,d,_=xyz(tc.outputs["Generated"])      # u は布の左はしから右はし、d は 0 が部屋の側（ひだの山）、1 が窓の側。寄せても布と一緒に動く
    M=lambda *a: a[0] if len(a)==1 else g.m("MULTIPLY",a[0],M(*a[1:])); sub=lambda a,b: g.m("SUBTRACT",a,b); add=lambda a,b: g.m("ADD",a,b)
    right=g.m("GREATER_THAN",x,MID); lead=add(M(right,u),M(sub(1.,right),sub(1.,u)))      # 合わせ目の端で 0、壁の側で 1
    big=g.noise(P,2.2,4,.6); mid=g.noise(P,11,5,.4); fine=g.noise(P,70,3)
    long=g.noise(g.vec(M(u,17),M(right,9),M(z,.35)),1,3,.1); thin=g.noise(g.vec(M(u,75),M(right,5),M(z,.6)),1,3,.1)      # 布にそって縦に長いむら
    rag=lambda v,k,by=mid: add(v,M(sub(by,.5),k)); col=(1.,1.,1.,1.)
    def mul(k,c):
        nonlocal col; col=g.tint(col,k,c)
    if lace:
        mul(g.ramp(big,.3,.7,.45,1.),(.97,.93,.82)); mul(M(g.ramp(rag(z,.8,big),.9,2.0),.8),(.95,.90,.78))             # たばこと煤の黄ばみ。上ほど濃い
        mul(M(g.ramp(thin,.50,.68),.5),(.91,.87,.78))
    else:
        if back: mul(1.,(1.40,1.22,1.28))
        else: mul(M(g.ramp(rag(d,.35,long),.42,.10),.9),(1.36,1.20,1.24))                                               # 部屋の側へ出たひだの山。すれて褪せる
        mul(M(g.ramp(long,.45,.62),.85),(1.36,1.19,1.20)); mul(M(g.ramp(thin,.52,.70),.5),(1.18,1.10,1.10))               # 日の当たった所の縦の筋
        mul(M(g.ramp(rag(lead,.22,big),.26,.0),.95),(1.62,1.32,1.36))                                                 # 毎日の日を受ける、合わせ目の端
        mul(M(g.ramp(z,1.6,2.02),g.ramp(mid,.3,.6,.5,1.),.6),(.80,.78,.74))                                            # レールの下のほこり
        mul(M(g.ramp(rag(lead,.10),.17,.03),g.ramp(rag(z,.25),.28,.46),g.ramp(rag(z,.25),.98,.70),.8),(.52,.45,.36))    # 引く手。身長80cmの手の高さ
    tide=rag(rag(z,.22,big),.10); w=.8 if lace else 1.
    mul(M(g.ramp(tide,.30,.04),.75*w),(.64,.58,.48)); mul(M(g.ramp(g.m("ABSOLUTE",sub(tide,.235)),.022,.003),g.ramp(big,.36,.56),.6*w),(.58,.50,.38))      # 結露を吸ったすそと、乾いた輪のふち
    mul(M(g.ramp(rag(z,.05),.055,.015),.8),(.45,.41,.35)); mul(M(g.ramp(z,.42,.06),g.ramp(fine,.60,.67),g.ramp(mid,.46,.60),.8),(.32,.33,.29))      # すその黒ずみと、黒かびの点
    for i in ends:
        c=i.links[0].from_socket if i.is_linked else tuple(i.default_value)
        n=t.nodes.new("ShaderNodeMix"); n.data_type="RGBA"; n.blend_type="MULTIPLY"; q=[k for k in n.inputs if k.enabled]; g.put(q[0],1.); g.put(q[1],c); g.put(q[2],col); t.links.new(next(k for k in n.outputs if k.enabled),i)
    return 1
def improve():
    n=[0,0]
    for k,(lace,back) in CLOTH.items():
        m=bpy.data.materials.get(k)
        if m and m.node_tree: n[lace]+=age(m,lace,back)
    return f"厚地 {n[0]}、レース {n[1]}"
