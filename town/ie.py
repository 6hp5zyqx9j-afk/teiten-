"""ふつうの家の作り込み。屋根の厚みと瓦の段、鼻隠しと軒裏、雨どい、窓の枠と雨戸と格子、ベランダの手すりと洗濯物、門、アンテナ。
   形は kit.house が決め、ここは近くで見る所だけを足す。乱数は家ごとに別なので、足しても家の形は変わらない"""
import math,random
from michi import bar,drum
import kit
L3=lambda a,b,t: tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def slope(P,m,A,B,b,a,kind,back=False):
    """屋根の1面。A→B が軒先、a→b が棟の側（同じ点でもよい）。瓦は段と筋、スレートは段だけ、金属は筋だけ"""
    W=math.dist(A,B); ex=[(B[i]-A[i])/W for i in range(3)]; s0=sum((a[i]-A[i])*ex[i] for i in range(3)); s1=W-sum((b[i]-A[i])*ex[i] for i in range(3)); foot=[A[i]+ex[i]*s0 for i in range(3)]; run=math.dist(foot,a); up=[(a[i]-foot[i])/run for i in range(3)]
    n=1 if kind=="金属" else max(3,round(run/(.28 if kind=="瓦" else .20))); th={"瓦":.034,"スレート":.014,"金属":.012}[kind]; Z=lambda p,k:(p[0],p[1],p[2]+k)
    for i in range(n):
        t,u=i/n,(i+1)/n; p,q,v,w=L3(A,a,t),L3(B,b,t),L3(B,b,u),L3(A,a,u); P.poly(m,[Z(p,th+.004),Z(q,th+.004),Z(v,.004),Z(w,.004)]); P.poly(m,[Z(p,0),Z(q,0),Z(q,th+.004),Z(p,th+.004)])
    if kind=="スレート" or back: return
    g,hw,hh=(.29,.055,.030) if kind=="瓦" else (.42,.014,.035); k=max(2,round(W/g))
    for i in range(k+(kind!="瓦")):
        s=W*(i+(.5 if kind=="瓦" else 0))/k; s=min(W-.02,max(.02,s)); t=min(1,s/s0 if s0>.01 else 1,(W-s)/s1 if s1>.01 else 1)*run
        if t<.15: continue
        c=[A[j]+ex[j]*s for j in range(3)]; d=[c[j]+up[j]*t for j in range(3)]; f=lambda p,o,z:(p[0]+ex[0]*o,p[1]+ex[1]*o,p[2]+z); lo=th if kind=="瓦" else .004
        P.poly(m,[f(c,-hw,lo-.01),f(c,0,lo+hh),f(d,0,hh+.01),f(d,-hw,0)]); P.poly(m,[f(c,0,lo+hh),f(c,hw,lo-.01),f(d,hw,0),f(d,0,hh+.01)]); P.poly(m,[f(c,-hw,lo-.01),f(c,hw,lo-.01),f(c,0,lo+hh)])
def roof(P,shape,m,x0,x1,y0,y1,z,h,r,e=.45):
    """kit.gable / kit.hip と同じ寸法の屋根に、厚みと細部をかぶせる"""
    kind="金属" if m=="屋根_青" and r.random()<.6 else "瓦" if r.random()<(.75 if m!="屋根_灰" else .45) else "スレート"; long=x1-x0>=y1-y0; F=r.choice(("鼻_白","鼻_茶","鼻_茶","壁_灰")); D=r.choice(("雨どい","サッシ","鼻_茶")); T=.15; X0,X1,Y0,Y1=x0-e,x1+e,y0-e,y1+e; cx,cy=(x0+x1)/2,(y0+y1)/2; rib=.10 if kind=="瓦" else .05
    if shape=="切妻":
        q=e*h/((min(x1-x0,y1-y0))/2); ze=z-q; t=z+h
        if long: S=[((X0,Y0,ze),(X1,Y0,ze),(X1,cy,t),(X0,cy,t)),((X1,Y1,ze),(X0,Y1,ze),(X0,cy,t),(X1,cy,t))]; ridge=((X0-.02,cy,t+.05),(X1+.02,cy,t+.05))
        else: S=[((X0,Y1,ze),(X0,Y0,ze),(cx,Y0,t),(cx,Y1,t)),((X1,Y0,ze),(X1,Y1,ze),(cx,Y1,t),(cx,Y0,t))]; ridge=((cx,Y0-.02,t+.05),(cx,Y1+.02,t+.05))
        for A,B,b,a in S:
            slope(P,m,A,B,b,a,kind,A[1]==B[1]==Y0); dn=lambda p,k:(p[0],p[1],p[2]-k)
            P.poly("軒裏",[dn(p,T) for p in(A,a,b,B)])
            for u,v in((A,a),(B,b)): P.poly(F,[dn(u,T+.04),dn(v,T+.04),dn(v,-.03),dn(u,-.03)])                    # 破風板
        L=[(A,B) for A,B,_,_ in S]; bar(P,m,*ridge,rib,6); H=[]
        for p in ridge:
            if kind=="瓦": P.box(m,p[0]-.11,p[0]+.11,p[1]-.11,p[1]+.11,p[2]-.12,p[2]+.17)                      # 鬼瓦
    else:
        ze=z-.12; t=ze+.12+h; i=min(X1-X0,Y1-Y0)/2
        if long: a,b=(X0+i,cy,t),(X1-i,cy,t); S=[((X0,Y0,ze),(X1,Y0,ze),b,a),((X1,Y1,ze),(X0,Y1,ze),a,b),((X0,Y1,ze),(X0,Y0,ze),a,a),((X1,Y0,ze),(X1,Y1,ze),b,b)]
        else: a,b=(cx,Y0+i,t),(cx,Y1-i,t); S=[((X0,Y0,ze),(X1,Y0,ze),a,a),((X1,Y1,ze),(X0,Y1,ze),b,b),((X0,Y1,ze),(X0,Y0,ze),a,b),((X1,Y0,ze),(X1,Y1,ze),b,a)]
        for A,B,c,d in S: slope(P,m,A,B,c,d,kind,A[1]==B[1]==Y0)
        P.poly("軒裏",[(X0,Y0,ze-T),(X0,Y1,ze-T),(X1,Y1,ze-T),(X1,Y0,ze-T)]); L=[(A,B) for A,B,_,_ in S]; up=lambda p:(p[0],p[1],p[2]+.04)
        if math.dist(a,b)>.1: bar(P,m,up(a),up(b),rib,6)
        for p,c in(((X0,Y0,ze),a),((X1,Y1,ze),b),((X0,Y1,ze),a if long else b),((X1,Y0,ze),b if long else a)): bar(P,m,up(p),up(c),rib*.8,5)
    for A,B in L:                                                                        # 鼻隠しと、軒先の雨どい、受け金具
        W=math.dist(A,B); ex,ey=(B[0]-A[0])/W,(B[1]-A[1])/W; o=(ey,-ex); f=lambda s,k,zz:(A[0]+ex*s+o[0]*k,A[1]+ey*s+o[1]*k,A[2]+zz); P.poly(F,[f(0,.012,-T-.01),f(W,.012,-T-.01),f(W,.012,.03),f(0,.012,.03)])
        bar(P,D,f(-.02,.075,-.055),f(W+.02,.075,-.055),.055,6)
        s=.4 if A[1]!=Y0 or B[1]!=Y0 else W
        while s<W: P.poly(D,[f(s-.012,.014,-.13),f(s+.012,.014,-.13),f(s+.012,.12,-.115),f(s-.012,.12,-.115)]); s+=.9
    front=[l for l in L if abs(l[0][0]-l[1][0])>1] or L                                  # たてどい。軒から壁へ曲がって、地面まで
    for A,B in front:
        for p in((A,B) if front is L else (A,)):
            sx=1 if p[0]>cx else -1; sy=1 if p[1]>cy else -1; w=((x1 if sx>0 else x0)-sx*.12,(y1 if sy>0 else y0)+sy*.06); g=(w[0],p[1]+sy*.075) if front is not L else (p[0]+sx*.075,w[1]); bar(P,D,(*g,ze-.06),(*g,ze-.2),.032,5); bar(P,D,(*g,ze-.2),(*w,ze-.5),.032,5); lo=P.low(*w) if getattr(P,"low",0) else .08; import geya_drain; end=(w[0]+(sx*.3 if lo>1 and (front is not L or P.low(w[0]+sx*.2,w[1])>1) else 0),w[1]+sy*.3,lo-.1); deferred=geya_drain.upper(P,D,w,ze,lo,end); (bar(P,D,(*w,ze-.5),(*w,lo),.032,5),lo>1 and bar(P,D,(*w,lo),end,.032,5)) if not deferred else None
            for k in(1.0,2.6,4.2): (k<lo) or (P.box(D,w[0]-.045,w[0]+.045,min(w[1],w[1]-sy*.06),max(w[1],w[1]+sy*.04),k,k+.025) if k<ze-.6 else 0)
    if r.random()<.55: antenna(P,cx+r.uniform(-1,1)*(1 if long else 0),cy+(0 if long else r.uniform(-1,1)),t+.02,r)
