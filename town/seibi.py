"""自動車の整備工場「梨野自動車」。昭和48年から。車検の札、上げた車、タイヤの山。まえの2つの口があいていて、中まで歩ける。横に硝子ばりの小さい事務所"""
import math,random
import kit,omote,share,michi,kuruma,nagare,hashira
from michi import bar,drum
F=.05
omote.K.setdefault("ャ",(((.16,.42),(.84,.55),(.66,.32)),((.32,.68),(.54,-.04))))
omote.K.setdefault("動",(((.52,.95),(.10,.88)),((.02,.78),(.56,.78)),((.10,.67),(.48,.67),(.48,.38),(.10,.38),(.10,.67)),((.10,.52),(.48,.52)),((.29,.90),(.29,.10)),((.06,.25),(.52,.25)),((.0,.07),(.56,.12)),((.60,.72),(.98,.72),(.92,.06),(.78,.10)),((.78,.98),(.76,.50),(.56,.02))))
def tire(P,x,y,z,n):
    """重ねたタイヤ"""
    for i in range(n): drum(P,"タイヤ",x,y,.30,.32,z+.2*i,z+.2*i+.1,14,False); drum(P,"タイヤ",x,y,.32,.30,z+.2*i+.1,z+.2*i+.19,14,True)
    k=16; [P.poly("車_銀",[(x+.17*math.cos(math.tau*i/k),y+.17*math.sin(math.tau*i/k),z+.2*n-.004) for i in range(k)])]
def lift(P,x,y,h):
    """2本の柱で車を上げる機械"""
    for s in(-1,1):
        P.box("看板_青",*sorted((x+s*1.45,x+s*1.72)),y-.17,y+.17,F,3.3); P.box("看板_青",*sorted((x+s*1.25,x+s*1.95)),y-.35,y+.35,F,F+.03); P.box("看板_黄",*sorted((x+s*1.30,x+s*1.45)),y-.22,y+.22,h-.12,h+.35,bottom=True); [bar(P,"看板_黄",(x+s*1.36,y+k*.1,h-.04),(x+s*.62,y+k*1.05,h-.04),.045,5) for k in(-1,1)]; [drum(P,"タイヤ",x+s*.62,y+k*1.05,.06,.06,h-.02,h+.05,10) for k in(-1,1)]
    P.box("看板_青",x-1.72,x+1.72,y-.1,y+.1,3.3,3.45,bottom=True)
