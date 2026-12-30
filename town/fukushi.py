"""老人ホーム「ナシノ園」（平成8年、田だった広い土地の3階建て。どの部屋にも手すりのベランダ）と、給食センター（昭和51年、低地の駐車場だった土地。川端の小学校2つと中学校の分を作る）
   ナシノ園は、玄関、広間、食堂、廊下まで歩ける。給食センターは、荷を出す口が2つあいていて、釜のならぶ調理場まで歩ける"""
import math,random
import kit,omote,share,michi,kuruma,hashira
from michi import bar,drum
from yakuba import F,T,ZC,outer,nakami,shikiri,sofa,tokei,uekibachi
def kurumaisu(P):
    """車いす"""
    for o in(-1,1):
        O=[(o*.28,-.05+.3*math.cos(math.tau*i/16),.3+.3*math.sin(math.tau*i/16)) for i in range(17)]; [bar(P,"タイヤ",a,b,.014,4) for a,b in zip(O,O[1:])]; [bar(P,"車_銀",(o*.28,-.05,.3),O[i],.004,3) for i in range(0,16,2)]; bar(P,"車_銀",(o*.24,-.28,.45),(o*.24,-.32,.92),.013,5); bar(P,"車_銀",(o*.24,-.28,.45),(o*.24,.28,.45),.013,5); bar(P,"車_銀",(o*.24,.28,.45),(o*.2,.42,.12),.013,5); bar(P,"鉄",(o*.24,-.32,.9),(o*.24,-.42,.9),.016,5); drum(P,"タイヤ",o*.24,.3,.02,.02,.0,.14,6); P.box("鉄",*sorted((o*.12,o*.24)),.38,.5,.09,.11,bottom=True); P.box("鉄",o*.24-.02,o*.24+.02,-.2,.15,.64,.67,bottom=True)
    P.box("布_紺",-.22,.22,-.24,.22,.44,.48,bottom=True); P.box("布_紺",-.22,.22,-.30,-.27,.5,.9,bottom=True)