def geya(P,m,wl,R1,R2,z,k,r,L,e=.45):
    """2階より広い1階の、下の屋根。2階の壁から外へ下がる。2方にある時は、角で合わせる"""
    ex={"L":R2[0]-R1[0],"R":R1[1]-R2[1],"B":R2[2]-R1[2],"F":R1[3]-R2[3]}; ex={a:b for a,b in ex.items() if b>.05}; kind="瓦" if r.random()<.75 and getattr(P,"era",1985)<1995 else "スレート"; T=.13; Fc=r.choice(("鼻_白","鼻_茶","鼻_茶"))
    for fc,d in ex.items():
        lr=fc in "LR"; s=1 if fc in "RF" else -1; at=dict(L=R1[0],R=R1[1],B=R1[2],F=R1[3])[fc]; u0,u1=(R1[2],R1[3]) if lr else (R1[0],R1[1]); lo,hi=("B","F") if lr else ("L","R"); f=lambda dist,u,dz=0.: ((at-s*dist,u) if lr else (u,at-s*dist))+(z+k*dist+dz,)
        a0,b0=(u0-e,u0+d) if lo in ex else (u0-.28,u0-.28); a1,b1=(u1+e,u1-d) if hi in ex else (u1+.28,u1+.28); A,B,b,a=f(-e,a0),f(-e,a1),f(d,b1),f(d,b0); cw=(B[0]-A[0])*(a[1]-A[1])-(B[1]-A[1])*(a[0]-A[0])
        if cw<0: A,B,a,b=B,A,b,a
        dn=lambda p,t:(p[0],p[1],p[2]-t); P.poly(m,[A,B,b,a]); P.poly("軒裏",[dn(q,T) for q in(A,a,b,B)])
        P.poly(Fc,[dn(A,T+.02),dn(B,T+.02),dn(B,-.03),dn(A,-.03)])
        for p,q in((A,a),(B,b)): P.poly(Fc,[dn(p,T+.02),dn(q,T+.02),dn(q,-.03),dn(p,-.03)]); P.poly(Fc,[dn(p,T+.02),dn(p,-.03),dn(q,-.03),dn(q,T+.02)])
        for end,u,o in((lo,u0,-1),(hi,u1,1)):                                 # 平らな端の、三角の壁
            if end in ex: continue
            q=[f(0,u),f(d,u),(*f(d,u)[:2],z)]; P.poly(wl,q); P.poly(wl,q[::-1])
        if L>=3:
            import geya_drain; rstart=geya_drain.mark(P); slope(P,m,A,B,b,a,kind); rend=geya_drain.mark(P); W=math.dist(A,B); x,y=(B[0]-A[0])/W,(B[1]-A[1])/W; o=(y,-x); g=lambda q,v,h:(A[0]+x*q+o[0]*v,A[1]+y*q+o[1]*v,A[2]+h); D=r.choice(("雨どい","サッシ","鼻_茶")); gs=geya_drain.mark(P); bar(P,D,g(0,.075,-.055),g(W,.075,-.055),.05,6); ge=geya_drain.mark(P); geya_drain.gutter(P,fc,D,g(0,.075,-.055),g(W,.075,-.055),rstart,rend,gs,ge); q=.5
            while q<W: P.poly(D,[g(q-.012,.014,-.12),g(q+.012,.014,-.12),g(q+.012,.115,-.105),g(q-.012,.115,-.105)]); q+=.9
            bar(P,"サッシ",(*f(d-.03,b0 if lo in ex else u0)[:2],z+k*d+.03),(*f(d-.03,b1 if hi in ex else u1)[:2],z+k*d+.03),.03,4)
    if len(ex)>1:                                                              # 角の棟
        X=(R1[0]-e,R2[0]) if "L" in ex else (R1[1]+e,R2[1]); Y=(R1[2]-e,R2[2]) if "B" in ex else (R1[3]+e,R2[3]); d=min(ex.values()); bar(P,m,(X[0],Y[0],z-k*e+.03),(X[1],Y[1],z+k*d+.03),.08,5)
