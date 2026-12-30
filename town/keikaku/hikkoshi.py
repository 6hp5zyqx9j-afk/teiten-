"""敷地の引っ越し表。敷地が動く作り直しをしたら、前の番号と新しい番号の対応を必ず出す（部屋に置いた物や、覚えた物を、新しい敷地へ移すため）
   python town/keikaku/hikkoshi.py 前の版 [新しい版]   版は git のしるしか、chizu.json.gz の道すじ。新しい版を書かないと、いまの手もとの街
   → hikkoshi/前_新.json.gz {"前":しるし,"新":しるし,"同じ":軒数,"移る":{前の番号:[新しい番号, 重なりの割合]},"無い":[前の番号]}
   python town/keikaku/hikkoshi.py --tomeru      アパートのまわりの敷地の番号を止める（tomeru.json）
   python town/keikaku/hikkoshi.py --tashikameru  止めた敷地が動いていないか。動いていたら、終わりの値が 1"""
import sys,os,json,gzip,subprocess,math
from shapely.geometry import Polygon
from shapely import STRtree
H=os.path.dirname(os.path.abspath(__file__)); IMA=os.path.join(H,"..","chizu.json.gz"); TOME=os.path.join(H,"tomeru.json"); HAN=150
TATE={"家","店","アパート","マンション","ビル","農家","町工場","沿道店","コンビニ","団地","倉庫","スーパー"}
def yomu(v):
    b=open(v,"rb").read() if os.path.exists(v) else subprocess.run(["git","-C",H,"show",v+":town/chizu.json.gz"],check=True,capture_output=True).stdout
    return [l for l in json.loads(gzip.decompress(b))["敷地"] if len(l["p"])>2]
def P(l): g=Polygon(l["p"]); return g if g.is_valid else g.buffer(0)
def hyou(A,B):
    """前の敷地ごとに、いちばん重なる新しい敷地。建物は建物へ。重なりは、小さい方の広さの割合で3割から"""
    G=[P(l) for l in B]; T=STRtree(G); N={l["s"]:i for i,l in enumerate(B)}; same=0; move={}; gone=[]
    for l in A:
        g=P(l); i=N.get(l["s"])
        if i is not None and g.intersection(G[i]).area>.97*max(g.area,G[i].area) and l["use"]==B[i]["use"]: same+=1; continue
        O=[]
        for j in T.query(g):
            a=g.intersection(G[j]).area/(min(g.area,G[j].area) or 1); k=l["use"] in TATE; O.append((a*(1 if B[j]["use"]==l["use"] else .6 if k and B[j]["use"] in TATE else .25),a,j))
        o=max(O,default=None)
        if o and o[1]>=.3 and o[0]>=.18: move[l["s"]]=[B[o[2]]["s"],round(o[1],2)]
        else: gone.append(l["s"])
    return dict(同じ=same,移る=move,無い=gone)
def chikaku():
    import runpy; L=yomu(IMA); a=next(l for l in L if l["use"]=="梨くんのアパート"); return L,[l for l in L if "r" in l and math.dist(l["r"][:2],a["r"][:2])<HAN]
def main(a):
    if a[:1]==["--tomeru"]:
        L,K=chikaku(); json.dump({"範囲":HAN,"敷地":{l["s"]:dict(use=l["use"],p=l["p"],z=l["z"]) for l in K}},open(TOME,"w",encoding="utf8"),ensure_ascii=False,separators=(",",":")); print("止めた敷地",len(K)); return 0
    if a[:1]==["--tashikameru"]:
        if not os.path.exists(TOME): print("まだ止めていない"); return 0
        N={l["s"]:l for l in yomu(IMA)}; D=json.load(open(TOME,encoding="utf8"))["敷地"]; bad=[]
        for s,o in D.items():
            l=N.get(s)
            if not l or l["use"]!=o["use"] or abs(l["z"]-o["z"])>.02 or P(l).symmetric_difference(Polygon(o["p"]).buffer(0)).area>.3: bad.append(s)
        print("止めた敷地",len(D),"動いた",len(bad),bad[:20]); return int(bool(bad))
    na=lambda v:"ima" if v==IMA else os.path.basename(v)[:8]; b=a[1] if len(a)>1 else IMA; R=dict(前=a[0],新=na(b),**hyou(yomu(a[0]),yomu(b)))
    f=os.path.join(H,"hikkoshi",f"{na(a[0])}_{na(b)}.json.gz")           # ファイル名は英数字だけ（試し撮りの取り込みが、日本語の名前でこける）
    os.makedirs(os.path.dirname(f),exist_ok=True); open(f,"wb").write(gzip.compress(json.dumps(R,ensure_ascii=False,separators=(",",":")).encode(),9,mtime=0)); print(os.path.basename(f),"同じ",R["同じ"],"移る",len(R["移る"]),"無い",len(R["無い"]),round(os.path.getsize(f)/1e3),"KB"); return 0
if __name__=="__main__": sys.exit(main(sys.argv[1:]))
