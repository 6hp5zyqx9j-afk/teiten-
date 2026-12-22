import bpy,math,sys,os,json,time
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
PROPS=[c.name for c in D.collections["PROPS"].children]
DEF=["掛布団・通常","玄関ドア・閉","冷蔵庫・閉","窓辺・平常","壁の半纏","踏み台","冬_みかん"]
SUB=[c.name for c in RES.children]
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=768,364,100
S.cycles.samples=int(SPP); S.render.resolution_percentage=int(os.environ.get("PCT","100")); S.cycles.use_denoising=True; S.render.image_settings.file_format="PNG"
S.render.use_persistent_data=False
bg=S.world.node_tree.nodes["Background"]; prog=D.objects["番組映像"]
SEAS={12:"WINTER",1:"WINTER",2:"WINTER",3:"SPRING",4:"SPRING",5:"SPRING",6:"SUMMER",7:"SUMMER",8:"SUMMER",9:"SUMMER",10:"AUTUMN",11:"AUTUMN"}
STEM={"WINTER":"冬","SPRING":"春","SUMMER":"夏","AUTUMN":"秋"}
BODY=next(o for o in RES.all_objects if o.name.startswith("胴"))
def setup(j,day=None):
    day=day or {}; month=day.get("month",12); season=SEAS[month]; extra=day.get("show",[])
    L=j["light"]
    mess=day.get("mess",0)
    for n in SEAS.values(): vis("SEASON_"+n,n==season)
    vis("SEASON_NEWYEAR",bool(day.get("newyear"))); vis("CLUTTER_2",False)
    for n in ["CLUTTER_0","CLUTTER_1"]: vis(n,not mess)
    for n in ["OCCUPIED","FURNITURE","PROPS"]: vis(n,True)
    vis("RESIDENT_201",False)
    show=(set(DEF)|set(j["show"])|set(extra))-set(j["hide"])
    if season!="WINTER":
        show-={"冬_みかん","壁の半纏"}
        if "冬_みかん" not in j["hide"]: show.add({"SPRING":"春_マスクの箱","SUMMER":"夏_うちわ" if month%2 else "夏_麦茶","AUTUMN":"秋_栗"}[season])
        if season=="SUMMER": show|={"夏_風鈴","夏_蚊取り線香"}
    if mess: show.add(f"ROOM_散らかり_{mess}")
    tv=j.get("tv")
    if tv and tv!="NONE": show.add("TV_"+tv)
    for n in PROPS: vis(n,n in show)
    vis("TV_ON",bool(tv)); prog.hide_render=prog.hide_viewport=True
    vis("KOTATSU_ON",season=="WINTER" and L in("lit","glow")); vis("LIGHTS_DAY",L=="day"); vis("LIGHTS_ROOM",L=="lit" or bool(j.get("room"))); vis("LIGHTS_HALL",L!="day"); vis("NIGHT_CITY",L!="day")
    vis("LIGHTS_BATH_201",j["cam"]=="CAM06" and L=="lit")
    bg.inputs[1].default_value={"day":.38,"lit":.015,"glow":.03,"dark":.004}[L]
    cam=D.objects[j["cam"]]; S.camera=cam; IR.hide_render=L!="dark"; IR.location=cam.matrix_world@Vector((0,0,-.03))
    S["calendar_month"]=month; S.update_tag()
    r=j["res"]; vis("RESIDENT",bool(r))
    if r:
        rig.animation_data.action=ACT["湯のみを引き寄せ、間を置く | seated tea beat"] if r["pose"]=="TEA" else ACT["POSE_"+r["pose"]]
        if hasattr(rig.animation_data,"action_slot") and rig.animation_data.action_slot is None: rig.animation_data.action_slot=rig.animation_data.action.slots[0]
        S.frame_set(r["frame"])
        on={"STEM_"+STEM[season],"EYES_CLOSED" if r["shut"] else "EYES_OPEN"}
        if r["item"]: on.add("HOLD_"+r["item"])
        if r["wear"] and (season=="WINTER" or r["wear"] not in ("マフラー","半纏")): on.add("WEAR_"+r["wear"])
        for n in SUB: vis(n,n in on)
        BODY.data.shape_keys.key_blocks["熟れ"].value=day.get("ripe",.5)
        s=D.objects[r["spot"]]; rig.location=s.matrix_world.translation; z=s.matrix_world.to_euler().z
        if r.get("pos"): rig.location=r["pos"]; z=r["rot"]
        if r.get("face"): d=cam.matrix_world.translation-rig.location; z=math.atan2(d.y,d.x)+math.pi/2
        rig.rotation_euler=(0,0,z+r.get("turn",0))
    bpy.context.view_layer.update()
def check():
    """モデルの更新で名前が変わっていないか。足りなければ撮らずに止める（前の写真がそのまま使われる）"""
    J=json.load(open(JOBS))["scenes"]; miss=set()
    for j in J.values():
        for n in j["show"]+j["hide"]:
            if n not in D.collections: miss.add(n)
        r=j["res"]
        if r:
            if not r.get("pos") and r["spot"] not in D.objects: miss.add(r["spot"])
            if r["pose"]!="TEA" and "POSE_"+r["pose"] not in ACT: miss.add("POSE_"+r["pose"])
            for k,p in(("item","HOLD_"),("wear","WEAR_")):
                if r[k] and p+r[k] not in SUB: miss.add(p+r[k])
    if miss: sys.exit("モデルに無い名前: "+", ".join(sorted(miss)))
if __name__=="__main__":
    P=json.load(open(JOBS)); check(); todo=P["shots"][SHARD[0]::SHARD[1]]   # shots: [日付, 場面名]
    for i,(d,n) in enumerate(todo):
        t=time.time(); p=f"{OUT}/{d}/{n}.png"
        if os.path.exists(p): continue
        day=P["days"][d]; sc=P["scenes"][n]
        if day.get("sky") and n.endswith("c3_laundry_day"): sc=json.loads(json.dumps(sc)); sc["show"]=[]; sc["res"].update(spot="SPOT_CAM03_lean",pose="手すりにもたれる")   # 雨や雪の日は干さない
        setup(sc,day); S.render.filepath=p; bpy.ops.render.render(write_still=True); print("done",d,n,round(time.time()-t,1),flush=True)
