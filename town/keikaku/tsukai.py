"""敷地の使い道、階数、建った年、高さ。高い建物は、広い道に面した所だけ（日本の決まり: 前の道が12mより細いと、建てられる床の広さが道幅で決まる）"""
import numpy as np,math,random,shapely,json,os
from shapely.geometry import Point,LineString
from scipy.spatial import cKDTree
import sekkei as S,chikei as C
from ami import rnd,machi
BASE={"駅前":(1932,1968),"宿":(1890,1962),"崖下":(1930,1963),"耕地":(1930,1964),"工場町":(1940,1968),"小開発":(1978,1996),"団地":(1965,1965),"古村":(1880,1970),"倉庫町":(1968,1985),"丘の町":(1971,1978),"台":(1930,1966),"梨畑の町":(1976,1994),"新田":(1950,1990),"区画整理":(1985,1996),"田":(1960,1980)}
FAR={"駅前":600,"宿":300,"耕地":200,"崖下":160,"工場町":200,"小開発":150,"団地":200,"古村":150,"倉庫町":200,"丘の町":100,"台":120,"梨畑の町":100,"新田":100,"区画整理":180,"田":80}
def year(r,k):
    a,b=BASE[k]; y=int(r.triangular(a,b+26,b)) if b>a else a
    while r.random()<.76 and (n:=y+r.randint(27,62))<=2026: y=n             # 建て替え
    return min(y,2026)
