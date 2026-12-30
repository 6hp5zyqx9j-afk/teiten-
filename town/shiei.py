"""市営住宅。昭和36年に、低地の田のはしへ市が建てた、平屋の2軒長屋の並び。家の少ない時代に、安い家賃で貸した。
   どの棟も同じ形で、南に縁側と小さい庭、北に玄関と風呂場の建て増し。いまは空いた棟から順にこわしていて、更地と、板でふさいだ家と、まだ人の住む家がまざる"""
import math,random
import kit,omote,michi,ie,ura,shisetsu,kusa,suimon
from michi import bar,drum
omote.K.update({k:v for k,v in {"ジ":omote.K["シ"]+omote.T,"ュ":(((.24,.62),(.66,.62),(.60,.10)),((.10,.08),(.88,.08)))}.items() if k not in omote.K})
W,D,E,RH=12.4,5.2,2.55,1.35                                                 # 1棟の間口、奥行、軒の高さ、屋根の高さ
def ko(P,x0,x1,m,sumu,r,L):
    """1軒ぶんの壁の物。南は -y、北は +y。sumu は人が住んでいるか"""
    Y0,Y1=-D/2,D/2; w=x1-x0; S=kit.Put(P.M,*P.p(0,0,0)[:2],math.atan2(P.s,P.c)+math.pi,P.z); a,b=-x1,-x0      # S は南がわを正面に見る
    # 南: 掃き出しの窓2つ
    for u,v in((a+.35,a+w/2-.12),(a+w/2+.12,b-.35)):
        S.box("サッシ" if r.random()<.6 else "鼻_茶",u-.05,v+.05,-Y0,-Y0+.05,.36,2.17,bottom=True)
        if sumu:
            S.front("窓",u,v,.41,2.12,-Y0+.056); c=r.choice(("カーテン_白","カーテン_茶","カーテン_緑")); k=r.uniform(.3,.95); [S.front(c,p,q,.43,2.1,-Y0+.059) for p,q in((u+.02,u+(v-u)*k*.5),(v-(v-u)*k*.5,v-.02))]; S.box("サッシ",(u+v)/2-.025,(u+v)/2+.025,-Y0+.05,-Y0+.07,.41,2.12,bottom=True)
        else: n=6; [S.box("板壁",u+(v-u)*i/n+.004,u+(v-u)*(i+1)/n-.004,-Y0+.05,-Y0+.066,.38,2.15,bottom=True) for i in range(n)]; [S.box("木",u,v,-Y0+.066,-Y0+.09,z,z+.07,bottom=True) for z in(.75,1.7)]
    if L<2: return
    S.box("木",a+.3,b-.3,-Y0,-Y0+.42,.33,.37,bottom=True); [S.box("木",u-.03,u+.03,-Y0+.34,-Y0+.4,0,.33) for u in(a+.5,(a+b)/2,b-.5)]      # 縁側
    # 北: 風呂場の建て増しと玄関、台所の窓
    fl=r.random()<.8; g=r.choice(("鉄板_灰","鉄板_青","壁_クリーム")); h0,h1=x0+.25,x0+2.05
    if fl:
        P.box(g,h0,h1,Y1,Y1+1.7,0,2.05); A=[(h0-.12,Y1+1.85,2.07),(h1+.12,Y1+1.85,2.07),(h1+.12,Y1,2.42),(h0-.12,Y1,2.42)]; P.poly("鉄板_灰",A[::-1]); P.poly("鉄板_灰",[(x,y,z-.03) for x,y,z in A]); [P.poly(g,[(x,Y1,2.05),(x,Y1+1.7,2.05),(x,Y1,2.36)][::o]) for x,o in((h0,-1),(h1,1))]
        P.box("サッシ",h0+.5,h1-.5,Y1+1.7,Y1+1.74,1.25,1.8,bottom=True); P.front("すりガラス",h0+.55,h1-.55,1.3,1.75,Y1+1.745); drum(P,"変圧器",h0+.2,Y1+1.82,.055,.055,1.0,2.75,8); drum(P,"変圧器",h0+.2,Y1+1.82,.09,.09,2.7,2.85,8)
    q0,q1=x0+2.35,x0+3.95; z=.25; P.box("側溝",q0-.1,q1+.1,Y1,Y1+.75,0,.12)
    if sumu: Q=type("Q",(),dict(box=P.box,front=P.front,poly=P.poly,o=type("O",(),dict(x=P.x,era=1961))()))(); hk=kit.Put(P.M,*P.p(0,Y1,0)[:2],math.atan2(P.s,P.c),P.z); hk.o=Q.o; hk.front("すりガラス",q0,q1,.12,2.05,.03); ie.hikido(hk,q0,q1,.12,2.12,r) if L>=3 else None
    else: P.box("鉄板_灰",q0,q1,Y1,Y1+.03,.12,2.1,bottom=True); [P.box("木",q0-.05,q1+.05,Y1+.03,Y1+.055,k,k+.08,bottom=True) for k in(.6,1.5)]
    A=[(q0-.25,Y1+.85,2.18),(q1+.25,Y1+.85,2.18),(q1+.25,Y1,2.38),(q0-.25,Y1,2.38)]; P.poly("鉄板_緑",A[::-1]); P.poly("木",[(x,y,k-.03) for x,y,k in A]); [bar(P,"木",(x,Y1+.75,2.15),(x,Y1,1.75),.025,4) for x in(q0-.15,q1+.15)]
    u,v=q1+.45,x1-.35; P.box("サッシ",u,v,Y1,Y1+.05,1.05,1.85,bottom=True); P.front("すりガラス" if sumu else "鉄板_灰",u+.05,v-.05,1.1,1.8,Y1+.055); L>=3 and [bar(P,"車_銀",(u+.1+.13*i,Y1+.12,1.0),(u+.1+.13*i,Y1+.12,1.9),.009,4) for i in range(int((v-u-.1)/.13))]
    if L<3: return
    c=x0+w*.62; ura.gas(P,q1+.75,Y1+.05,2) if sumu else None
    P.box("室外機",v-.32,v-.02,Y1+.0,Y1+.14,1.95,2.3,bottom=True) if sumu else None                            # 電気のメーター
    n=int(1+r.random()*9); P.box("看板_白",q0-.32,q0-.12,Y1,Y1+.012,1.6,1.8,bottom=True)
    if sumu:
        P.box("看板_赤" if r.random()<.5 else "車_銀",q0-.36,q0-.1,Y1,Y1+.12,1.15,1.48,bottom=True); michi.pots(P,q0+.2,q1+.9,Y1+1.25,r); r.random()<.6 and michi.bike(P,x0+1.2,Y1+2.5,r.uniform(-.2,.2),r)
        y=Y0-1.9; [bar(P,"鉄_灰",(u,y,0),(u,y,1.95),.025,6) for u in(x0+1.0,x1-1.0)]; [bar(P,"鉄_灰",(u,y-.3,1.9),(u,y+.3,1.9),.018,5) for u in(x0+1.0,x1-1.0)]; ie.hang(S,a+1.0,b-1.0,-y+.2,1.92,r) if r.random()<.7 else bar(P,"車_銀",(x0+.9,y,1.93),(x1-.9,y,1.93),.014,5)
        if r.random()<.55: P.box("室外機",x0+.3,x0+1.08,Y0-1.05,Y0-.75,.08,.62); P.box("側溝",x0+.3,x0+1.08,Y0-1.0,Y0-.8,0,.08)
        t=r.random()
        if t<.55:                                                            # 庭の物置
            k=x1-1.5; P.box("鉄板_緑" if t<.3 else "鉄板_灰",k,k+1.3,Y0-3.15,Y0-2.4,.08,1.85); P.box("サッシ",k-.04,k+1.34,Y0-3.2,Y0-2.32,1.85,1.92,bottom=True); P.box("鉄",k+.62,k+.65,Y0-2.4,Y0-2.385,.15,1.8,bottom=True)
        if t>.35:                                                            # 小さい畑
            for i in range(2):
                yy=Y0-2.45-.58*i; P.poly("畑土",[(x0+.5,yy-.24,.02),(x0+3.3,yy-.24,.02),(x0+3.3,yy,.14),(x0+.5,yy,.14)]); P.poly("畑土",[(x0+.5,yy,.14),(x0+3.3,yy,.14),(x0+3.3,yy+.24,.02),(x0+.5,yy+.24,.02)]); m_=r.choice(("ネギ","小松菜","葉物","大根")); [kusa.put(P,m_,x0+.7+.36*j,yy,r,.13,r.uniform(.8,1.05)) for j in range(8) if r.random()<.85]
    else:
        for _ in range(26): kusa.put(P,r.choice(("すすき","穂の草","枯れ草","茎の草","細い草")),r.uniform(x0,x1),Y0-r.uniform(.5,3.2),r,0,r.uniform(.6,1.1))
        for _ in range(9): kusa.put(P,r.choice(("枯れ草","細い草","根生え")),r.uniform(x0,x1),Y1+r.uniform(.3,2.3),r,0,r.uniform(.6,1.))