def make(P,l,w,d,r,L):
    import shisetsu
    r=random.Random("整備"); shisetsu.ground(P,"側溝",-w/2+.1,w/2-.1,-d/2+.1,d/2,.012); o=3.6 if w>13 else 2.8; x1=w/2-.5; x0=-w/2+.5; y1=d/2-(5.0 if d>17 else 3.0); y0=max(-d/2+.7,y1-11); gx=x1-o; H=5.0; n=3 if gx-x0>10.5 else 2; bw=(gx-x0)/n; wl="鉄板_灰"
    for x,s in((x0,-1),(gx,1)): P.side(wl,y0,y1,.9,H,x,s); P.side("側溝",y0,y1,0,.9,x+s*.02,s); P.side("鉄_灰",y0,y1,.9,H,x-s*.04,-s); P.side("側溝",y0,y1,0,.9,x-s*.05,-s)
    P.front(wl,x0,gx,0,H,y0,-1); P.front("鉄_灰",x0,gx,0,H,y0+.04); kit.gable(P,"鉄板_青",wl,x0,gx,y0,y1,H,1.3,.35); q=[(x0,y0,H-.02),(gx,y0,H-.02),(gx,y1,H-.02),(x0,y1,H-.02)]
    P.box("看板_白",x0-.05,gx+.05,y1,y1+.12,3.75,5.0,bottom=True); s="ナシノ自動車"; h=min(.8,(gx-x0-1)/(len(s)*1.06)); c=(x0+gx)/2; omote.text(P,"看板_青",s,c+(len(s)*1.08-.22)*h/2,4.37+h/2,h,y1+.125,gap=.22,bold=.14); P.box("看板_赤",x0-.05,gx+.05,y1+.12,y1+.13,3.75,3.9,bottom=True)
    if L<2: P.front("窓",x0+.4,gx-.4,.1,3.5,y1+.01); P.box("壁_白",gx,x1,y1-4,y1,0,2.9); return
    [P.box("鉄_灰",x0+bw*i-.12,x0+bw*i+.12,y1-.24,y1,0,3.75) for i in range(n+1)]; [P.box("シャッター",x0+bw*i+.12,x0+bw*(i+1)-.12,y1-.18,y1-.12,3.45 if i<n-1 or n==2 else F,3.75,bottom=True) for i in range(n)]
    P.poly("側溝",[(x0,y0,F),(gx,y0,F),(gx,y1,F),(x0,y1,F)]); P.poly("油じみ",[(x0+bw*.3,y0+3,F+.002),(x0+bw*.75,y0+2.6,F+.002),(x0+bw*.8,y0+5,F+.002),(x0+bw*.45,y0+5.6,F+.002)])
    # 事務所
    b=y1-4.4; P.box("壁_白",gx+.02,x1,b,y1,0,.6); P.box("壁_白",gx+.02,x1,b,y1,2.35,2.9,"屋上",bottom=True); P.front("壁_白",gx+.02,x1,.6,2.35,b,-1); P.front("内_白",gx+.02,x1,.6,2.35,b+.03); P.side("壁_白",b,y1,.6,2.35,x1,1); P.side("内_白",b,y1,.6,2.35,x1-.03,-1); P.front("硝子",gx+.05,x1-.05,.6,2.35,y1-.03); [P.box("サッシ",u-.03,u+.03,y1-.06,y1,.6,2.35) for u in(gx+.06,gx+1.0,x1-.05)]; P.box("サッシ",gx+.05,gx+.95,y1,y1+.03,.08,2.2,bottom=True); P.front("窓",gx+.12,gx+.88,.9,2.1,y1+.033)
    P.box("看板_青",gx,x1+.03,y1,y1+.05,2.42,2.82,bottom=True); s="シャケン"; h=min(.3,(o-.5)/(len(s)*.98)); omote.text(P,"看板_白",s,(gx+x1)/2+omote.width(s,h)/2,2.62+h/2,h,y1+.054)
    if L<3: return
    from gakko import jimu,lamp
    share.put(P,"先生の机",jimu,(gx+x1)/2+.3,b+1.5,.05,0); lamp(P,(gx+x1)/2,b+2.2,2.35); [lamp(P,x0+bw*(i+.5),v,3.6,1.3) for i in range(n) for v in(y0+2.5,y0+7.5)]; [[bar(P,"鉄_灰",(x0+bw*(i+.5)+s*.5,v,3.6),(x0+bw*(i+.5)+s*.5,v,H),.008,3) for s in(-1,1)] for i in range(n) for v in(y0+2.5,y0+7.5)]
    [P.box("鉄_灰",x0,gx,v-.06,v+.06,H-.25,H-.05,bottom=True) for v in(y0+2.6,y0+5.4,y0+8.2) if v<y1]
    X=x0+bw*.5; Y=y0+4.6; lift(P,X,Y,1.55); Q=kit.Put(P.M,*P.p(X,Y,0)[:2],math.atan2(P.s,P.c),P.z+1.36); share.MARU["車セダン車_銀"]=36; share.put(Q,"車セダン車_銀",lambda R:kuruma.make(R,"セダン","車_銀"),0,0,0,0)
    kuruma.put(P,"軽ハイト","車_白",x0+bw*1.5,y0+4.8,math.pi,r); drum(P,"看板_赤",X+.1,Y-.4,.11,.11,F,.85,10); drum(P,"看板_黄",X+.1,Y-.4,.26,.30,.85,.98,14,False)
    # 奥の壁: 工具の箱、棚、タイヤ
    P.box("看板_赤",x0+.4,x0+1.2,y0+.1,y0+.6,F,1.15); [P.box("車_銀",x0+.44,x0+1.16,y0+.6,y0+.615,.2+.17*i,.215+.17*i,bottom=True) for i in range(6)]; P.box("木",x0+1.6,x0+bw*1.5,y0+.1,y0+.75,.82,.9,bottom=True); [P.box("鉄_灰",u-.03,u+.03,v-.03,v+.03,F,.82) for u in(x0+1.7,x0+bw*1.5-.1) for v in(y0+.15,y0+.7)]; P.box("鉄",x0+2.0,x0+2.3,y0+.3,y0+.6,.9,1.1); P.box("看板_緑",x0+1.6,x0+bw*1.5,y0+.045,y0+.06,1.25,2.2,bottom=True); [P.box("車_銀",x0+1.75+.17*i,x0+1.79+.17*i,y0+.06,y0+.08,2.05-.15-.05*(i%5),2.08,bottom=True) for i in range(int((bw*1.5-1.9)/.17))]
    for z in(.35,1.15,1.95):
        P.box("鉄_灰",gx-3.0,gx-.1,y0+.1,y0+.75,z-.04,z,bottom=True)
        for i in range(8): share.put(P,"立てたタイヤ",tatetire,gx-2.8+.35*i,y0+.42,z,0)
    [bar(P,"鉄_灰",(u,v,F),(u,v,2.7),.025,4) for u in(gx-3.0,gx-.1) for v in(y0+.12,y0+.72)]
    # 表: 積んだタイヤ、待つ車、のぼり、油のかん
    tire(P,x0+.6,y1+.6,.02,5); tire(P,x0+1.35,y1+.55,.02,3); [drum(P,m,gx-.5,y0+2.0+.65*i,.29,.29,F,.9,14) for i,m in enumerate(("看板_青","看板_赤","鉄_灰"))]
    if d/2-y1>4: [kit.car(P,x1-1.4-2.7*i,d/2-2.7,random.Random(f"整備の車{i}")) for i in range(2 if w>14 else 1)]
    import tenpo; tenpo.nobori(P,x0+2.2,y1+.8,"看板_赤","シャケン",r); P.box("看板_黄",(gx+x1)/2-.4,(gx+x1)/2+.4,y1+.06,y1+.065,2.9,3.3,bottom=True)
def tatetire(P):
    """立てて置いたタイヤ。x の向きに転がらない"""
    import shoubou; shoubou.drum2(P,"タイヤ",-.09,0,.31,.31,.18,1,16); shoubou.drum2(P,"車_銀",-.095,0,.31,.17,.19,1,12)
