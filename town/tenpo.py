"""店舗つきの家。1階の手前が店、奥と2階が住まい。keikaku/sekkei.py の MISE で場所と種類を決める
   build が街に建てる形（硝子ごしに簡単な店の中が見える）、shell が散歩アプリに渡す形（扉と窓は穴。中はアプリの方で作る）。外の形はどちらも同じ
   種類は、アプリの mise.py にある名前だけを使う"""
import math,random
import kit,ie,omote,michi,share
from city import R
from michi import bar,drum
# 種類: 看板の地、字の色、大きい字、小さい字、日よけ（色2つ）、扉の枠、扉の場所（0 左 .5 真ん中 1 右）、窓の下の高さ、屋上が平らか
KIND={"八百屋":("看板_緑","看板_白","ヤサイ","クダモノ",("看板_緑","看板_白"),"サッシ",.5,.30,0),"本屋":("看板_白","看板_青","本","マンガ",("看板_青","看板_白"),"サッシ",.5,.30,1),"理髪店":("看板_白","看板_青","カットサロン","",None,"サッシ",0,.75,0),
"食堂":("看板_赤","看板_白","ラーメン","カレー",None,"木",.5,.85,0),"酒屋":("看板_白","鉄","酒","ビール",("看板_青","看板_青"),"サッシ",1,.30,0),"雑貨店":("看板_黄","看板_赤","ザッカ","",("看板_赤","看板_白"),"サッシ",.5,.30,1),
"駄菓子屋":("看板_白","看板_赤","オカシ","アイス",("看板_赤","看板_黄"),"木",.5,.55,0),"クリーニング":("看板_青","看板_白","クリーニング","",None,"サッシ",1,.55,1),"喫茶店":("壁_茶","看板_白","コーヒー","",("壁_茶","壁_茶"),"木",0,.80,0),"薬局":("看板_白","看板_緑","クスリ","",("看板_緑","看板_緑"),"サッシ",0,.30,1)}
Z0,FH=.10,2.95                                                              # 店の床と、階の高さ
def is_(l): return l["use"]=="店" and l.get("name") in KIND
def make(l,L=3):
    """面をぜんぶ作る。戻す物: P（外の面 P.F）、店先の扉の面、店先の硝子の面、穴、寸法"""
    import ireru
    X,Y,a,w,d=l["r"]; P=ireru.Rec(None,X,Y,a,l["z"]); P.era=l.get("y",1980); P.d=d; r=R("店"+l["s"]); k=l["name"]; bg,ink,word,sub,tent,fr,at,low,flat=KIND[k]
    bw=min(w-.9,r.uniform(6.6,9)); bd=min(d-1.35,r.uniform(7.4,9.6)); s=max(0,w-.9-bw); x0=-w/2+.45+s*(0 if s>2.6 else r.random()); x1=x0+bw; y1=d/2-r.uniform(.8,.95); y0=y1-bd
    wl,rf=kit.age(P,r.choice(kit.WALL),r.choice(kit.ROOF)); wl="壁_クリーム" if wl==bg else wl; top=Z0+FH*2; ri=random.Random(r.random()); f2=Z0+FH
    # ---- 店先の割り付け
    n=x0+.34; m=x1-.34; dw=1.74; lo=n+.02; hi=m-dw-.02; du=min(hi,max(lo,n+(m-n-dw)*at)); D=[0,"F",du,du+dw,Z0,2.22,"door"]; S=[]
    for u,v in((n,du-.13),(du+dw+.13,m)):
        if v-u>.7: S.append([0,"F",u,v,low,2.22,"window"])
    # ---- ほかの窓（枠や雨戸も）
    q=(x1-x0-.9-1.7*2)/1; W2=[(x0+.45+q*.12,1.65),(x1-.45-q*.12-1.65,1.65)] if x1-x0>5.6 else [((x0+x1)/2-.82,1.65)]
    for u,g in W2: kit.glass(P,u,u+g,f2+.85,f2+2.05,y1,1,L,ri,False,(x0,x1))
    for f in(0,1):
        z=Z0+FH*f; u=x0+.6
        while u<x1-1.2:
            g=r.choice((.8,1.2) if f==0 else (.8,1.65)); g=min(g,x1-.4-u); kit.glass(P,u,u+g,z+1.05,z+2.0,y0,-1,L,ri,False,(x0,x1)); u+=g+r.uniform(.75,1.4)
        for x,o in((x0,-1),(x1,1)):
            u=y0+.8
            while u<y1-(1.1 if f else 3.4):
                if r.random()<.6: P.side("サッシ",u-.05,u+.85,z+1.0,z+1.95,x+.02*o,o); P.side("窓",u,u+.8,z+1.05,z+1.9,x+.04*o,o); ie.pane(P,u,u+.8,z+1.05,z+1.9,x,o,ri) if L>2 else 0
                u+=r.uniform(1.7,2.8)
    H=ireru.openings(P.F,x0,x1,y0,y1,Z0,FH); H=[D]+S+H; frame=P.F; P.F=[]
    # ---- 屋根
    if flat or bw<5.4 and bd>8: P.poly("屋上",[(x0,y0,top+.02),(x1,y0,top+.02),(x1,y1,top+.02),(x0,y1,top+.02)]); [P.box(wl,*b,top,top+t,"側溝") for b,t in(((x0,x1,y1-.15,y1),.95),((x0,x1,y0,y0+.15),.45),((x0,x0+.15,y0+.15,y1-.15),.45),((x1-.15,x1,y0+.15,y1-.15),.45))]; P.box("側溝",x0-.03,x1+.03,y1-.18,y1+.03,top+.95,top+1.0,bottom=True)
    else:
        h=r.uniform(1.3,1.8); (kit.hip if (g:=r.random()<.4) else kit.gable)(P,*((rf,) if g else (rf,wl)),x0,x1,y0,y1,top,h); ie.roof(P,"寄棟" if g else "切妻",rf,x0,x1,y0,y1,top,h,ri) if L>2 else 0
    # ---- 店先: 柱、敷居、幕板、看板、日よけ
    pm="木" if fr=="木" else "サッシ"; P.box("基礎",x0-.02,x1+.02,y0-.02,y1+.01,-.25,Z0-.02)
    for h in [D]+S: [P.box(pm,*b,y1-.10,y1+.03,*z,bottom=True) for b,z in(((h[2]-.05,h[2]),(h[4] if h is not D else 0,h[5])),((h[3],h[3]+.05),(h[4] if h is not D else 0,h[5])),((h[2]-.05,h[3]+.05),(h[5],h[5]+.06)))]
    for h in S: P.box(pm,h[2]-.05,h[3]+.05,y1-.10,y1+.05,h[4]-.05,h[4],bottom=True); (P.box("タイル_茶" if k in("喫茶店","理髪店") else "タイル_灰",h[2]-.05,h[3]+.05,y1,y1+.015,Z0,h[4]-.05) if h[4]>.4 and k not in("食堂","駄菓子屋") else P.box("板壁",h[2]-.05,h[3]+.05,y1,y1+.015,Z0,h[4]-.05) if h[4]>.4 else 0)
    P.box("側溝",du-.1,du+dw+.1,y1-.02,y1+.32,0,Z0-.01); a_,b_=x0+.12,x1-.12; P.box(bg,a_,b_,y1,y1+.16,2.42,3.04,bottom=True); [P.box(fr if fr=="木" else "サッシ",a_-.02,b_+.02,y1,y1+.18,z,z+.03,bottom=True) for z in(2.40,3.03)]
    if L>2:
        t=min(.44,(b_-a_-.5-(len(sub)*.26+.4 if sub else 0))/(len(word)*.98)); W=omote.width(word,t); W+=.35+omote.width(sub,.26) if sub else 0; c=(a_+b_)/2+W/2; omote.text(P,ink,word,c,2.73+t/2,t,y1+.164,bold=.13); omote.text(P,ink,sub,c-omote.width(word,t)-.35,2.73+.10,.26,y1+.164) if sub else 0
        for u in(a_+(b_-a_)*.2,a_+(b_-a_)*.8): bar(P,"鉄",(u,y1+.16,3.08),(u,y1+.55,3.22),.012,4); P.box("灯具",u-.36,u+.36,y1+.48,y1+.60,3.14,3.2,bottom=True); P.poly("店の灯",[(u-.34,y1+.49,3.136),(u+.34,y1+.49,3.136),(u+.34,y1+.59,3.136),(u-.34,y1+.59,3.136)][::-1])                # 看板を照らす灯り
    if tent:
        ey,ez=y1+.78,2.06; N=max(6,round((b_-a_)/.32))
        for i in range(N):
            u,v=a_+(b_-a_)*i/N,a_+(b_-a_)*(i+1)/N; c=tent[i%2]; q=[(u,y1+.02,2.39),(v,y1+.02,2.39),(v,ey,ez+.04),(u,ey,ez+.04)]; P.poly(c,q[::-1]); P.poly(c,q)
            e=[(u,ey,ez+.04),(v,ey,ez+.04),(v,ey,ez-.10),((u+v)/2,ey,ez-.15),(u,ey,ez-.10)]; P.poly(c,e); P.poly(c,e[::-1])
        for u in(a_,b_): q=[(u,y1+.02,2.39),(u,ey,ez+.04),(u,y1+.02,2.1)]; P.poly(tent[0],q); P.poly(tent[0],q[::-1]); bar(P,"鉄_灰",(u,y1+.02,2.1),(u,ey-.01,ez+.02),.012,4)
    # ---- 店先の硝子と扉（引き違いの2枚）
    out=P.F; P.F=G=[]
    for h in S:
        P.front("硝子",h[2],h[3],h[4],h[5],y1-.045); n_=max(1,round((h[3]-h[2])/1.3)); P.F=out; [P.box(pm,u-.02,u+.02,y1-.07,y1-.02,h[4],h[5]) for i in range(1,n_) for u in(h[2]+(h[3]-h[2])*i/n_,)]; P.F=G
    P.F=leaf=[]; md=du+dw/2; LV=((du,md+.03,y1-.035),(md-.03,du+dw,y1-.075))
    for u,v,y in LV:
        f=lambda b,c,z,t: P.box(fr,b,c,y-.016,y+.016,z,t,bottom=True); f(u,u+.055,Z0+.005,2.215); f(v-.055,v,Z0+.005,2.215); f(u,v,2.15,2.215); f(u,v,Z0+.005,Z0+(.42 if fr=="木" else .16)); (f(u,v,1.02,1.06) if fr=="木" else 0); P.front("硝子",u+.055,v-.055,Z0+.16,2.15,y); P.front("硝子",u+.055,v-.055,Z0+.16,2.15,y,-1)
    q=LV[0][0]+.03; [P.box("車_銀" if fr!="木" else "鉄",b-.012,b+.012,y+.016,y+.028,.95,1.25) for b,y in((LV[0][0]+.03,LV[0][2]),(LV[1][1]-.03,LV[1][2]))]
    P.F=out; return dict(P=P,r=r,k=k,wl=wl,top=top,x0=x0,x1=x1,y0=y0,y1=y1,H=H,shop=[D]+S,frame=frame,leaf=leaf,glass=G,slide=[[b,c] for b,c,_ in LV],w=w,d=d,ri=ri)
