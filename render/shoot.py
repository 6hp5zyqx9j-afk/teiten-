import bpy,mathutils,math,sys,os,json,time
T0=time.time()
from mathutils import Vector
OUT,JOBS,R=sys.argv[1:4]; SPP="16"; R=R.rstrip("/")+"/"; SHARD=[int(x) for x in (sys.argv[4] if len(sys.argv)>4 else "0/1").split("/")]; os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=R+"Apartment_201.blend",load_ui=False,use_scripts=False)
S,D=bpy.context.scene,bpy.data
for l in list(D.libraries): D.libraries.remove(l)
with D.libraries.load(R+"Resident.blend",link=False) as (a,b): b.collections=["RESIDENT"]; b.actions=a.actions
RES=b.collections[0]; S.collection.children.link(RES)
rig=next(o for o in RES.all_objects if o.type=="ARMATURE")
ACT={a.name:a for a in D.actions}
IR=D.objects.new("IR",D.lights.new("IR","POINT")); S.collection.objects.link(IR); IR.data.energy=122; IR.data.shadow_soft_size=.05
LC={}
def walk(l):
    LC[l.collection.name]=l
    for c in l.children: walk(c)
walk(bpy.context.view_layer.layer_collection)
def vis(n,on):
    c=D.collections[n]; c.hide_render=c.hide_viewport=not on
    if n in LC: LC[n].exclude=False; LC[n].hide_viewport=not on
for o in D.objects: o.hide_viewport=o.hide_viewport and o.hide_render
# 201号室から見えない場所（WORLD_202 など）は同じファイルに入っていてよい。撮影では外して軽くする
def drop_world():
    ws=[c for c in D.collections if c.name.startswith("WORLD_")]
    # 建物そのもの（屋根、1 階と隣の壁、階段、道）は残す。無いと 201 号室が宙に浮いて、下や横から日が抜ける。中の暮らしと、離れた場所の家は外す
    body=[c for w in ws if w.name!="WORLD_実家" for c in w.children if c.name.startswith(("外｜建物","外｜鉄階段","外｜道")) or c.name.endswith(("｜建具","｜天井"))]
    if body:
        B=D.collections.new("建物まわり"); S.collection.children.link(B)
        for c in body:
            for w in ws:
                if c.name in w.children: w.children.unlink(c)
            B.children.link(c); c.hide_render=c.hide_viewport=False
        def show(l,inside=False):
            inside=inside or l.collection==B
            if inside: l.exclude=False; l.hide_viewport=False
            [show(x,inside) for x in l.children]
        show(bpy.context.view_layer.layer_collection); print("done 建物まわり:",[(c.name,len(c.all_objects)) for c in body],flush=True)
    inside={o for c in ws for o in c.all_objects}; keep={o for c in D.collections if not c.name.startswith("WORLD_") and not any(c in set(w.children_recursive) for w in ws) for o in c.objects}|set(S.collection.objects)
    for o in inside-keep: D.objects.remove(o,do_unlink=True)
    for c in ws:
        for k in list(c.children_recursive)+[c]:
            try: D.collections.remove(k)
            except ReferenceError: pass
    if ws: LC.clear(); walk(bpy.context.view_layer.layer_collection); print("WORLD を外した:",len(inside-keep),"個",flush=True)
drop_world()
import town,fittings,events,basho,machi; town.fix(); fittings.fit(); events.build()
# 小物だけの小さいファイル（Props_○○.blend）を部屋に合わせる。PROP_○○ と 来客 のコレクションだけを、その場所のまま足す。壊れていても撮影は止めない
def add_parts():
    import glob
    for f in sorted(glob.glob(R+"Props_*.blend")):
        n=os.path.basename(f)
        try:
            with D.libraries.load(f,link=False) as (a,b): b.collections=[c for c in a.collections if (c.startswith("PROP_") or c=="来客") and c not in D.collections]; names=list(b.collections)
            for c in b.collections:
                for o in list(c.all_objects):
                    if o.type in("LIGHT","CAMERA","SPEAKER"): D.objects.remove(o,do_unlink=True)
                (D.collections["PROPS"] if c.name=="来客" else S.collection).children.link(c)
            PARTS[n]=names
        except Exception as e: PARTS[n]="読めません: "+type(e).__name__
    for l in list(D.libraries): D.libraries.remove(l)
    if PARTS: LC.clear(); walk(bpy.context.view_layer.layer_collection); print("足した小物:",PARTS,flush=True)
