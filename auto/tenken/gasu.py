# 室外機とガス容器の重なり、雨どいの突き抜けを、全部の家で数える
import os; TOWN=os.environ.get("TOWN_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","town")
import sys,math; sys.path.insert(0,TOWN); import kit,city,random,json
S=[l for l in city.chizu()["敷地"] if l["use"]=="家" and l.get("r")]
if len(sys.argv)>2: k=set(sys.argv[2].split(",")); S=[l for l in S if l["s"] in k]
else: a,b=map(int,sys.argv[1].split("-")); S=S[a::b]
def cl(b,c): return max(b[0]-c[0],0,c[0]-b[1]),max(b[2]-c[1],0,c[1]-b[3])
n=0; R=[]
for l in S:
    M=kit.Mesh(); M.L=3; kit.lot(M,l,3); P=kit.Put(M,*l["r"][:3],l["z"]); L=lambda p:((p[0]-P.x)*P.c+(p[1]-P.y)*P.s,(p[1]-P.y)*P.c-(p[0]-P.x)*P.s,p[2]-P.z); F={}
    for m in("室外機","鉄_灰"): F[m]=[[L(M.v[m][i]) for i in f] for f in M.f.get(m,[])]
    A=[(min(p[0] for p in q),max(p[0] for p in q),min(p[1] for p in q),max(p[1] for p in q),min(p[2] for p in q),max(p[2] for p in q)) for q in F["室外機"]]; A=[a for a in A if (abs(a[5]-a[4]-.56)<.03 or abs(a[5]-a[4]-.62)<.05) and a[4]<.6]
    G=set()
    for q in F["鉄_灰"]:
        z0,z1=min(p[2] for p in q),max(p[2] for p in q)
        if len(q)==4 and abs(z1-z0-1.06)<.02: G.add((sum(p[0] for p in q)/4,sum(p[1] for p in q)/4))
    h=[(a,g) for a in A for g in G if a[0]-.005<g[0]<a[1]+.005 and a[2]-.005<g[1]<a[3]+.005]
    if h: R.append(l["s"])
print(len(S),"軒 室外機とガスが重なる",len(R),R)
