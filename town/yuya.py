"""梨野湯。中まで歩ける銭湯。昭和27年の建物で、寸法は dotsくんの形（12.6×18.5m、煙突6m下がり）に合わせる
   街では、dotsくんの Town_sento.blend が無いときに使う。散歩アプリには shell が渡す（中の物も全部入り。扉は入口の引き違い2枚だけで、ほかはのれんか開けたまま）
   原点は建物の真ん中、+y が道の側、x+ が男湯、x- が女湯。床: 玄関の間 .128、脱衣場と洗い場 .195"""
import math,random
import kit,ie,omote,share
from michi import bar,drum
F0,F1=.128,.195; X,Y0,YB,YH,Y1=6.1,-8.9,.6,5.4,7.9; H=4.5                    # 外の壁、浴場と脱衣場の境、脱衣場と玄関の間の境、表。壁の高さ
CX=3.76                                                                   # 脱衣場の入口の真ん中
def wall(P,ax,at,a,b,z0,z1,holes,A,B,t=.06,waku="木"):
    """穴のある仕切り。ax="y" は y=at の壁、"x" は x=at の壁。A は +側、B は −側の材質"""
    U=sorted({a,b,*(v for h in holes for v in h[:2] if a<v<b)}); V=sorted({z0,z1,*(v for h in holes for v in h[2:4] if z0<v<z1)}); g=(lambda u,k,z:(u,at+k,z)) if ax=="y" else (lambda u,k,z:(at+k,u,z)); on=lambda u,z:any(h[0]<u<h[1] and h[2]<z<h[3] for h in holes)
    for u,v in zip(U,U[1:]):
        for s,e in zip(V,V[1:]):
            if on((u+v)/2,(s+e)/2): continue
            q=[g(u,t,s),g(v,t,s),g(v,t,e),g(u,t,e)]; w=[g(u,-t,s),g(v,-t,s),g(v,-t,e),g(u,-t,e)]; P.poly(A,q[::-1] if ax=="y" else q); P.poly(B,w if ax=="y" else w[::-1])
    for u,v,s,e in(h[:4] for h in holes):
        for p,q in(((u,s-.004),(v,s-.004)),((v,s),(v,e)),((v,e),(u,e)),((u,e),(u,s))): f=[g(p[0],-t,p[1]),g(q[0],-t,q[1]),g(q[0],t,q[1]),g(p[0],t,p[1])]; P.poly(waku,f if ax=="y" else f[::-1])      # 穴の内がわを向く面だけ（裏表を重ねると黒くなる）
def sash(P,ax,at,a,b,z0,z1,m="すりガラス",n=2,fr="木"):
    """はめ殺しか、閉じた窓"""
    B=lambda u,v,s,e,k=.03: P.box(fr,*((u,v,at-k,at+k) if ax=="y" else (at-k,at+k,u,v)),s,e,bottom=True); U=[a+.025+(b-a-.05)*i/n for i in range(n+1)]; [B(u-.025,u+.025,z0,z1) for u in U]; [B(u+.025,v-.025,s,s+.05) for u,v in zip(U,U[1:]) for s in(z0,z1-.05)]
    for g in((1,) if m=="硝子" else (1,-1)): (P.front if ax=="y" else P.side)(m,a,b,z0,z1,at+.004*g,g)
def cloth(P,x0,x1,y,z,h,m,ch,ink,r,n=3,ax="y"):
    """のれん。ax="y" は表向き"""
    p=(lambda u,k,zz:(u,y+k,zz)); bar(P,"木",p(x0-.1,0,z+.02),p(x1+.1,0,z+.02),.015,5)
    for i in range(n):
        u,v=x0+(x1-x0)*i/n+.01,x0+(x1-x0)*(i+1)/n-.01; g=r.uniform(-.02,.03); q=[p(u,0,z),p(v,0,z),p(v,g,z-h),p(u,g,z-h)]; P.poly(m,q); P.poly(m,q[::-1])
    if ch: omote.text(P,ink,ch,(x0+x1)/2+h*.31,z-h*.12,h*.72,y+.034,bold=.14)
