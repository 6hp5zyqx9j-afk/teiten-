"""防災の放送塔と、防災倉庫。昭和56年ごろから、市が公園、学校、公民館に立てた。夕方5時に、町じゅうで同じ音楽が鳴る
   場所は、およそ330mおき。近い公園や学校から順にえらぶ（erabi）。倉庫は、塔のある公園と小学校のすみ。散歩アプリは TOU の場所から音を鳴らせる"""
import math,random,functools
import kit,omote,michi
from michi import bar,drum
omote.K.setdefault("ボ",omote.K["ホ"]+omote.T)
AIDA=330; H=13.5
TOU={}                                                                      # 敷地の番号 → 塔の場所（x,y,標高）。建てたあとに入る
@functools.lru_cache(1)
def erabi():
    """塔を立てる敷地。前の街の地図から決まるので、いつも同じ"""
    import city
    K={"学校":0,"公民館":1,"公園":2,"詰所":3,"広場":4}; S=sorted((l for l in city.chizu()["敷地"] if l.get("r") and l["use"] in K and min(l["r"][3:])>7),key=lambda l:(K[l["use"]],l["s"])); A=[]
    for l in S:
        x,y=l["r"][:2]
        if all(math.hypot(x-a,y-b)>=AIDA for a,b,_ in A): A.append((x,y,l["s"]))
    return frozenset(s for _,_,s in A)
def rappa(P,x,y,z,a,k=1.):
    """角ばったラッパの形のスピーカー"""
    c,s=math.cos(a),math.sin(a); f=lambda u,v,w:(x+c*u-s*v,y+s*u+c*v,z+w); A=[(.18*k,-.05,-.05),(.18*k,.05,-.05),(.18*k,.05,.05),(.18*k,-.05,.05)]; B=[(.72*k,-.30*k,-.20*k),(.72*k,.30*k,-.20*k),(.72*k,.30*k,.20*k),(.72*k,-.30*k,.20*k)]
    for i in range(4): p,q,u,v=A[i],A[(i+1)%4],B[(i+1)%4],B[i]; P.poly("変圧器",[f(*p),f(*q),f(*u),f(*v)][::-1]); P.poly("変圧器",[f(p[0]+.004,p[1]*.96,p[2]*.96),f(q[0]+.004,q[1]*.96,q[2]*.96),f(u[0],u[1]*.96,u[2]*.96),f(v[0],v[1]*.96,v[2]*.96)])
    P.poly("鉄",[f(*q) for q in A]); P.poly("変圧器",[f(-.04,-.1,-.1),f(-.04,.1,-.1),f(-.04,.1,.1),f(-.04,-.1,.1)][::-1]); [P.poly("変圧器",[f(-.04,*p),f(-.04,*q),f(.18*k,*q),f(.18*k,*p)][::-1]) for p,q in(((-.1,-.1),(.1,-.1)),((.1,-.1),(.1,.1)),((.1,.1),(-.1,.1)),((-.1,.1),(-.1,-.1)))]
def tou(P,x,y,L,r):
    drum(P,"鉄_灰",x,y,.13,.075,0,H,10 if L>1 else 6)
    if L<2: return
    P.box("側溝",x-.45,x+.45,y-.45,y+.45,-.2,.14); a=r.uniform(0,1.57); [rappa(P,x,y,H-.75-.5*(i%2),a+math.pi/2*i) for i in range(4)]; bar(P,"鉄_灰",(x,y,H),(x,y,H+1.6),.02,5); [bar(P,"鉄_灰",(x-.35+.05*i,y,H+.6+.25*i),(x+.35-.05*i,y,H+.6+.25*i),.010,4) for i in range(4)]
    P.box("変圧器",x-.26,x+.26,y+.12,y+.42,1.35,2.35,bottom=True); P.front("サッシ",x-.22,x+.22,1.40,2.30,y+.424); P.box("鉄",x+.15,x+.18,y+.424,y+.45,1.75,1.92,bottom=True); bar(P,"鉄_灰",(x+.13,y+.02,2.35),(x+.13,y+.02,H-1.4),.018,5)
    P.box("看板_白",x-.24,x+.24,y+.10,y+.125,2.55,3.35,bottom=True); omote.text(P,"看板_赤","ボウサイ",x+.17,3.28,.155,y+.128,down=True); omote.text(P,"看板_青","ナシノ",x-.06,3.20,.13,y+.128,down=True)
    if L>=3: [bar(P,"鉄_灰",(x-.17,y,z),(x+.17,y,z),.011,4) for z in(2.6+.45*i for i in range(int((H-3.4)/.45)))]      # のぼる足がけ
def souko(P,x,y,a,L):
    """防災倉庫。緑の鉄の小屋。水、毛布、発電機"""
    Q=kit.Put(P.M,*P.p(x,y,0)[:2],math.atan2(P.s,P.c)+a,P.z); Q.box("側溝",-1.55,1.55,-.95,.95,-.1,.12); Q.box("鉄板_緑",-1.45,1.45,-.85,.85,.12,2.25); Q.box("サッシ",-1.52,1.52,-.92,.95,2.25,2.33,bottom=True)
    if L<2: return
    [Q.box("鉄_灰",u-.012,u+.012,.85,.866,.2,2.2,bottom=True) for u in(-1.4,0,1.4)]; Q.box("車_銀",.08,.12,.85,.9,1.05,1.35,bottom=True); Q.box("看板_白",-1.25,-.1,.85,.862,1.5,1.98,bottom=True); omote.text(Q,"看板_赤","ボウサイ",-.67+omote.width("ボウサイ",.22)/2,1.86,.21,.864); Q.box("看板_黄",.5,1.2,.85,.862,1.55,1.9,bottom=True)
def hairu(l,x,y,m):
    """敷地のふちから m だけ内がわか"""
    import shiei; G=[(q[0],q[1]) for q in l["p"]]; e=.05; return shiei.haitte(G,[(x-e,y-e),(x+e,y-e),(x-e,y+e),(x+e,y+e)],m)
def oku(M,l,L):
    """敷地を建てた後に呼ぶ。道の側のすみに塔、そのわきに倉庫"""
    if l["s"] not in erabi(): return
    x,y,a,w,d=l["r"]; P=kit.Put(M,x,y,a,l["z"]); r=random.Random("放送"+l["s"]); q=None
    for v in(d/2-1.0,d/2-2.2,-d/2+1.2):
        for u in(w/2-1.0,-w/2+1.0,w/2-2.4,-w/2+2.4):
            if hairu(l,*P.p(u,v,0)[:2],.55): q=(u,v); break
        if q: break
    if not q: return
    tou(P,*q,L,r); TOU[l["s"]]=P.p(*q,H)
    if l["use"] in("公園","学校"):
        s=1 if q[0]>0 else -1; u,v=q[0]-s*3.2,q[1]-.4
        if all(hairu(l,*P.p(u+i,v+k,0)[:2],.3) for i in(-1.6,1.6) for k in(-1,1)): souko(P,u,v,0. if q[1]<0 else math.pi,L)
