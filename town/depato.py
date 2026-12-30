"""駅前デパートの1階の中。昭和42年開店、平成20年ごろ閉店。持ち主が別々で話がまとまらず、陳列台も、止まったエスカレーターも、そのまま残った。
   入口は、下まで下りきらずに止まったシャッター。段階1 = 1階。後で: 地下の食品売り場、2階から上、屋上"""
import math,random
import omote
from michi import bar,drum
F,TOP=.12,3.46                                                               # 床と天井
def rec(P,m,x0,x1,y0,y1,z,up=1): q=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]; P.poly(m,q if up>0 else q[::-1])
def mado(f,lo,hi,m,z0,z1,s):
    """高窓のならぶ壁。f(材質, a, b, 下, 上, 壁の厚みの中の奥行)"""
    n=int((hi-lo)/4.2); w=(hi-lo)/n; f(m,lo,hi,z0,2.2,0); f(m,lo,hi,3.1,z1,0); u=lo
    for i in range(n):
        a,b=lo+w*i+.6,lo+w*(i+1)-.6; f(m,u,a,2.2,3.1,0); u=b
        if s<0: f("硝子",a,b,2.2,3.1,.1); [f("車_銀",q-.025,q+.025,2.2,3.1,.09) for q in(a+.03,(a+b)/2,b-.03)]
    f(m,u,hi,2.2,3.1,0)
def hako(P,W,D,L,n):
    """1階の外の壁。+y が表。入れるのは、まん中の口 k"""
    x0,x1,y0,y1=-W/2+.4,W/2-.4,-D/2+.4,D/2-.4; k=n//2; s=W/n; H=3.6; m="壁_灰"
    if L<3: P.side(m,y0,y1,0,H,x0,-1); P.side(m,y0,y1,0,H,x1,1); P.front(m,x0,x1,0,H,y0,-1)
    else:                                                                    # 横と裏の高窓。よごれた硝子から、奥へ少しだけ光が入る
        for c,lo,hi,f in((x0,y0,y1,lambda q,a,b,u,v,o:P.side(q,a,b,u,v,x0+o,-1)),(x1,y0,y1,lambda q,a,b,u,v,o:P.side(q,a,b,u,v,x1-o,1)),(y0,x0,x1,lambda q,a,b,u,v,o:P.front(q,a,b,u,v,y0+o,-1))): mado(f,lo,hi,m,0,H,-1)
    e=[-W/2+s*(i+.5) for i in range(n)]; u=x0
    for i,x in enumerate(e): P.box(m,u,x-1.6,y1-.2,y1,0,H,bottom=True); u=x+1.6; P.box(m,x-1.6,x+1.6,y1-.2,y1,3.1,H,bottom=True)
    P.box(m,u,x1,y1-.2,y1,0,H)
    for i,x in enumerate(e):
        if i!=k and L>=3 and i%3!=k%3:                                        # 飾り窓。外せずに残った硝子に、内から紙が貼ってある
            q=random.Random(f"飾り窓{i}"); P.box("壁_茶",x-1.6,x+1.6,y1-.1,y1,0,.42); P.front("硝子",x-1.6,x+1.6,.42,3.1,y1-.03,1); [P.box("車_銀",x+v-.03,x+v+.03,y1-.06,y1,.42,3.1) for v in(-1.57,0,1.57)]; P.box("車_銀",x-1.6,x+1.6,y1-.06,y1,2.35,2.4,bottom=True)
            for g in range(4):
                if q.random()<.62: v=x-1.5+.76*g; t=q.uniform(1.5,2.2); P.poly("看板_白" if q.random()<.7 else "内_クリーム",[(v,y1-.06,t),(v+.72,y1-.06,t-q.uniform(-.1,.1)),(v+.72,y1-.06,.45),(v,y1-.06,.45)]); P.poly("内_クリーム",[(v,y1-.065,.45),(v+.72,y1-.065,.45),(v+.72,y1-.065,t-.05),(v,y1-.065,t)])
            continue
        z=.05 if i!=k else 1.98                                               # 1枚だけ、途中で止まっている
        P.front("シャッター",x-1.6,x+1.6,z,3.1,y1+.02,1); P.front("シャッター",x-1.6,x+1.6,z,3.1,y1-.02,-1)
        if i==k: P.box("サッシ",x-1.6,x+1.6,y1-.04,y1+.04,z-.05,z,bottom=True)
    return x0,x1,y0,y1,e[k]
