"""升目と図面の番号。日本じゅうで1組だけ。街ごとに振り直さない（わけは ../HIROGERU.md）
   - 図面: 原点の緯度と経度ごとに1枚。0 が梨野の図面。中心から130kmまで使い、となりの図面と10km重ねる
   - 街: 4km四方。(0,0) が梨野。x は西へ、y は南へ増える（街の座標と同じ向き）
   - 区画: 250m。梨野は -8〜7。となりの街はその続き（西の湧井は 8〜23）。1枚の図面の中で、番号は1つの場所だけを指す
   - 細かい区画: 62.5m（区画のちょうど4分の1）"""
import math
import chikyu
MACHI,KUKAKU,KOMAKAI=4000,250,62.5; NOBI,KASANE=130e3,10e3
ZUMEN={0:(chikyu.LAT,chikyu.LON,"梨野")}                      # 図面の番号: 原点の緯度, 経度, 名。足す時は後ろへ。前の番号は変えない
def kukaku(x,y): return math.floor(x/KUKAKU),math.floor(y/KUKAKU)
def komakai(x,y): return math.floor(x/KOMAKAI),math.floor(y/KOMAKAI)
def machi(tx,ty): return (tx+8)//16,(ty+8)//16               # 区画の番号 → 街の番号
def hani(mx,my): return range(mx*16-8,mx*16+8),range(my*16-8,my*16+8)      # 街の番号 → 区画の番号の範囲
def zumen(lat,lon):
    """その場所を描く図面の番号と、そこでの街の座標 (x,y)。重なりの所は、番号の小さい図面"""
    O=[]
    for k,(a,b,_) in ZUMEN.items(): e,n=chikyu.en(lat,lon,a,b); O.append((math.hypot(e,n)>NOBI,k if math.hypot(e,n)<=NOBI else math.hypot(e,n),k,-e,-n))
    s,_,k,x,y=min(O); return (None if s else k),x,y
def tameshi():
    """番号が1つの場所だけを指すか、境目に重なりとすき間が無いか"""
    import chihou; S={}
    for n,e,s,_ in [("梨野",0,0,"")]+chihou.TONARI:
        m=machi(*kukaku(-e*1000,-s*1000)); X,Y=hani(*m)
        for q in ((a,b) for a in X for b in Y): assert q not in S,(n,q,S[q]); S[q]=n; assert machi(*q)==m
        print(n,"街",m,"区画",(X[0],X[-1]),(Y[0],Y[-1]))
    for x,y in((-2000,0),(1999.99,-.01),(2000,0),(62.5,-62.5)): a,b=komakai(x,y); assert (a//4,b//4)==kukaku(x,y)
    assert zumen(chikyu.LAT,chikyu.LON)==(0,0.,0.) or zumen(chikyu.LAT,chikyu.LON)[0]==0; assert zumen(34.7,135.5)[0] is None      # 大阪のあたりは、まだ図面が無い
    print("よい",len(S))
if __name__=="__main__": tameshi()