def mado(Q,o,R,L,r):
    """間取りから出た窓1つ。Q は madori.Men（+y が外）"""
    a,b,z,t,k=o["u0"],o["u1"],o["z0"],o["z1"],o["k"]; lim=(R[0],R[1]) if o["face"] in "FB" else (R[2],R[3])
    if k in("玄関","勝手口"):
        if o.get("hiki"):
            Q.front("すりガラス",a,b,z,t,.03,1); L<3 and [Q.front("サッシ",u-.03,u+.03,z,t,.04,1) for u in(a+.03,(a+b)/2,b-.03)]
            if L>=3: hikido(Q,a,b,z,t,r)
            return
        Q.front("玄関戸",a,b,z,t,.04,1)
        if k=="勝手口" and L>=2:
            [Q.box("サッシ",u-.05,u,0,.08,z-.03,t+.05,bottom=True) for u in(a,b+.05)]; Q.box("サッシ",a,b,0,.08,t,t+.05,bottom=True); Q.box("壁_灰",a-.25,b+.25,0,.62,t+.18,t+.24,bottom=True); Q.box("側溝",a-.1,b+.1,0,.55,0,.24); L>=3 and bar(Q,"車_銀",(b-.1,.09,z+.95),(b-.1,.09,z+1.1),.016,5)
        return
    if k in("すり","細窓"):
        g="すりガラス" if k=="すり" else "窓"; Q.front("サッシ",a-.05,b+.05,z-.05,t+.05,.025,1); Q.front(g,a,b,z,t,.05,1)
        if L>=3:
            W=lambda m,P_: Q.poly(m,[(u,v,h) for u,h,v in P_]); ring(W,a,b,z,t,.10); b-a>.5 and Q.front("サッシ",(a+b)/2-.018,(a+b)/2+.018,z,t,.06,1)
            if z<3 and k=="すり" and r.random()<.75: grid(W,a,b,z,t,.15,max(3,round((b-a)/.12)))
        return
    kit.glass(Q,a,b,z,t,0,1,L,r,b-a>1.3,lim)
    if k=="掃き出し" and z<1 and L>=3 and r.random()<.7: Q.box("側溝",a+.1,b-.1,.12,.52,0,.24)                    # 庭へ下りる石
def antenna(P,x,y,z,r):
    """屋根のテレビのアンテナ。少し傾いている"""
    a=.7+r.uniform(-.06,.06); H=r.uniform(1.5,2.3); k=r.uniform(-.06,.06); c,s=math.cos(a),math.sin(a); top=(x+k,y,z+H); bar(P,"鉄_灰",(x,y,z),top,.018,4)
    for zz,l,w,n in((H-.08,.62,.20,7),(H-.62,.45,.46,3)):
        q=(x+k*zz/H,y,z+zz); bar(P,"車_銀",(q[0]-c*l,q[1]-s*l,q[2]),(q[0]+c*l,q[1]+s*l,q[2]),.010,3)
        for i in range(n): u=-l+2*l*i/(n-1); v=w*(1-.25*i/n); bar(P,"車_銀",(q[0]+c*u-s*v,q[1]+s*u+c*v,q[2]),(q[0]+c*u+s*v,q[1]+s*u-c*v,q[2]),.006,3)
    for i in range(3): b=2.09*i+.5; bar(P,"鉄_灰",(x+k*.6,y,z+H*.6),(x+.9*math.cos(b),y+.9*math.sin(b),z-(.32 if i else .3)),.004,3)      # 支え線
def ring(Q,a,b,c,d,k,t=.045):
    """窓の枠。前の輪と、内と外の横の面、下の水切り。Q(m,横,高さ,前) で1点"""
    O=[(a-t,c-t),(b+t,c-t),(b+t,d+t),(a-t,d+t)]; I=[(a,c),(b,c),(b,d),(a,d)]
    for i in range(4):
        j=(i+1)%4; o,p,q,w=O[i],O[j],I[j],I[i]; Q("サッシ",[(*o,k),(*p,k),(*q,k),(*w,k)]); Q("サッシ",[(*o,0),(*p,0),(*p,k),(*o,k)])
        if i!=1: Q("サッシ",[(*w,.04),(*q,.04),(*q,k),(*w,k)])
    e=t+.02; Q("サッシ",[(a-e,c-t-.03,k+.04),(b+e,c-t-.03,k+.04),(b+e,c-.01,k+.04),(a-e,c-.01,k+.04)]); Q("サッシ",[(a-e,c-.01,k),(b+e,c-.01,k),(b+e,c-.01,k+.04),(a-e,c-.01,k+.04)])
def grid(Q,a,b,c,d,k,n):
    """面格子。細いので、前を向いた面だけ"""
    for i in range(n+1): u=a+(b-a)*i/n; Q("サッシ",[(u-.009,c-.05,k),(u+.009,c-.05,k),(u+.009,d+.05,k),(u-.009,d+.05,k)])
    for z in(c+.04,d-.04): Q("サッシ",[(a-.05,z-.012,k-.006),(b+.05,z-.012,k-.006),(b+.05,z+.012,k-.006),(a-.05,z+.012,k-.006)])
def frame(P,x0,x1,z0,z1,y,out,r,big,lim):
    """表と裏の窓。硝子より前に出る枠、下の水切り、上の小さなひさし、雨戸の戸袋"""
    f=lambda m,a,b,c,d,k,j=0: P.box(m,a,b,min(y+j*out,y+k*out),max(y+j*out,y+k*out),c,d,bottom=True); t=.045
    Q=lambda m,L: P.poly(m,[(u,y+k*out,z) for u,z,k in L]); ring(Q,x0,x1,z0,z1,.10)
    q=r.random()
    if big and q<.55: w=min(.6,(x1-x0)*.52); s=1 if r.random()<.5 else -1; s=s if lim[0]+.05<(x1+t+w if s>0 else x0-t-w)<lim[1]-.05 else -s; a=x1+t if s>0 else x0-t-w; f("戸袋",a,a+w,z0-t,z1+t+.03,.13); [P.front("雨どい",a+w*i/6-.006,a+w*i/6+.006,z0,z1,y+.134*out,out) for i in range(1,6)]
    elif not big and q<.6 and z0<3: grid(Q,x0,x1,z0,z1,.15,max(4,round((x1-x0)/.12)))
    if r.random()<.35: P.poly("屋根_灰",[(x0-.2,y,z1+.24),(x1+.2,y,z1+.24),(x1+.2,y+.42*out,z1+.13),(x0-.2,y+.42*out,z1+.13)]); f("屋根_灰",x0-.2,x1+.2,z1+.10,z1+.13,.42,.40)