def assign(s):
    E=s.edges; st=S.STATION[0],S.STATION[1]; H=s.K.G; L=s.lots; kara=0; r2=S
    P=np.array([[l.poly.centroid.x,l.poly.centroid.y] for l in L]); area=np.array([l.poly.area for l in L]); T=cKDTree(P)
    for l in L:                                                          # 高さ: 表の道に合わせ、土地が高ければ少し上げる
        e=E[l.edge]; x,y,a,w,d=l.rect or (l.poly.centroid.x,l.poly.centroid.y,0,4,4); v=np.array([-math.sin(a),math.cos(a)]); f=np.array([x,y])-v*d/2; q=LineString(e.q); t=q.project(Point(f)); D=np.r_[0,np.cumsum(e.d)]; zf=float(np.interp(t,D*q.length/max(D[-1],1e-6),e.z))
        g=float(np.mean(C.at(H,np.array([x,x+v[0]*d*.35,x-v[0]*d*.2]),np.array([y,y+v[1]*d*.35,y-v[1]*d*.2])))); l.z=(zf,g)
    have={l.name for l in L if l.name}
    for n,k,e,m,lo,hi in S.KOMONO:                                       # 小さな施設
        if n in have: continue
        for i in T.query([e,m],k=400)[1]:
            l=L[i]
            if l.use is None and l.rect and lo<=area[i]<=hi and min(l.rect[3:])>5: l.use,l.name=k,n; break
        else: kara+=1; print("入らない",n)
    shop=0; konbini=[]
    order=sorted(range(len(L)),key=lambda i:-L[i].w)
    for i in order:
        l=L[i]; k=l.m[5]; r=rnd("使い道",l.seed); e=E[l.edge]; l.year=year(r,k); d=math.hypot(P[i][0]-st[0],P[i][1]-st[1]); w=l.w
        if l.use is not None:
            l.fl={"学校":3 if l.poly.area<18000 else 4,"病院":5,"百貨店":8,"役所":3,"大型店":3,"スーパー":1+(d<500),"郵便局":2,"消防署":3,"診療所":2,"公民館":1,"幼稚園":2,"交番":1,"銭湯":1}.get(l.use,1); l.year=1974 if l.use=="梨くんのアパート" else l.year
            if l.use=="マンション": l.fl=max(4,min(14,round(min(400,w*50 if w<12 else 400)/45*r.uniform(.7,1.15)))); l.year=r.randint(1986,2023)
            continue
        A=l.poly.area; ww,dd=l.rect[3:] if l.rect else (0,0); hw=e.name=="梨野街道"; bigrd=w>=14; q=r.random(); shoten=(k=="駅前" and(w>=5 or d<260)) or(k=="宿" and hw) or(k=="東町" and e.name=="参道")
        far=min(FAR[k] if not bigrd else max(FAR[k],300),(w*60 if k in("駅前","宿","工場町","倉庫町") or bigrd else w*40) if w<12 else 999)
        def fl(cov,lo=1,hi=14): return max(lo,min(hi,int(round(far/100/cov*r.uniform(.55,1.02)))))
        if min(ww,dd)<4.5 or A<42: l.use="すき間"; continue
        if k=="団地": l.use="団地" if A>900 else "公園" if A>300 else "駐車場"; l.fl=5; l.year=1965; continue
        if shoten:
            if q<.06: l.use="駐車場"
            elif q<.075: l.use="空き地"
            elif k=="駅前":
                tall=A>330 and w>=12 and r.random()<.22; l.use="マンション" if tall or(A>300 and r.random()<.2) else "ビル"; l.fl=r.randint(9,13) if tall else fl(.8,2,9); l.year=max(l.year,1964+r.randint(0,40)); 
                if tall: l.year=max(1994,l.year)
            else: l.use="店" if q<.72 else "家"; l.fl=2 if l.year<1966 or r.random()<.55 else fl(.8,2,5)
            if l.use in("店","ビル") and r.random()<(.36 if k=="宿" else .14): l.state="閉店"
            continue
        if bigrd and k not in("駅前",):                                  # 大きな通りぞい
            if q<.2 and A>230: l.use="マンション"; l.fl=fl(.55,4,11); l.year=max(l.year,1978+r.randint(0,40))
            elif q<.42: l.use="沿道店" if A>240 else "店"; l.fl=1 if A>240 else 2; l.year=max(l.year,1976+r.randint(0,45)); l.state="閉店" if r.random()<.12 else ""
            elif q<.56: l.use="駐車場"
            elif q<.68: l.use="ビル"; l.fl=fl(.7,2,5); l.year=max(l.year,1970+r.randint(0,30))
            elif q<.74 and k in("工場町","倉庫町"): l.use="町工場"; l.fl=2
            elif q<.80: l.use="アパート"; l.fl=2+(r.random()<.4); l.year=max(l.year,1970)
            else: l.use="家"; l.fl=2
            continue
        if k=="倉庫町": l.use="倉庫" if q<.52 else "町工場" if q<.76 else "駐車場" if q<.84 else "資材置き場" if q<.91 else "家"; l.fl=1 if l.use=="倉庫" else 2; continue
        if k=="工場町" and q<.17: l.use="町工場"; l.fl=2; continue
        near=max(0,1-d/1150); apt={"崖下":.15,"耕地":.17,"工場町":.14,"台":.08,"駅前":.3,"宿":.12,"区画整理":.10,"小開発":.07,"丘の町":.01,"梨畑の町":.05,"新田":.05,"古村":.03}.get(k,.05)*(.55+1.25*near)
        if q<apt and ww>8 and A>120: l.use="アパート"; l.fl=2 if r.random()<.72 or w<5 else 3; l.year=min(2024,max(l.year,1958+r.randint(0,30)))
        elif q<apt+.03*(1+2*near) and A>300 and w>=4.5 and k not in("丘の町",): l.use="マンション"; l.fl=fl(.55,3,7); l.year=max(l.year,1980+r.randint(0,30))
        elif q>.985-.03*near and w>=4: l.use="店"; l.fl=2; l.state="閉店" if r.random()<.45 else ""       # 町なかの小さな店
        elif .90<q<.935: l.use="駐車場"
        elif .935<q<.955: l.use="空き地"
        elif .955<q<.965 and k in("台","小開発","崖下","梨畑の町","新田","区画整理","古村"): l.use="畑"
        else: l.use="家"; l.fl=1 if l.year<1960 and r.random()<.45 else 2; 
        if l.use=="家" and k in("新田","古村") and A>520: l.use="農家"
        if l.use=="家":
            u=r.random(); old=l.year<1975
            if l.state=="旗竿": pass
            elif u<(.17 if old else .03): l.state="空き家"
            elif l.year>=2023: l.state="新築"
        if l.use in("駐車場","空き地","畑"): l.year=0
    for l in L:                                                          # 奥行き6m未満では、廊下と階段のあるアパートは建たない。ふつうの家にする
        if l.use=="アパート" and l.rect and (l.rect[4]<6 or l.rect[3]<4.6): l.use="家"; l.fl=2
    for k,e,m,y in S.MISE:                                                # 町なかの店舗つきの家。ほかの敷地には影響しない
        l=L[min(range(len(L)),key=lambda i:math.hypot(L[i].rect[0]-e,L[i].rect[1]-m) if L[i].rect and L[i].use in("家","店") and not L[i].name and L[i].state!="旗竿" and L[i].rect[3]>5.2 and L[i].rect[4]>8 else 1e9)]
        if l.use in("家","店") and not l.name: l.use,l.name,l.fl,l.year,l.state="店",k,2,y,""
        else: print("店を置けない",k,l.use)
    pts=[]                                                               # コンビニ: 広い道の角に、約450mごと
    for i in order:
        l=L[i]
        if l.w<6 or l.use not in("店","沿道店","家","ビル","駐車場") or not 130<area[i]<1500 or l.name or l.m[5] in("田",): continue
        if all(math.hypot(P[i][0]-x,P[i][1]-y)>470 for x,y in pts): pts.append(tuple(P[i])); l.use,l.fl,l.name,l.state,l.year="コンビニ",1,"コンビニ","",2005
    print("コンビニ",len(pts))
    s.souden=[]
    for PL in S.SOUDEN:                                                   # 送電の鉄塔
        g=LineString(PL); n=max(1,round(g.length/230)); O=[]
        for j in range(n+1):
            q=g.interpolate(j/n,normalized=True); best=None
            for i in T.query([q.x,q.y],k=160)[1] if abs(q.x)<1985 else ():
                l=L[i]; c=(l.use in("駐車場","空き地","資材置き場","畑","田","梨園","農家","倉庫","家","町工場")) and l.rect and not l.name and min(l.rect[3:])>8.5 and not(l.poly.area>600 and l.use in("倉庫","家","町工場","農家"))
                if not c: continue
                k=math.hypot(l.rect[0]-q.x,l.rect[1]-q.y)+{"家":38,"倉庫":45,"町工場":38,"農家":25}.get(l.use,0)
                if best is None or k<best[0]: best=(k,i)
            if best and best[0]<105:
                l=L[best[1]]; big=l.poly.area>600
                if not big: l.use="鉄塔"; l.name="鉄塔"; l.state=""; l.fl=1; l.year=1969; O.append((l.rect[0],l.rect[1],l))
                else: v=np.array([-math.sin(l.rect[2]),math.cos(l.rect[2])]); O.append((l.rect[0]-v[0]*(l.rect[4]/2-5),l.rect[1]-v[1]*(l.rect[4]/2-5),l))
            elif abs(q.x)>=1985 or j in(0,n): O.append((q.x,q.y,None))
        s.souden.append(O)
    print("鉄塔",[[(round(e),round(m),l and l.use) for e,m,l in O] for O in s.souden])
    for u,k,e,m,y in S.ASOBI:                                             # 映画館とゲームセンター
        l=min((l for l in L if l.rect),key=lambda l:math.hypot(l.rect[0]-e,l.rect[1]-m)); print(k,l.use,l.name,round(math.hypot(l.rect[0]-e,l.rect[1]-m),1)); l.use,l.name,l.year,l.state=u,k,y,""
    narabi(L,s.edges); kai(L)
    return s
