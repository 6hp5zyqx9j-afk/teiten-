"""ますを組み立てて Blender の物にする。build(tiles=None, near=None): near のますだけ細かく、遠くは粗く"""
import bpy,math,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import city,kit,michi,tettou,tsuji,senro,kawa,oogawa,doboku,shisetsu,hosou,ki,kusa,hei,kuruma,kabe,wakimizu,kidou
from city import T,N,G
C={"ろう石":(.46,.45,.43),"土間":(.235,.228,.21),"金箔":(.50,.30,.075),"壁_石":(.50,.47,.40),"街灯":(.66,.66,.62),"軒裏":(.50,.47,.40),"鼻_白":(.52,.50,.45),"鼻_茶":(.105,.065,.042),"戸袋":(.37,.34,.29),"門":(.055,.05,.048),"布_白":(.72,.72,.70),"布_青":(.20,.32,.47),"布_桃":(.60,.32,.34),"布_紺":(.045,.06,.12),"布_黄":(.62,.52,.26),"箱_赤":(.27,.055,.04),"箱_黄":(.40,.29,.07),"箱_青":(.075,.13,.23),"段ボール":(.33,.23,.13),"瓶":(.055,.030,.010),"油じみ":(.20,.165,.12),"灯具":(.50,.49,.44),"苔":(.045,.060,.022),"壁_白":(.62,.61,.57),"壁_クリーム":(.56,.49,.36),"壁_灰":(.34,.34,.33),"壁_茶":(.25,.17,.12),"壁_ベージュ":(.45,.37,.28),"壁_薄緑":(.36,.41,.34),"タイル_茶":(.26,.13,.08),"タイル_灰":(.28,.29,.30),"基礎":(.33,.32,.30),"屋根_黒":(.045,.045,.05),"屋根_灰":(.14,.14,.15),"屋根_茶":(.16,.08,.05),"屋根_青":(.055,.075,.095),"屋上":(.27,.28,.27),"窓":(.035,.045,.05),"店の窓":(.10,.10,.09),"サッシ":(.42,.42,.40),"玄関戸":(.13,.09,.06),"室外機":(.55,.54,.49),"塀_ブロック":(.32,.31,.29),"塀_白":(.55,.53,.48),"生垣":(.05,.10,.03),"葉":(.075,.145,.038),"葉_明":(.125,.21,.055),"葉_暗":(.04,.082,.024),"幹":(.115,.092,.072),"芝":(.11,.15,.05),"土":(.185,.153,.112),"木":(.18,.10,.05),"朱":(.42,.06,.03),"電柱":(.33,.32,.30),"鉄":(.12,.12,.12),"タイヤ":(.02,.02,.02),"車_白":(.68,.68,.66),"車_銀":(.38,.39,.40),"車_黒":(.03,.03,.035),"車_青":(.05,.10,.24),"車_赤":(.33,.03,.03),"看板灯_赤":(.45,.04,.03),"看板灯_青":(.04,.11,.35),"看板灯_緑":(.04,.22,.09),"看板灯_白":(.65,.64,.6),"看板灯_黄":(.6,.42,.04),"看板_赤":(.45,.04,.03),"看板_青":(.04,.11,.35),"看板_緑":(.04,.22,.09),"看板_白":(.65,.64,.6),"看板_黄":(.6,.42,.04),"道":(.085,.085,.088),"線":(.55,.55,.52),"側溝":(.27,.27,.255),"歩道":(.25,.235,.22),"道_継ぎ":(.058,.058,.061),"道_古い":(.125,.123,.118),"鉄ぶた":(.10,.095,.09),"電線":(.018,.018,.02),"碍子":(.6,.6,.58),"変圧器":(.44,.45,.44),"黄":(.62,.42,.02),"橙":(.62,.2,.02),"鏡":(.55,.6,.64),"柵":(.5,.5,.47),"鉄_灰":(.40,.41,.41),"信号_青":(.03,.45,.33),"信号_黄":(.22,.13,.01),"信号_赤":(.2,.02,.01),"灯":(.72,.75,.76),"素焼き":(.36,.15,.07),"シャッター":(.40,.40,.38),"シャッター_緑":(.20,.27,.23),"店の床":(.30,.27,.23),"店の灯_夜通し":(.9,.88,.8),"店の灯":(.9,.88,.8),"硝子":(.9,.92,.92),"雨どい":(.36,.32,.27),"すりガラス":(.30,.34,.35),"カーテン_白":(.42,.41,.37),"カーテン_茶":(.24,.17,.11),"カーテン_緑":(.14,.18,.13),"地面":(.24,.23,.20),"砕石":(.20,.18,.16),"枕木":(.24,.23,.21),"レール":(.22,.17,.13),"川":(.05,.075,.07),"護岸":(.31,.31,.29),"ホーム":(.36,.35,.33)}
C["窓_昼"]=C["窓"]; C.update(kuruma.COL); C.update(kuruma.EXTRA); C.update(kabe.C); C.update({"内"+k[1:]:v for k,v in C.items() if k.startswith("壁_")})
[C.update(m.C) for m in(kusa,doboku,shisetsu,kidou)]
GLOSS={"浴室タイル":.22,"浴室床":.28,"湯":.05,"板_脱衣":.38,"窓":.06,"窓_昼":.06,"街灯":.4,"店の窓":.08,"川":.09,"池":.07,"青緑":.06,"車_白":.2,"車_銀":.2,"車_黒":.15,"車_青":.2,"車_赤":.2,"レール":.35,"鏡":.03,"灯":.25,"碍子":.3,"すりガラス":.32,"カーテン_白":.12,"カーテン_茶":.12,"カーテン_緑":.12,**kuruma.GL}
SIDING={"タイル_茶":.10,"タイル_灰":.10,"護岸":.42,"シャッター":.075,"シャッター_緑":.075,"塀_ブロック":.20,**shisetsu.SIDING}      # 横の目地の間かく
def foot(t,z):
    """足もとからの高さ。坂の上の家でも、汚れと目地が足もとから始まる。使い回す形は、置いた高さを引く"""
    a=t.nodes.new("ShaderNodeAttribute"); a.attribute_name="地"; o=t.nodes.new("ShaderNodeObjectInfo"); q=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(o.outputs["Location"],q.inputs[0]); m=t.nodes.new("ShaderNodeMath"); m.operation="SUBTRACT"; t.links.new(z,m.inputs[0]); t.links.new(q.outputs[2],m.inputs[1]); k=t.nodes.new("ShaderNodeMath"); k.operation="SUBTRACT"; t.links.new(m.outputs[0],k.inputs[0]); t.links.new(a.outputs["Fac"],k.inputs[1]); return k.outputs[0]