def tou(P,no,r,L,ku):
    """1棟。ku は2軒それぞれの、人が住んでいるか"""
    w=("壁_クリーム","壁_ベージュ","壁_灰")[no%3]; P.box("基礎",-W/2-.03,W/2+.03,-D/2-.03,D/2+.03,-.3,.33); P.box(w,-W/2,W/2,-D/2,D/2,.33,E)
    m="屋根_灰" if r.random()<.7 else "屋根_青"
    if L>=3: ie.roof(P,"切妻",m,-W/2,W/2,-D/2,D/2,E,RH,random.Random(3),.5)
    kit.gable(P,m,w,-W/2,W/2,-D/2,D/2,E-(.03 if L>=3 else 0),RH,.5 if L<3 else .4)
    if L<2: [ko(P,*x,w,s,r,L) for x,s in(((-W/2,0),ku[0]),((0,W/2),ku[1]))]; return
    for o,x in((1,W/2),(-1,-W/2)):                                            # 妻の壁: 腰の板、換気口、棟の番号
        P.side("板壁",-D/2,D/2,.33,1.15,x+o*.012,o); P.side("木",-D/2,D/2,1.15,1.21,x+o*.02,o); P.box("変圧器",*sorted((x,x+o*.05)),-.22,.22,E+.45,E+.8,bottom=True)
        T=kit.Put(P.M,*P.p(x+o*.02,0,0)[:2],math.atan2(P.s,P.c)-o*math.pi/2,P.z); k=str(no+1); omote.text(T,"鉄",k,omote.width(k,.55)/2,2.35,.55,.004,bold=.14)
    for y,o in((-D/2-.55,-1),(D/2+.55,1)): bar(P,"雨どい",(-W/2-.5,y,E-.38),(W/2+.5,y,E-.33),.05,5)
    for x in(-W/2+.08,W/2-.08): bar(P,"雨どい",(x,D/2+.5,E-.4),(x,D/2+.06,E-.75),.03,5); bar(P,"雨どい",(x,D/2+.06,E-.75),(x,D/2+.06,.05),.03,5)
    [ko(P,*x,w,s,r,L) for x,s in(((-W/2,0),ku[0]),((0,W/2),ku[1]))]
    if L>=3: [ie.antenna(P,u,0,E+RH-.05,r) for u,s in zip((-W/4,W/4),ku) if s]
    for u in(-W/2-.15,0,W/2+.15): L>=3 and [bar(P,"木",(u,-D/2-3.4,0),(u,-D/2-3.4,.8),.03,4)]
    if L>=3: hei(P,-W/2-.15,W/2+.15,-D/2-3.4,r)
