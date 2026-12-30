"""ビルとアパートの作り込み。壁に彫り込んだ窓、笠木、ベランダと裏の廊下の手すり、隔て板、洗濯物、屋上の水のタンク。
   形と階数は kit.block が決め、ここは近くで見る所だけを受け持つ。乱数は建物ごとに別なので、足しても街の並びは変わらない"""
import math,random
from michi import bar
import omote,ie,ura,share
FH=3.05; IN=.17                                                             # 1階の高さ / 窓を壁から彫り込む深さ
def glass(P,x0,x1,z0,z1,y,r,upper=0):
    """彫り込みの奥の窓。1枚ごとにわずかに傾き、映る空がそろわない。upper は上の小窓の高さ"""
    n=max(2,round((x1-x0)/.95)); s=(x1-x0)/n; H=[(z0,z1)] if not upper else [(z0,z1-upper),(z1-upper,z1)]
    for a,b in H:
        for i in range(n):
            u,v=x0+s*i,x0+s*(i+1); p,q=r.gauss(0,.0035),r.gauss(0,.0035); P.poly("窓",[(v,y+p,a),(u,y-p,a),(u,y-p+q,b),(v,y+p+q,b)])
    omote.curtain(P,x0,x1,z0,H[0][1],y+.017,1); k=y+.035
    for i in range(n+1): u=x0+s*i; t=.028 if 0<i<n else .04; P.front("サッシ",max(x0,u-t),min(x1,u+t),z0,z1,k)
    for z,t in((z0+.03,.03),(z1-.03,.03),*(((z1-upper,.025),) if upper else ())): P.front("サッシ",x0,x1,z-t,z+t,k+.002)
