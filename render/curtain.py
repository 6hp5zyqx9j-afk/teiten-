"""201 号室のカーテン。寝るときは閉める。夜起きているときと留守の夜は半分とレース。日中は開けるが、元気のない日は半分のままのことがある"""
import bpy,zlib
D=bpy.data; IN=("襖からの返り","台所の返り","土間の返り","枕元の返り","反射光・台所","反射光・土間")
def asleep(day,act,minute): return act.startswith(("sleep","sick")) or (minute is not None and any(a<=minute<b for a,b in day.get("asleep",())))
def state(day,act,light,minute):
    """場面の名前と時刻だけで決める。同じ時刻なら、どのカメラでも同じになる。返り値は (緑, レース)"""
    if asleep(day,act,minute): return "閉","閉"
    if act.startswith(("window","rail","sit","laundry","smoke")): return "平常","開"
    if light!="day": return "半分","閉"
    low=day.get("story") in("wait","gone","bill","cold") and zlib.crc32(("幕"+day.get("iso","")).encode())%100<45
    return ("半分","閉") if low else ("平常","開")
def show(vis,st,storm):
    if "窓辺・閉" not in D.collections: return "平常"
    g,l=("平常","開") if storm else st
    if not storm: [vis("窓辺・"+n,n==g) for n in("平常","閉","半分")]
    if "レース・閉" in D.collections: vis("レース・開",l=="開"); vis("レース・閉",l=="閉")
    return g
def dim(g):   # 閉めた昼は、窓からの光の返りも減る。カメラは明るさを自動で少し上げる
    for n in IN:
        o=D.objects.get(n)
        if o: o.data.energy*={"閉":.30,"半分":.62}.get(g,1)
    bpy.context.scene.view_settings.exposure+={"閉":.55,"半分":.18}.get(g,0)