def hei(P,x0,x1,y,r):
    """庭のさかいの、低い生け垣か、竹の柵"""
    if r.random()<.5: import ki; ki.hedge(P,x0+.1,x1-.1,y-.3,y+.2,.95,f"市営{P.x:.0f}"); return
    n=int((x1-x0)/1.6); [bar(P,"木",(x0+(x1-x0)*i/n,y,0),(x0+(x1-x0)*i/n,y,.85),.03,5) for i in range(n+1)]; [bar(P,"草_枯",(x0,y+.03,z),(x1,y+.03,z),.018,5) for z in(.35,.75)]
def ato(P,r,L):
    """こわしたあと。基礎の線だけ残る更地に、草"""
    P.poly("砕石",[(-W/2-1,-D/2-1.2,.022),(W/2+1,-D/2-1.2,.022),(W/2+1,D/2+1.6,.022),(-W/2-1,D/2+1.6,.022)])
    if L<2: return
    for a,b,c,d in((-W/2,W/2,-D/2,-D/2+.14),(-W/2,W/2,D/2-.14,D/2),(-W/2,-W/2+.14,-D/2,D/2),(W/2-.14,W/2,-D/2,D/2),(-.07,.07,-D/2,D/2)): P.box("基礎",a,b,c,d,-.1,.07)
    if L<3: return
    for _ in range(46): kusa.put(P,r.choice(("すすき","枯れ草","細い草","細い草","穂の草","根生え")),r.uniform(-W/2-1,W/2+1),r.uniform(-D/2-1.2,D/2+1.6),r,.02,r.uniform(.5,1.))