def dai(P,x,y,w,d,r,cover):
    """硝子の陳列台。空のまま。白い布をかけた物もある"""
    a,b,c,e=x-w/2,x+w/2,y-d/2,y+d/2
    if cover:
        z=F+1.0; P.poly("布_白",[(a-.03,c-.03,z),(b+.03,c-.03,z),(b+.03,e+.03,z),(a-.03,e+.03,z)]); C=[(a,c),(b,c),(b,e),(a,e)]; N=[(-1,-1),(1,-1),(1,1),(-1,1)]
        for i in range(4):                                                   # ひだのある、床まで届かない布
            p,q=C[i],C[(i+1)%4]; m=max(3,int(math.dist(p,q)/.22)); g=[]
            t=(q[0]-p[0],q[1]-p[1]); l=math.hypot(*t); o=(t[1]/l,-t[0]/l)
            for j in range(m+1): u=j/m; k=.03+.05*(j%2)*r.uniform(.6,1.3); X,Y=p[0]+t[0]*u,p[1]+t[1]*u; g.append(((X+o[0]*.03,Y+o[1]*.03,z),(X+o[0]*k,Y+o[1]*k,F+r.uniform(.05,.16))))
            for A,B in zip(g,g[1:]): P.poly("布_白",[A[1],B[1],B[0],A[0]])
        return
    P.box("内_クリーム",a,b,c,e,F,F+.42); P.box("車_銀",a-.01,b+.01,c-.01,e+.01,F+.42,F+.45)
    [P.box("車_銀",X-.012,X+.012,Y-.012,Y+.012,F+.45,F+.98) for X in(a+.012,b-.012) for Y in(c+.012,e-.012)]; P.front("硝子",a,b,F+.45,F+.98,e,1); P.front("硝子",a,b,F+.45,F+.98,c,-1); P.side("硝子",c,e,F+.45,F+.98,a,-1); P.side("硝子",c,e,F+.45,F+.98,b,1); rec(P,"硝子",a,b,c,e,F+.985)
    [P.box("車_銀",*q,F+.975,F+.995) for q in((a,b,c,c+.02),(a,b,e-.02,e),(a,a+.02,c,e),(b-.02,b,c,e))]; rec(P,"硝子",a+.02,b-.02,c+.03,e-.03,F+.72)
    if r.random()<.35: X=r.uniform(a+.2,b-.2); P.box("看板_白",X-.09,X+.09,y-.05,y-.04,F+.45,F+.57)      # 残った値札立て
def shima(P,x,y,w,d,r):
    """陳列台を四角に並べた島。中に店員の立つ所、まん中に背の高い棚"""
    c=r.random()<.45
    for s in(-1,1):
        m=max(1,int(w/1.5)); [dai(P,x-w/2+w*(i+.5)/m,y+s*(d/2-.25),w/m-.02,.5,r,c and r.random()<.85) for i in range(m) if r.random()<.93]
        if s<0 or r.random()<.5: dai(P,x+s*(w/2-.25),y,.5,d-1.06,r,c)
    if w>3.4 and d>2.6: P.box("布_白",x-.7,x+.7,y-.22,y+.22,F,F+1.75,"内_クリーム"); [P.box("車_銀",x-.7,x+.7,*sorted((y+s*.22,y+s*.4)),F+z,F+z+.02,bottom=True) for s in(-1,1) for z in(.5,.95,1.4)]
