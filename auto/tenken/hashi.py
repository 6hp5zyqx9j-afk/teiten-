# 橋の桁や土が、道の面より上に出ていないか、全部の橋で見る
import os; TOWN=os.environ.get("TOWN_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","town")
import sys; sys.path.insert(0,TOWN); import kit,city,kawa,michi,math
from mathutils.bvhtree import BVHTree
def T(M,ms):
    V=[];F=[]
    for m in ms:
        o=len(V); V+=M.v.get(m,[]); F+=[tuple(i+o for i in f) for f in M.f.get(m,[])]
    return BVHTree.FromPolygons(V,F) if F else None
n=0
for r,q,q0,w,k in [(o[1],0,*o[2:5]) if False else (o[1],o[0],o[2],o[3],o[4]) for o in kawa.over()]:
    if r.kind in("段","人道橋"): continue
    M=kit.Mesh(); M.L=3; michi.surface(M,r); R=T(M,["道","白線"] if "道" in M.f else list(M.f)); W=city.brook(); B=kit.Mesh(); B.L=3; kawa.bank(B,q-14,q+14,3); kawa.side(B,q-14,q+14,3); kawa.cross(B,r,q0,w,k,3); e=[]; OO=[(m,T(B,[m])) for m in B.f if m not in("水","川")]
    for i in range(-24,25):
        for j in(-.9,-.5,-.1,.1,.5,.9):
            y=q0+i*.5
            if not 0<y<r.L: continue
            x,yy=r.at(y,j*r.w/2); a=R.ray_cast((x,yy,99),(0,0,-1))[0]; C=[(t.ray_cast((x,yy,99),(0,0,-1))[0],m) for m,t in OO]; C=[(c.z,m) for c,m in C if c and a and .002<c.z-a.z<.4]
            for z,m in C: e.append((m,round((z-a.z)*1000),i*.5,j))
    if e: n+=1; print(r.no,r.kind,"出ている点",len(e),sorted(e,key=lambda v:-v[1])[:9],[round(v) for v in r.at(q0)])
print("橋",n)
