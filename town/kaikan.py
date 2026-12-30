"""町内会館。旧い町ごとに1つある、平屋の集会所。畳の広間と台所と、物置。祭りのたいこ、折りたたみの机、まわし板をしまう。玄関の戸が半分あいていて、土間と広間の手前まで見える"""
import math,random
import kit,omote,share,michi,ie,hashira
from michi import bar,drum
from yakuba import F,T
def make(P,l,w,d,r,L):
    import shisetsu; from yuya import wall,sash
    n=l.get("name") or "ネギシカイカン"; r=random.Random(n); W=min(w-1.4,9.5); D=min(d-3.6,7.6); x0,x1=-W/2,W/2; y1=d/2-2.6; y0=y1-D; h=3.05; O=("壁_クリーム","壁_白","壁_灰","壁_クリーム")[r.randrange(4)]; ro=r.choice(("屋根_灰","屋根_灰","鉄板_青","鉄板_緑")); dx=x1-1.7; g="硝子"; fz=.42; ce=2.75
    shisetsu.ground(P,"砕石",-w/2+.1,w/2-.1,-d/2+.1,d/2,.010); P.box("基礎",x0-.04,x1+.04,y0-.04,y1+.04,-.2,.36); hd=(dx-.9,dx+.9,.08,2.25); wi=[(x0+.6,dx-1.5,.75,2.2)]
    wall(P,"y",y1,x0,x1,.0,h,[hd]+wi,O,"内_白",T,"サッシ"); wall(P,"y",y0,x0,x1,0,h,[(x0+.8,x0+2.6,1.1,2.1)],"内_白",O,T,"サッシ"); wall(P,"x",x0,y0,y1,0,h,[(y0+1.2,y1-1.6,.75,2.2)],"内_白",O,T,"サッシ"); wall(P,"x",x1,y0,y1,0,h,[],O,"内_白",T); [P.box(O,*sorted((x,x+o*T)),*sorted((y,y+k*T)),0,h) for x,o in((x0,-1),(x1,1)) for y,k in((y0,-1),(y1,1))]
    a,b,s,t=wi[0]; sash(P,"y",y1,a,b,s,t,g if L>2 else "窓_昼",3,"サッシ"); sash(P,"x",x0,y0+1.2,y1-1.6,.75,2.2,g if L>2 else "窓_昼",2,"サッシ"); sash(P,"y",y0,x0+.8,x0+2.6,1.1,2.1,"すりガラス",2,"サッシ"); sash(P,"y",y1+.03,dx,dx+.88,.1,2.25,"すりガラス",1,"サッシ")
    if L>2 and ro=="屋根_灰": ie.roof(P,"寄棟",ro,x0,x1,y0,y1,h,1.6,random.Random(4),.6)
    kit.hip(P,ro,x0,x1,y0,y1,h-(.03 if L>2 and ro=="屋根_灰" else 0),1.6 if ro=="屋根_灰" else 1.2,.55); P.poly(ro,[(dx-1.4,y1+T,2.72),(dx+1.4,y1+T,2.72),(dx+1.4,y1+1.35,2.42),(dx-1.4,y1+1.35,2.42)][::-1]); P.poly("木",[(dx-1.4,y1+T,2.68),(dx+1.4,y1+T,2.68),(dx+1.4,y1+1.35,2.38),(dx-1.4,y1+1.35,2.38)]); [P.box("木",dx+u-.05,dx+u+.05,y1+1.15,y1+1.25,0,2.42) for u in(-1.25,1.25)]; P.box("側溝",dx-1.3,dx+1.3,y1+T,y1+1.3,0,.08)
    if L<2: return
    P.box("木",dx+1.0,dx+1.28,y1+T,y1+T+.03,.95,2.2,bottom=True); k=min(.17,1.15/(len(n)*1.12)); omote.text(P,"看板_白",n,dx+1.14+k*.43,2.12,k,y1+T+.032,down=True)
    # 前庭: 掲示板、物置（みこしと祭りの道具）、消火の箱
    X=x0+.2; [bar(P,"鉄_灰",(X+u,d/2-.7,0),(X+u,d/2-.7,2.0),.03,5) for u in(0,1.9)]; P.box("木",X-.05,X+1.95,d/2-.74,d/2-.68,.85,1.85,bottom=True); P.box("鉄板_緑",X-.12,X+2.02,d/2-.86,d/2-.5,1.98,2.05,bottom=True); [P.box(m,X+.08+.46*i,X+.46+.46*i,d/2-.68,d/2-.675,1.0+.1*(i%2),1.65,bottom=True) for i,m in enumerate(("看板_白","布_黄","看板_白","布_桃"))]
    if w-W>4: P.box("鉄板_緑",x1+.6,x1+2.7,y0+.4,y0+2.4,.05,2.3); P.box("鉄_灰",x1+1.64,x1+1.66,y0+2.4,y0+2.42,.1,2.2,bottom=True)
    michi.pots(P,x0+.5,x0+2.4,y1+.5,r) if L>=3 else 0
    if L<3: return
    lo,hi,b_,t_=x0+T,x1-T,y0+T,y1-T; q=[(lo,b_),(hi,b_),(hi,t_),(lo,t_)]; P.poly("内_白",[(*p,ce) for p in q][::-1]); ex=dx-1.15; ye=y1-1.6
    P.poly("側溝",[(ex,ye,.1),(hi,ye,.1),(hi,t_,.1),(ex,t_,.1)]); P.poly("板_脱衣",[(ex,b_,fz),(hi,b_,fz),(hi,ye,fz),(ex,ye,fz)]); P.front("木",ex,hi,.1,fz,ye); P.side("木",ye,t_,.1,fz,ex,1); P.poly("畳",[(lo,b_,fz),(ex,b_,fz),(ex,t_,fz),(lo,t_,fz)])      # 土間、板の間、畳
    m=int((ex-lo)/.91); [P.poly("葉_暗",[(lo+.91*i-.018,b_,fz+.003),(lo+.91*i+.018,b_,fz+.003),(lo+.91*i+.018,t_,fz+.003),(lo+.91*i-.018,t_,fz+.003)]) for i in range(1,m+1)]
    yk=b_+1.9; P.box("内_白",ex-.04,ex+.04,b_,yk,fz,ce); P.box("内_白",lo,ex,yk-.04,yk+.04,fz,ce); [P.box("木",u,u+.03,yk+.04,yk+.06,fz,2.3) for u in(lo+.3,lo+1.9,lo+3.5) if u<ex]; [P.front("カーテン_白",lo+.36+1.6*i,lo+1.88+1.6*i,fz+.05,2.25,yk+.045) for i in range(int((ex-lo-.3)/1.6))]; P.box("木",lo+.3,ex-.1,yk+.04,yk+.065,2.27,2.33,bottom=True)      # 奥の台所との、ふすま
    from gakko import lamp; lamp(P,(lo+ex)/2,(yk+t_)/2,ce); lamp(P,dx,(b_+ye)/2,ce,.9)
    [share.put(P,"座り机",zatsukue,(lo+ex)/2,yk+1.3+1.15*i,fz) for i in range(2) if yk+1.3+1.15*i<t_-.6]; [P.box(("布_紺","箱_赤")[(i+j)%2],lo+.12,lo+.65,t_-1.0-.0,t_-.45,fz+.07*i,fz+.065+.07*i) for i in range(9) for j in(0,)]
    drum(P,"木",dx+.5,b_+1.0,.36,.42,fz+.35,fz+.75,18,False); drum(P,"木",dx+.5,b_+1.0,.42,.36,fz+.75,fz+1.15,18); drum(P,"布_白",dx+.5,b_+1.0,.34,.34,fz+1.15,fz+1.16,18); [bar(P,"木",(dx+.5+u,b_+1.0+v,fz),(dx+.5-u*.4,b_+1.0-v*.4,fz+.5),.03,5) for u in(-.35,.35) for v in(-.3,.3)]      # 祭りのたいこ
    P.box("木",ex+.05,ex+.4,ye+.2,t_-.2,.1,.95); [P.side("鼻_茶",ye+.24+.3*i,ye+.50+.3*i,.16+.26*j,.38+.26*j,ex+.402,1) for i in range(int((t_-ye-.4)/.3)) for j in range(3)]; [P.box(("布_桃","布_青")[i%2],dx-.5+.3*i,dx-.28+.3*i,ye+.1,ye+.36,.1,.16) for i in range(4)]
    P.box("木",hi-.03,hi,ye-2.2,ye-.3,1.4,2.2,bottom=True); [P.side("看板_白",ye-2.1+.2*i,ye-1.96+.2*i,1.5,2.12,hi-.033,-1) for i in range(9)]      # 役の名札
def zatsukue(P): P.box("木",-.9,.9,-.23,.23,.30,.33,bottom=True); [bar(P,"鉄_灰",(u*.75,v*.18,0),(u*.75,v*.18,.30),.014,5) for u in(-1,1) for v in(-1,1)]
