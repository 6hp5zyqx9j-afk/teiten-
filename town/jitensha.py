"""自転車屋「サイクル」。通学の子とスクーターの面倒を見る、昭和44年からの店。1階の手前が土間の仕事場で、中まで歩ける。店先に中古の札の付いた自転車が並び、空気入れは、だれでも使ってよい"""
import math,random
import kit,omote,share,michi,ura
from michi import bar,drum
F,C=.06,2.75
def rin(P,x,y,z,r,a=0.,m="タイヤ"):
    """つるした車輪。y を向く"""
    n=20; V=[(math.cos(math.tau*i/n),math.sin(math.tau*i/n)) for i in range(n)]; [bar(P,m,(x+r*p,y,z+r*q),(x+r*u,y,z+r*v),.018,5) for (p,q),(u,v) in zip(V,V[1:]+V[:1])]; [bar(P,"車_銀",(x,y,z),(x+r*math.cos(math.tau*i/9+a),y,z+r*math.sin(math.tau*i/9+a)),.004,3) for i in range(9)] if m=="タイヤ" else None
def make(P,l,w,d,r,L):
    import shisetsu
    r=random.Random("自転車屋"); x0,x1=-w/2+.35,w/2-.35; W=x1-x0; y1=d/2-1.7; y0=max(-d/2+.6,y1-10.5); H1,H=3.05,5.9; wl="壁_クリーム"; ym=max(y0+2.6,y1-5.6); c=0.
    shisetsu.ground(P,"側溝",-w/2+.1,w/2-.1,y1,d/2,.012); P.box("側溝",x0,x1,y0,y1,-.25,F-.003)
    [P.side(wl,y0,y1,0,H,x,o) for x,o in((x0,-1),(x1,1))]; P.front(wl,x0,x1,0,H,y0,-1); P.front(wl,x0,x1,H1,H,y1); kit.gable(P,"屋根_灰",wl,x0,x1,y0,y1,H,1.5,.5)
    n=2 if W>5 else 1; [kit.window(P,x0+W*(i+.5)/n-.85,x0+W*(i+.5)/n+.85,4.0,5.25,y1,1,L) for i in range(n)]
    P.box("看板_黄",x0-.03,x1+.03,y1,y1+.18,2.52,3.35,bottom=True); s="ナシノサイクル"; h=min(.5,(W-.6)/(len(s)*.98)); omote.text(P,"看板_青",s,c+omote.width(s,h)/2,2.93+h/2,h,y1+.184)
    q=[(x0,y1+.18,2.5),(x1,y1+.18,2.5),(x1,y1+1.35,2.2),(x0,y1+1.35,2.2)]; N=max(4,int(W/.45)); [[P.poly(("看板_青","看板_白")[i%2],g[::e]) for e in(1,-1)] for i in range(N) for u,v in((x0+W*i/N,x0+W*(i+1)/N),) for g in([(u,y1+.18,2.5),(v,y1+.18,2.5),(v,y1+1.35,2.2),(u,y1+1.35,2.2)],[(u,y1+1.35,2.2),(v,y1+1.35,2.2),(v,y1+1.35,2.02),(u,y1+1.35,2.02)])]
    if L<2: P.front("窓",x0,x1,0,2.5,y1); return
    # 表の硝子戸4枚。まん中2枚ぶんがあいている
    [P.box(wl,*sorted((a,a+k)),y1-.12,y1,0,2.52) for a,k in((x0,.16),(x1,-.16))]; a,b=x0+.16,x1-.16; g=(b-a)/4; P.box("サッシ",a,b,y1-.1,y1-.02,2.42,2.52,bottom=True)
    for i,y in((0,y1-.04),(0,y1-.08),(3,y1-.04),(3,y1-.08)): u,v=a+g*i,a+g*(i+1); P.front("硝子",u+.05,v-.05,.55,2.36,y); P.box("サッシ",u,v,y-.012,y+.012,F,.55,bottom=True); [P.box("サッシ",p,p+.05,y-.012,y+.012,.55,2.42) for p in(u,v-.05)]; P.box("サッシ",u,v,y-.012,y+.012,2.36,2.42,bottom=True)
    # 中
    lo,hi=x0+.1,x1-.1; t=y1-.12; P.poly("内_白",[(lo,ym,C),(hi,ym,C),(hi,t,C),(lo,t,C)][::-1]); P.front("板壁",lo,hi,F,C,ym); [P.side("板壁",ym,t,F,C,x,o) for x,o in((lo,1),(hi,-1))]; [P.box("看板_白",u-.11,u+.11,(ym+t)/2-.7,(ym+t)/2+.7,C-.06,C,bottom=True) or P.poly("店の灯",[(u-.09,(ym+t)/2-.66,C-.062),(u+.09,(ym+t)/2-.66,C-.062),(u+.09,(ym+t)/2+.66,C-.062),(u-.09,(ym+t)/2+.66,C-.062)][::-1]) for u in(lo+W*.28,hi-W*.28)]
    if L<3: return
    P.box("木",lo+.1,lo+.75,ym+.3,t-1.2,.78,.84,bottom=True); [P.box("木",lo+u-.03,lo+u+.03,y-.03,y+.03,F,.78) for u in(.15,.7) for y in(ym+.35,t-1.25)]      # 仕事の台
    P.box("鉄",lo+.35,lo+.6,t-1.75,t-1.5,.84,1.02); P.box("看板_赤",lo+.2,lo+.6,ym+.5,ym+.75,.84,1.04); [P.box("車_銀",lo+.012,lo+.03,ym+.5+.16*i,ym+.53+.16*i,1.35-.0,1.35+.12+.03*(i%4),bottom=True) for i in range(int((t-ym-1.9)/.16))]; P.box("看板_緑" if r.random()<.5 else "木",lo,lo+.011,ym+.35,t-1.3,1.15,1.8,bottom=True)
    [rin(P,hi-.45-.0,ym+.08+.07*i,1.95,.33,i) for i in range(3)]; [rin(P,hi-1.25,ym+.08+.07*i,1.95,.30,i+.5) for i in range(3)]; [rin(P,lo+1.15+.13*i,ym+.06,2.25,.27,0,"電線") for i in range(4)]
    for z in(.9,1.35): P.box("鉄_灰",lo+1.1,hi-.05,ym,ym+.32,z-.02,z,bottom=True); [P.box(r.choice(omote.GOODS+("段ボール","段ボール")),lo+1.16+.26*i,lo+1.37+.26*i,ym+.05,ym+.28,z,z+r.uniform(.1,.24)) for i in range(int((hi-lo-1.3)/.26))]
    X=c+W*.12; Y=(ym+t)/2-.1; P.box("鉄",X-.3,X+.3,Y-.25,Y+.25,F,.12); bar(P,"鉄",(X,Y,.12),(X,Y,.55),.03,6); Q=kit.Put(P.M,*P.p(X,Y,0)[:2],math.atan2(P.s,P.c),P.z+.42); michi.bike(Q,0,0,.25,r); drum(P,"鉄",X+.95,Y-.5,.16,.18,F,.26,12,False); P.box("布_青",X-.95,X-.55,Y+.3,Y+.62,F,.16)      # 直している1台
    [michi.bike(P,hi-.35-.0,ym+1.1+.55*i,.05,r) for i in range(int((t-ym-1.8)/.55)) if i<3]
    # 店先: 売り物の自転車に札、空気入れ、のぼり
    m=int((W-.9)/.56)
    for i in range(m):
        u=x0+.5+.56*i
        if abs(u-c)<g*.95: continue
        michi.bike(P,u,y1+.72,1.42,r); P.box("看板_黄",u-.09,u+.09,y1+1.02,y1+1.025,.80,1.02,bottom=True); P.front("看板_赤",u-.065,u+.065,.86,.93,y1+1.028)
    u=x0+.22; drum(P,"看板_赤",u,y1+.35,.05,.05,.03,.62,10); bar(P,"車_銀",(u,y1+.35,.62),(u,y1+.35,.86),.012,5); bar(P,"木",(u-.13,y1+.35,.87),(u+.13,y1+.35,.87),.016,6); s="クウキ"; P.box("看板_白",u-.13,u+.13,y1+.01,y1+.02,1.1,1.6,bottom=True); omote.text(P,"看板_赤",s,u+.055,1.56,.13,y1+.023,down=True)
    P.box("木",lo+W*.45,lo+W*.45+.8,ym,ym+.03,F,.88,bottom=True)
