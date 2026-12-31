"""居間と台所の境の戸口に、木の柱と縦枠と敷居を入れる。鴨居だけがあって、両わきが白い壁の切り口のままだった所。居間の側は柱の見える幅、台所の側は細い見切り。戸を外して長いので、溝のすり減った敷居と、通るたびにさわる高さの黒光りが残る。木目と年月は、居間の柱（200）と踏み板（160）の道具をそのまま使う。元の壁の形、名前、材質は変えない。通れる幅は92cmから88cmになる"""
import bpy,os,runpy
import fittings as F
HERE=os.path.dirname(os.path.abspath(__file__)); H=runpy.run_path(os.path.join(HERE,"200_hashira.py")); K=runpy.run_path(os.path.join(HERE,"160_kagu.py")); box=H["box"]
WOOD="木・飴色"
def find(n):
    o=bpy.data.objects.get(n); return box(o) if o and o.type=="MESH" else None
def improve():
    bpy.context.view_layer.update(); L,R,T,top=[find(n) for n in("腰壁.002","腰壁.003","鴨居.001","垂壁.001")]; base=bpy.data.materials.get(WOOD)
    if not(L and R and T and top and base and base.node_tree): return "0（戸口の壁か材質が見つからない）"
    x0,x1,y0,y1,k,h=L[1][0],R[0][0],L[0][1],L[1][1],T[0][2],top[0][2]                      # 戸口の左右、壁の厚み、鴨居の下、台所の側の下がり壁の下
    if not(.6<x1-x0<1.3 and .08<y1-y0<.18 and abs(R[1][1]-y1)<.02 and 1.7<k<=h<2.2): return "0（戸口の寸法がちがう）"
    if F.has("戸口の柱"): return "0（もうある）"
    n=0
    def part(name,lo,hi,seed,r=.0025,pins=(),step=False):
        nonlocal n
        m=base.copy(); m.name="戸口｜"+name
        ok=K["wood"](m,lo,hi,"踏板",(),seed) if step else H["wood"](m,lo,hi,seed,pins)
        if ok: n+=1
        return F.cube("戸口の"+name,lo,hi,m,r)
    out,ins,t,mid=y1+.012,y0-.012,.020,(y0+y1)/2                                             # 居間へ1.2cm、台所へ1.2cm出る。厚み2cm
    # 居間の側。鴨居を受ける柱。東は見える幅10cm、西は上の袋戸棚の敷居をよけて4.5cm
    part("柱",(x0-.085,mid+.002,0.),(x0+t,out,k+.001),2.,.0035,[(x0+.004,out,1.18),(x0-.03,out,1.21)])
    part("柱.西",(x1-t,mid+.002,0.),(x1+.026,out,k+.001),5.,.0035,[(x1+.006,out,1.12)])
    # 台所の側。2mm 引っこんだ縦枠と、上の横枠
    part("縦枠",(x0-.028,ins,0.),(x0+t-.002,mid,h-.045),7.)
    part("縦枠.西",(x1-t+.002,ins,0.),(x1+.028,mid,h-.045),4.)
    part("横枠",(x0-.028,ins,h-.045),(x1+.028,T[0][1]-.001,h+.012),6.)
    # 敷居。戸を外したあとの溝が2本。床との段は3mm
    a,b=x0+t-.001,x1-t+.001; e=[y0-.004,y0+.034,y0+.055,y0+.067,y0+.088,y1-.001]
    dark=F.mat("溝の底のほこり",(.055,.040,.028),.95,0,.35)
    F.cube("戸口の溝の底",(a,e[1]-.002,-.01),(b,e[4]+.002,.0006),dark)
    for i in(0,2,4): part(f"敷居.{i//2}",(a,e[i],-.01),(b,e[i+1],.0032),1.+i,.0010,(),True)
    return f"戸口の木 {n}、幅 {b-a:.2f}"