def pane(P,y0,y1,z0,z1,x,o,r):
    """横の壁の小窓。枠と、半分は格子。すりガラスが多い"""
    X=lambda k:x+k*o; Q=lambda m,L: P.poly(m,[(X(k),u,z) for u,z,k in L]); ring(Q,y0,y1,z0,z1,.09); P.side("サッシ",(y0+y1)/2-.018,(y0+y1)/2+.018,z0,z1,X(.05),o)
    if r.random()<.62: P.side("すりガラス",y0,y1,z0,z1,X(.045),o)
    if z0<3 and r.random()<.6: grid(Q,y0,y1,z0,z1,.14,7)
CLOTH=("布_白","布_白","布_白","布_青","布_桃","布_紺","布_黄")
def hang(P,x0,x1,y,z,r):
    """竿と、干した物。タオル、シャツ、ズボン。風で少しだけ、ななめに揺れる"""
    bar(P,"車_銀",(x0,y,z),(x1,y,z),.014,5); x=x0+r.uniform(.1,.3)
    while x<x1-.4:
        w=r.uniform(.3,.62); m=r.choice(CLOTH); k=r.random(); g=r.uniform(-.05,.09); h=r.uniform(.5,.8); w=min(w,x1-.05-x)
        S=lambda u,v:(x+w*u,y+g*v*v+.018*math.sin(7*u+x*3)*v,z-h*v)
        if k<.55: [P.poly(m,[S(i/4,j/3),S((i+1)/4,j/3),S((i+1)/4,(j+1)/3),S(i/4,(j+1)/3)]) for i in range(4) for j in range(3)]
        elif k<.85: P.poly(m,[S(.22,.04),S(.42,.08),S(.58,.08),S(.78,.04),S(.78,1),S(.22,1)]); [P.poly(m,[S(a,.04),S(b,.34),S(c,.44),S(a,.3)]) for a,b,c in((.22,-.08,.04),(.78,1.08,.96))]
        else: P.poly(m,[S(.2,.02),S(.8,.02),S(.8,.2),S(.2,.2)]); [P.poly(m,[S(a,.2),S(a+.29,.2),S(a+.26,1.25),S(a+.03,1.25)]) for a in(.2,.51)]
        x+=w+r.uniform(.03,.35)
def soto(P,x0,x1,y0,y1,z,o,H=2.2,fine=True):
    """エアコンの外の機械。o は羽の向き（+1 = +y）。足の石、羽の丸と桟、わきのふた、壁へ上がる管"""
    P.box("室外機",x0,x1,y0,y1,z+.07,z+.62)
    if not fine: return
    [P.box("側溝",a,a+.1,y0-.03,y1+.03,z-.04,z+.07) for a in(x0+.07,x1-.17)]; y=(y1 if o>0 else y0)+.004*o; c=x0+(x1-x0)*.40; k=min(.23,(x1-x0)*.36); w=z+.345
    q=[(c+k*math.cos(math.tau*i/16),y,w+k*math.sin(math.tau*i/16)) for i in range(16)]; P.poly("電線",q[::-1] if o>0 else q); drum_=[P.front("室外機",c-k*m,c+k*m,w+k*t-.006,w+k*t+.006,y+.006*o,o) for t in(-.72,-.36,0,.36,.72) for m in(math.sqrt(1-t*t),)]
    P.front("室外機",c-.045,c+.045,w-.045,w+.045,y+.009*o,o); P.front("サッシ",x1-.17,x1-.03,z+.12,z+.57,y+.002*o,o); b=y0 if o>0 else y1; P.box("室外機",x1-.02,x1+.04,*sorted((b,b-.05*o)),z+.2,z+H)
def balcony(P,x0,x1,y0,y1,z,r):
    """2階のベランダ。壁の上の手すり、下の幕板、洗濯物、隅の室外機"""
    top=z+1.05; [bar(P,"サッシ",(a,y1-.035,top+.14),(b,y1-.035,top+.14),.022,5) for a,b in((x0,x1),)]; P.box("サッシ",x0-.02,x1+.02,y1-.09,y1+.02,top,top+.03); n=max(2,round((x1-x0)/.9))
    for i in range(n+1): x=x0+(x1-x0)*i/n; bar(P,"サッシ",(x,y1-.035,top),(x,y1-.035,top+.14),.014,4)
    for x in(x0+.03,x1-.03):
        for i in range(8): q=y0+(y1-y0)*(i+.5)/8; P.poly("サッシ",[(x,q-.01,z),(x,q+.01,z),(x,q+.01,top+.13),(x,q-.01,top+.13)])
        bar(P,"サッシ",(x,y0,top+.14),(x,y1-.03,top+.14),.022,5)
    if r.random()<.62: hang(P,x0+.15,x1-.15,y1-.32,z+1.95,r); [bar(P,"サッシ",(x,y0,z+2.05),(x,y1-.26,z+1.97),.014,4) for x in(x0+.2,x1-.2)]