import juku,yokocho,mise2                                                    # 字（ジ、ソ、ョ、ビ…）
# 上の階を借りている店や事務所。窓に貼った字で分かる。（字、色、選ばれやすさ、2階だけか）
KASHI=(("ジャンソウ","看板_赤",3,0),("カラオケ","看板_黄",3,0),("ビリヤード","看板_緑",2,1),("イゴショウギ","看板_白",2,1),("ホウリツジムショ","看板_白",2,0),("ゼイリシ","看板_白",3,0),("エイカイワ","看板_黄",2,1),("ダンスキョウシツ","看板_赤",1,0),("タッキュウ","看板_黄",1,1),("ホケン","看板_白",2,1),("パーマ","看板_赤",2,1),("テナント","看板_白",3,0))
def mado_fuda(P,x0,s,nb,floors,yi,lo,hi,k):
    """窓ガラスの字。1階ごとに1つの借り手で、窓2つか3つに分けて貼る"""
    q=omote.rnd(P,"窓の字"); U=set()
    for f in range(1,min(floors,6)):
        t=q.choices(KASHI,[a[2] for a in KASHI])[0]; go=q.random()<(.62 if f==1 else .36)
        if not go or t[0] in U or t[3] and f>1: continue
        U.add(t[0]); g=.2+FH*f; w=s*.62 if k>=.30 else s-.8; w=max(.9,w-.34 if .30<=k<.58 else w); n=len(t[0]); m=1 if n<=4 or nb<2 else 2; a=[t[0]] if m==1 else ([t[0][:-3],t[0][-3:]] if t[0].endswith(("ョウギ",)) else [t[0][:(n+1)//2],t[0][(n+1)//2:]])
        if t[0]=="ホウリツジムショ": a=["ホウリツ","ジムショ"] if m==2 else a
        if t[0]=="ダンスキョウシツ": a=["ダンス","キョウシツ"] if m==2 else a
        if t[0]=="イゴショウギ": a=["イゴ","ショウギ"] if m==2 else a
        h=min(.62,(hi-lo)*.45,*(w*.92/omote.width(c,1) for c in a)); j0=q.randrange(nb-m+1); [omote.text(P,t[1],c,x0+s*(nb-1-j0-i+.5)+omote.width(c,h)/2,g+(lo+hi)/2-.08+h/2,h,yi+.075,bold=.15) for i,c in enumerate(a)]
def front(P,x0,x1,y,wl,H,nb,floors,shop,bal):
    """表の壁。窓の所を彫り込むので、軒のように影が落ちる"""
    r=omote.rnd(P,"窓わり"); s=(x1-x0)/nb; k=r.random(); lo=.9; hi=2.3; up=.42 if not bal and r.random()<.4 else 0; z=2.56 if shop else 0; sill=r.random()<.75
    for f in range(1 if shop else 0,floors):
        g=.2+FH*f; O=[]
        for i in range(nb):
            a,b=x0+s*i,x0+s*(i+1)
            if bal: O.append((a+.5,b-.7)); lo,hi=.1,2.1
            elif k<.30: O.append((a+.3,b-.3))
            elif k<.58: m=(a+b)/2; O+=[(a+.28,m-.17),(m+.17,b-.28)]
            elif k<.80: O.append((a+.05,b-.05)); lo,hi=1.0,2.35                        # 横に続く窓
            else: c=(b-a)*.24; O.append((a+c,b-c)); lo,hi=.75,2.3
        c,d=g+lo,g+hi; P.front(wl,x0,x1,z,c,y); z=d; e=x0
        for a,b in O+[(x1,x1)]:
            if a-e>.001: P.front(wl,e,a,c,d,y)
            e=b
            if b<=a: continue
            i=y-IN; P.poly(wl,[(a,i,c),(a,y,c),(a,y,d),(a,i,d)]); P.poly(wl,[(b,y,c),(b,i,c),(b,i,d),(b,y,d)]); P.poly(wl,[(a,y,d),(b,y,d),(b,i,d),(a,i,d)]); P.poly("サッシ",[(b,y,c),(a,y,c),(a,i,c+.03),(b,i,c+.03)])
            if sill and not bal: P.box("サッシ",a-.03,b+.03,y,y+.045,c-.035,c,bottom=True)                    # 水切り
            glass(P,a,b,c+.03 if not bal else c,d,i+.01,r,up)
    P.front(wl,x0,x1,z,H,y)
    if shop and not bal and H-FH*floors<3 and all(c in omote.K for t in KASHI for c in t[0]): mado_fuda(P,x0,s,nb,floors,y-IN,lo,hi,k)
    if not bal and r.random()<.35:                                                      # 階の境の見切り
        for f in range(1,floors): P.box("壁_灰",x0-.02,x1+.02,y,y+.05,.2+FH*f-.10,.2+FH*f+.06,bottom=True)
def crown(P,x0,x1,y0,y1,H,r):
    """屋上の壁のふちにかぶせた、金物の笠木"""
    z=H+.9; m=r.choice(("サッシ","室外機","壁_灰","鉄_灰"))
    for a in((x0-.04,x1+.04,y0-.04,y0+.21),(x0-.04,x1+.04,y1-.21,y1+.04),(x0-.04,x0+.21,y0+.21,y1-.21),(x1-.21,x1+.04,y0+.21,y1-.21)): P.box(m,*a,z-.05,z+.03,bottom=True)
def slats(P,m,x0,x1,y,z0,z1,step=.13):
    """たて格子。前と後ろからだけ見えればよいので、細い板にする"""
    n=max(2,round((x1-x0)/step)); [P.poly(m,[(x0+(x1-x0)*i/n-.011,y,z0),(x0+(x1-x0)*i/n+.011,y,z0),(x0+(x1-x0)*i/n+.011,y,z1),(x0+(x1-x0)*i/n-.011,y,z1)]) for i in range(n+1)]
W=3.4                                                                       # 使い回す手すりと洗濯物の、もとの長さ
def rails(P,kind,wl,x0,x1,y,o,z,nb):
    """手すり1階ぶんを、部屋ごとに同じ形を並べて作る"""
    s=(x1-x0)/nb
    for i in range(nb): q=share.put(P,"手すり"+kind+wl,lambda Q: rail(Q,kind,wl,-W/2,W/2,0,1,0),x0+s*(i+.5),y,z,0 if o>0 else math.pi); q.scale[0]=s/W
    for x in(x0,x1): share.put(P,"手すりの端"+kind+wl,lambda Q: ends(Q,kind,wl,0,0,-1.03,.02,0),x,y,z,0 if o>0 else math.pi)
def cloth(P,x0,x1,y,z,r):
    """物干しの1部屋ぶん。10通りを使い回す"""
    n=r.randrange(10); q=share.put(P,f"物干し{n}",lambda Q: ie.hang(Q,-1.35,1.35,0,0,random.Random(f"物干し{n}")),(x0+x1)/2,y,z); q.scale[0]=min(1.15,(x1-x0)/2.7)
def rail(P,kind,wl,x0,x1,y,o,z):
    """手すり1階ぶん。o は外の向き。壁／格子／くもり硝子の板"""
    f=lambda m,a,b,j,k,c,d: P.box(m,a,b,min(y+j*o,y+k*o),max(y+j*o,y+k*o),c,d,bottom=True)
    if kind=="壁": f(wl,x0,x1,0,.12,z,z+1.0); f("サッシ",x0-.01,x1+.01,-.02,.14,z+1.0,z+1.04); bar(P,"サッシ",(x0,y+.06*o,z+1.16),(x1,y+.06*o,z+1.16),.022,5); n=max(2,round((x1-x0)/1.7)); [bar(P,"サッシ",(x0+(x1-x0)*i/n,y+.06*o,z+1.0),(x0+(x1-x0)*i/n,y+.06*o,z+1.16),.014,4) for i in range(n+1)]; return
    m="サッシ" if kind=="硝子" else "鉄_灰"; f(wl,x0,x1,0,.12,z,z+.12); f(m,x0,x1,.03,.09,z+1.10,z+1.15); f(m,x0,x1,.045,.075,z+.20,z+.23); n=max(2,round((x1-x0)/1.7)); [f(m,x0+(x1-x0)*i/n-.02,x0+(x1-x0)*i/n+.02,.04,.08,z+.1,z+1.12) for i in range(n+1)]
    if kind=="硝子": P.front("すりガラス",x0,x1,z+.24,z+1.08,y+.06*o,o); P.front("すりガラス",x0,x1,z+.24,z+1.08,y+.05*o,-o)
    else: slats(P,m,x0,x1,y+.06*o,z+.22,z+1.11)
def ends(P,kind,wl,x0,x1,ya,yb,z):
    """手すりの両端。横から見て開いたままにしない"""
    for x in{x0,x1}:
        a,b=min(ya,yb),max(ya,yb); u=x-.05
        if kind=="壁": P.box(wl,u,u+.10,a,b,z,z+1.0)
        else: P.box("鉄_灰" if kind=="格子" else "サッシ",u+.03,u+.07,a,b,z+1.10,z+1.15,bottom=True); [P.side("鉄_灰" if kind=="格子" else "サッシ",y-.011,y+.011,z,z+1.1,u+.05,1) for y in[a+(b-a)*i/8 for i in (1,2,3,4,5,6,7)]]
def balconies(P,x0,x1,y1,wl,nb,floors,shop,r):
    """表のベランダ。隔て板、室外機、物干し、縦のとい"""
    s=(x1-x0)/nb; kind=r.choice(("壁","壁","格子","格子","硝子")); D=1.15; slab="壁_白"
    for f in range(1,floors):
        z=.2+FH*f; P.box(slab,x0,x1,y1,y1+D,z-.14,z,bottom=True); rails(P,kind,wl,x0,x1,y1+D-.12,1,z,nb)
        for i in range(nb):
            a,b=x0+s*i,x0+s*(i+1); q=r.random()
            if i: P.box("戸袋",a-.02,a+.02,y1+.03,y1+D-.14,z+.12,z+1.95,bottom=True)                       # 隔て板
            if r.random()<.62: u=b-.78 if q<.8 else a+.08; P.box("室外機",u,u+.68,y1+.12,y1+.40,z+.03,z+.60)
            if f<7:
                t=z+1.88; [bar(P,"サッシ",(u,y1+D-.10,z+1.1),(u,y1+D-.10,t+.05),.013,4) for u in(a+.25,b-.25)] if kind!="壁" or q<.5 else 0
                if q<.42: cloth(P,a+.3,b-.3,y1+D-.36,t,r)
                elif q<.72: bar(P,"車_銀",(a+.25,y1+D-.36,t),(b-.25,y1+D-.36,t),.014,5)                      # 竿だけ
            if q>.9: P.box(r.choice(("箱_青","段ボール","壁_クリーム")),a+.2,a+.6,y1+.5,y1+.85,z+.01,z+.45)
    z=.2+FH*floors; P.box(slab,x0,x1,y1,y1+D,z-.14,z,bottom=True)                                         # いちばん上のひさし
    for x in{x0+.12,x1-.12}: bar(P,"雨どい",(x,y1+D-.2,3.2 if shop else .1),(x,y1+D-.2,z),.04,5)
def corridor(P,x0,x1,y0,wl,nb,floors,r):
    """裏の廊下。手すり、柱、部屋ごとの戸と台所の小窓、給湯器、灯り"""
    s=(x1-x0)/nb; kind=r.choice(("壁","格子","格子")); D=1.2; Y=y0-D; dr=r.choice(("玄関戸","鉄","壁_灰","壁_薄緑","看板_青")); see=ura.some(P)      # see は、空き地ごしに見える裏手
    for f in range(floors):
        z=.2+FH*f
        if f: P.box("壁_灰",x0,x1,Y,y0,z-.14,z,bottom=True); rails(P,kind,wl,x0,x1,Y+.12,-1,z,nb)
        for i in range(nb):
            a=x0+s*i; b=a+s; P.front(dr,a+.4,a+1.25,z+.02,z+2.05,y0-.03,-1)
            if not see:                                                                 # 建物の裏どうしで見えにくい所は、面だけ
                if b-a>2.7: P.front("サッシ",a+1.55,min(b-.4,a+2.65),z+1.05,z+1.9,y0-.02,-1); P.front("すりガラス",a+1.6,min(b-.45,a+2.6),z+1.1,z+1.85,y0-.03,-1)
                continue
            for u in(a+.35,a+1.25): P.box("サッシ",u,u+.05,y0-.07,y0,z,z+2.10)
            P.box("サッシ",a+.35,a+1.30,y0-.07,y0,z+2.05,z+2.10,bottom=True); P.box("車_銀",a+1.12,a+1.17,y0-.09,y0-.03,z+.95,z+1.12,bottom=True); P.front("鉄",a+.72,a+.94,z+1.05,z+1.09,y0-.034,-1)
            if b-a>2.7:                                                                 # 台所の小窓と格子
                u,v=a+1.6,min(b-.45,a+2.6); Q=lambda m,L: P.poly(m,[(p,y0-k,q) for p,q,k in L]); ie.ring(Q,u,v,z+1.1,z+1.85,.08); P.front("すりガラス",u,v,z+1.1,z+1.85,y0-.03,-1); ie.grid(Q,u,v,z+1.1,z+1.85,.12,8)
            if r.random()<.55: P.box("変圧器",b-.38,b-.05,y0-.2,y0,z+1.15,z+1.75,bottom=True)               # 給湯器
            P.box("灯具",a+1.36,a+1.48,y0-.1,y0,z+1.95,z+2.12,bottom=True)
            if r.random()<.16: tube=r.choice(("看板_赤","箱_青","側溝")); P.box(tube,a+1.7,a+2.0,y0-.35,y0-.05,z,z+.42)
    if getattr(P,"apt",0): P.box("側溝",x0,x1,Y,y0+.02,-.05,.2); [P.box("側溝",*sorted((x,x+.32*o)),Y,y0,-.05,.1) for x,o in((x0,-1),(x1,1))]      # 1階の廊下のたたきと、両はしの踏段（地面から10cmずつ上がる）
    z=.2+FH*floors; P.box("壁_灰",x0,x1,Y,y0,z-.14,z,bottom=True)
    for i in range(0,nb+1,2 if nb>3 else 1): x=min(x1-.16,x0+s*i); P.box("壁_灰",x,x+.16,Y,Y+.12,0,z)     # 柱
def tank(P,x,y,z,r):
    """水のタンク。鉄の台に載った、板を継いだ箱"""
    w,d,h=r.choice(((1.0,.8,1.5),(1.3,1.0,1.7),(.8,.8,1.4))); q=r.uniform(.5,1.3); [P.box("鉄_灰",x+u*w-.05,x+u*w+.05,y+v*d-.05,y+v*d+.05,z,z+q) for u in(-.85,.85) for v in(-.85,.85)]; P.box("鉄_灰",x-w,x+w,y-d,y+d,z+q-.08,z+q,bottom=True)
    P.box("室外機",x-w,x+w,y-d,y+d,z+q,z+q+h); [P.box("サッシ",x-w-.02,x+w+.02,y-d-.02,y+d+.02,z+q+h*k-.018,z+q+h*k+.018,bottom=True) for k in(.33,.66,1)]
    for o in(-1,1): P.front("サッシ",x-.02,x+.02,z+q,z+q+h,y+o*(d+.01),o); P.side("サッシ",y-.02,y+.02,z+q,z+q+h,x+o*(w+.01),o)
    bar(P,"雨どい",(x+w+.12,y,z),(x+w+.12,y,z+q+h*.8),.035,5); bar(P,"雨どい",(x+w+.12,y,z+q+h*.8),(x+w-.02,y,z+q+h*.8),.035,5); [bar(P,"鉄_灰",(x-w-.07,y+u,z),(x-w-.07,y+u,z+q+h),.014,4) for u in(-.17,.17)]; [bar(P,"鉄_灰",(x-w-.07,y-.17,z+.3*k),(x-w-.07,y+.17,z+.3*k),.010,3) for k in range(1,int((q+h)/.3))]
def top(P,x0,x1,y0,y1,H,floors,r):
    """屋上。手前からも頭が見えるように、タンクは表に寄せることがある"""
    crown(P,x0,x1,y0,y1,H,r); w,d=x1-x0,y1-y0
    if floors>2 and w>6 and d>6 and r.random()<.6: tank(P,r.uniform(x0+2,x1-2.2),y1-r.choice((2,2,min(4,d/2))),H,r)
    if r.random()<.55: ie.antenna(P,r.uniform(x0+1,x1-1),y1-r.uniform(1.2,2.5),H+.4,r)
    if floors>3 and r.random()<.35:                                                      # 上がれる屋上の柵
        for a,b in(((x0,y1),(x1,y1)),((x0,y0),(x0,y1)),((x1,y0),(x1,y1))):
            for z in(.35,.75): bar(P,"柵",(*a,H+.93+z),(*b,H+.93+z),.018,4)
            n=max(2,round(math.dist(a,b)/1.8)); [bar(P,"柵",(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,H+.9),(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,H+1.7),.018,4) for i in range(n+1)]
def ashi(P,x0,x1,y0,y1,wl,nb,floors,r,st=0):
    """アパートの、歩く人の目の高さ。横の壁の腰のタイルと階の帯、集合ポスト、壁の建物の名、水道のふた、入口の案内板"""
    import shisetsu
    s=(x1-x0)/nb; t=r.choice(("タイル_茶","タイル_灰","壁_灰","基礎")); band=r.random()<.6; sg=-st or r.choice((-1,1))
    for x,o in((x0,-1),(x1,1)):
        if t!=wl: P.box(t,*sorted((x,x+.022*o)),y0,y1,0,1.02,bottom=True); P.box("側溝",*sorted((x,x+.035*o)),y0,y1,1.02,1.05,bottom=True)
        if band: [P.box("壁_灰",*sorted((x,x+.03*o)),y0,y1,.2+FH*f-.09,.2+FH*f+.03,bottom=True) for f in range(1,floors+1)]
    X=x1 if sg>0 else x0; Q=shisetsu.at(P,X,(y0+y1)/2,-sg*math.pi/2); Q.M=P.M; n=r.choice(("ナシノハイツ","コーポナシノ","サンハイツ","グリーンコーポ","ハイツタニ","コーポサクラ")); h=min(.42,(y1-y0-1.5)/(len(n)*.98))
    if h>.2: omote.text(Q,"鉄" if wl in("壁_白","壁_クリーム","壁_ベージュ") else "看板_白",n,omote.width(n,h)/2,.2+FH*floors-.55,h,.036,bold=.13)
    m=r.choice(("車_銀","鉄_灰","壁_灰")); k=nb*floors; c=min(4,k); w=.27; u=(x0+s-.1-c*w/2) if nb>1 else x0+.1; u=max(x0+.05,min(u,x1-c*w-.05)); rows=-(-k//c); z=1.62-.17*rows
    P.box(m,u-.02,u+c*w+.02,y1,y1+.03,z-.03,1.65,bottom=True)
    for i in range(k):                                                                  # 集合ポスト
        a=u+w*(i%c); b=1.62-.17*(i//c); P.box(m,a+.008,a+w-.008,y1+.03,y1+.26,b-.162,b-.008,bottom=True); P.front("鉄",a+.04,a+w-.04,b-.05,b-.03,y1+.262); P.front("看板_白",a+.05,a+.13,b-.125,b-.085,y1+.262); (P.poly("看板_白",[(a+.06,y1+.262,b-.045),(a+w-.07,y1+.262,b-.045),(a+w-.06,y1+.33,b-.02),(a+.07,y1+.33,b-.02)][::-1]) if r.random()<.25 else 0)
    v,e=(.75,.022) if getattr(P,"d",99)/2-y1>1.1 else (.17,.06); [P.box("鉄_灰",x0+s*i+s*.5-.2,x0+s*i+s*.5+.2,y1+v,y1+v+.23,-.02,e) for i in range(nb)]; P.box("側溝",x0,x1,y1,y1+.55,-.05,.05)             # 量水器のふた、犬走り
def kaidan(P,x0,x1,y0,y1,d,s,r):
    """アパートの横の外階段（鉄の段、15段、けあげ20cm）。表から上がり、裏の2階の廊下に着く。s は建物のどちら側か"""
    X=x1 if s>0 else x0; a,b=sorted((X+s*.12,X+s*1.02)); H=.2+FH; n=15; t=.245; k=H/n; ya=y0+n*t+.02; m=r.choice(("鉄","壁_薄緑","看板_青","鼻_茶","鉄_灰")); D=1.2; g="鉄_灰"
    for i in range(n-1): y=ya-t*(i+1); z=k*(i+1); P.box(g,a+.03,b-.03,y,y+t+.02,z-.035,z,bottom=True); P.box(m,a+.03,b-.03,y+t-.01,y+t+.022,z-.035,z+.003,bottom=True)
    for x in(a,b): q=[(x,ya,-.02),(x,ya,.16),(x,ya-t*n,H+.02),(x,ya-t*n,H-.22)]; [P.poly(m,[(u+e,v,z) for u,v,z in q][::o]) for e in(-.015,.015) for o in(1,-1)]; P.poly(m,[(x-.015,ya,.16),(x+.015,ya,.16),(x+.015,ya-t*n,H+.02),(x-.015,ya-t*n,H+.02)]); P.poly(m,[(x-.015,ya,.16),(x+.015,ya,.16),(x+.015,ya-t*n,H+.02),(x-.015,ya-t*n,H+.02)][::-1])
    P.box("壁_灰",*sorted((X,X+s*1.05)),y0-D,y0+.02,H-.14,H,bottom=True); o=X+s*1.0                                   # 上の踊り場
    for x in(a,b):                                                                  # 手すり
        [bar(P,m,(x,ya,z),(x,ya-t*n,H+z),.018,6) for z in(.55,.95)]; [bar(P,m,(x,ya-t*i,k*i),(x,ya-t*i,k*i+.95),.014,4) for i in range(0,n+1,3)]
    for p,q in(((o,y0+.02),(o,y0-D+.04)),((o,y0-D+.04),(X,y0-D+.04))): [bar(P,m,(*p,H+z),(*q,H+z),.018,6) for z in(.35,.7,1.08)]; [bar(P,m,(p[0]+(q[0]-p[0])*i/6,p[1]+(q[1]-p[1])*i/6,H),(p[0]+(q[0]-p[0])*i/6,p[1]+(q[1]-p[1])*i/6,H+1.08),.012,4) for i in range(7)]
    e=x0 if s>0 else x1; [bar(P,m,(e,y0,H+z),(e,y0-D+.04,H+z),.018,6) for z in(.35,.7,1.08)]                              # 廊下の反対のはし
    [bar(P,m,(o,y,0),(o,y,H-.14),.045,8) for y in(y0-D+.1,y0)]; P.box("側溝",*sorted((X+s*.02,X+s*1.2)),ya-.35,ya+.6,-.05,.03); P.box("灯具",*sorted((X,X+s*.1)),y0+.3,y0+.42,H+2.0,H+2.16,bottom=True)