def haitte(G,C,m):
    """四角 C が、敷地 G のふちから m より内がわに入っているか"""
    n=len(G); K=[C[0],C[1],C[3],C[2]]; Q=[(K[i][0]+(K[(i+1)%4][0]-K[i][0])*t/8,K[i][1]+(K[(i+1)%4][1]-K[i][1])*t/8) for i in range(4) for t in range(8)]
    for x,y in Q:
        s=False
        for i in range(n):
            (a,b),(c,e)=G[i],G[(i+1)%n]
            if (b>y)!=(e>y) and x<a+(y-b)*(c-a)/(e-b): s=not s
            k=(c-a)**2+(e-b)**2; t=max(0,min(1,((x-a)*(c-a)+(y-b)*(e-b))/k)) if k else 0
            if math.dist((x,y),(a+t*(c-a),b+t*(e-b)))<m: return False
        if not s: return False
    return True
def make(P,l,w,d,r,L):
    r=random.Random("市営住宅"); shisetsu.ground(P,"土",-w/2+.5,w/2-.5,-d/2+.5,d/2-.5,.006); G=[(p[0],p[1]) for p in l["p"]]
    sw=W+4.2; sd=D+7.6; nx=max(1,int((w-6)/sw)); ny=max(1,int((d-3)/sd)); K=[(-(nx-1)*sw/2+sw*i-2.5,-(ny-1)*sd/2+sd*j+1.2) for j in range(ny) for i in range(nx)]; X=max(k[0] for k in K)+W/2+2.4; no=0
    south=1 if math.cos(l["r"][2])>0 else -1                                 # 敷地の +y が南なら1。縁側をいつも南へ向ける
    for j in range(ny): y=-(ny-1)*sd/2+sd*j+1.2-south*(D/2+2.9); shisetsu.ground(P,"道_古い",min(k[0] for k in K)-W/2-1,X+3,y-.9,y+.9,.012)
    shisetsu.ground(P,"道_古い",X,X+3.2,-d/2+1,d/2-.05,.014)
    for x,y in K:
        C=[P.p(x+u,y+v,0)[:2] for u in(-W/2-.3,W/2+.3) for v in(-D/2-.6,D/2+.6)]
        if not haitte(G,C,1.2): continue
        q=random.Random(f"市営{no}"); Q=shisetsu.at(P,x,y,math.pi if south>0 else 0.)
        if no in(3,8,9): ato(Q,q,L)
        else: tou(Q,no,q,L,((q.random()<.68,q.random()<.6)))
        no+=1
    if L<2: return
    for i in range(3 if L>=3 else 0): kit.car(P,X+4.6,d/2-7-5.6*i,random.Random(f"市営車{i}")) if w/2-X-4.6>1.2 else None
    # 入口の札。取りこわしの知らせも
    x,y=X-1.6,d/2-1.2; [drum(P,"鉄_灰",x+u,y,.03,.03,0,2.1,8) for u in(-.85,.85)]; P.box("看板_白",x-1.1,x+1.1,y+.03,y+.06,.95,2.05,bottom=True); T=suimon.Men(P,1,y+.061); s="シエイジュウタク"; k=.2; T.ita("看板_緑",x-1.1,x+1.1,1.68,2.05); omote.text(T,"看板_白",s,x+omote.width(s,k)/2,1.965,k,.003,bold=.13); [T.ita("鉄",x+.95-c,x+.95,1.5-.13*i,1.53-.13*i,.002) for i,c in enumerate((1.7,1.4,1.75,.9))]
    if L>=3: [michi.leafy(shisetsu.at(P,u,v),0,0,h,r) for u,v,h in((X-3.6,d/2-2.4,4.6),(-w/2+2,d/2-3,5.2),(-w/2+2,-d/2+4,4.2))]