def esuka(P,x,y0,y1,up,r):
    if up<0:                                                                 # 表から奥へ上がる向き
        import kit; Q=kit.Put(P.M,*P.p(x,y0+y1,0)[:2],math.atan2(P.s,P.c)+math.pi,P.z); return esuka(Q,0,y0,y1,1,r)
    """止まったエスカレーター。上は、板でふさがれている"""
    n=int((y1-y0)/.4); t=(y1-y0)/n; h=.205
    for i in range(n):
        z=F+h*i; y=y0+t*i
        if z+h>TOP: break
        P.box("鉄_灰",x-.5,x+.5,y,y1,z,z+h); [P.front("鉄",x-.5+.1*j,x-.46+.1*j,z,z+h,y-.002,-1) for j in range(10)]; P.box("看板_黄",x-.5,x+.5,y,y+.035,z+h-.004,z+h+.003)
    zt=min(TOP,F+h*n); Y=y0+t*((zt-F)/h)
    for s in(-1,1):
        X=x+s*.62; P.poly("車_銀",[(X,y0-.7,F),(X,y0-.7,F+.55),(X,Y,zt),(X,y1,zt),(X,y1,F)][::s]); P.poly("車_銀",[(X-s*.12,y0-.7,F),(X-s*.12,y0-.7,F+.55),(X-s*.12,Y,zt),(X-s*.12,y1,zt),(X-s*.12,y1,F)][::-s])
        a=[(X-s*.06,y0-.7,F+.55),(X-s*.06,y0-.75,F+.98),(X-s*.06,y0-.1,F+1.02),(X-s*.06,Y-1.2,zt-.25)]; [bar(P,"タイヤ",u,v,.045,6) for u,v in zip(a,a[1:])]; P.poly("硝子",[a[0],(X-s*.06,Y-1.2,zt-.75),a[3],a[2],a[1]])
    P.box("看板_赤",x-.56,x+.56,y0-.98,y0-.95,F+.55,F+.62); [bar(P,"看板_赤",(x+s*.56,y0-.965,F),(x+s*.56,y0-.965,F+.95),.02,5) for s in(-1,1)]; bar(P,"看板_黄",(x-.56,y0-.965,F+.9),(x+.56,y0-.965,F+.9),.018,5)
def erebe(P,x,y,r):
    """箱の乗り物の扉。上に、半円の階の針"""
    P.box("壁_茶",x-.85,x+.85,y,y+.06,F,F+2.55); P.front("車_銀",x-.55,x-.005,F,F+2.1,y+.065,1); P.front("車_銀",x+.005,x+.55,F,F+2.1,y+.065,1); P.box("看板_黄",x+.66,x+.76,y+.06,y+.08,F+1.05,F+1.3)
    A=[(x+.42*math.cos(math.pi*i/14),y+.07,F+2.16+.42*math.sin(math.pi*i/14)*.75) for i in range(15)]; P.poly("内_クリーム",A[::-1]); t=r.uniform(.4,2.7); bar(P,"鉄",(x,y+.08,F+2.17),(x+.33*math.cos(t),y+.08,F+2.17+.25*math.sin(t)),.012,4)
def torso(P,x,y,a,r):
    """服の無い、腰から上の人形。台は一本足"""
    drum(P,"車_銀",x,y,.16,.15,F,F+.02,14); drum(P,"車_銀",x,y,.012,.012,F+.02,F+.95,6)
    z=F+.92
    for p,q,h in((.13,.155,.10),(.155,.115,.14),(.115,.15,.16),(.15,.165,.10),(.165,.06,.10),(.055,.05,.07)): drum(P,"内_クリーム",x,y,p,q,z,z+h,14); z+=h