def shokutaku(P): P.box("木",-.8,.8,-.45,.45,.68,.72,bottom=True); [P.box("木",a*.72-.03,a*.72+.03,b*.37-.03,b*.37+.03,0,.68) for a in(-1,1) for b in(-1,1)]
def isu(P): P.box("布_桃",-.21,.21,-.2,.2,.38,.43,bottom=True); P.box("木",-.21,.21,-.23,-.19,.55,.82,bottom=True); [P.box("木",a*.18-.018,a*.18+.018,b*.17-.018,b*.17+.018,0,.38 if b>0 else .82) for a in(-1,1) for b in(-1,1)]
def en(P,l,w,d,r,L):
    import shisetsu; from gakko import lamp; r=random.Random("ナシノ園"); W=min(w-6,38); D=min(d-15,13); x0,x1=-W/2,W/2; y1=d/2-10; y0=y1-D; fh=3.3; H=3*fh+.3; O="壁_クリーム"; dx=x0+W*.32; g=3.1
    shisetsu.ground(P,"歩道",-w/2+.2,w/2-.2,y1,d/2,.012); shisetsu.ground(P,"砕石",-w/2+.2,w/2-.2,-d/2+.2,y1,.010)
    U=[]; u=x0+.5
    while u+g<=x1-.4: U.append(u); u+=g
    fr=[(a+.4,a+g-.4,.35,2.4) for a in U if a+g<dx-1.9 or a>dx+1.9]; outer(P,L,x0,x1,y0,y1,fh+.1,O,(dx-1.4,dx+1.4),fr,[(a+.7,a+g-.7,1.,2.2) for a in U],[(y0+D*.4,y0+D*.6,1.,2.3)],[(y0+D*.4,y0+D*.6,1.,2.3)])
    P.box(O,x0-T,x1+T,y0-T,y1+T,fh+.1,H,"屋上"); [P.box("側溝",*q,H-.02,H+.7) for q in((x0-T,x1+T,y1,y1+T),(x0-T,x1+T,y0-T,y0),(x0-T,x0,y0,y1),(x1,x1+T,y0,y1))]; P.box(O,dx-2.6,dx+2.6,y0+1,y0+5,H,H+2.7,"屋上")
    for f in(1,2):
        z=fh*f+.1
        for a in U:
            P.box("サッシ",a+.35,a+g-.35,y1+T,y1+T+.03,z+.12,z+2.3,bottom=True); P.front("カーテン_白" if r.random()<.4 else "窓",a+.42,a+g/2-.02,z+.18,z+2.24,y1+T+.032); P.front("カーテン_白" if r.random()<.25 else "窓",a+g/2+.02,a+g-.42,z+.18,z+2.24,y1+T+.032); P.front("窓",a+.7,a+g-.7,z+.95,z+2.15,y0-T-.01,-1)
            if L>=2: P.box("側溝",a-.05,a+.05,y1+T,y1+1.5,z,z+2.6,bottom=True)
        P.box("側溝",x0+.45,U[-1]+g+.05,y1+T,y1+1.55,z-.18,z,bottom=True)
        if L>=2:
            for z2 in(z+.12,z+1.08): bar(P,"木" if z2>z+1 else "鉄_灰",(x0+.5,y1+1.5,z2),(U[-1]+g,y1+1.5,z2),.03,5)
            if L>=3: [bar(P,"鉄_灰",(x0+.5+.14*i,y1+1.5,z+.12),(x0+.5+.14*i,y1+1.5,z+1.08),.008,3) for i in range(int((U[-1]+g-x0-.5)/.14))]; [r.random()<.35 and (bar(P,"車_銀",(a+.4,y1+1.0,z+1.7),(a+g-.4,y1+1.0,z+1.7),.012,4),[P.box(r.choice(("布_白","布_桃","布_青","布_黄")),a+.6+.55*i,a+1.0+.55*i,y1+.99,y1+1.01,z+1.05,z+1.7,bottom=True) for i in range(r.randint(1,4))]) for a in U]
            else: P.front("鉄_灰",x0+.5,U[-1]+g,z+.3,z+.9,y1+1.5)
    # 車よせの屋根
    P.box("側溝",dx-4,dx+4,y1+T,y1+7.2,3.05,3.4,"屋上",bottom=True); [P.box("タイル_茶",u-.28,u+.28,y1+6.2,y1+6.76,0,3.05) for u in(dx-3.4,dx+3.4)]; s="ナシノエン"; h=.5; P.box("壁_白",dx-1.9,dx+1.9,y1+6.9,y1+7.05,3.4,4.15); omote.text(P,"布_青",s,dx+omote.width(s,h)/2,4.02,h,y1+7.054,bold=.14)
    if L<2: return
    kuruma.put(P,"軽ハイト","車_白",dx+.4,y1+4.0,math.pi/2,r); [kit.car(P,x1-2-2.7*i,d/2-3.4,random.Random(f"園の車{i}")) for i in range(3)]; [kit.car(P,x0+2+2.7*i,d/2-3.4,random.Random(f"園の車左{i}")) for i in range(1)]; michi.pots(P,dx-3.2,dx-1.7,y1+.7,r)
    if L<3: return
    a,b=x0,x1; nakami(P,a,b,y0,y1); yr=y0+4.6; shikiri(P,"y",yr,a+T,b-T,[(dx-1.1,dx+1.1),(dx+4,dx+5.2),(b-3,b-1.8),(a+2,a+3.2)]); xs=dx+7.; shikiri(P,"x",xs,yr,y1-T,[(yr+1.,yr+2.6)]); xo=dx-3.2; shikiri(P,"x",xo,yr,y1-T,[(yr+.5,yr+1.5)])
    [lamp(P,x,y,F+ZC,1.2) for x in(dx-1.6,dx+1.6,dx+5) for y in(yr+1.6,y1-1.8)]; [lamp(P,x,y,F+ZC,1.2) for x in(xs+2.5,xs+6.5,b-2) if x<b-1 for y in(yr+2,y1-2)]; [lamp(P,x,(y0+yr)/2+.9,F+ZC,1.) for x in(a+3,dx-4,dx,dx+5,b-4)]
    P.box("木",dx+2.4,dx+3.0,yr+.8,yr+3.6,F,1.05); P.box("看板_白",dx+2.3,dx+3.1,yr+.7,yr+3.7,1.05,1.09,bottom=True); share.put(P,"園のソファ",sofa("布_桃",1.8),dx-1.9,yr+.7,F,0); share.put(P,"車いす",kurumaisu,dx-2.4,y1-1.4,F,.5); share.put(P,"車いす",kurumaisu,dx-1.6,y1-1.3,F,.3); share.put(P,"植木鉢",uekibachi,dx+1.9,y1-.8,F)
    yk=yr-1.9; P.box("内_白",a+T,b-T,yk-.05,yk+.05,F,F+ZC); u=a+1.2                                              # 廊下と部屋の戸。手すり
    while u<b-1.5: P.box("木",u,u+1.1,yk+.05,yk+.08,F,2.1); P.front("看板_白",u+1.2,u+1.42,1.5,1.62,yk+.055); u+=3.1
    [bar(P,"木",(a+.3,yk+.12,.85),(b-.3,yk+.12,.85),.025,6)]
    for x in[xs+1.6+2.7*i for i in range(6)]:
        for y in(yr+1.9,y1-2.2):
            if x<b-1.2: share.put(P,"園の食卓",shokutaku,x,y,F); [share.put(P,"園のいす",isu,x+q,y+e*.72,F,math.pi if e>0 else 0) for q in(-.4,.4) for e in(-1,1)]
    P.box("鉄",b-T-.1,b-T,yr+3.0,yr+4.2,1.2,1.9,bottom=True)
