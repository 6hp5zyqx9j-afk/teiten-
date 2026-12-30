# 道のまん中と左右を真上から見て、道の面より上に、低い物（2mm〜40cm）が出ていないか。引数 ます…
import os; TOWN=os.environ.get("TOWN_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","town")
import sys,math,collections; sys.path.insert(0,TOWN); import kit,city,build as B
from mathutils.bvhtree import BVHTree
OK=("道","白線","黄線","マンホール","鉄ぶた","側溝","点字","レール","踏切","水","影","落ち葉","葉","草","枕木","石畳","歩道")
C=collections.defaultdict(list)
for a in sys.argv[1:]:
    tx,ty=map(int,a.split(",")); M=B.tile(tx,ty,3); T={}
    V=[];F=[];K=[]
    R=[]; RV=[]
    for m in M.f:
        if m.startswith("道"):
            o=len(RV); RV+=M.v[m]; R+=[tuple(i+o for i in f) for f in M.f[m]]
        else: o=len(V); V+=M.v[m]; F+=[tuple(i+o for i in f) for f in M.f[m]]; K+=[m]*len(M.f[m])
    S=BVHTree.FromPolygons(RV,R); O=BVHTree.FromPolygons(V,F)
    for r in city.roads():
        if r.kind!="道" and r.kind!="大通り": pass
        for i in range(int(r.L/1.)):
            for j in(-.6,-.25,.25,.6):
                x,y=r.at(i+.5,j*r.w/2)
                if not(tx*250-60<=x<tx*250+310 and ty*250-60<=y<ty*250+310): continue
                h=r.h(i+.5); p=S.ray_cast((x,y,h+.25),(0,0,-1),.6)[0]
                if not p:
                    q,_,k,_=O.ray_cast((x,y,h+.4),(0,0,-1),1.2)
                    if q and tx*250<=x<tx*250+250 and ty*250<=y<ty*250+250 and K[k] not in("歩道","線","側溝","石畳","砕石"): C[(a,"道なし→"+K[k],r.no,r.kind,r.w)].append(round((q.z-h)*100,1))
                    continue
                q,_,k,_=O.ray_cast((x,y,p.z+.40),(0,0,-1),.398)
                if q and q.z>p.z+.012: C[(a,K[k],r.no,r.kind,r.w)].append(round((q.z-p.z)*100,1))
    print(a,flush=True)
A=collections.Counter()
for k,v in C.items(): A[(k[1],k[3])]+=len(v)
print(A.most_common(30))
for k,v in sorted(C.items(),key=lambda z:-len(z[1])):
    if k[3]!="段" and k[1] not in("歩道",) and max(v)>-99: print(k,len(v),min(v),max(v))