def mat(n):
    k="街｜"+n; m=bpy.data.materials.get(k)
    if m: return m
    m=bpy.data.materials.new(k); m.use_nodes=True; t=m.node_tree; b=next(x for x in t.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=GLOSS.get(n,.82); c=C[n]; b.inputs["Base Color"].default_value=(*c,1)
    if n in("川","池","青緑","湯"):      # さざ波。大きなうねりと細かい波
        g=t.nodes.new("ShaderNodeNewGeometry"); p=t.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value=.35; p.inputs["Distance"].default_value=.05; q=t.nodes.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value=2.6; q.inputs["Detail"].default_value=5; t.links.new(g.outputs["Position"],q.inputs["Vector"]); t.links.new(q.outputs[0],p.inputs["Height"]); t.links.new(p.outputs[0],b.inputs["Normal"])
    if n=="灯": b.inputs["Emission Color"].default_value=(1,.98,.93,1); b.inputs["Emission Strength"].default_value=.22      # 自販機の明かり
    if n=="硝子":      # 正面は中が見え、斜めからは空が映る。裏から見ても同じ（板1枚なので）
        o=next(x for x in t.nodes if x.type=="OUTPUT_MATERIAL"); a=t.nodes.new("ShaderNodeBsdfTransparent"); a.inputs[0].default_value=(.86,.89,.88,1); q=t.nodes.new("ShaderNodeBsdfGlossy"); q.inputs["Roughness"].default_value=.03; f=t.nodes.new("ShaderNodeFresnel"); f.inputs[0].default_value=1.45; g=t.nodes.new("ShaderNodeNewGeometry"); u=t.nodes.new("ShaderNodeMapRange"); u.inputs[3].default_value=1.45; u.inputs[4].default_value=1/1.45; t.links.new(g.outputs["Backfacing"],u.inputs[0]); t.links.new(u.outputs[0],f.inputs[0]); x=t.nodes.new("ShaderNodeMixShader"); t.links.new(f.outputs[0],x.inputs[0]); t.links.new(a.outputs[0],x.inputs[1]); t.links.new(q.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0]); return m
    if n=="金箔": b.inputs["Metallic"].default_value=.75; b.inputs["Roughness"].default_value=.34      # 寺の金。古びて、光りすぎない
    if n=="スクリーン": b.inputs["Emission Color"].default_value=(1,.97,.90,1); b.inputs["Emission Strength"].default_value=.2      # 映画館。うすく照らされた幕
    if n.startswith("看板灯_"): b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=.55      # 中に灯りの入った、夜通しの看板
    if n.startswith("店の灯"): b.inputs["Emission Color"].default_value=(1,.95,.84,1); b.inputs["Emission Strength"].default_value=5
    if n=="幹": ki.bark(t,b,n,c); return m
    if n in("段石","蹴上","手すり"): hosou.old(t,b,n,c); return m
    if n in ki.LEAF or n in kusa.LEAF: ki.surface(t,b,n,c); return m
    if n in hosou.PAVE: hosou.surface(t,b,n,c); return m
    if n in hosou.SLAB: hosou.slab(t,b,n,c); return m
    if n in kidou.C: kidou.surface(t,b,n,c); return m
    if n in kusa.SOIL: kusa.soil(t,b,n,c); return m
    if n in doboku.GRASS: doboku.turf(t,b,n,c); return m
    if n in doboku.STONE: doboku.surface(t,b,n,c); return m
    if n in hosou.PAINT: hosou.paint(t,b,n,c); return m
    if n not in GLOSS:   # 大きなむらと、近くで見える細かい粒
        g=t.nodes.new("ShaderNodeNewGeometry"); mix=None
        for s,d in((.21,.14),(1.3,.07),(38,.10)):
            q=t.nodes.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value=s; q.inputs["Detail"].default_value=6; t.links.new(g.outputs["Position"],q.inputs["Vector"]); r=t.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value=.3; r.inputs["From Max"].default_value=.7; r.inputs["To Min"].default_value=1-d; r.inputs["To Max"].default_value=1+d*.6; t.links.new(q.outputs[0],r.inputs[0])
            if mix is None: mix=r.outputs[0]
            else: x=t.nodes.new("ShaderNodeMath"); x.operation="MULTIPLY"; t.links.new(mix,x.inputs[0]); t.links.new(r.outputs[0],x.inputs[1]); mix=x.outputs[0]
        def mul(o):
            nonlocal mix
            x=t.nodes.new("ShaderNodeMath"); x.operation="MULTIPLY"; t.links.new(mix,x.inputs[0]); t.links.new(o,x.inputs[1]); mix=x.outputs[0]
        def ramp(o,a,e,c0,c1): r=t.nodes.new("ShaderNodeMapRange"); [setattr(r.inputs[i],"default_value",w) for i,w in((1,a),(2,e),(3,c0),(4,c1))]; t.links.new(o,r.inputs[0]); return r.outputs[0]
        if n.startswith(("壁_","外壁_","煉瓦壁","タイル_","塀_","シャッター","護岸","板壁","鉄板_")):      # たてに長い雨だれと、足もとの泥はね、横の目地
            s=t.nodes.new("ShaderNodeVectorMath"); s.operation="MULTIPLY"; s.inputs[1].default_value=(3.4,3.4,.16); t.links.new(g.outputs["Position"],s.inputs[0]); q=t.nodes.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value=1; q.inputs["Detail"].default_value=5; q.inputs["Roughness"].default_value=.62; t.links.new(s.outputs[0],q.inputs["Vector"]); mul(ramp(q.outputs[0],.50,.74,1,.66 if n.startswith("壁_") else .86 if n.startswith("外壁_") else .8))
            z=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(g.outputs["Position"],z.inputs[0]); up=foot(t,z.outputs[2]); mul(ramp(up,0,.7,.72,1))
            if n in hei.ALL: hei.medi(t,b,n,g,up,mul)
            elif n in kabe.C or n=="煉瓦壁": kabe.hari(t,b,n,g,up,mul)
            elif n.startswith("壁_"): kabe.nuri(t,b,g,mul)
            elif n in SIDING: d=SIDING[n]; k=t.nodes.new("ShaderNodeMath"); k.operation="PINGPONG"; k.inputs[1].default_value=d/2; t.links.new(up,k.inputs[0]); mul(ramp(k.outputs[0],0,min(.012,d*.13),.62,1))
        v=t.nodes.new("ShaderNodeVectorMath"); v.operation="SCALE"; v.inputs[0].default_value=c; t.links.new(mix,v.inputs["Scale"]); t.links.new(v.outputs[0],b.inputs["Base Color"])
    return m