def kama(P):
    """大きな回転釜"""
    drum(P,"車_銀",0,0,.35,.62,.45,.8,22,False); drum(P,"車_銀",0,0,.62,.66,.8,1.0,22,False); drum(P,"車_銀",0,0,.60,.40,.98,.7,22,False); drum(P,"鉄_灰",0,0,.42,.42,.70,.72,22); [P.box("鉄_灰",o*.82-.08,o*.82+.08,-.12,.12,0,1.05) for o in(-1,1)]; [bar(P,"鉄_灰",(o*.62,0,.9),(o*.8,0,.9),.04,6) for o in(-1,1)]
def kyushoku(P,l,w,d,r,L):
    import shisetsu; from gakko import lamp; from yuya import wall,sash; r=random.Random("給食"); W=min(w-2.4,24); D=min(d-9.5,16); x0,x1=-W/2,W/2; y0=-d/2+1; y1=y0+D; H=5.2; O="壁_白"; z0=.75; B=[(x0+1.2+3.6*i,x0+3.9+3.6*i) for i in range(2)]; dx=x1-2.0; g="硝子" if L>2 else "窓_昼"
    shisetsu.ground(P,"道_古い",-w/2+.1,w/2-.1,-d/2+.1,d/2,.010); P.box("側溝",x0,x1,y0,y1,-.2,z0-.004); wi=(x0+8.6,dx-1.2,z0+1.,z0+2.2)
    wall(P,"y",y1,x0,x1,0,H,[(a,b,z0,z0+2.8) for a,b in B]+[(dx-.5,dx+.5,z0,z0+2.1)]+([wi] if wi[1]>wi[0]+1 else []),O,"内_白",T,"サッシ"); wall(P,"y",y0,x0,x1,0,H,[(x0+2+3*i,x0+4+3*i,z0+1.4,z0+2.4) for i in range(int((W-3)/3))],"内_白",O,T,"サッシ"); [wall(P,"x",x,y0,y1,0,H,[],*(("内_白",O) if o<0 else (O,"内_白")),T) for x,o in((x0,-1),(x1,1))]; [P.box(O,*sorted((x,x+o*T)),*sorted((y,y+k*T)),0,H) for x,o in((x0,-1),(x1,1)) for y,k in((y0,-1),(y1,1))]
    wi[1]>wi[0]+1 and sash(P,"y",y1,*wi,g,max(2,round((wi[1]-wi[0])/1.3)),"サッシ"); [sash(P,"y",y0,x0+2+3*i,x0+4+3*i,z0+1.4,z0+2.4,"すりガラス",2,"サッシ") for i in range(int((W-3)/3))]
    kit.gable(P,"鉄板_青",O,x0-.2,x1+.2,y0-.2,y1+.2,H,1.2,.3) if W<D else P.box("鉄板_青",x0-.3,x1+.3,y0-.3,y1+.3,H,H+.35,"屋上",bottom=True); P.box("看板_緑",x0-T,x1+T,y1+T,y1+T+.02,H-.75,H-.55,bottom=True)
    s="キュウショクセンター"; ok=all(c in omote.K for c in s); s=s if ok else "ナシノ"; h=.42; omote.text(P,"看板_青",s,(x0+x1)/2+omote.width(s,h)/2,H-.07,h,y1+T+.03,bold=.14)
    [P.box("鉄_灰",a-.2,b+.2,y1+T,y1+1.6,z0+3.0,z0+3.15,bottom=True) for a,b in B]; P.box("側溝",B[0][0]-.4,B[1][1]+.4,y1+T,y1+1.3,0,z0-.003); [P.box("タイヤ",a+.1+q,a+.35+q,y1+1.3,y1+1.4,.3,z0-.05,bottom=True) for a,b in B for q in(0,2.25)]; n=4; [P.box("側溝",dx-.8,dx+.8,y1+T,y1+.4+.3*(n-i),0,z0*(i+1)/n-.003) for i in range(n)]
    # 屋根の太い排気の管、ボイラーのえんとつ
    for i in range(3): x=x0+W*(.25+.25*i); P.box("室外機",x-.5,x+.5,y0+3,y0+5,H+.35,H+1.5); drum(P,"車_銀",x,y0+4,.32,.32,H+1.5,H+2.4,14); drum(P,"車_銀",x,y0+4,.5,.1,H+2.5,H+2.8,14)
    drum(P,"車_銀",x1-1,y0+1.2,.28,.28,H,H+6,14); [bar(P,"鉄_灰",(x1-1,y0+1.2,H+4),(x1-1+a,y0+1.2+b,H+.3),.01,3) for a,b in((-2.5,0),(0,3))]
    if L<2: return
    kuruma.put(P,"軽ハイト","車_白",(B[0][0]+B[0][1])/2,y1+3.9,math.pi,r); [kit.car(P,x1-1.6-2.7*i,d/2-2.8,random.Random(f"給食の車{i}")) for i in range(2)] if d/2-y1>7 else 0
    if L<3: return
    q=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)]; P.poly("浴室床",q); P.poly("内_白",[(x,y,z0+3.6) for x,y,_ in q][::-1]); [lamp(P,x,y,z0+3.6,1.3) for x in[x0+2+3.4*i for i in range(int((W-2)/3.4))] for y in(y0+3,y0+7.5,y1-2)]
    for i in range(int((W-5)/2.4)): share.put(P,"回転釜",kama,x0+2.2+2.4*i,y0+2.2,z0); P.box("室外機",x0+1.5+2.4*i,x0+2.9+2.4*i,y0+.8,y0+3.2,z0+2.6,z0+3.0,bottom=True)
    for i in range(int((W-4)/3)): x=x0+2.5+3*i; P.box("車_銀",x-1.1,x+1.1,y0+5.6,y0+6.5,z0+.8,z0+.85,bottom=True); P.box("車_銀",x-1.05,x+1.05,y0+5.65,y0+6.45,z0+.2,z0+.23,bottom=True); [bar(P,"車_銀",(x+a*1.05,y0+6.05+b*.4,z0),(x+a*1.05,y0+6.05+b*.4,z0+.8),.02,5) for a in(-1,1) for b in(-1,1)]; [drum(P,"車_銀",x-.7+.5*j,y0+6.05,.17,.19,z0+.85,z0+1.2,14) for j in range(4) if (i+j)%3]
    for i,(a,b) in enumerate(B):                                             # 学校へ送る、かごの台車
        for j in range(2): x=a+.6+1.3*j; y=y1-1.6; [bar(P,"車_銀",(x+u*.4,y+v*.3,z0+.12),(x+u*.4,y+v*.3,z0+1.6),.014,4) for u in(-1,1) for v in(-1,1)]; [P.box("車_銀",x-.42,x+.42,y-.32,y+.32,z0+z,z0+z+.02,bottom=True) for z in(.15,.6,1.05,1.5)]; [P.box(r.choice(("看板_黄","箱_青","看板_白")),x-.38+.4*k,x-.02+.4*k,y-.28,y+.28,z0+z+.02,z0+z+.3) for k in(0,1) for z in(.15,.6,1.05) if r.random()<.8]