def oke(P,x,y,z,m="看板_黄"): share.put(P,"おけ"+m,lambda Q:(drum(Q,m,0,0,.095,.115,0,.11,12,False),drum(Q,m,0,0,.105,.088,.11,.012,12,False),Q.poly(m,[(.09*math.cos(.5236*i),.09*math.sin(.5236*i),.012) for i in range(12)])),x,y,z)
def isu(P,x,y,m="布_青"): share.put(P,"風呂いす"+m,lambda Q:(Q.box(m,-.15,.15,-.11,.11,.24,.28,bottom=True),[Q.box(m,-.15,.15,s-.015,s+.015,0,.24) for s in(-.095,.095)]),x,y,F1)
def lockers(P,m,x,y0,y1,s,r,rows=5):
    """木の扉の並んだ脱衣棚。x の壁から s の向きへ .42 出る。番号札とかぎ"""
    a,b=sorted((x,x+s*.42)); P.box(m,a,b,y0,y1,F1,F1+.08); P.box(m,a,b,y0,y1,F1+.08+rows*.34,F1+.12+rows*.34,bottom=True); P.box(m,a,b,y0,y0+.02,F1+.08,F1+.08+rows*.34); P.box(m,a,b,y1-.02,y1,F1+.08,F1+.08+rows*.34); n=round((y1-y0)/.36); f=x+s*.42; e=x+s*.02
    P.side("鼻_茶",y0,y1,F1+.08,F1+.08+rows*.34,f-s*.02,s)
    for i in range(n):
        for j in range(rows):
            u=y0+(y1-y0)*i/n; v=u+(y1-y0)/n; z=F1+.08+.34*j; op=r.random()<.1; k=f-s*.02
            if op: P.side("鉄",u+.02,v-.02,z+.02,z+.32,k+s*.001,s); c=[(k,v-.02,z+.02),(k+s*.24,v+.16,z+.02),(k+s*.24,v+.16,z+.32),(k,v-.02,z+.32)]; P.poly(m,c); P.poly(m,c[::-1])
            else: P.box(m,*sorted((k,f+s*.004)),u+.012,v-.012,z+.012,z+.328,bottom=True)
            if not op: P.side("看板_白",u+.05,u+.12,z+.25,z+.295,f+s*.006,s); P.side("車_銀" if r.random()<.6 else "看板_赤",v-.065,v-.04,z+.12,z+.18,f+s*.007,s)
def kabe_e(P,y,x0,x1,z0,z1,s):
    """浴場の奥の絵。男湯は谷川と山、女湯は梨畑と山。タイルの上のペンキ絵"""
    w=x1-x0; r=random.Random(3+s); q=lambda m,L,k: P.poly(m,[(x0+w*u,y+k,z0+(z1-z0)*v) for u,v in L][::-1]); sky=("空_上","空_中","空_下")
    [q(m,[(0,1-.2*(i+1)),(1,1-.2*(i+1)),(1,1-.2*i),(0,1-.2*i)],.002) for i,m in enumerate(sky)]; q("空_下",[(0,.2),(1,.2),(1,.42),(0,.42)],.002)
    for c,a,b,h in((.24,.94,.10,.55),(.78,.88,.12,.5)): [q("布_白",[(c+u*a*.17,.88-v*.05+k) for u,v in((-.5,.5),(-.2,1),(.2,1),(.5,.5),(.2,0),(-.2,0))],.004) for k in(0,-.03)]
    t=.42 if s>0 else .60; q("山_遠",[(0,.36),(1,.36),(1,.47),(.8,.52),(t+.22,.60),(t+.05,.86),(t-.03,.88),(t-.08,.84),(t-.28,.56),(.08,.47),(0,.50)],.006); q("布_白",[(t-.125,.76),(t-.075,.72),(t-.03,.765),(t+.015,.715),(t+.06,.775),(t+.085,.77),(t+.05,.862),(t-.03,.882),(t-.08,.842)],.008)
    q("山_近",[(0,.30),(1,.30),(1,.40),(.86,.47),(.70,.41),(.52,.43),(.36,.38),(.18,.46),(0,.41)],.010)
    if s>0:                                                                # 谷川と松
        q("空_下",[(.30,0),(.86,0),(.66,.20),(.60,.31),(.50,.31),(.52,.18)],.012); q("壁画_緑",[(0,0),(.32,0),(.51,.18),(.50,.31),(0,.33)],.012); q("壁画_緑",[(1,0),(.84,0),(.65,.20),(.61,.31),(1,.33)],.012); [q("布_白",[(a,b),(a+.07,b),(a+.06,b+.008),(a+.01,b+.008)],.014) for a,b in((.46,.04),(.58,.09),(.52,.15),(.55,.22),(.66,.05))]
        for c in(.08,.19,.93): q("鼻_茶",[(c-.008,.05),(c+.008,.05),(c+.014,.55),(c+.004,.55)],.014); [q("葉_暗",[(c+d-.075,h),(c+d+.075,h),(c+d+.045,h+.055),(c+d-.045,h+.055)],.016+.001*i) for i,(d,h) in enumerate(((.02,.52),(-.03,.43),(.05,.36)))]
    else:                                                                  # 梨畑
        q("壁画_緑",[(0,0),(1,0),(1,.31),(0,.31)],.012); [q("壁画_明",[(0,.05+.075*i),(1,.05+.075*i),(1,.068+.075*i),(0,.068+.075*i)],.013) for i in range(4)]
        for j in range(3):
            for i in range(9-j): c=.05+.115*i+.05*j; h=.25-.09*j; k=.6+.25*j; q("鼻_茶",[(c-.004*k,h-.06*k),(c+.004*k,h-.06*k),(c+.004*k,h),(c-.004*k,h)],.014+j*.004); q("葉",[(c+.045*k*math.cos(.7854*a),h+.05*k+.055*k*math.sin(.7854*a)) for a in range(8)],.015+j*.004); [q("看板_黄",[(c+d*k+.007*k*math.cos(1.571*a),h+e*k+.012*k*math.sin(1.571*a)) for a in range(4)],.016+j*.004) for d,e in((-.022,.03),(.018,.06),(.004,.02))]