def narabi(L,E):
    """同じ形の新しい家。1軒分の広い土地や田を3〜5軒に分けて、同じ会社が同じ年に建てた並び。はばと奥行の近い、となり合う家から選ぶ"""
    B={}; n=0
    for l in L:
        if l.use=="家" and l.state in("","新築") and not l.name and l.rect and l.year>=1968 and 5.5<l.rect[3]<13 and l.rect[4]>8.5: v=l.rect[2]; B.setdefault((l.edge,round(math.degrees(v)/25)),[]).append((l.rect[0]*math.cos(v)+l.rect[1]*math.sin(v),l))
    for k,Q in B.items():
        Q.sort(key=lambda q:q[0]); i=0; r=rnd("並び",Q[0][1].seed)
        while i<len(Q)-2:
            m=r.choice((3,3,4,5)); G=[Q[i][1]]
            for (a,p),(b,l) in zip(Q[i:],Q[i+1:]):
                if len(G)>=m or b-a>(p.rect[3]+l.rect[3])/2+1.2 or abs(l.rect[3]-G[0].rect[3])>1.6 or abs(l.rect[4]-G[0].rect[4])>2.6: break
                G.append(l)
            if len(G)>=3 and r.random()<.42:
                y=max(1974,min(2024,max(l.year for l in G)))
                for l in G: l.g=G[0].seed; l.year=y; l.state="新築" if y>=2023 else ""
                n+=len(G)
            i+=len(G) if len(G)>=3 else 1
    print("同じ形の家",n)