def hikido(Q,a,b,z,t,r):
    """昭和の玄関の引き戸。2枚の戸に細い縦の格子、腰の板、上に欄間。アルミの銀か、茶の色つきか、古い家は木"""
    m=random.Random(f"戸{Q.o.x:.1f}").choice(("サッシ","サッシ","鼻_茶") if getattr(Q.o,"era",1980)>=1966 else ("木","鼻_茶","サッシ")); k=t-.30; c=(a+b)/2
    F=lambda u,v,y0,y1,s,e: Q.box(m,u,v,y0,y1,s,e,bottom=True); F(a,b,.035,.10,k-.03,k+.03)
    n=max(4,round((b-a)/.2)); [F(a+(b-a)*i/n-.008,a+(b-a)*i/n+.008,.045,.06,k+.03,t) for i in range(1,n)]                                        # 欄間の格子
    for u,v,y in((a,c+.03,.075),(c-.03,b,.04)):                                                                                       # 左の戸が前
        F(u,u+.045,y,y+.03,z,k-.03); F(v-.045,v,y,y+.03,z,k-.03); F(u+.045,v-.045,y,y+.03,z,z+.09); F(u+.045,v-.045,y,y+.03,k-.085,k-.03); F(u+.045,v-.045,y+.006,y+.02,z+.09,z+.40); F(u+.045,v-.045,y,y+.03,z+.40,z+.44); F(u+.045,v-.045,y+.004,y+.024,z+.98,z+1.01)
        n=max(4,round((v-u-.09)/.105)); [F(u+.045+(v-u-.09)*i/n-.006,u+.045+(v-u-.09)*i/n+.006,y+.012,y+.026,z+.44,k-.085) for i in range(1,n)]
        h=v-.022 if u>a+.1 else u+.022; Q.box("鉄",h-.011,h+.011,y+.03,y+.034,z+.86,z+1.0)                                                       # 引き手
def door(P,x0,x1,y,r,e=9):
    """玄関。枠、細い硝子、取っ手、段、郵便受けの上の灯り。e は道までのあき。せまければ段を短くして、道へ出ないようにする"""
    f=lambda m,a,b,c,d,k: P.box(m,a,b,y,y+k,c,d,bottom=True); [f("サッシ",a,a+.05,.42,2.55,.09) for a in(x0-.05,x1)]; f("サッシ",x0,x1,2.5,2.55,.09)
    q=x0+r.uniform(.15,.55)
    if x1-x0<1.1: P.front("すりガラス",q,q+.16,.95,2.3,y+.046); bar(P,"車_銀",(x1-.12,y+.10,1.15),(x1-.12,y+.10,1.6),.014,5)
    t=min(1.05,max(.45,e-.80)); P.box("側溝",x0-.35,x1+.45,y,y+t,0,.30); P.box("側溝",x0-.2,x1+.3,y+t,y+t+.31,0,max(.03,(.30-getattr(P,"hr",0))/2) if e<1.5 else .15); P.box("灯",x1+.22,x1+.36,y,y+.10,2.05,2.25,bottom=True)
def gate(P,wa,x0,x1,y,h,r):
    """門柱と、低い鉄の門。塀の上の笠木は wall で"""
    m="壁_灰" if wa in("生垣","鉄板_灰") else wa; g=x0-.28,x1+.28; H=max(1.25,h+.12)
    for a,b in((g[0],x0),(x1,g[1])): P.box(m,a,b,y-.30,y+.01,0,H); P.box("側溝",a-.03,b+.03,y-.33,y+.04,H,H+.05,bottom=True)
    P.front("看板_白",x0-.22,x0-.05,1.0,1.1,y+.016); P.front("鉄",x0-.2,x0-.07,1.035,1.065,y+.019); P.box("鉄",x0-.21,x0-.07,y+.01,y+.04,.74,.90)
    k=r.random()
    if k<.75:
        s=(x1-x0)/2; op=r.random()<.3 or getattr(P,"open",0)
        for hx,d in((x0,1),(x1,-1)):
            c,q=(d*math.cos(1.35),-math.sin(1.35)) if op else (d,0); f=lambda u,z:(hx+c*u,y-.16+q*u,z); [bar(P,"門",f(.03,z),f(s-.02,z),.016,4) for z in(.12,.62,1.02)]
            for i in range(8): u=.04+(s-.07)*i/7; P.poly("門",[f(u-.009,.12),f(u+.009,.12),f(u+.009,1.04),f(u-.009,1.04)])
def monchu(P,x,y,r):
    """塀の無い家の、道ぎわの門柱。表札、郵便の口、呼び鈴、足もとの低い植えこみ"""
    m=r.choice(("壁_白","壁_灰","壁_茶","タイル_灰","壁_ベージュ")); w=r.uniform(.5,.95); a,b=x-w*.5,x+w*.35; h=r.uniform(1.3,1.55); P.box(m,a,b,y-.42,y-.24,0,h); P.box("側溝",a-.02,b+.02,y-.44,y-.22,h,h+.03,bottom=True); P.front("看板_白",a+.08,a+.34,h-.30,h-.18,y-.236); P.front("鉄",b-.36,b-.04,h-.62,h-.50,y-.236); P.front("鉄_灰",b-.16,b-.07,h-.30,h-.17,y-.236); P.box("灯具",(a+b)/2-.05,(a+b)/2+.05,y-.25,y-.18,h-.1,h-.02,bottom=True)
def masu(P,wl,x0,x1,y0,y1,w,d,r):
    """古い家の建て増し。横か裏のあいた所に、壁の色のちがう低い部屋か、波板のさしかけ"""
    if r.random()>.46: return
    L,R_,B=x0+w/2-.35,w/2-x1-.35,y0+d/2-.4; hut=r.random()<.45; m=r.choice(("鉄板_灰","鉄板_緑","板壁",wl)); rf=r.choice(("屋根_灰","屋根_青","鉄板_灰"))
    if B>=1.5: t=min(B,r.uniform(1.6,2.7)); a=x0+r.uniform(.2,.9); b=min(x1-.3,a+r.uniform(2.4,4.2)); Q=(a,b,y0-t,y0); top=lambda x,y:2.62-.62*(y0-y)/t
    elif R_>=1.5 and R_<2.9: t=min(R_,2.2); a=y0+.3; b=min(y1-2.4,a+r.uniform(2.4,3.8)); Q=(x1,x1+t,a,b); top=lambda x,y:2.62-.62*(x-x1)/t
    else: return
    a,b,c,e=Q
    if b-a<1.4 or e-c<1.4: return
    D=getattr(P,"D",None); fc,u,v=("B",a,b) if e==y0 else ("R",c,e)
    if D and any(o["f"]==0 and o["face"]==fc and o["u0"]<v+.1 and o["u1"]>u-.1 for o in D["mado"]): return        # 窓や勝手口はふさがない
    if hut: [bar(P,"木" if i%2 else "鉄_灰",(x,y,0),(x,y,top(x,y)),.04,4) for i,(x,y) in enumerate(((a+.08,c+.08),(b-.08,c+.08)) if e==y0 else ((b-.08,c+.08),(b-.08,e-.08)))]
    else:
        C=[(a,c),(b,c),(b,e),(a,e)]
        for (p,q),(s,t_) in zip(C,C[1:]+C[:1]): P.poly(m,[(p,q,0),(s,t_,0),(s,t_,top(s,t_)),(p,q,top(p,q))])
        u=(a+b)/2; e==y0 and (P.front("サッシ",u-.52,u+.52,1.15,1.95,c-.012,-1),P.front("すりガラス",u-.46,u+.46,1.2,1.9,c-.02,-1)); e!=y0 and (P.side("サッシ",(c+e)/2-.52,(c+e)/2+.52,1.15,1.95,b+.012,1),P.side("すりガラス",(c+e)/2-.46,(c+e)/2+.46,1.2,1.9,b+.02,1))
    k=.16; F=[(a-k,c-k),(b+k,c-k),(b+k,e),(a-k,e)] if e==y0 else [(a,c-k),(b+k,c-k),(b+k,e+k),(a,e+k)]; F=[(x,y,top(x,y)+.03) for x,y in F]; P.poly(rf,F); P.poly("軒裏",F[::-1]); G=[(x,y,z+.05) for x,y,z in F]; P.poly(rf,G); [P.poly("鼻_茶",[p,q,t_,s]) for p,q,s,t_ in zip(F,F[1:]+F[:1],G,G[1:]+G[:1])]
    return True