PARTS={}; add_parts()
import goods,rooms; goods.build(R,PARTS); rooms.improve(PARTS); LC.clear(); walk(bpy.context.view_layer.layer_collection); print("goods:",{k:v for k,v in PARTS.items() if k.startswith(("goods/","rooms/"))},flush=True)
PROPS=[c.name for c in D.collections["PROPS"].children]
DEF=["掛布団・通常","玄関ドア・閉","冷蔵庫・閉","窓辺・平常","壁の半纏","踏み台","冬_みかん"]
SUB=[c.name for c in RES.children]
GONE=["家具_テレビ"]
ALLPROP=[c.name for c in D.collections if c.name.startswith("PROP_")]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import additions
ADD=additions.Additions(R+"Additions.json",set(SUB),set(ACT),set(ALLPROP))
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=768,364,100
S.cycles.samples=int(SPP); S.render.resolution_percentage=int(os.environ.get("PCT","100")); S.cycles.use_denoising=True; S.render.image_settings.file_format="PNG"
S.render.use_persistent_data=False
bg=S.world.node_tree.nodes["Background"]; prog=D.objects["番組映像"]
SEAS={12:"WINTER",1:"WINTER",2:"WINTER",3:"SPRING",4:"SPRING",5:"SPRING",6:"SUMMER",7:"SUMMER",8:"SUMMER",9:"SUMMER",10:"AUTUMN",11:"AUTUMN"}
STEM={"WINTER":"冬","SPRING":"春","SUMMER":"夏","AUTUMN":"秋"}
BODY=next(o for o in RES.all_objects if o.name.startswith("胴"))
def lamp():
    """夜の街灯の柱が車を突き抜けているので、車の後ろへずらす。モデル側で動かされたら何もしない"""
    if "NIGHT_CITY" not in D.collections: return
    vis("NIGHT_CITY",True); bpy.context.view_layer.update()   # 隠れたままだと位置が計算されない
    mid=lambda o: sum((o.matrix_world@Vector(b) for b in o.bound_box),Vector())/8
    for x,dx in((-3,-2.05),(4,-.55)):   # 道の中ほどに立っていたので、塀ぎわへも寄せる
        c=next((mid(o) for o in D.collections["NIGHT_CITY"].all_objects if o.name.startswith("灯柱") and abs(mid(o).x-x)<.08 and abs(mid(o).y+8)<.08),None)
        if c is None: continue
        near=[o for o in D.collections["NIGHT_CITY"].all_objects if ((sum((o.matrix_world@Vector(b) for b in o.bound_box),Vector())/8 if o.type=="MESH" else o.matrix_world.translation)-c).xy.length<.35]
        for o in near:
            if o.parent not in near: o.matrix_world=mathutils.Matrix.Translation((dx,-.6,0))@o.matrix_world
        print("街灯をずらした:",[o.name for o in near],flush=True)