def kaburi(P,s,r):
    """片側の脱衣場と浴場。s=1 男湯、-1 女湯"""
    a,b=sorted((s*.06,s*(X-.06))); w="板_脱衣"; mn=lambda u,v: sorted((s*u,s*v)); T="浴室タイル"
    P.poly(w,[(a,YB,F1),(b,YB,F1),(b,YH,F1),(a,YH,F1)]); [P.box("鼻_茶",a,b,YB+.6*i-.004,YB+.6*i+.004,F1,F1+.001) for i in range(1,8)]
    # 脱衣場: 棚、長いす、かご、鏡と流し、体重計、扇風機、牛乳の箱
    lockers(P,"木",s*(X-.06),YB+.35,YH-.45,-s,r); lockers(P,"木",s*.06,2.4,YH-.35,s,r,4)
    x0,x1=mn(2.35,3.15); P.box("木",x0,x1,1.7,3.7,F1+.34,F1+.40,bottom=True); [P.box("木",u-.03,u+.03,v-.03,v+.03,F1,F1+.34) for u in(x0+.08,x1-.08) for v in(1.8,3.6)]
    for i in range(3): share.put(P,"脱衣かご",kago,s*(2.75+r.uniform(-.1,.1)),2.05+.62*i,F1+.40,r.uniform(-.2,.2)) if r.random()<.75 else 0
    for i in range(4): share.put(P,"脱衣かご",kago,s*1.0,4.55,F1+.01+.055*i,.1*i)
    P.box("浴室タイル",*mn(.06,.56),.75,2.25,F1+.55,F1+.80,bottom=True); P.side("鏡",.8,2.2,F1+1.0,F1+1.75,s*.085,s); [bar(P,"車_銀",(s*.1,v,F1+.92),(s*.26,v,F1+.92),.014,5) for v in(1.1,1.9)]; P.box("車_銀",*mn(.10,.52),.8,2.2,F1+.801,F1+.802)
    share.put(P,"体重計",hakari,s*4.95,YB+.62,F1,0); share.put(P,"扇風機",senpuki,s*1.5,YH-.45,F1,math.pi*.2*s)
    # 境の戸（硝子の引き違い。半分は開けたまま）
    u,v=mn(2.2,3.05); sash(P,"y",YB+.03,u,v,F1+.02,F1+2.05,"すりガラス",1,"サッシ"); sash(P,"y",YB-.03,*mn(2.26,3.11),F1+.02,F1+2.05,"すりガラス",1,"サッシ")
    # 浴場: 床、腰の高さまでのタイル、湯船2つ、洗い場
    P.poly("浴室床",[(a,Y0+.06,F1),(b,Y0+.06,F1),(b,YB,F1),(a,YB,F1)]); yb=Y0+.06; ye=yb+2.35; m=a+(b-a)*(.36 if s>0 else .64); bx=[(a,m),(m,b)]
    for i,(p,q) in enumerate(bx):                                                    # 湯船。ふちは .52、湯は .44
        P.box("浴室床",p,q,ye-.18,ye,F1,F1+.52); (P.box("浴室床",q-.09 if i==0 else p,q if i==0 else p+.09,yb,ye-.18,F1,F1+.52)); P.box("看板_青",p,q,ye,ye+.004,F1+.30,F1+.34,bottom=True)
    P.poly("湯",[(a,yb,F1+.44),(b,yb,F1+.44),(b,ye-.18,F1+.44),(a,ye-.18,F1+.44)]); [P.box("浴室床",*mn(u_-.35,u_+.35),ye,ye+.3,F1,F1+.24) for u_ in(1.6,4.4)]; bar(P,"車_銀",(m,ye-.05,F1+.52),(m,ye-.05,F1+1.25),.02,6); bar(P,"車_銀",(m,ye-.05,F1+1.25),(m,yb+.5,F1+1.1),.02,6)
    P.box("側溝",m-.16,m+.16,yb,yb+.22,F1+.52,F1+.95); bar(P,"車_銀",(m,yb+.22,F1+.85),(m,yb+.38,F1+.78),.03,6)                                        # 湯の口
    kabe_e(P,yb,a,b,1.75,H-.35,s); P.front(T,a,b,F1,1.75,yb+.001); P.box("看板_青",a,b,yb,yb+.02,1.72,1.78,bottom=True)
    def arai(x,g,n,y0):                                                      # 壁に向かった洗い場: 台、鏡、湯と水の栓、おけ、いす
        P.box(T,*sorted((x,x+g*.22)),y0,y0+n*.78,F1,F1+.42)
        for i in range(n):
            y=y0+.78*(i+.5); P.side("鏡",y-.2,y+.2,F1+.72,F1+1.27,x+g*.012,g); [(bar(P,"車_銀",(x,y+e,F1+.55),(x+g*.13,y+e,F1+.55),.014,5),P.box(c,*sorted((x+g*.05,x+g*.09)),y+e-.025,y+e+.025,F1+.565,F1+.60,bottom=True)) for e,c in((-.09,"看板_赤"),(.09,"看板_青"))]; bar(P,"車_銀",(x,y,F1+1.62),(x+g*.2,y,F1+1.60),.012,5); drum(P,"車_銀",x+g*.2,y,.045,.02,F1+1.53,F1+1.60,8)
            if r.random()<.8: isu(P,x+g*r.uniform(.5,.62),y+r.uniform(-.08,.08),("布_青" if s>0 else "布_桃"))
            if r.random()<.75: oke(P,x+g*.11,y+r.uniform(-.05,.05),F1+.42)
    arai(s*(X-.06),-s,5,-5.6); arai(s*.06,s,5,-5.6)
    c=s*3.05; P.box(T,c-.06,c+.06,-4.9,-1.5,F1,F1+1.3); P.box("浴室床",c-.09,c+.09,-4.93,-1.47,F1+1.3,F1+1.34,bottom=True); arai(c-.06,-1,4,-4.8); arai(c+.06,1,4,-4.8)
    y=YB-.35; x=s*1.0; [oke(P,x+.26*i+.13*(j%2),y,F1+.115*j) for j in range(4) for i in range(3-j//2)]; [isu(P,s*5.3,YB-.3-.3*i,"布_青" if s>0 else "布_桃") for i in range(2)]                    # 積んだおけ
    drum(P,"浴室タイル",s*5.35,-1.35,.03,.03,F1,F1,3,False); [P.box("鉄_灰",s*4.6-.02+.05*i,s*4.6+.01+.05*i,-3.2,-3.0,F1+.001,F1+.004) for i in range(4)]
def kago(P):
    """とうのかご"""
    [drum(P,m,0,0,p,q,z,t,14,False) for m,p,q,z,t in(("素焼き",.21,.25,0,.17),("木",.25,.262,.15,.18),("素焼き",.24,.20,.17,.012))]; P.poly("素焼き",[(.2*math.cos(.4488*i),.2*math.sin(.4488*i),.012) for i in range(14)])
def hakari(P):
    """目もりの丸い体重計"""
    P.box("壁_灰",-.22,.22,-.28,.2,0,.07); P.box("鉄",-.19,.19,-.1,.18,.07,.08); P.box("車_銀",-.04,.04,-.26,-.18,.07,1.15); n=20; f=lambda k,y:[(k*math.cos(math.tau*i/n),y,1.33+k*math.sin(math.tau*i/n)) for i in range(n)]; A,B=f(.19,-.28),f(.19,-.15); [P.poly("壁_灰",[A[i],A[(i+1)%n],B[(i+1)%n],B[i]][::-1]) for i in range(n)]; P.poly("看板_白",f(.17,-.145)[::-1]); P.poly("壁_灰",A); P.poly("壁_灰",B[::-1])
    for i in range(24): a=math.tau*i/24; k=.015 if i%6 else .035; P.poly("鉄",[(p*math.cos(a)+q*math.sin(a),-.143,1.33+p*math.sin(a)-q*math.cos(a)) for p,q in((.155-k,-.002),(.155-k,.002),(.155,.002),(.155,-.002))][::-1]); 
    P.poly("看板_赤",[(-.006,-.14,1.30),(.006,-.14,1.30),(.003,-.14,1.47),(-.003,-.14,1.47)][::-1])
def senpuki(P):
    drum(P,"壁_薄緑",0,0,.19,.17,0,.06,16); bar(P,"車_銀",(0,0,.06),(0,0,1.05),.018,6); P.box("壁_薄緑",-.06,.06,-.12,.05,.98,1.12,bottom=True); n=20
    for k in(.21,.14,.07): [bar(P,"車_銀",(k*math.cos(math.tau*i/n),.12,1.05+k*math.sin(math.tau*i/n)),(k*math.cos(math.tau*(i+1)/n),.12,1.05+k*math.sin(math.tau*(i+1)/n)),.004,3) for i in range(n)]
    [bar(P,"車_銀",(.03*math.cos(a),.13,1.05+.03*math.sin(a)),(.21*math.cos(a),.05,1.05+.21*math.sin(a)),.002,3) for a in[math.tau*i/20 for i in range(20)]]; [P.poly("布_青",[(p*math.cos(a+q),.07,1.05+p*math.sin(a+q)) for p,q in((.03,0),(.17,-.25),(.19,.15),(.12,.45))][::g]) for a in(0,2.094,4.189) for g in(1,-1)]
def genkan(P,r):
    """玄関の間: 下駄箱、番台、牛乳の箱、長いす、時計、傘立て"""
    X_=X-.06; P.poly("タイル_灰",[(-X_,YH,F0),(X_,YH,F0),(X_,Y1-.06,F0),(-X_,Y1-.06,F0)]); P.box("布_紺",-.9,.9,Y1-1.25,Y1-.45,F0,F0+.012)
    for s in(1,-1):                                                         # 木札の下駄箱。表の壁ぎわ
        a,b=sorted((s*1.35,s*(X_-.9))); y=Y1-.06; n=12; P.box("木",a,b,y-.36,y,F0,F0+1.72); P.front("鼻_茶",a+.02,b-.02,F0+.05,F0+1.68,y-.362,-1)
        for i in range(n):
            for j in range(6): u=a+.03+(b-a-.06)*i/n; v=u+(b-a-.06)/n; z=F0+.06+.27*j; P.box("木",u+.008,v-.008,y-.378,y-.363,z+.006,z+.262,bottom=True); P.box("看板_白" if r.random()<.7 else "戸袋",(u+v)/2-.028,(u+v)/2+.028,y-.386,y-.378,z+.13,z+.21,bottom=True)
    # 番台。男女の入口の間
    y=YH+.06; P.box("木",-1.15,1.15,y+.75,y+.83,F0,F0+1.02); P.box("木",-1.15,-1.07,y,y+.75,F0,F0+1.02); P.box("木",1.07,1.15,y,y+.75,F0,F0+1.02); P.box("木",-1.22,1.22,y+.55,y+.92,F0+1.02,F0+1.07,bottom=True); [P.box("鼻_茶",u,u+.03,y+.83,y+.845,F0+.08,F0+.94) for u in[-1.05+.262*i for i in range(9)]]
    P.box("木",-.25,.25,y+.05,y+.35,F0+.42,F0+.46,bottom=True); P.box("布_紺",-.2,.2,y+.08,y+.32,F0+.46,F0+.52); P.box("車_銀",-.9,-.55,y+.6,y+.86,F0+1.07,F0+1.21); P.box("看板_赤",-.86,-.6,y+.862,y+.866,F0+1.10,F0+1.18); P.box("看板_白",.5,.75,y+.62,y+.80,F0+1.07,F0+1.075); [P.box(m,.82,1.05,y+.62,y+.80,F0+1.07+.03*i,F0+1.10+.03*i) for i,m in enumerate(("布_白","布_桃","布_白","布_青"))]
    P.box("看板_白",-1.3,1.3,y,y+.03,2.18,2.52,bottom=True); omote.text(P,"看板_青","ナシノユ",.66,2.49,.27,y+.034); n=20; f=lambda k:[(k*math.cos(math.tau*i/n),y+(.03 if k<.2 else .02),1.86+k*math.sin(math.tau*i/n)) for i in range(n)][::-1]; P.poly("鼻_茶",f(.22)); P.poly("看板_白",f(.19)); [P.poly("鉄",[(k*l*math.cos(a)+q*math.sin(a),y+.034,1.86+k*l*math.sin(a)-q*math.cos(a)) for k,q in((0,-.008),(0,.008),(1,.004),(1,-.004))][::g]) for l,a in((.10,2.2),(.16,.6)) for g in(1,-1)]
    x=X_-.55; share.put(P,"牛乳の箱",gyunyu,x,YH+.4,F0,0); a=-X_+.2; P.box("木",a,a+.42,YH+.5,YH+2.0,F0+.36,F0+.42,bottom=True); [P.box("木",a+.05,a+.37,v,v+.06,F0,F0+.36) for v in(YH+.6,YH+1.84)]; P.box("布_紺",a+.03,a+.39,YH+.55,YH+1.2,F0+.42,F0+.46)
    drum(P,"鉄_灰",X_-.35,Y1-.55,.17,.17,F0,F0+.5,14,False); [bar(P,c,(X_-.35+d,Y1-.55+e,F0+.02),(X_-.35+d*2.2,Y1-.55+e*2.2,F0+.86),.016,5) for c,d,e in(("布_紺",.05,.04),("鉄",-.06,.03),("看板_赤",.01,-.06))]
    for s,m,c in((1,"布_紺","男"),(-1,"看板_赤","女")): cloth(P,s*CX-.48,s*CX+.48,YH+.10,2.03,.62,m,c,"布_白",r)
    for i in range(5): P.box(r.choice(("看板_白","布_桃","布_黄","布_青")),2.0+.42*i-(.0),2.34+.42*i,YH+.06,YH+.066,1.25,1.72) if not abs(2.17+.42*i-CX)<.75 else 0       # 貼り紙
def gyunyu(P):
    """ガラス扉の冷蔵の箱。びんの牛乳"""
    P.box("壁_白",-.42,.42,-.3,.24,0,.32); P.box("壁_白",-.42,.42,-.3,-.26,.32,1.72); [P.box("壁_白",u-.02,u+.02,-.3,.24,.32,1.72) for u in(-.4,.4)]; P.box("看板_青",-.42,.42,-.3,.26,1.72,1.95,bottom=True); omote.text(P,"看板_白","ミルク",.24,1.92,.16,.264)
    for z in(.32,.68,1.04,1.38):
        P.box("車_銀",-.38,.38,-.26,.2,z-.01,z,bottom=True); [(drum(P,m,u,v,.028,.028,z,z+.12,8,False),drum(P,m,u,v,.028,.016,z+.12,z+.155,8),drum(P,c,u,v,.018,.018,z+.155,z+.165,8)) for i in range(9) for v in(.13,.03) for u,m,c in((-.32+.08*i,*(("布_白","看板_青"),("壁_茶","看板_赤"),("布_黄","看板_緑"))[(i//3+round(z*3))%3]),)]
    P.front("硝子",-.38,.38,.32,1.72,.235); P.box("車_銀",.30,.33,.24,.27,.9,1.2)
def outer(P,L,r,inn=True):
    """外の壁、屋根、入口。壁はうらおもて別の材質"""
    O="壁_クリーム"; I="浴室タイル"; J="戸袋"; za=F1; P.box("基礎",-X-.03,X+.03,Y0-.03,Y1+.03,-.25,.10)
    hall=[(-1.0,1.0,F0,2.3)]+[(s*2.6-.8,s*2.6+.8,1.95,2.55) if s>0 else (-3.4,-1.8,1.95,2.55) for s in(1,-1)]; wf=[(4.1,5.7,1.95,2.55),(-5.7,-4.1,1.95,2.55)]; hall+=wf
    wall(P,"y",Y1,-X,X,0,H,hall,O,J); wb=[(s*3.05-1.9,s*3.05+1.9,3.25,3.25) for s in()]; wall(P,"y",Y0,-X,X,0,H,[],I,O)
    side=[(-7.6+1.9*i,-6.3+1.9*i,2.45,3.65) for i in range(4)]+[(1.2,2.6,2.25,3.05),(3.3,4.7,2.25,3.05)]
    for s in(1,-1):
        wall(P,"x",s*X,Y0,YB,0,H,side[:4],*((O,I) if s>0 else (I,O))); wall(P,"x",s*X,YB,Y1,0,H,side[4:],*((O,J) if s>0 else (J,O)))
        for h in side: sash(P,"x",s*X,*h,"すりガラス",2,"木" if h[0]>YB else "サッシ")
    for h in hall[1:]: sash(P,"y",Y1,*h,"すりガラス",3,"木")
    # 外の腰板と、角の柱、胴の帯
    for m,z,t,k in(("板壁",.10,1.35,.075),("鼻_茶",1.35,1.42,.10),("鼻_茶",3.86,3.98,.085)):
        for u in(-1,1): P.box(m,*sorted((u*(X+.06),u*(X+k))),Y0-k,Y1+k,z,t,bottom=True)
        P.box(m,-X-.06,X+.06,Y0-k,Y0-.06,z,t,bottom=True); [P.box(m,a,b,Y1+.06,Y1+k,z,t,bottom=True) for a,b in((-X-.06,-1.12),(1.12,X+.06))] if z<3 else P.box(m,-X-.06,X+.06,Y1+.06,Y1+k,z,t,bottom=True)
    [P.box("鼻_茶",u-.09,u+.09,v-.09,v+.09,0,H) for u in(-X-.02,X+.02) for v in(Y0-.02,Y1+.02)]; ri=random.Random(8)
    kit.gable(P,"屋根_黒",O,-X,X,Y0,Y1,H,3.1,.75); ie.roof(P,"切妻","屋根_黒",-X,X,Y0,Y1,H,3.1,random.Random(5),.75) if L>2 else 0
    y=-4.2; P.box("鼻_茶",-1.1,1.1,y-2.2,y+2.2,H+2.55,H+3.55); [P.box("屋根_灰",s*1.105-.004,s*1.105+.004,y-2.0+.44*i,y-1.7+.44*i,H+2.75,H+3.4) for s in(1,-1) for i in range(10)]; kit.gable(P,"屋根_黒","鼻_茶",-1.1,1.1,y-2.2,y+2.2,H+3.55,.55,.35)         # 湯気抜き
    # 入口の屋根（むくりの切妻）、柱、段、看板
    P.box("側溝",-1.6,1.6,Y1+.02,Y1+1.55,-.05,.062); [P.box("木",u-.075,u+.075,Y1+1.2,Y1+1.35,.06,2.62) for u in(-1.42,1.42)]; P.box("木",-1.62,1.62,Y1+1.18,Y1+1.37,2.62,2.80,bottom=True); [P.box("木",u-.06,u+.06,Y1+.06,Y1+1.37,2.62,2.76,bottom=True) for u in(-1.42,1.42)]
    kit.gable(P,"屋根_黒","壁_白",-1.6,1.6,Y1-.1,Y1+1.4,2.80,.95,.35); ie.roof(P,"切妻","屋根_黒",-1.6,1.6,Y1-.1,Y1+1.4,2.80,.95,random.Random(6),.35) if L>2 else 0
    P.box("看板_青",-.62,.62,Y1+1.38,Y1+1.42,2.86,3.36,bottom=True); omote.text(P,"看板_白","ゆ",.20,3.33,.44,Y1+1.424,bold=.15); cloth(P,-.98,.98,Y1+.12,2.26,.52,"布_紺","ゆ","布_白",r,4); P.box("木",-1.06,-1.0,Y1-.08,Y1+.1,F0,2.36); P.box("木",1.0,1.06,Y1-.08,Y1+.1,F0,2.36); P.box("木",-1.06,1.06,Y1-.08,Y1+.1,2.3,2.36,bottom=True)
def doors(P):
    """入口の引き違い2枚（木の枠とすりガラス）。左右に開けた形にはせず、x の範囲だけ返す"""
    LV=((-1.0,.03,Y1+.02),(-.03,1.0,Y1-.03))
    for a,b,y in LV: f=lambda p,q,z,t: P.box("木",p,q,y-.018,y+.018,z,t,bottom=True); f(a,a+.07,F0+.004,2.295); f(b-.07,b,F0+.004,2.295); [f(a,b,z,t) for z,t in((F0+.004,F0+.42),(F0+1.02,F0+1.08),(2.22,2.295))]; [P.front("硝子",a+.07,b-.07,F0+.42,2.22,y,g) for g in(1,-1)]
    return LV
def inner(P,r):
    """仕切り、天井、灯り、中の物"""
    T="浴室タイル"; J="戸袋"; X_=X-.06; zc=2.95
    wall(P,"y",YH,-X_,X_,0,H,[(s*CX-.48,s*CX+.48,F0,2.08) for s in(1,-1)],J,J); wall(P,"y",YB,-X_,X_,0,H,[h for s in(1,-1) for h in((*sorted((s*2.2,s*3.9)),F1,F1+2.07),(*sorted((s*4.3,s*5.5)),1.25,2.27),(*sorted((s*.7,s*1.8)),1.25,2.27))],J,T)
    for s in(1,-1): [sash(P,"y",YB,*sorted((s*a,s*b)),1.25,2.27,"すりガラス",2,"木") for a,b in((4.3,5.5),(.7,1.8))]
    wall(P,"x",0,YB,YH,0,H,[],J,J); wall(P,"x",0,Y0,YB,0,3.0,[],T,T); P.box("浴室床",-.09,.09,Y0,YB,3.0,3.05,bottom=True)              # 男女の仕切り。浴場は上があいている
    P.poly("布_白",[(-X_,Y1-.06,2.72),(X_,Y1-.06,2.72),(X_,YH,2.72),(-X_,YH,2.72)]); [P.box("鼻_茶",-X_,X_,y-.03,y+.03,2.68,2.72,bottom=True) for y in(YH+.1,YH+.85,YH+1.65,Y1-.1)]
    P.poly("木",[(-X_,YH,3.95),(X_,YH,3.95),(X_,YB,3.95),(-X_,YB,3.95)]); [P.box("鼻_茶",-X_,X_,YB+.6*i-.035,YB+.6*i+.035,3.88,3.95,bottom=True) for i in range(1,8)]; [P.box("鼻_茶",u-.035,u+.035,YB,YH,3.885,3.95,bottom=True) for u in[-X_+.61*i for i in range(1,20)]]        # 格天井
    P.poly("壁_白",[(-X_,YB,H-.06),(X_,YB,H-.06),(X_,Y0,H-.06),(-X_,Y0,H-.06)]); [P.box("軒裏",-X_,X_,y-.06,y+.06,H-.22,H-.06,bottom=True) for y in(-1.8,-4.2,-6.6)]
    lamp=lambda x,y,z,w=.16,d=1.2: (P.box("壁_白",x-w/2-.03,x+w/2+.03,y-d/2-.03,y+d/2+.03,z,z+.05),P.poly("店の灯",[(x-w/2,y+d/2,z-.001),(x+w/2,y+d/2,z-.001),(x+w/2,y-d/2,z-.001),(x-w/2,y-d/2,z-.001)]))
    [lamp(x,YH+1.25,2.66,1.2,.16) for x in(-3.6,0,3.6)]
    for s in(1,-1):
        for y in(2.0,4.0): bar(P,"鉄",(s*3,y,3.2),(s*3,y,3.95),.008,4); lamp(s*3,y,3.15,.5,1.2)
        for y in(-1.2,-3.6,-6.0): lamp(s*3.05,y,H-.28,.42,1.8)
        kaburi(P,s,r)
    genkan(P,r)
def build(P,l,L):
    """街に建てる。P は敷地の座標。建物は道から少し下げる"""
    import shisetsu
    Q=shisetsu.at(P,-2,-.9); Q.M=P.M; r=random.Random("梨野湯"); outer(Q,L,r); doors(Q); (inner(Q,r) if L>2 else 0); return Q
def shell(l):
    """散歩アプリへ渡す。J: 床の高さ、入口、歩ける所、通る道すじ（建物の座標と、街への行列）"""
    import ireru
    x,y,a,w,d=l["r"]; B=kit.Put(None,x,y,a,l["z"]); gx,gy=B.p(-2,-.9,0)[:2]; P=ireru.Rec(None,gx,gy,a,l["z"]); P.d=d; r=random.Random("梨野湯"); outer(P,3,r); keep=P.F; P.F=leaf=[]; LV=doors(P); P.F=keep; inner(P,r); gl=[f for f in P.F if f[0] in("硝子","すりガラス")]; keep=[f for f in P.F if f[0] not in("硝子","すりガラス")]
    way=[(0,Y1+2.2),(0,Y1+.6),(0,Y1-.8),(1.9,YH+1.35),(CX,YH+.6),(CX,YH-.6),(4.2,2.9),(3.6,1.2),(3.5,.0),(4.3,-1.0),(4.3,-5.6)]
    J=dict(id="湯_梨野湯",kind="湯",W=2*X,D=Y1-Y0,floors=[F0,F1],matrix=[[P.c,-P.s,0,gx],[P.s,P.c,0,gy],[0,0,1,l["z"]],[0,0,0,1]],s=l["s"],year=1952,room=[dict(name="玄関の間",x=[-X,X],y=[YH,Y1],z=F0)]+[dict(name=n+k,x=sorted((s*.06,s*X)),y=q,z=F1) for s,n in((1,"男湯の"),(-1,"女湯の")) for k,q in(("脱衣場",[YB,YH]),("浴場",[Y0,YB]))],hinge=dict(how="引き違い",leaves=[[p,q] for p,q,_ in LV]),way=dict(男湯=way,女湯=[(-u if i>2 else u,v) for i,(u,v) in enumerate(way)]),water=dict(z=F1+.44,y=[Y0+.06,Y0+2.23]))
    return ireru.pack(P,l,J,keep,leaf,gl)
