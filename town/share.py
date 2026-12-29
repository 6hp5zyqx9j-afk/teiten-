"""くり返す細かい物（木、自転車）を、形は1つだけ作って何度も置く。ますの三角形が増えない
   put(P,名前,作り方,x,y,z,向き,大きさ)。作り方は、原点に立つ P を受け取る。同じ名前なら同じ形を使う"""
import bpy,math,itertools,kit
MESH={}; COUNT=itertools.count()
class Local(kit.Put):
    def __init__(s,M): s.M=M; s.x=s.y=s.z=s.s=0.; s.c=1.
    def p(s,x,y,z): return (x,y,z)
def put(P,name,make,x,y,z=0,a=0,size=1):
    if name not in MESH: import build; M=kit.Mesh(); M.L=9; make(Local(M)); MESH[name]=build.solid(M,"形｜"+name)
    o=bpy.data.objects.new(f"置いた｜{next(COUNT):07d}｜{name}",MESH[name])      # 番号を先に付ける。同じ名前で始めると、増えるほど遅くなる
    (bpy.data.collections.get("TOWN") or bpy.context.scene.collection).objects.link(o)
    o.location=P.p(x,y,z); o.rotation_euler=(0,0,math.atan2(P.s,P.c)+a); o.scale=(size,)*3; return o