def yard(l,g,L=3):
    """店のまわり。店先のコンクリート、並べた物、横と裏の塀や室外機"""
    P,r,k,x0,x1,y0,y1,w,d=(g[i] for i in("P","r","k","x0","x1","y0","y1","w","d")); du,dv=g["shop"][0][2:4]; e=d/2
    P.box("歩道",-w/2+.02,w/2-.02,y1,e,-.05,.045)
    if L<3: return
    omote.sides(P,x0,x1,y0,y1,2,Z0,FH,omote.rnd(P,"横"),False)
    for u in(-w/2,w/2-.12): P.box("塀_ブロック",u,u+.12,-e,y1-1.2,0,1.2); P.box("側溝",u-.02,u+.14,-e,y1-1.2,1.2,1.245,bottom=True)
    P.box("塀_ブロック",-w/2+.12,w/2-.12,-e,-e+.12,0,1.2)
    if w/2-x1>2.55: kit.car(P,(x1+w/2)/2,e-2.7,r)
    elif x1-.1<w/2-.5: [P.box("鉄_灰",x1+.08,x1+.36,y1-2.2-.34*i,y1-1.92-.34*i,.05,1.25) for i in range(2)] if w/2-.12-x1>.45 else 0
    # 扉の左右に、置ける幅
    sp=[(u,v) for u,v in((x0+.1,du-.3),(dv+.3,x1-.1)) if v-u>.5]; big=max(sp,key=lambda s:s[1]-s[0]); ym=(y1+e)/2+.05; near=lambda u,v,n:[u+(v-u)*(i+.5)/n for i in range(n)]
    ab=lambda x,c,t="":(share.put(P,"立て看板"+c+t,lambda Q:aboard(Q,c,t),x,y1+.42,.045,r.uniform(-.25,.25)))
    if k=="八百屋":
        for u,v in sp:
            for x in near(u,v,max(1,int((v-u)/.62))): c=r.randrange(6); share.put(P,f"野菜の台{c}",lambda Q:stall(Q,c),x,y1+.36,.045)
    elif k=="本屋": x=big[0]+(big[1]-big[0])/2; share.put(P,"雑誌の台",rack,x,y1+.3,.045); ab(sp[0 if big is sp[-1] else -1][0]+.4,"看板_白","本") if len(sp)>1 else 0
    elif k=="理髪店": share.put(P,"床屋の印",pole,dv+.13 if dv+.3<x1 else du-.13,y1+.16,1.15); michi.pots(P,big[0]+.2,big[1]-.3,y1+.3,r)
    elif k=="食堂": noren(P,du,dv,y1+.09,"看板_青",r); ab(big[0]+.5,"看板_黄","カレー"); share.put(P,"見本の棚",sample,(big[0]+big[1])/2+.4,y1+.2,.045); crates(P,sp[0][0]+.25 if len(sp)>1 else x1-.3,y1+.28,r,"箱_黄",2)
    elif k=="酒屋": 
        for i in range(2 if big[1]-big[0]>2.4 else 1): share.put(P,f"自販機{i}",lambda Q:michi.vending(Q,0,0,random.Random(i+3)),big[0]+.6+1.06*i,y1+.44,0)
        crates(P,big[1]-.3,y1+.3,r,"箱_赤",3); crates(P,big[1]-.72,y1+.3,r,"箱_黄",2) if big[1]-big[0]>3 else 0
    elif k=="雑貨店":
        for x in near(*big,max(1,int((big[1]-big[0])/1.1))): c=r.randrange(3); share.put(P,f"特売の台{c}",lambda Q:wagon(Q,c),x,y1+.4,.045)
        if len(sp)>1: brooms(P,sp[0 if big is sp[-1] else -1],y1,r)
        import machikado; share.put(P,"郵便ポスト",machikado.post,x0+.35 if du-x0>x1-dv else x1-.35,e-.32,.03)
    elif k=="駄菓子屋":
        x=big[0]+.25
        for i in range(3): share.put(P,f"カプセルの機械{i}",lambda Q:gacha(Q,i),x+.38*i,y1+.26,.045)
        o=sp[0 if big is sp[-1] else -1]; share.put(P,"アイスの箱",ice,(o[0]+o[1])/2 if len(sp)>1 else big[1]-.6,y1+.38,.045); nobori(P,x1-.25,e-.12,"看板_赤","アイス",r)
        if big[1]-big[0]>2.6: import shisetsu; share.put(P,"ベンチ",lambda Q:shisetsu.bench(Q),big[1]-.95,y1+.34,.045,0,.85)
    elif k=="クリーニング": ab(big[1]-.4,"看板_青","スーツ"); nobori(P,x0+.2,e-.12,"看板_赤","クリーニング",r); michi.pots(P,big[0]+.2,big[1]-1,y1+.28,r)
    elif k=="喫茶店": ab(dv+.45 if dv+.9<x1 else du-.45,"壁_茶","ランチ"); michi.pots(P,big[0]+.9 if big[0]>du else big[0]+.1,big[1]-(.1 if big[0]>du else .9),y1+.24,r); P.box("壁_茶",x1,x1+.62,y1-.28,y1-.12,3.3,5.1,bottom=True); omote.text(P,"看板_白","コーヒー",x1+.31+.145,4.98,.34,y1-.116,down=True); [bar(P,"鉄",(x1-.02,y1-.2,z),(x1+.05,y1-.2,z),.02,4) for z in(3.6,4.8)]
    elif k=="薬局":
        for i,x in enumerate(near(*big,max(1,int((big[1]-big[0])/1.05)))): (share.put(P,f"紙の山{i%3}",lambda Q:papers(Q,i%3),x,y1+.36,.045,r.uniform(-.05,.05)) if i%4<2 else 0)
        ab(sp[0 if big is sp[-1] else -1][0]+.35,"看板_緑","クスリ") if len(sp)>1 else 0
    P.box("室外機",x0+.5,x0+1.3,y0-.42,y0-.1,.05,.62)
    q=x0+.17; P.box("変圧器",q-.09,q+.09,y1,y1+.05,1.2,1.5); P.front("看板_白",du-.115,du-.055,1.35,1.75,y1+.034)