BIG={"学校","公園","工場","大型店","処理場","病院","配水場","墓地","梨園","畑","田","寺","神社","池"}
DZ=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"soroe.json")))       # 門の所の高さを石段に合わせる直し（soroe.py が作る）
def kai(L):
    """敷地の高さ。坂の横の家は、土地の高さに合わせて、道より上げたり下げたりする（段は saka.py）。平らな所の家も、水はけのために少しずつちがう高さに盛ってある。店やビルは、道と同じ高さ"""
    for l in L:
        if l.use=="家" and l.poly.area>620 and not l.name:                   # 家には広すぎる土地
            A=l.poly.area; r=rnd("広い土地",l.seed); k=l.m[5]; l.use="倉庫" if k in("倉庫町","工場町") and A<4000 else "資材置き場" if k in("倉庫町","工場町") else "農家" if A<2300 else "畑"; l.state=""; l.fl=1 if l.use!="農家" else 2
        zf,g=l.z; k=g-zf; r=rnd("高さ",l.seed)
        if l.use in BIG: k=max(-.8,min(.8,k*.62)); k=k if abs(k)>.16 else .05
        elif l.use=="家" and l.rect and min(l.rect[3:])>=5.5:
            d=l.rect[4]; hi=max(.17 if d>=7.9 else .06,min(2.7,((d-7.95)/.27+1)*.175)); k*=.85
            if l.state=="旗竿": hi=min(hi,.7)
            q=r.random(); b=.05 if q<.42 else r.uniform(.09,.19) if q<.74 else r.uniform(.3,.55); b=b if l.m[5] not in("区画整理","丘の町","小開発") else min(b,.19) if q<.9 else r.uniform(.4,.8)
            b=min(b,.06) if d<7.9 else b; k=max(k,b) if k>-.35 else k; k=max(-min(1.7,hi),min(hi,k))
        elif l.use in("家","アパート","駐車場","空き地","農家"): k=max(-.2,min(.2,k*.62)); k=k if abs(k)>.12 else .05
        elif l.use=="すき間": k=max(-.4,min(.9,k*.62)); k=k if abs(k)>.16 else .05
        elif l.use in("梨くんのアパート","地下道"): k=.05
        else: k=max(-.05,min(.15,k*.4)); k=k if abs(k)>.09 else .05
        l.z=round(zf+k+(DZ.get(l.seed,0) if l.use=="家" else 0),3)
def points(s):
    """停留所とごみ置き場。[(種類, 道の番号, 道のりの位置, 右左, 名前)]"""
    out=[]; seen=[]
    for n,W in S.BASU:
        for name in W:
            es=[i for i,e in enumerate(s.edges) if e.name==name]
            for i in sorted(es,key=lambda i:(s.edges[i].q[0][0],s.edges[i].q[0][1])):
                e=s.edges[i]; m=e.q[len(e.q)//2]
                if e.len-sum(e.t)<16 or e.kind=="高" or any(math.hypot(*(m-q))<290 for q in seen): continue
                seen.append(m); out+=[("停留所",i,.5,1,name),("停留所",i,.4,-1,name)]
    return out
import sys; OUT=sys.argv[1] if len(sys.argv)>1 else "/tmp/nashino"
if __name__=="__main__":
    import pickle,sys,__main__,ami,kumi,shikichi,time; from collections import Counter; __main__.Machi=kumi.Machi; __main__.Edge=kumi.Edge; __main__.Shikichi=shikichi.Shikichi; __main__.Lot=shikichi.Lot
    t=time.time(); s=pickle.load(open(OUT+"/shikichi.pkl","rb")); assign(s); s.pts=points(s); print(Counter(l.use for l in s.lots).most_common(60)); print("階",Counter(l.fl for l in s.lots if l.use in("ビル","マンション"))); print(Counter(l.state for l in s.lots),len(s.pts)); y=[l.year for l in s.lots if l.year]; print("建った年",np.percentile(y,[5,25,50,75,95])); pickle.dump(s,open(OUT+"/machi.pkl","wb")); print(round(time.time()-t,1))
