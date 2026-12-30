"""門の前に、本当に道があるかを確かめ、無い家の直しの表 setudo.json を作る。soroe.py --new と kakidasu.py のあとに走らせる。使い方: python town/keikaku/setudo.py（約80秒。bpy が要る）"""
import sys,os,json,time,multiprocessing as mp; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,"..")); F=os.path.join(H,"setudo.json")
import numpy as np,city,kit,saka; city.nashi().clear()                       # 前の直しは使わず、はじめから確かめる（書くのは、全部終わってから）
from shapely.geometry import Polygon,LineString,Point
from shapely import STRtree
C=city.chizu(); R=city.roads(); G=[]
for r in R:
    if r.kind=="高": continue
    try: G.append(LineString([tuple(r.at(q,0)) for q in np.linspace(0,r.L,max(2,int(r.L/4)))]).buffer(r.w/2+(r.walk or 0)+.6,cap_style=2))
    except Exception: pass
for n in C["交差点"]:
    if n["p"] and len(n["p"])>2: G.append(Polygon(n["p"]).buffer(.5))
T=STRtree(G); L=[l for l in C["敷地"] if l["use"]=="家" and "r" in l]
def mae(l,k):
    """門の幅のうち、すぐ前が道の割合"""
    P=kit.Put(None,*l["r"][:3],0); X=np.linspace(*k["g"],9); Y=saka.front([saka.local(l,p) for p in l["p"]],sum(k["g"])/2,0) or k["yf"]
    return sum(any(G[i].contains(p) for i in T.query(p)) for p in (Point(P.p(x,min(Y,k["yf"]+.5)+.8,0)[:2]) for x in X))/9
def f(l):
    k=saka._make(l) if saka.foot(l) else None
    if not k or k["hata"] or mae(l,k)>.4: return None
    city.nashi()[l["s"]]="左右"; k=saka._make(l); return l["s"],"左右" if k and mae(l,k)>.4 else "空き地"
if __name__=="__main__":
    t=time.time()
    with mp.get_context("fork").Pool(4) as p: O=dict(o for o in p.map(f,L,60) if o)
    json.dump(O,open(F,"w",encoding="utf8"),ensure_ascii=False,separators=(",",":")); print("家",len(L),"左右",sum(v=="左右" for v in O.values()),"空き地",sum(v=="空き地" for v in O.values()),round(time.time()-t))
