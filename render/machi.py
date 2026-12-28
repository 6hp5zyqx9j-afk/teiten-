"""アパートの敷地の外を、街（town/）からそのまま建てる。モデルに SITE_根岸 があるときだけ。
   敷地の中（棟、階段、前庭、裏庭、塀）はモデル、敷地の外（道、線路、崖、家、電柱、空き地）は街。見え方が変わる季節や時刻の物は、ここには入れない"""
import bpy,math,os,sys,time
from mathutils import Matrix
import basho
X0,Y0,X,Y,A,Z=.99,-.90,716.72,-72.42,3.0692,17.303                          # 正式な原点（APAATO.md）
def frame():
    """街の座標から、モデルの座標へ"""
    return Matrix.Translation((X0,Y0,-Z))@Matrix.Rotation(math.pi-A,4,"Z")@Matrix.Translation((-X,-Y,0))
RAIL=((1.8,6.55,-2.83),(1.8,15.88,-3.316),math.atan2(19.28-11.92,31))        # 列車: 今の線路の上の点、新しい線路の上の点、線路の向き
def train():
    D=bpy.data; a,b,t=RAIL; m=Matrix.Translation(b)@Matrix.Rotation(t,4,"Z")@Matrix.Translation([-v for v in a]); done=set()
    for n in("通過する電車","通過する電車・光"):
        for o in D.collections[n].all_objects if n in D.collections else []:
            if o.parent is None and o not in done: done.add(o); o.matrix_basis=m@o.matrix_basis      # 隠れている間は matrix_world が古い
    return len(done)
def build(near=1,reach=3):
    """near: 塀や草まで作るますの広さ。reach: 屋根と窓だけのますの広さ（1ます250m）"""
    if not basho.new(): return
    t0=time.time(); D=bpy.data; sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"town"))
    import city,build as B
    old=D.collections.get("TOWN")
    if old: old.name="モデルのTOWN"
    k=city.key(X,Y); L=min((l for l in city.chizu()["敷地"] if l.get("name")=="梨くんのアパート"),key=lambda l:abs(l["r"][0]-X)); n=0; tile=B.tile
    B.tile=lambda x,y,l,omit=():tile(x,y,l,(L["s"],))
    for q in sorted((a,b) for a in range(k[0]-reach,k[0]+reach+1) for b in range(k[1]-reach,k[1]+reach+1) if -8<=a<8 and -8<=b<8): n+=B.build([q],None if max(abs(q[0]-k[0]),abs(q[1]-k[1]))<=near else (99,99))
    B.tile=tile; c=D.collections["TOWN"]; m=frame()
    bpy.context.view_layer.update()
    for o in c.objects:
        if o.parent is None: o.matrix_world=m@o.matrix_world
    c.name="街"; w=train() if RAIL else 0; bpy.context.view_layer.update(); print("done 街:",n,"三角形",len(c.objects),"個 列車",w,round(time.time()-t0,1),"秒",flush=True)