def tile(tx,ty,L,omit=()):
    """1つのます。omit は、建てない敷地の番号（l["s"]）。L: 1 = 遠くから見る大きさと屋根、2 = 窓、3 = 塀や電柱や草まで"""
    M=kit.Mesh(); M.L=L; B=(tx*T,(tx+1)*T,ty*T,(ty+1)*T); I=lambda k:city.items(tx,ty,k); sp=city.special(tx,ty); skip=sp.get("SKIP",()) if sp else ()
    doboku.nature(M,tx,ty,L)
    for r in I("道"): michi.road(M,r,L); r.kind=="高" and doboku.elevated(M,r,L)
    for n in I("交差点"): michi.corner(M,n,L)
    ps=michi.poles(M,I("電柱")) if L>=3 else []; senro.side(M,B,L); kawa.river(M,B,L); oogawa.river(M,B,L)
    for q in city.chizu()["水面"]: city.key(*q["p"][0])==(tx,ty) and doboku.water(M,q,L)
    for l in I("敷地"): l.get("name") in skip or l["s"] in omit or kit.lot(M,l,L,ps)
    for p in I("点"): shisetsu.busstop(M,p,L)
    tettou.build(M,tx,ty,L); tsuji.build(M,tx,ty,L); wakimizu.build(M,tx,ty,L)
    if sp: sp["build"](kit,lambda x,y,a=0.: kit.Put(M,x,y,a,city.ground(x,y)),city.ground)
    return M