def tsuchi(P,x0,x1,y0,y1,w,d,cut,r):
    """庭の地面。古い家は土、新しい家は砂利と芝とコンクリートを張り分ける。cut は、段や車の所の (x0,x1,奥の y)"""
    import kusa
    E=getattr(P,"era",1985); q=r.random(); m=("土","土","砕石") if E<1975 else ("土","砕石","地面") if E<2000 else ("砕石","砕石","芝生","地面"); A,B,C_,D=-w/2+.13,w/2-.05,-d/2+.05,d/2-.16; F=[]
    for a,b,c,e in((A,x0-.05,C_,y1),(x1+.05,B,C_,y1),(x0-.05,x1+.05,C_,y0-.05)): F.append((r.choice(m),a,b,c,e))      # 両わきと裏
    k=r.choice(m); X=[(A,B)]
    for a,b,_ in list(cut)+[(getattr(P,'gx',x0+1)-.85,getattr(P,'gx',x0+1)+1.25,0)]: X=[(u,v) for p,s in X for u,v in((p,min(s,a-.05)),(max(p,b+.05),s)) if v-u>.3]
    F+=[(k,a,b,y1+.05,D) for a,b in X]
    for n,(g,a,b,c,e) in enumerate(F):
        if g=="地面" or b-a<.35 or e-c<.35: continue
        for u,v in((a,b),):
            H=[(p,s,t) for p,s,t in cut if p<v and s>u and t<e]                                      # 車の切りこみにかかる所は、手前で止める
            e2=min([e]+[t-.18 for _,_,t in H]); e2-c>.35 and P.poly(g,[(u,c,-.003+.0006*n),(v,c,-.003+.0006*n),(v,e2,-.003+.0006*n),(u,e2,-.003+.0006*n)])
        if g=="土" and r.random()<.6: [kusa.tuft(P,r.uniform(a,b),r.uniform(c,min(e,e2)),r,r.choice((.5,.8,1))) for _ in range(int((b-a)*(e2-c)*.5)) if e2>c]
def cap(P,wa,a,b,y0,y1,h,r):
    """ブロック塀の笠木と、ところどころの透かし"""
    if wa=="生垣" or b-a<.3: return
    if wa in("板壁","鉄板_灰"): P.box("鼻_茶",a,b,y0-.03,y1+.03,h,h+.035,bottom=True); return
    P.box("側溝",a,b,y0-.02,y1+.02,h,h+.045,bottom=True)
    if wa!="塀_ブロック" or h<1.2: return
    x=a+.8
    while x<b-.6:
        P.front("鉄",x,x+.36,h-.42,h-.24,y1+.004); [P.front("塀_ブロック",x+.18*i-.02,x+.18*i+.02,h-.42,h-.24,y1+.008) for i in range(3)]; P.front("塀_ブロック",x,x+.36,h-.345,h-.315,y1+.008); x+=1.2
def wall(P,x0,x1,y0,y1,n,r):
    """壁の足もとの水切りと、階の境の胴差"""
    for z,t,k,m in(((.45,.05,.05,"サッシ"),) + (((3.22,.13,.028,r.choice(("鼻_茶","鼻_白"))),) if n>1 and r.random()<.55 else ())): P.box(m,x0-k,x1+k,y0-k,y1+k,z,z+t,bottom=True)
def _gas_group(P,b,t,y,dz=0.):
    """同じ2本、台、壁側の留め。場所を変える場合も一体として動かす。"""
    [(drum(P,"鉄_灰",b+t*.27,y+.36*i,.155,.155,.06+dz,1.12+dz,12),drum(P,"鉄",b+t*.27,y+.36*i,.09,.09,1.12+dz,1.27+dz,8)) for i in range(2)]
    P.box("側溝",*sorted((b+t*.08,b+t*.46)),y-.2,y+.56,dz,.06+dz)
    bar(P,"鉄",(b+t*.02,y+.18,1.0+dz),(b+t*.10,y+.18,1.0+dz),.02,4)
def _gas_hits_ac(P,b,t,y):
    """実際に出た室外機とボンベの胴を照合。重なりがなければ従来どおり。"""
    u=b+t*.27
    for X,Y,Z in getattr(P,"_ac_reservations",()):
        if min(Z[1],1.12)<=max(Z[0],.06): continue
        for v in (y,y+.36):
            if math.hypot(max(X[0]-u,0,u-X[1]),max(Y[0]-v,0,v-Y[1]))<.155: return True
    return False