# ---- 店先の物（原点に立つ。+y が道の側）
def aboard(P,c,t):
    for g in(1,-1): q=[(-.26,.20*g,0),(.26,.20*g,0),(.26,.03*g,.92),(-.26,.03*g,.92)]; P.poly(c,q[::g]); P.poly("木",[(x,y-.012*g,z) for x,y,z in q][::-g])
    if t:
        h=min(.2,.8/(len(t)*1.12)); 
        class S:                                                            # かたむいた板の上に字を書く
            poly=staticmethod(lambda m,L:P.poly(m,[(x,.20-.17*z/.92+(y+.004),z) for x,y,z in L]))
        omote.text(S,"看板_白" if c!="看板_白" and c!="看板_黄" else "看板_赤",t,h*.43,.44+len(t)*h*.56,h,0,down=True)
def ball(P,m,x,y,z,s,k=1.,n=6):
    V=[[(x+s*math.cos(6.2832*i/n)*math.sin(b),y+s*math.sin(6.2832*i/n)*math.sin(b),z+s*k*math.cos(b)) for i in range(n)] for b in(.02,.9,1.7,2.5)]
    for A,B in zip(V,V[1:]): [P.poly(m,[B[i],B[(i+1)%n],A[(i+1)%n],A[i]]) for i in range(n)]
    P.poly(m,V[0])