def solid(M,name):
    """ためた面を、1つの物にする"""
    V=[];F=[];I=[];ms=[];U=[];H=[]
    for k,(m,v) in enumerate(M.v.items()): a=len(V); V+=v; H+=M.b[m]; f=M.f[m]; F+=[tuple(i+a for i in q) for q in f]; I+=[k]*len(f); ms.append(mat(m)); u=M.uv.get(m,{}); U+=[c for i,q in enumerate(f) for c in(u.get(i) or [(0,0)]*len(q))] if M.uv else []
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); [me.materials.append(m) for m in ms]; me.polygons.foreach_set("material_index",I)
    me.attributes.new("地","FLOAT","POINT").data.foreach_set("value",H)
    if U: me.uv_layers.new(name="道").data.foreach_set("uv",[c for q in U for c in q])
    me.update(); return me
def build(tiles=None,near=None,reach=1):
    col=bpy.data.collections.get("TOWN") or bpy.data.collections.new("TOWN")
    if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
    n=0
    for tx,ty in tiles or city.masu():
        L=city.level(tx,ty)
        if near is not None and max(abs(tx-near[0]),abs(ty-near[1]))>reach: L=1
        me=solid(tile(tx,ty,L),f"街_{tx}_{ty}"); col.objects.link(bpy.data.objects.new(me.name,me)); n+=sum(p.loop_total-2 for p in me.polygons)
    return n