def _gas_hits_opening_equipment(P,b,t,y):
    """実生成済みの段、窓枠、設備箱が既存ボンベ組に重なるか。
       どの家でも調べる（はじめの3軒は dotsくんの検収ずみ）"""
    L=getattr(P,"l",None);start=getattr(P,"_equipment_face_start",None)
    if not L or start is None:return False
    X=tuple(sorted((b+t*.08,b+t*.46)));Y=(y-.20,y+.56);gx=b+t*.27
    def loc(p):return ((p[0]-P.x)*P.c+(p[1]-P.y)*P.s,(p[1]-P.y)*P.c-(p[0]-P.x)*P.s,p[2]-P.z)
    if start[0]=="rec": faces=iter(P.F[start[1]:])
    else:faces=((m,[loc(P.M.v[m][i]) for i in idx]) for m,F in P.M.f.items() for idx in F[start[1].get(m,0):])
    for m,W in faces:
        if m not in ("側溝","サッシ","変圧器") or not W:continue
        A,B,C=[(min(p[k] for p in W),max(p[k] for p in W)) for k in range(3)]
        if C[1]<.035 or C[0]>1.12:continue
        if m=="側溝" and C[0]<.06 and A[0]<X[1] and X[0]<A[1] and B[0]<Y[1] and Y[0]<B[1]:return True
        for gy in (y,y+.36):
            if C[1]>.06 and C[0]<1.12 and math.hypot(max(A[0]-gx,0,gx-A[1]),max(B[0]-gy,0,gy-B[1]))<.155:return True
    return False
def _gas_place(P,b,t,y,y0,y1,w,d,rear=False):
    """室外機と交差した場合のみ、同じ壁沿いの既存空きへ。
       実形の面から保守的な空き区間を調べ、敷地外、窓・戸、切込み、階段、
       車の範囲は使用しない。成立しない家は元位置を残し、要点検を記録する。追加の歩行帯も空ける。
       美術上の干渉チェックであり、設備施工の基準ではない。"""
    import doboku
    start=getattr(P,"_equipment_face_start",None); lot=getattr(P,"l",None)
    if start is None or not lot or not lot.get("p"): return None
    Q=lot["p"]; X=tuple(sorted((b+t*.08,b+t*.46))); Xa=tuple(sorted((b,b+t*.12))); Xwalk=tuple(sorted((b+t*.47,b+t*.91))); obs=[]; supports=[]
    # Frame n/u maps to original lot x/y for side, or (-y,x) for the rear.
    proj=lambda p:(-p[1],p[0],p[2]) if rear else p
    unproj=lambda a,c:(c,-a) if rear else (a,c)
    def world_to_local(p):
        return proj(((p[0]-P.x)*P.c+(p[1]-P.y)*P.s,(p[1]-P.y)*P.c-(p[0]-P.x)*P.s,p[2]-P.z))
    def meet(a,b,pad=0.): return a[0]<=b[1]+pad and b[0]<=a[1]+pad
    # Mesh is the tile generator; Rec.F is the separate enterable-home recorder.
    # Both contain the same local exterior geometry but use different storage.
    if start[0]=="rec": faces=((m,[proj(p) for p in W]) for m,W in P.F[start[1]:])
    else: faces=((m,[world_to_local(P.M.v[m][i]) for i in idx]) for m,F in P.M.f.items() for idx in F[start[1].get(m,0):])
    for m,W in faces:
        if not W: continue
        A,B,C=[(min(p[k] for p in W),max(p[k] for p in W)) for k in range(3)]
        if not (meet(A,X,.04) or meet(A,Xa,.015) or meet(A,Xwalk,.005)): continue
        if C[0]<1.50 and C[1]>.018:
            # Preserve the original decorative anchor's spacing; do not move the wall.
            if C[0]<1.30 and meet(A,X,.025): obs.append((B[0]-.025,B[1]+.025,"body"))
            if meet(A,Xwalk,.005): obs.append((B[0]-.01,B[1]+.01,"walk"))
            if meet(A,Xa,.001) and C[1]>.965 and C[0]<1.035 and max(t*(A[0]-b),t*(A[1]-b))>.004:
                obs.append((B[0]-.035,B[1]+.035,"anchor"))
        elif m in ("地面","土間","道_古い","土","砕石","芝生","歩道") and C[1]-C[0]<.0005 and -.04<C[0]<.018:
            supports.append(([(p[0],p[1]) for p in W],C[1]))
    if rear and (getattr(P,"_gd",None) or {}).get("fc")=="B":
        terminal=P.D["R"][0][0]+.12
        obs.append((terminal-.075,terminal+.075,"body"))   # 雨どいが下りる所は、あけておく
    face="B" if rear else ("R" if t>0 else "L")
    # Openings are reserved from the actual plan, even if some draw mode has no wall mesh.
    for o in getattr(P,"D",{}).get("mado",()):
        if o["f"]!=0 or o["face"]!=face or o["z0"]>1.30: continue
        e=max(.16,o["u1"]-o["u0"]) if o["k"] in ("玄関","勝手口") else .16
        obs.append((o["u0"]-e,o["u1"]+e,"body"))
    f=getattr(P,"saka",None) or {}; forbidden=list(f.get("ana",()))
    car=f.get("car")
    if car: forbidden.append((*car["x"],car["y"]-car["dep"]))
    # A flag-lot's approach / stair opening is protected even where it is level.
    if f.get("g") and (f.get("mono") or f.get("hata")):
        forbidden.append((*f["g"],f["yf"]-f.get("dep",0)-.45))
    # Fixed transverse width. Search closest along the selected wall at 20mm steps;
    # no arbitrary move to the front, other side, beside a door, or into a lot opening.
    def check(v):
        Y=(v-.20,v+.56)
        corner=.44 if rear else .12                            # 裏へ回る角は、人の幅だけあける
        if Y[0]<y0+corner or Y[1]>y1-corner or any(meet((v+.18-.02,v+.18+.02) if k=="anchor" else Y,(a,c)) for a,c,k in obs): return None
        corners=[unproj(a,c) for XX in (X,Xwalk) for a in XX for c in Y]
        xx=[a for a,_ in corners]; yy=[c for _,c in corners]
        if any(meet((min(xx),max(xx)),(a-.12,c+.12)) and max(yy)>z-.12 for a,c,z in forbidden): return None
        # Require an actual 0.44m-wide exterior passage outside the new footprint,
        # not just the unchanged worst cross-section at another obstacle.
        for a in Xwalk:
            for c in (Y[0],sum(Y)/2,Y[1]):
                q=P.p(*unproj(a,c),0)[:2]
                if not doboku.inside(Q,*q) or doboku.rim(Q,*q)<.045: return None
        # Original pad never crosses the wall, but on irregular parcels the edge may
        # be angled. The actual lot polygon and its retaining cap are kept clear.
        pts=[(X[0]+(X[1]-X[0])*a/4,Y[0]+(Y[1]-Y[0])*c/8) for a in range(5) for c in range(9)]
        z=[]
        for a,c in pts:
            q=P.p(*unproj(a,c),0)[:2]
            if not doboku.inside(Q,*q) or doboku.rim(Q,*q)<.16: return None
            z.append(max([-.012]+[h for F,h in supports if doboku.inside(F,a,c)])) # 同じ平らな敷地面、上に庭の土がある場合はその面
        if max(z)-min(z)>.002: return None
        return v,max(z)
    for i in range(0 if rear else 1,math.ceil((y1-y0)/.02)+1):
        for v in (y+.02*i,y-.02*i):
            q=check(v)
            if q is not None: return q
    return None