VEG=(("看板_赤",.045,.9),("橙",.045,.85),("葉_明",.085,.7),("看板_緑",.05,1.3),("素焼き",.048,.8),("看板_黄",.05,1.1))
def stall(P,c):
    """ななめの台に、かごを上下2つ。中に野菜か果物"""
    r=random.Random(c); [P.box("木",x-.02,x+.02,y-.02,y+.02,0,h) for x in(-.27,.27) for y,h in((-.26,.78),(.26,.42))]
    for i,(y,z) in enumerate(((.13,.44),(-.14,.70))):
        P.box("段ボール" if (c+i)%3 else "箱_青",-.28,.28,y-.14,y+.14,z,z+.10,bottom=True); m,s,k=VEG[(c+i*2)%6]; n=int(.5/(s*2.05)); n2=max(2,int(.25/(s*2.05)))
        for a in range(n):
            for b in range(n2): ball(P,m,-.25+s+a*(.5-2*s)/(n-1)+r.uniform(-.006,.006),y-.12+s+b*(.24-2*s)/(n2-1),z+.10+s*.55+r.uniform(0,.02),s,k)
        P.front("看板_白",-.09,.09,z+.015,z+.09,y+.142); P.front("看板_赤",-.06,.06,z+.035,z+.065,y+.144)
