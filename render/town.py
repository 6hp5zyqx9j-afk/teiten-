"""建物と道の矛盾を直す（モデル側で直ったものは、何もしない）。寸法は m。+Y が南（線路側）、+X が西、2 階の床が Z=0、地面が Z=-3"""
import bpy,basho
from mathutils import Vector
def box(o): b=[o.matrix_world@Vector(v) for v in o.bound_box]; return [min(v[i] for v in b) for i in range(3)],[max(v[i] for v in b) for i in range(3)]
def fix():
    D=bpy.data; bpy.context.view_layer.update(); done=[]
    o,q=D.objects.get("間仕切り"),D.objects.get("腰壁.003")   # 2 枚の壁の面がぴったり重なり、黒い筋に写る
    if o and q and abs(box(o)[1][1]-box(q)[1][1])<.002:
        o.data=o.data.copy(); I=o.matrix_world.inverted(); top=box(o)[1][1]
        for v in o.data.vertices:
            w=o.matrix_world@v.co
            if w.y>top-.01: w.y-=.004; v.co=I@w
        done.append("重なった壁")
    if not basho.at("直し"):                                                 # 新しい土地では、部屋の中の壁だけを直す
        bpy.context.view_layer.update(); print("done 街の直し:",done,flush=True); return
    if D.objects.get("冬至｜西の踊り場"):   # 階段の踊り場と 2 階の廊下の間をふさいでいる壁
        w=[o for o in D.objects if o.name.split(".")[0] in("突き当たり","塀筋") and box(o)[0][0]<-5.2 and box(o)[1][0]>-5.6 and box(o)[1][1]>-5.4]
        for o in w: D.objects.remove(o,do_unlink=True)
        if w: done.append("階段の壁")
    lamp=[o for o in D.objects if o.name.split(".")[0] in("冬至｜外灯柱","冬至｜外灯の笠","冬至｜乳白カバー")]
    if any(o.name.startswith("冬至｜外灯柱") and box(o)[0][1]>-8.4 for o in lamp):   # 車を突き抜ける外灯。もとからある街灯だけにする
        for o in lamp: D.objects.remove(o,do_unlink=True)
        done.append("車に刺さる外灯")
    pit=D.objects.get("冬至｜ごみ置場")
    if pit and box(pit)[0][1]>-8.3:   # 道の真ん中のごみ置場を、塀ぎわへ
        lo,hi=box(pit)
        for o in list(D.collections["外｜道と駐車場"].all_objects):   # 台、袋、網をまとめて
            if o.parent or o.type=="LIGHT": continue
            a,b=box(o)
            if a[0]>lo[0]-.3 and b[0]<hi[0]+.3 and a[1]>lo[1]-.3 and b[1]<hi[1]+.3: o.location.y-=.95
        done.append("ごみ置場")
    bpy.context.view_layer.update(); print("done 街の直し:",done,flush=True)