def niwa(P,x0,x1,y0,y1,w,d,n,r):
    """家の足もと。門から玄関までの踏み石、横と裏の物（物置、ガスのボンベ、水栓、物干し）、妻の換気口、表札"""
    e=d/2-getattr(P,"fumi",0); u=getattr(P,'gx',x0+1.0); k=r.random()
    if e-y1>1.5:                                                                          # 門から玄関まで
        if k<.5: P.box("歩道",u-.55,u+.55,y1+1.3,e-.02,-.04,.035)
        else: z=y1+1.62; m=r.choice(("側溝","段石")); [P.box(m,u-.27+.1*(i%2),u+.23+.1*(i%2),z+.62*i-.2,z+.62*i+.22,-.03,.04) for i in range(int((e-z-.1)/.62)+1)]
    L,Q=x0+w/2,w/2-x1; s=-1 if L>Q else 1; g=max(L,Q); sx=(x0 if s<0 else x1)                # あいている方の横
    gas_later=None
    if r.random()<.5 and min(L,Q)>.62:                                                   # ガスのボンベは、せまい方の横
        t=-s; b=x1 if t>0 else x0; y=y0+r.uniform(.6,1.4)
        if _gas_hits_ac(P,b,t,y) or _gas_hits_opening_equipment(P,b,t,y): gas_later=(b,t,y)
        else: _gas_group(P,b,t,y)
    if g>1.5 and not(w-(x1-x0)>3.4) and not getattr(P,"masu",0):                                                      # 物置（車の無い家だけ）
        a,b=sorted((sx+s*(g-.95),sx+s*(g-.2))); y=y0+.4; m=r.choice(("鉄板_灰","鉄板_緑","室外機")); P.box(m,a,b,y,y+1.5,.08,1.88); P.box("屋根_灰",a-.05,b+.05,y-.05,y+1.58,1.88,1.95,bottom=True); f=a if s>0 else b; [P.side("サッシ",y+.04+.72*i,y+.72+.72*i,.12,1.84,f-s*(.006+.004*i),-s) for i in range(2)]; [P.box("側溝",a+.02,b-.02,v,v+.15,0,.08) for v in(y+.05,y+1.3)]
    if r.random()<.55: t=x1-r.uniform(.3,.8); P.box("側溝",t-.05,t+.05,y1+.12,y1+.22,0,.86); bar(P,"車_銀",(t,y1+.22,.74),(t,y1+.33,.72),.014,5); P.box("側溝",t-.24,t+.24,y1+.14,y1+.60,0,.09)                                          # 外の水栓
    if y0+d/2>1.55 and not getattr(P,"masu",0):                                                                       # 裏の物干し
        a,b=x0+.6,min(x1-.4,x0+3.4); v=y0-.95; [bar(P,"車_銀",(q,v,0),(q,v,1.95),.02,6) for q in(a,b)]; [bar(P,"車_銀",(q,v-.3,1.8),(q,v+.3,1.8),.014,4) for q in(a,b)]; hang(P,a-.2,b+.2,v-.26,1.84,r) if r.random()<.6 else bar(P,"車_銀",(a-.2,v-.26,1.84),(b+.2,v-.26,1.84),.014,5)
    for y,o in((y1,1),(y0,-1)):                                                           # 床下の換気口
        x=x0+2.4
        while x<x1-.6:
            if o>0 and abs(x+.18-getattr(P,'gx',x0+1))<1.1: x+=1.82; continue
            P.front("鉄",x,x+.36,.17,.33,y+.034*o,o); [P.front("基礎",x+.09*i-.008,x+.09*i+.008,.17,.33,y+.038*o,o) for i in range(1,4)]; x+=1.82
    P.box(r.choice(("墓石","木","看板_白")),u0_:=getattr(P,'gx',x0+1)+getattr(P,'hh',.45)+.17,u0_+.24,y1,y1+.03,1.62,1.74)                 # 表札
    if gas_later:
        b,t,y=gas_later; q=_gas_place(P,b,t,y,y0,y1,w,d)
        if q:
            P._gas_move=(y,q,"side"); _gas_group(P,b,t,*q)
        else:
            # On a narrow side passage, try the adjacent rear wall instead of
            # extending the obstructed stretch. The same geometry is rigidly rotated 90° toward the rear.
            u=x0+.32 if t<0 else x1-.68; v=_gas_place(P,-y0,1,u,x0,x1,w,d,rear=True)
            P._gas_move=(y,v,("rear_left" if t<0 else "rear_right") if v else "unresolved")
            if v:
                Q=kit.Put(P.M,P.x,P.y,math.atan2(P.s,P.c)-t*math.pi/2,P.z); _gas_group(Q,-t*y0,t,v[0] if t>0 else -v[0]-.36,v[1])
            # どこにも置けない家は、都市ガスの家。ボンベは無い
def tsuma(P,m,x0,x1,y0,y1,z,h,r):
    """切妻の三角の壁。換気の格子と、梁の先"""
    q=r.choice(("サッシ","鼻_茶")); w=.26; c=z+h*.42; long=x1-x0>=y1-y0
    for o in(-1,1):
        if long: X=x1 if o>0 else x0; v=(y0+y1)/2; P.box(q,*sorted((X,X+.03*o)),v-w,v+w,c-.16,c+.16,bottom=True); [P.side("鉄",v-w+.03,v+w-.03,c-.13+.055*i,c-.10+.055*i,X+.033*o,o) for i in range(5)]
        else: Y=y1 if o>0 else y0; v=(x0+x1)/2; P.box(q,v-w,v+w,*sorted((Y,Y+.03*o)),c-.16,c+.16,bottom=True); [P.front("鉄",v-w+.03,v+w-.03,c-.13+.055*i,c-.10+.055*i,Y+.033*o,o) for i in range(5)]