def rack(P):
    """表紙を見せて並べる雑誌の台"""
    r=random.Random(5); W=.62; [P.box("サッシ",x-.015,x+.015,-.2,.2,0,1.25) for x in(-W,W)]
    for j in range(4):
        z=.28+.27*j; y=.17-.085*j; P.box("サッシ",-W,W,y-.09,y,z-.02,z,bottom=True)
        for i in range(6): x=-W+.05+i*.2; m=r.choice(omote.GOODS); q=lambda a,b,t:(x+a,y-.012-.05*t/.25+.0+b,z+t); L=[q(0,0,0),q(.175,0,0),q(.175,0,.235),q(0,0,.235)]; P.poly(m,L[::-1]); c=r.choice(("看板_白","看板_黄","鉄")); P.poly(c,[q(.02,.003,.17),q(.155,.003,.17),q(.155,.003,.215),q(.02,.003,.215)][::-1])
def pole(P):
    """赤と白と青のしまが回る、床屋の印"""
    n=24; s=.085; drum(P,"車_銀",0,0,.10,.10,-.06,0,12); drum(P,"車_銀",0,0,.10,.10,.72,.78,12); ball(P,"車_銀",0,0,.82,.07,n=8); C=("看板_白","看板_赤","看板_白","看板_青"); f=lambda a,z:(s*math.cos(a),s*math.sin(a),z); P.box("車_銀",-.03,.03,-.18,-.08,.1,.16,bottom=True); P.box("車_銀",-.03,.03,-.18,-.08,.6,.66,bottom=True)
    for j in range(12):
        for i in range(12): a,b=6.2832*i/12,6.2832*(i+1)/12; k=6.2832/12*.5; o=j*k; P.poly(C[(i//3)%4],[f(a+o,.06*j),f(b+o,.06*j),f(b+o+k,.06*j+.06),f(a+o+k,.06*j+.06)])
def noren(P,a,b,y,m,r):
    bar(P,"木",(a-.08,y,2.2),(b+.08,y,2.2),.014,5); n=5
    for i in range(n):
        u,v=a+(b-a)*i/n+.012,a+(b-a)*(i+1)/n-.012; g=r.uniform(-.03,.05); q=[(u,y,2.19),(v,y,2.19),(v,y+g*.4,1.95),(u,y+g*.4,1.95)]; t=[(u,y+g*.4,1.95),(v,y+g*.4,1.95),(v,y+g,1.76),(u,y+g,1.76)]; [P.poly(m,L[::e]) for L in(q,t) for e in(1,-1)]
def sample(P):
    """料理の見本のガラス棚"""
    P.box("木",-.55,.55,-.18,.16,0,.75); P.box("木",-.55,.55,-.18,-.14,.75,1.55); P.box("木",-.55,.55,-.18,.16,1.55,1.6,bottom=True); [P.box("木",x-.02,x+.02,-.18,.16,.75,1.55) for x in(-.53,.53)]; P.box("壁_白",-.51,.51,-.14,.1,1.13,1.15,bottom=True); r=random.Random(2)
    for z in(.75,1.15):
        for i in range(4): x=-.38+.25*i; drum(P,r.choice(("看板_白","看板_赤","看板_青")),x,-.02,.05,.095,z,z+.07,10,False); drum(P,r.choice(("壁_茶","素焼き","看板_黄","橙")),x,-.02,.085,.05,z+.055,z+.085,9)
    P.front("硝子",-.51,.51,.75,1.55,.15)
def crates(P,x,y,r,m,n):
    """びんの箱を重ねた物"""
    for i in range(n): e=r.uniform(-.015,.015); share.put(P,"びんの箱"+m,lambda Q:crate(Q,m),x+e,y,.045+.31*i,r.uniform(-.05,.05))
def crate(P,m):
    [P.box(m,*b,*z,bottom=True) for z in((0,.10),(.21,.30)) for b in((-.18,.18,.115,.13),(-.18,.18,-.13,-.115),(-.18,-.165,-.115,.115),(.165,.18,-.115,.115))]; [P.box(m,x-.015,x+.015,y-.008,y+.008,.1,.21) for x in(-.165,0,.165) for y in(-.122,.122)]; P.box(m,-.165,.165,-.115,.115,.0,.02)
    [drum(P,"瓶",-.125+.083*i,-.075+.075*j,.032,.032,.02,.20,6,False) or drum(P,"瓶",-.125+.083*i,-.075+.075*j,.032,.013,.20,.27,6) for i in range(4) for j in range(3)]
def wagon(P,c):
    """特売の台車。かごに小物を山もり"""
    r=random.Random(c+9); [P.box("鉄_灰",x-.012,x+.012,y-.012,y+.012,0,.72) for x in(-.42,.42) for y in(-.25,.25)]; P.box("サッシ",-.44,.44,-.27,.27,.55,.58,bottom=True); [P.box("サッシ",*b,.58,.76) for b in((-.44,.44,.255,.27),(-.44,.44,-.27,-.255),(-.44,-.425,-.255,.255),(.425,.44,-.255,.255))]
    for i in range(26): x,y=r.uniform(-.36,.36),r.uniform(-.19,.19); s=r.uniform(.05,.08); z=.58+r.uniform(0,.12); P.box(r.choice(omote.GOODS+("布_桃","布_青")),x-s,x+s,y-s*.8,y+s*.8,z,z+r.uniform(.06,.14))
    P.box("看板_黄",-.22,.22,.0,.012,.95,1.2,bottom=True); omote.text(P,"看板_赤",("セール","ヤスイ","トクバイ")[0 if "セ" in omote.K else 1],.19,1.14,.115,.014); bar(P,"鉄_灰",(0,0,.58),(0,0,.96),.008,4)
def brooms(P,s,y,r):
    for i in range(3): x=s[0]+.15+.13*i; bar(P,"木",(x,y+.28,.045+.28),(x+.02,y+.03,1.45),.011,5); P.box(r.choice(("看板_黄","看板_緑","素焼き")),x-.11,x+.11,y+.24,y+.31,.05,.34)
    for i in range(3): drum(P,r.choice(("看板_青","箱_青","布_桃")),s[0]+.75,y+.3,.12,.15,.045+.05*i,.045+.05*i+.24,12,False)
def gacha(P,i):
    c=("看板_赤","看板_青","看板_黄")[i]; [P.box(c,-.16,.16,-.17,.17,z,z+.30,bottom=True) or P.box("硝子" if False else "看板_白",-.14,.14,-.15,.165,z+.30,z+.56) or P.front("鉄",-.12,.12,z+.06,z+.2,.172) or drum(P,"車_銀",0,.17,.035,.035,z+.2,z+.205,8) or P.box(c,-.16,.16,-.17,.17,z+.56,z+.6,bottom=True) for z in(.12,.74)]; r=random.Random(i)
    [ball(P,r.choice(("看板_赤","看板_青","看板_緑","看板_黄","布_桃")),-.105+.052*a,.15,z+.335+.052*b,.026,n=6) for z in(.12,.74) for a in range(5) for b in range(4)]; [P.box("鉄_灰",x-.015,x+.015,y-.015,y+.015,0,.12) for x in(-.13,.13) for y in(-.14,.14)]
def ice(P):
    """アイスの箱。上がガラス"""
    P.box("看板_青",-.5,.5,-.3,.3,.06,.80,"看板_白"); P.box("看板_白",-.52,.52,-.32,.32,.80,.86,bottom=True); P.front("看板_白",-.46,.46,.52,.72,.303); omote.text(P,"看板_赤","アイス",.24,.69,.15,.306); r=random.Random(1); [P.box(r.choice(omote.GOODS+("布_桃","布_青")),-.44+.11*a,-.35+.11*a,-.24+.12*b,-.15+.12*b,.86,.862) for a in range(8) for b in range(4)]; P.box("サッシ",-.02,.02,-.3,.3,.862,.885)
def nobori(P,x,y,m,t,r):
    drum(P,"側溝",x,y,.16,.14,.045,.16,10); bar(P,"看板_白",(x,y,.1),(x,y,2.3),.013,5); bar(P,"看板_白",(x+.02,y,2.24),(x-.44,y,2.24),.008,4); s=lambda u,z:(x-u,y+.05*math.sin(u*9)*(2.2-z)*.5,z); [P.poly(m,L[::e]) for i in range(4) for j in range(4) for L in([s(.11*i,.75+.36*j),s(.11*i+.11,.75+.36*j),s(.11*i+.11,1.11+.36*j),s(.11*i,1.11+.36*j)],) for e in(1,-1)]; h=min(.3,1.3/(len(t)*1.12)); omote.text(P,"看板_白",t,x-.22+h*.43,1.47+len(t)*h*.56,h,y+.05,down=True)
def papers(P,k=0):
    """特売の紙の束と箱"""
    r=random.Random(4+k); P.box("段ボール",-.46,.46,-.24,.24,0,.34); [P.box(r.choice(("看板_白","布_桃","布_青","看板_緑")),-.45+.23*a,-.24+.23*a,-.23+.24*b,-.01+.24*b,.34+.12*c,.455+.12*c) for a in range(4) for b in range(2) for c in range(r.randint(1,4))]; P.front("看板_黄",-.2,.2,.08,.28,.243)
def inside(g):
    """硝子ごしに見える、簡単な店の中"""
    P,k,x0,x1,y1,r=(g[i] for i in("P","k","x0","x1","y1","r")); r=random.Random(r.random()); a,b=x0+.12,x1-.12; y=y1-.12; Y=max(g["y0"]+.12,y-3.6); z0,z1=Z0,2.62; wl={"喫茶店":"鼻_茶","駄菓子屋":"戸袋"}.get(k,"軒裏"); fl="木" if k in("喫茶店","駄菓子屋") else "店の床"
    P.poly(fl,[(a,Y,z0),(b,Y,z0),(b,y1,z0),(a,y1,z0)]); P.poly("布_白",[(a,y1,z1),(b,y1,z1),(b,Y,z1),(a,Y,z1)]); P.front(wl,a,b,z0,z1,Y); P.side(wl,Y,y1,z0,z1,a); P.side(wl,Y,y1,z0,z1,b,-1); P.front(wl,a,b,2.22,z1,y1-.121,-1)
    for i in range(max(1,int((b-a)/1.9))): u=a+.8+i*1.9; (P.poly("店の灯",[(u,y-.6,z1-.03),(u+.16,y-.6,z1-.03),(u+.16,Y+.4,z1-.03),(u,Y+.4,z1-.03)]) if u+.3<b else 0)
    G={"八百屋":("看板_赤","橙","葉_明","看板_緑","看板_黄","素焼き"),"酒屋":("瓶","瓶","看板_白","看板_赤","壁_茶"),"薬局":("看板_白","看板_白","看板_青","看板_緑","布_桃"),"本屋":omote.GOODS}.get(k,omote.GOODS)
    if k in("食堂","喫茶店"):
        P.box("木",a+.4,b-1,Y+.7,Y+1.1,z0,1.0,bottom=False); [P.box("木",a+.2,b-.4,Y+.02,Y+.28,z,z+.03,bottom=True) or [drum(P,r.choice(("看板_白","瓶","壁_茶","看板_青")),a+.35+.16*i,Y+.15,.04,.045,z+.03,z+r.uniform(.1,.24),7) for i in range(int((b-a-.8)/.16))] for z in(1.4,1.8)]
        for i in range(max(1,int((b-a)/1.8))):
            u=a+(b-a)*(i+.5)/max(1,int((b-a)/1.8)); v=y-.95; P.box("木",u-.42,u+.42,v-.3,v+.3,.78,.82,bottom=True); P.box("鉄",u-.04,u+.04,v-.04,v+.04,z0,.78); [P.box("看板_赤" if k=="食堂" else "壁_茶",u+s-.17,u+s+.17,v-.17,v+.17,.50,.57,bottom=True) or P.box("鉄",u+s-.03,u+s+.03,v-.03,v+.03,z0,.5) or P.box("看板_赤" if k=="食堂" else "木",u+s*1.24-.02,u+s*1.24+.02,v-.17,v+.17,.57,.95) for s in(-.66,.66)]; P.box("店の灯",u-.13,u+.13,v-.13,v+.13,1.86,2.0,bottom=True)
    elif k=="理髪店":
        for i in range(2): u=a+(b-a)*(.3+.4*i); P.front("鏡",u-.45,u+.45,.95,1.9,Y+.02); P.box("壁_白",u-.5,u+.5,Y,Y+.32,.75,.82,bottom=True); P.box("鉄",u-.27,u+.27,Y+.85,Y+1.35,.5,.62,bottom=True); P.box("看板_赤",u-.27,u+.27,Y+1.33,Y+1.45,.6,1.2,bottom=True); drum(P,"車_銀",u,Y+1.1,.25,.2,z0,z0+.06,12); drum(P,"車_銀",u,Y+1.1,.05,.05,z0,.5,8)
    else:
        for z in(.55,1.0,1.45,1.9):
            for s in((a+.05,b-.05,Y+.02,Y+.34),(a+.02,a+.32,Y+.4,y-.75),(b-.32,b-.02,Y+.4,y-.75)):
                if k=="クリーニング" and s[1]-s[0]<1: continue
                P.box("木" if k in("駄菓子屋","八百屋") else "壁_白",*s,z-.03,z,bottom=True); o=s[1]-s[0]>1; q=(s[0] if o else s[2])+.05; e=(s[1] if o else s[3])-.1
                while q<e:
                    f=r.uniform(.10,.27) if k!="本屋" else r.uniform(.03,.07); h=r.uniform(.10,.28) if k!="本屋" else r.uniform(.2,.3); m=r.choice(G); f=min(f,e+.05-q); t=r.random()
                    if k=="本屋": P.box(m,*((q,q+f,s[2]+.05,s[3]-.03) if o else (s[0]+.03,s[1]-.03,q,q+f)),z,z+h) if t<.95 else 0
                    elif t<.32:                                                   # びんや缶を並べる
                        c=.035+.02*r.random(); [drum(P,m,*((q+c+i*c*2.1,s[3]-.06-c) if o else ((s[0]+s[1])/2,q+c+i*c*2.1)),c,c*(1 if t<.2 else .8),z,z+h,7) for i in range(int(f/(c*2.1))+1)]
                    elif t<.94:                                                   # 箱。表に札
                        P.box(m,*((q,q+f,s[2]+.05,s[3]-.03) if o else (s[0]+.03,s[1]-.03,q,q+f)),z,z+h); P.front(r.choice(("看板_白","看板_黄","看板_赤","看板_白")),q+f*.18,q+f*.82,z+h*.3,z+h*.72,s[3]-.027) if o else 0
                    q+=f+(.012 if k=="本屋" else r.uniform(.015,.05))
        n=max(1,int((b-a-1.6)/1.5)); u0=a+.9
        for i in range(n):
            u=u0+(b-a-1.8)*(i+.5)/n; v=y-1.75; P.box("木" if k in("駄菓子屋","八百屋") else "壁_白",u-.5,u+.5,v-.4,v+.4,z0,.78)
            for j in range(18): q=u-.46+(j%6)*.155; t=v-.36+(j//6)*.25; P.box(r.choice(G),q,q+.13,t,t+.2,.78,.78+r.uniform(.05,.2))
        if k=="クリーニング": [bar(P,"車_銀",(a+.4,Y+e,1.95),(b-.4,Y+e,1.95),.015,4) for e in(.7,1.2)]; [P.box(r.choice(("布_白","布_紺","壁_灰","布_青","壁_茶")),a+.5+.09*i,a+.55+.09*i,Y+e-.22,Y+e+.22,1.0,1.85) for e in(.7,1.2) for i in range(int((b-a-1)/.09))]
def walls(g,H):
    """穴を空けた外の壁"""
    import ireru
    P=g["P"]; x0,x1,y0,y1=(g[i] for i in("x0","x1","y0","y1")); [ireru.holed(P,g["wl"],sd,at,lo,hi,Z0,g["top"],[h for h in H if h[1]==sd]) for sd,at,lo,hi in(("F",y1,x0,x1),("B",y0,x0,x1),("L",x0,y0,y1),("R",x1,y0,y1))]; ireru.reveal(P,H,x0,x1,y0,y1)
def build(P0,l,L):
    """街に建てる"""
    g=make(l,L); P=g["P"]; walls(g,g["shop"]); yard(l,g,L); (inside(g) if L>2 else P.front("店の窓",g["x0"]+.1,g["x1"]-.1,Z0,2.25,g["y1"]-.12)); [P0.poly(m,q) for m,q in P.F+g["frame"]+g["leaf"]+g["glass"]]; return g["x0"]+.5,g["y1"]+.1,g["top"]-.5
def shell(l):
    """散歩アプリへ渡す"""
    import ireru
    g=make(l); P=g["P"]; x0,x1,y0,y1=(g[i] for i in("x0","x1","y0","y1")); keep,_,gl=ireru.split(g["frame"],g["H"],x0,x1,y0,y1); walls(g,g["H"]); yard(l,g); H=g["H"]
    J=ireru.record(P,l,"店",x0,x1,y0,y1,[Z0,Z0+FH],H,l["name"],[2.62,2.45]); J["hinge"].update(how="引き違い",leaves=[[round(x1-ireru.TH-b,3),round(x1-ireru.TH-a,3)] for a,b in g["slide"]]); return ireru.pack(P,l,J,P.F+keep,g["leaf"],g["glass"]+gl)