def naka(P,W,D,L,n):
    x0,x1,y0,y1,xk=hako(P,W,D,L,n)
    if L<3: return
    r=random.Random("デパートの1階"); a,b,c,d=x0+.02,x1-.02,y0+.02,y1-.2; m="内_クリーム"
    P.poly("側溝",[(xk-1.6,y1+.38,.02),(xk-1.6,d,F),(xk+1.6,d,F),(xk+1.6,y1+.38,.02)][::-1])
    # 床は1mほどの大きな市松、通路は茶色
    N,M=int((b-a)/1.8),int((d-c)/1.8); u,v=(b-a)/N,(d-c)/M
    for i in range(N):
        for j in range(M): rec(P,"内_ベージュ" if (i+j)%2 else "内_白",a+u*i,a+u*(i+1),c+v*j,c+v*(j+1),F)
    rec(P,m,a,b,c,d,TOP,-1); [mado(f,lo,hi,m,F,TOP,1) for lo,hi,f in((y0,y1,lambda q,a_,b_,u,v,o:P.side(q,a_,b_,u,v,a+.12,1)),(y0,y1,lambda q,a_,b_,u,v,o:P.side(q,a_,b_,u,v,b-.12,-1)),(x0,x1,lambda q,a_,b_,u,v,o:P.front(q,a_,b_,u,v,c,1)))]
    s=W/n; e=[-W/2+s*(i+.5) for i in range(n)]; w=a
    for x in(*e,None): P.front(m,w,(x-1.6) if x is not None else b,F,TOP,d-.005,-1); w=(x or 0)+1.6
    [P.front(m,x-1.6,x+1.6,3.1,TOP,d-.005,-1) for x in e]
    # 柱。胸から上に鏡、足もとに石
    X=[a+(b-a)*(i+.5)/5 for i in range(5)]; Y=[c+(d-c)*(j+.5)/4 for j in range(4)]
    for x in X:
        for y in Y: P.box(m,x-.42,x+.42,y-.42,y+.42,F,TOP); P.box("壁_茶",x-.44,x+.44,y-.44,y+.44,F,F+.3); P.box("鏡",x-.432,x+.432,y-.432,y+.432,F+1.0,F+2.1); [P.box("看板_黄",x-.436,x+.436,y-.436,y+.436,z,z+.02) for z in(F+.98,F+2.1)]
    # 天井の、消えた蛍光灯の列と、非常口の緑の灯だけ
    for i in range(6):
        for j in range(5): x,y=a+(b-a)*(i+.5)/6,c+(d-c)*(j+.5)/5; P.box("すりガラス",x-.65,x+.65,y-.16,y+.16,TOP-.07,TOP,bottom=True)
    for x,y,o in((xk,d-.02,-1),(b-1.2,c+.02,1)): P.box("看板灯_緑",x-.36,x+.36,*sorted((y,y+o*.09)),2.55 if o>0 else 3.14,2.77 if o>0 else 3.34,bottom=True)
    # まん中にエスカレーター2本、奥に箱の扉3つ
    ym=(c+d)/2; esuka(P,X[2]-3.0,ym-5.2,ym+3.2,-1,r); esuka(P,X[2]-1.6,ym-5.2,ym+3.2,1,r)
    ya=c+.03; [erebe(P,X[1]+2.1*i,ya,r) for i in range(3)]; P.box("看板_白",X[1]-.8,X[1]+5.0,ya,ya+.05,2.85,3.25); omote.text(P,"鉄","レストラン",X[1]+3.2,3.19,.27,ya+.055)
    P.box("看板_青",b-7.6,b-5.2,c,c+.05,2.55,2.95); omote.text(P,"看板_白","トイレ",b-5.75,2.9,.28,c+.055); P.box("壁_茶",b-7.3,b-6.4,c,c+.05,F,F+2.1)
    # 売り場の島
    for i in range(4):
        for j in range(3):
            x,y=(X[i]+X[i+1])/2,(Y[j]+Y[j+1])/2
            if i in(1,2) and j in(0,1,2) and abs(x-X[2]+2.3)<4.8 and y<ym+4 and y>ym-7: continue
            if abs(x-xk)<1.6 and y>ym+3: continue
            shima(P,x+r.uniform(-.2,.2),y,r.uniform(4.2,5.4),r.uniform(2.8,3.8),r)
    for x,y in((X[2]-.9,d-3.2),(X[2]+1.4,d-4.0),(b-2.2,d-2.0),(a+2.0,c+3.0)): torso(P,x,y,0,r)
    # 床に残った物: 段ボール、ちらし、倒れた値札、ほこりをかぶった植木の鉢
    for _ in range(9): x,y=r.uniform(a+1,b-1),r.uniform(c+1,d-1); q=r.uniform(.3,.5); P.box("段ボール",x-q/2,x+q/2,y-q*.4,y+q*.4,F,F+r.uniform(.2,.4))
    for _ in range(40):
        x,y,t=xk+r.gauss(0,4),d-abs(r.gauss(0,5))-.3,r.uniform(0,6.28); g,h=.105,.148; k,o=math.cos(t),math.sin(t)
        if a<x-.2 and x+.2<b and y-.2>c: P.poly(r.choice(("看板_白","看板_白","布_桃","布_黄")),[(x+k*u-o*v,y+o*u+k*v,F+.004) for u,v in((-g,-h),(g,-h),(g,h),(-g,h))])
