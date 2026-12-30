# 道から玄関まで、散歩アプリと同じ歩ける地図（段 24cm まで、体の半径 17cm）で行けるか。引数: 半径（無ければ歩ける範囲ぜんぶ）
import os; TOWN=os.environ.get("TOWN_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","town")
import sys,math,time,os; sys.path[:0]=[TOWN,os.environ["WALK_DIR"]]; import numpy as np,types,kit,city,ireru,share,michi,doboku,walkmap,multiprocessing as mp
PUT=[]; SOFT=("葉","芝","布_","草","稲","花","苔")
def put(P,name,make,x,y,z=0,a=0,size=1):
    o=types.SimpleNamespace(scale=[1,1,1],location=[0,0,0],rotation_euler=[0,0,0])
    if name.startswith("木") or "草" in name: return o
    Q=ireru.Rec(None,0,0,0,0); make(Q); c,s=math.cos(a),math.sin(a); PUT.extend((m,[P.p(x+size*(u*c-v*s),y+size*(u*s+v*c),z+size*k) for u,v,k in q]) for m,q in Q.F); return o
share.put=put
A=[(651,759,-127,-57.5),(652,680,-178,-112),(528,660,-160,-98),(545,612,-208,-145),(478,562,-240,-160),(528,562,-182,-50),(528,690,-74,-48),(528,715,-48,2),(545,612,-232,-208),(700,760,-36,-28)]
D=lambda x,y:min(math.hypot(max(w[0]-x,0,x-w[1]),max(w[2]-y,0,y-w[3])) for w in A)
def NODES(): return city.chizu()["交差点"]
def tri(F): return [(q[0],q[i],q[i+1]) for q in F for i in range(1,len(q)-1)]
def test(l):
    PUT.clear(); h=ireru.shell(l)
    if not h: return None
    M=kit.Mesh(); M.L=2; doboku.pad(M,l,2); xs=[p[0] for p in l["p"]]; ys=[p[1] for p in l["p"]]; b=(min(xs)-3,max(xs)+3,min(ys)-3,max(ys)+3); r0=city.roads()[l["e"]]
    for r in city.roads():
        if r.kind!="高" and any(b[0]-9<p[0]<b[1]+9 and b[2]-9<p[1]<b[3]+9 for p in r.q): michi.surface(M,r) if r.kind=="道" else michi.steps(M,r,2)
    for n in NODES():
        if n["p"] and b[0]-9<n["c"][0]<b[1]+9 and b[2]-9<n["c"][1]<b[3]+9: M.quad("道",[(x,y,n["z"]) for x,y in n["p"]])
    for v in {f'{math.floor(a/250)}_{math.floor(c/250)}' for a in b[:2] for c in b[2:]}:
        for _,Fs in city.chizu()['自然'].get(v,[]):
            for q in Fs:
                if min(p[0] for p in q)<b[1] and max(p[0] for p in q)>b[0] and min(p[1] for p in q)<b[3] and max(p[1] for p in q)>b[2]: M.quad('地面',[tuple(p) for p in q])
    F=[q for m,v in M.v.items() for f in M.f[m] for q in([v[i] for i in f],)]+[list(q) for m,q,_ in h["家"]+h["硝子"] if not m.startswith(SOFT)]+[q for m,q in PUT if not m.startswith(SOFT)]
    J=h["J"]; m=J["matrix"]; e=next(q for q in J["open"] if q["kind"]=="door" and q["f"]==0); x=(e["u0"]+e["u1"])/2; y=-.12-.45; t=(m[0][0]*x+m[0][1]*y+m[0][3],m[1][0]*x+m[1][1]*y+m[1][3]); q=r0.near(*t)[0]; S=[]
    for dq in np.arange(-6,6.1,1.5): k=max(.3,min(r0.L-.3,q+dq)); p=r0.at(k,.3); S.append((*p,r0.top(k,.3)))
    try: O=walkmap.build(np.array(tri(F),float),S,[(*b,.08)])
    except Exception as ex: return l["s"],"エラー "+repr(ex),l["r"][3:]
    ok=False
    for o in O: X=b[0]+(o["i"]+.5)*.08; Y=b[2]+(o["j"]+.5)*.08; ok|=bool((np.hypot(X-t[0],Y-t[1])<.32).any())
    import saka; f=saka.foot(l); return l["s"],ok,[round(v,1) for v in l["r"][3:]],f and (f.get("mono"),round(f["h"],2),f["hata"],f["car"] and f["car"]["k"]),l["use"],l.get("st")
if __name__=="__main__":
    t=time.time(); R=float(sys.argv[1]) if len(sys.argv)>1 else 0; AP=city.place("梨くんのアパート"); city.roads(); near=(lambda l:math.dist(l["r"][:2],AP)<R) if R else (lambda l:D(*l["r"][:2])<8+max(l["r"][3:])/2); L=[l for l in city.chizu()["敷地"] if l["use"] in("家","店") and "r" in l and near(l)]
    if len(sys.argv)>2: L=L[int(sys.argv[3]) if len(sys.argv)>3 else 0::int(sys.argv[2])]
    with mp.get_context("fork").Pool(4) as p: O=p.map(test,L,8)
    N=[o for o in O if o]; print(len(L),"軒 入れる",len(N),"行けない",sum(o[1] is not True for o in N),round(time.time()-t)); [print(o) for o in N if o[1] is not True][:0]; print([l["s"]+l["use"]+str(l["r"][3:]) for l,o in zip(L,O) if not o][:12])