bpy.context.view_layer.update(); lamp()
def posts():
    """街灯の柱と灯具が「夜の明かり」と一緒に昼は消えていたので、昼も立っているようにする。昼は明かりだけ消す"""
    if "NIGHT_CITY" not in D.collections: return []
    N=D.collections["NIGHT_CITY"]; ps=[o for o in N.all_objects if o.type=="MESH" and o.name.startswith(("灯柱","街灯"))]
    off=D.materials.new("消えた街灯"); off.use_nodes=True; b=next(n for n in off.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(.62,.61,.56,1); b.inputs["Roughness"].default_value=.35
    heads=[]
    for o in ps:
        for c in list(o.users_collection): c.objects.unlink(o)
        D.collections["EXTERIOR"].objects.link(o); o.hide_render=o.hide_viewport=False
        if o.name.startswith("街灯"): heads+=[(o,i,k.material) for i,k in enumerate(o.material_slots)]
    return [(lambda v,o=o,i=i,m=m: setattr(o.material_slots[i],"material",m if v else off)) for o,i,m in heads]
HEADS=posts()
def damp():
    """雨の床が青い敷物に見えるのを、濡れて暗くなったコンクリートにする。モデル側で色が直されたら何もしない"""
    m=D.materials.get("濡れ面"); b=next((n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None) if m and m.node_tree else None
    if not b or b.inputs["Alpha"].is_linked or b.inputs["Base Color"].is_linked: return
    c=b.inputs["Base Color"].default_value
    if c[2]<c[0]*1.6: return
    c[0],c[1],c[2]=.045,.043,.04; b.inputs["Roughness"].default_value=.28; T=m.node_tree; n=T.nodes.new("ShaderNodeTexNoise"); g=T.nodes.new("ShaderNodeNewGeometry"); r=T.nodes.new("ShaderNodeMapRange")
    n.inputs["Scale"].default_value=3.2; n.inputs["Detail"].default_value=5; r.inputs["From Min"].default_value=.4; r.inputs["From Max"].default_value=.7; r.inputs["To Min"].default_value=.12; r.inputs["To Max"].default_value=.6
    T.links.new(g.outputs["Position"],n.inputs["Vector"]); T.links.new(n.outputs[0],r.inputs["Value"]); T.links.new(r.outputs["Result"],b.inputs["Alpha"])
damp()
def bathdoor():
    """浴室の明かりが、すりガラスの折戸から漏れるようにする。住人は映さない"""
    ps=[o for o in D.objects if o.type=="MESH" and "浴室" in o.name and "外折戸" in o.name and "ガラス" in o.name and o.data.materials]
    if not ps: return None
    old=ps[0].data.materials[0]; m=old.copy(); m.name="浴室の明かり"; T=m.node_tree; out=next(n for n in T.nodes if n.type=="OUTPUT_MATERIAL" and n.is_active_output); src=out.inputs["Surface"].links[0].from_socket
    N=T.nodes.new; L=T.links.new; g=N("ShaderNodeNewGeometry"); x=N("ShaderNodeSeparateXYZ"); r=N("ShaderNodeMapRange"); n=N("ShaderNodeTexNoise"); k=N("ShaderNodeMath"); e=N("ShaderNodeEmission"); add=N("ShaderNodeAddShader")
    L(g.outputs["Position"],x.inputs[0]); L(x.outputs["Z"],r.inputs["Value"]); r.inputs["From Min"].default_value=.7; r.inputs["From Max"].default_value=2.0; r.inputs["To Min"].default_value=.32; r.inputs["To Max"].default_value=1.0   # 上の灯りに近いほど明るい
    n.inputs["Scale"].default_value=2.2; L(g.outputs["Position"],n.inputs["Vector"]); k.operation="MULTIPLY_ADD"; L(n.outputs[0],k.inputs[0]); k.inputs[1].default_value=.35; k.inputs[2].default_value=.0
    q=N("ShaderNodeMath"); q.operation="MULTIPLY"; L(r.outputs["Result"],q.inputs[0]); w=N("ShaderNodeMath"); w.operation="ADD"; L(k.outputs[0],w.inputs[0]); w.inputs[1].default_value=.8; L(w.outputs[0],q.inputs[1]); p=N("ShaderNodeMath"); p.operation="MULTIPLY"; L(q.outputs[0],p.inputs[0]); p.inputs[1].default_value=BATH[0]
    e.inputs["Color"].default_value=(1,.73,.40,1); L(p.outputs[0],e.inputs["Strength"]); L(src,add.inputs[0]); L(e.outputs[0],add.inputs[1]); L(add.outputs[0],out.inputs["Surface"])
    l=D.lights.new("浴室の漏れ光","AREA"); l.shape="RECTANGLE"; l.size,l.size_y=1.45,.8; l.energy=BATH[1]; l.color=(1,.73,.40); o=D.objects.new(l.name,l); S.collection.objects.link(o)
    c=sum((p.matrix_world@Vector(b) for p in ps for b in p.bound_box),Vector())/(8*len(ps)); o.location=(c.x-.03,c.y,c.z); o.rotation_euler=(0,math.pi/2,0); o.visible_camera=False
    def on(v):
        o.hide_render=not v
        for p in ps: p.data.materials[0]=m if v else old
    on(False); return on
BATH=[float(x) for x in os.environ.get("BATH","0.42,6").split(",")]; BATHDOOR=bathdoor()
import dress
for n in ["家族写真"]+[f"植物_{i}" for i in range(5)]:
    if n in D.collections: vis(n,True)   # 隠れたままだと位置が計算されない
bpy.context.view_layer.update(); dress.dress(); LC.clear(); walk(bpy.context.view_layer.layer_collection); PROPS=[c.name for c in D.collections["PROPS"].children]
import daylight; daylight.keep()
if basho.new(): machi.build(); LC.clear(); walk(bpy.context.view_layer.layer_collection)   # 街はいちばん最後。物が多いので、先に建てると、ここまでの準備がぜんぶ遅くなる
import curtain
def fidget(j,key):
    """同じ場面でも、数分ごとに少しだけ違う仕草にする。同じ時間帯なら、どのカメラでも同じ仕草になる"""
    import random
    r=j["res"]; R=random.Random(key); sleep=r["shut"]; held=bool(r["item"]) or r["pose"] in("TEA","ネクタイを締める")
    keep={p.name:p.matrix_basis.copy() for p in rig.pose.bones}; rig.animation_data.action=None
    for p in rig.pose.bones: p.matrix_basis=keep[p.name]
    def turn(b,x=0,y=0,z=0):
        p=rig.pose.bones.get(b)
        if p: p.matrix_basis=p.matrix_basis@mathutils.Euler((x,y,z)).to_matrix().to_4x4()
    g=lambda s: max(-2*s,min(2*s,R.gauss(0,s)))
    if sleep:
        b=1+R.uniform(-.012,.018); p=rig.pose.bones["DEF_trunk"]; p.matrix_basis=p.matrix_basis@mathutils.Matrix.Diagonal((b,1,b,1)); turn("DEF_crown",y=g(.03)); rig.rotation_euler.z+=g(.012)
    else:
        turn("DEF_trunk",x=g(.03),z=g(.025)); turn("DEF_crown",x=g(.05),y=g(.03 if held else .12),z=g(.03)); rig.rotation_euler.z+=g(.025 if held or r.get("pos") or "こたつ" in r["pose"] or "手すり" in r["pose"] else .07)
        if R.random()<.05 and "EYES_CLOSED" in SUB: vis("EYES_OPEN",False); vis("EYES_CLOSED",True)   # まばたき
    bpy.context.view_layer.update()
TVS=["ニュース","野球","時代劇","通販"]
def setup(j,day=None):
    day=day or {}; month=day.get("month",12); season=SEAS[month]; extra=day.get("show",[])
    L=j["light"]
    mess=day.get("mess",0)
    for n in SEAS.values(): vis("SEASON_"+n,n==season)
    vis("SEASON_NEWYEAR",bool(day.get("newyear"))); vis("CLUTTER_2",False)
    for n in ["CLUTTER_0","CLUTTER_1"]: vis(n,not mess)
    for n in ["OCCUPIED","FURNITURE","PROPS"]: vis(n,True)
    vis("RESIDENT_201",False)
    for n in GONE: n in D.collections and vis(n,n not in day.get("gone",()))   # 手放した家具
    show=(set(DEF)|set(j["show"])|set(extra))-set(j["hide"])-set(day.get("gone",()))
    if season!="WINTER":
        show-={"冬_みかん","壁の半纏"}
        if "冬_みかん" not in j["hide"]: show.add({"SPRING":"春_マスクの箱","SUMMER":"夏_うちわ" if month%2 else "夏_麦茶","AUTUMN":"秋_栗"}[season])
        if season=="SUMMER": show|={"夏_風鈴","夏_蚊取り線香"}
    if mess: show.add(f"ROOM_散らかり_{mess}")
    tv=j.get("tv")
    if tv and tv!="NONE": show.add("TV_"+tv)
    for n in PROPS: vis(n,n in show)
    for n in ALLPROP: vis(n,n in j.get("props",()))   # メモで足された小物
    vis("TV_ON",bool(tv)); prog.hide_render=prog.hide_viewport=True
    vis("KOTATSU_ON",season=="WINTER" and L in("lit","glow")); vis("LIGHTS_DAY",L=="day"); vis("LIGHTS_ROOM",L=="lit" or bool(j.get("room"))); vis("LIGHTS_HALL",L!="day"); vis("NIGHT_CITY",L!="day"); [h(L!="day") for h in HEADS]; machi.night(L!="day",j.get("minute")); machi.sky(show)
    vis("LIGHTS_BATH_201",bool(j.get("bath"))); BATHDOOR and BATHDOOR(bool(j.get("bath")))
    bg.inputs[1].default_value={"day":.38,"lit":.015,"glow":.03,"dark":.004}[L]
    daylight.reset()
    if L=="day" and day.get("iso"):   # 時刻と天気の光。雨の午後、部屋にいるときは電気をつける
        dark=daylight.apply(day["iso"],j.get("minute"),day.get("cloud",0),day.get("sky",""),j["cam"])
        if dark and j["res"] and str(j["res"]["spot"])[5:10] in("CAM01","CAM02","CAM04") and not curtain.asleep(day,j.get("act",""),j.get("minute")): vis("LIGHTS_ROOM",True)
        if j["cam"] in("CAM01","CAM02","CAM04") and not D.collections["LIGHTS_ROOM"].hide_render: S.view_settings.exposure=min(S.view_settings.exposure,.32)   # 電気がついたら、カメラは増感をやめる
    if day.get("iso"):
        g=curtain.show(vis,curtain.state(day,j.get("act",""),L,j.get("minute")),"WEATHER_台風" in show)
        if L=="day" and j["cam"] in("CAM01","CAM02"): curtain.dim(g)
    train="通過する電車" in show
    if "通過する電車・光" in D.collections: vis("通過する電車・光",train and L!="day")
    if train and L=="day":
        o=D.objects.get("線路側の空")
        if o: o.data.energy*=basho.at("電車の陰り")   # 車体が近すぎて白く飛ぶ
    for o in D.collections["通過する電車"].all_objects:
        if o.type=="LIGHT": o.hide_render=L=="day" or "通過する電車・光" in D.collections
    m=D.materials.get("車窓")   # 車内の明かり。昼は外の方が明るい
    if train and m and m.use_nodes:
        b=next((n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None)
        if b: E=b.inputs["Emission Strength"]; m["e0"]=m.get("e0",E.default_value); E.default_value=m["e0"]*(.06 if L=="day" else .45)
    events.apply(day.get("iso"),j.get("minute"),L); bpy.context.view_layer.update()
    S.render.image_settings.color_depth="16" if j["cam"]=="CAM03" and L in("lit","glow") else "8"   # 夜のベランダは、grade.py が暗い所を増感する
    cam=D.objects[j["cam"]]; S.camera=cam; IR.hide_render=L!="dark"; IR.location=cam.matrix_world@Vector((0,0,-.03))
    S["calendar_month"]=month; S.update_tag()
    if "隣の人" in show and "隣の人" in D.objects: o=D.objects["隣の人"]; o.location=j["apple"][:3]; o.rotation_euler=(0,0,j["apple"][3])
    r=j["res"]; vis("RESIDENT",bool(r))
    if r:
        rig.animation_data.action=ACT["湯のみを引き寄せ、間を置く | seated tea beat"] if r["pose"]=="TEA" else ACT["POSE_"+r["pose"]]
        if hasattr(rig.animation_data,"action_slot") and rig.animation_data.action_slot is None: rig.animation_data.action_slot=rig.animation_data.action.slots[0]
        S.frame_set(r["frame"])
        on={"STEM_"+STEM[season],"EYES_CLOSED" if r["shut"] else "EYES_OPEN"}
        if r["item"]: on.add("HOLD_"+r["item"])
        if r["wear"] and (r.get("added") or season=="WINTER" or r["wear"] not in ("マフラー","半纏")): on.add("WEAR_"+r["wear"])
        for n in SUB: vis(n,n in on)
        BODY.data.shape_keys.key_blocks["熟れ"].value=day.get("ripe",.5)
        s=D.objects[r["spot"]]; rig.location=s.matrix_world.translation; z=s.matrix_world.to_euler().z
        if r.get("pos"): rig.location=r["pos"]; z=r["rot"]
        if r.get("face"): d=D.objects[j.get("facecam",j["cam"])].matrix_world.translation-rig.location; z=math.atan2(d.y,d.x)+math.pi/2
        rig.rotation_euler=(0,0,z+r.get("turn",0))
    bpy.context.view_layer.update()
def check():
    """モデルの更新で名前が変わっていないか。足りなければ撮らずに止める（前の写真がそのまま使われる）"""
    J=json.load(open(JOBS)); miss=set()
    for j in list(J["scenes"].values())+[x for d in J["days"].values() for x in d.get("scenes",{}).values()]:
        for n in j["show"]+j["hide"]:
            if n not in D.collections: miss.add(n)
        r=j["res"]
        if r:
            if not r.get("pos") and r["spot"] not in D.objects: miss.add(r["spot"])
            if r["pose"]!="TEA" and "POSE_"+r["pose"] not in ACT: miss.add("POSE_"+r["pose"])
            for k,p in(("item","HOLD_"),("wear","WEAR_")):
                if r[k] and p+r[k] not in SUB: miss.add(p+r[k])
    return sorted(set(miss)-{"来客","隣の人"})   # 「来客」はまだ無くてもよい（作られた日から映る）
def scene_of(d,shot):
    """撮る 1 枚の設定: 元の場面に、天気とメモの足し物を重ねる"""
    n,_,slot=shot.partition("~"); day={**P["days"][d],"iso":d}; sc=json.loads(json.dumps(day.get("scenes",{}).get(n) or P["scenes"][n])); sc["minute"]=int(slot)*3+1 if slot else None; n=n.split("+")[0]+"_"+n.rsplit("_",1)[1] if "+" in n else n; act=n.split("_x_")[-1].rsplit("_",1)[0]; sc["act"]=act.split("_",1)[-1]   # 隣のカメラからの場面も、元の行動名で揃える
    if any(x.startswith("郵便受け_") for x in sc["show"]): day={**day,"show":[x for x in day["show"] if not x.startswith("郵便受け_")]}
    if set(day.get("gone",()))&{c.name for c in D.collections}: sc["tv"]=None   # テレビが無いので、台だけを見ている
    if day.get("sky") and act=="c3_laundry": sc["show"]=[]; sc["res"].update(spot="SPOT_CAM03_lean",pose="手すりにもたれる")   # 雨や雪の日は干さない
    if slot and sc.get("tv") in TVS: sc["tv"]=TVS[(int(slot)//8+len(d+act)+int(d[-2:]))%4]   # 番組は24分ごとに変わる
    return sc,ADD.apply(sc,n,int(slot) if slot else None,d,day),day,slot,act
def report(miss):
    """モデルを作る側への返事: 何が使われ、何が使えなかったか"""
    use={}
    if not miss:
        for d,shot in P["shots"]:
            for x in scene_of(d,shot)[1]: u=use.setdefault(x,{"photos":0,"example":None}); u["photos"]+=1; u["example"]=[d,shot] if "~" in shot or not u["example"] else u["example"]
    names={o["name"] for o in ADD.rules}; kids={"PROP_"+n if not n.startswith("PROP_") else n for o in ADD.rules if o["type"]=="prop" for n in o["names"]}
    known={"WEAR_"+str(s["res"]["wear"]) for s in ALLSC.values() if s["res"]}|{"HOLD_"+str(s["res"]["item"]) for s in ALLSC.values() if s["res"]}|{"POSE_"+s["res"]["pose"] for s in ALLSC.values() if s["res"]}|{n for o in ADD.rules for n in o["names"]}|{"HOLD_"+o["hold"] for o in ADD.rules if o["hold"]}
    unused=sorted(n for n in set(SUB)|set(ACT)|set(ALLPROP) if n.startswith(("WEAR_","HOLD_","POSE_","PROP_")) and n not in known)
    json.dump({"撮影を止めた、足りない名前":miss,"足した小さいファイル":PARTS,"使えなかった行":ADD.bad,"使った足し物":use,"条件に合わず今回は出なかった":sorted(names-set(use)),"モデルにあるのに、どこでも使われていない名前":unused},open(f"{OUT}/report.json","w"),ensure_ascii=False,indent=1)
BLOCK={}; CLEAR=("ガラス","レース","結露","しずく","水滴","雨","雪","湯気")
def seen(cam):
    """住人が本当にこのカメラに写っているか。体の表面の点から、ガラスとレースだけを通して確かめる"""
    from bpy_extras.object_utils import world_to_camera_view as wv
    import random
    dg=bpy.context.evaluated_depsgraph_get(); e=BODY.evaluated_get(dg); m=e.to_mesh(); M=e.matrix_world; R=random.Random(1); n=0; o0=cam.matrix_world.translation; mine={o.name for o in RES.all_objects}
    P0=[M@v.co for v in R.sample(list(m.vertices),min(160,len(m.vertices)))]; e.to_mesh_clear()
    for p in P0:
        w=wv(S,cam,p)
        if not(0<w.x<1 and 0<w.y<1 and w.z>0): continue
        d=(p-o0); L=d.length; d.normalize(); o=o0.copy()
        for _ in range(14):
            ok,h,_n,_i,ob,_m=S.ray_cast(dg,o,d,distance=max(.001,L-(o-o0).length-.03))
            if not ok or ob.name in mine: n+=1; break
            mt=ob.material_slots[0].material.name if ob.material_slots and ob.material_slots[0].material else ""
            if not ob.hide_render and not any(k in ob.name or k in mt for k in CLEAR): BLOCK[ob.name]=BLOCK.get(ob.name,0)+1; break
            o=h+d*.003
        if n>=2: return True
    return False
if __name__=="__main__":
    P=json.load(open(JOBS)); ADD.rain=P.get("rain",[]); ALLSC=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"scenes.json"))); miss=check(); todo=P["shots"][SHARD[0]::SHARD[1]]   # shots: [日付, 場面名]
    if SHARD[0]==0: report(miss)
    if miss: sys.exit("モデルに無い名前: "+", ".join(miss))
    SEE={}
    print("INFO done 準備:",round(time.time()-T0,1),"秒 物",len(D.objects),flush=True)
    for i,(d,shot) in enumerate(todo):
        t=time.time(); p=f"{OUT}/{d}/{shot}.png"
        if os.path.exists(p): continue
        sc,used,day,slot,act=scene_of(d,shot); setup(sc,day)
        if slot and sc["res"]: fidget(sc,f"{d}/{slot}/{act}")
        if sc["res"] and "_x_" in shot: SEE[f"{d}/{shot}"]=seen(S.camera)
        if i==0:                                                             # 明るさが違うときに見くらべる、全体に効く設定
            v=S.view_settings; Y=[o for o in S.objects if o.type=="LIGHT" and not o.hide_render and o.visible_get()]; print("INFO done 光の条件:",v.view_transform,v.look,"露出",round(v.exposure,2),"ガンマ",v.gamma,"フィルム",S.cycles.film_exposure,"光の木",S.cycles.use_light_tree,"上限",S.cycles.sample_clamp_direct,S.cycles.sample_clamp_indirect,"はね返り",[S.cycles.max_bounces,S.cycles.diffuse_bounces,S.cycles.glossy_bounces,S.cycles.transmission_bounces,S.cycles.transparent_max_bounces],"打ち切り",round(S.cycles.light_sampling_threshold,3),"簡易",S.cycles.use_fast_gi,"空",round(S.world.node_tree.nodes["Background"].inputs[1].default_value,4),"単位",S.unit_settings.scale_length,"灯",len(Y),"合計W",round(sum(o.data.energy for o in Y)),"強い順",[(o.name,round(o.data.energy,1),[round(q,1) for q in o.matrix_world.translation]) for o in sorted(Y,key=lambda o:-o.data.energy)[:8]],flush=True)
        t1=time.time(); S.render.filepath=p; bpy.ops.render.render(write_still=True); print("done",d,shot,round(time.time()-t,1),*used,flush=True); print("INFO done 内わけ: 設定",round(t1-t,1),"描画",round(time.time()-t1,1),flush=True)
    json.dump(SEE,open(f"{OUT}/seen-{SHARD[0]}.json","w"),ensure_ascii=False)
