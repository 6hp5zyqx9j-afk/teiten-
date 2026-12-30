"""学習塾「ナシノゼミ」。平成4年、商店の土地に建った2階建て。1階は受付と教室で、中まで歩ける。2階も教室。硝子に、合格の紙と夏期講習の紙
   タクシーの営業所「ナシノタクシー」。昭和38年から。駅前の駐車場だった土地。屋根つきの車庫に車が3台、わきに無線の部屋、2階は運転手の寝る部屋"""
import math,random
import kit,omote,share,michi,kuruma,hashira
from michi import bar,drum
from yakuba import F,T
from yuya import wall,sash
omote.K.setdefault("ゼ",omote.K["セ"]+omote.T) if "セ" in omote.K else None
def nagatsukue(P): P.box("木",-.75,.75,-.21,.21,.67,.70,bottom=True); P.box("鉄_灰",-.7,.7,-.17,.17,.53,.545,bottom=True); [(bar(P,"鉄_灰",(o*.66,-.18,.02),(o*.66,.18,.02),.016,5),bar(P,"鉄_灰",(o*.66,0,.02),(o*.66,0,.67),.018,5)) for o in(-1,1)]
def isu(P): P.box("布_紺",-.2,.2,-.19,.19,.41,.45,bottom=True); P.box("布_紺",-.19,.19,-.21,-.18,.6,.8,bottom=True); [bar(P,"車_銀",(a*.17,b*.17,0),(a*.17,b*.17-(.03 if b<0 else 0),.41 if b>0 else .78),.011,4) for a in(-1,1) for b in(-1,1)]
def make(P,l,w,d,r,L):
    import shisetsu; r=random.Random("ゼミ"); W=min(w-.7,9.2); D=min(d-2.4,9.5); x0,x1=-W/2,W/2; y1=d/2-1.9; y0=y1-D; h=3.05; H=6.5; O="壁_白"; dx=x1-1.15; g="硝子" if L>2 else "窓_昼"; shisetsu.ground(P,"歩道",-w/2+.1,w/2-.1,-d/2+.1,d/2,.012)
    hd=(dx-.85,dx+.85,F,2.3); a,b=x0+.45,dx-1.35; wall(P,"y",y1,x0,x1,0,h,[hd,(a,b,.7,2.4)],O,"内_白",T,"サッシ"); wall(P,"y",y0,x0,x1,0,h,[(x0+1,x0+2.6,1.1,2.1)],"内_白",O,T,"サッシ"); [wall(P,"x",x,y0,y1,0,h,[],*(("内_白",O) if o<0 else (O,"内_白")),T) for x,o in((x0,-1),(x1,1))]; [P.box(O,*sorted((x,x+o*T)),*sorted((y,y+k*T)),0,h) for x,o in((x0,-1),(x1,1)) for y,k in((y0,-1),(y1,1))]
    sash(P,"y",y1,a,b,.7,2.4,g,3,"サッシ"); sash(P,"y",y0,x0+1,x0+2.6,1.1,2.1,"すりガラス",2,"サッシ"); sash(P,"y",y1+.02,dx-.85,dx,F,2.3,g,1,"サッシ")
    P.box(O,x0-T,x1+T,y0-T,y1+T,h,H,"屋上"); kit.rim(P,x0-T,x1+T,y0-T,y1+T,H,.35) if hasattr(kit,"rim") else None; n=3; k=(W-.8)/n
    for i in range(n): u=x0+.4+k*i; P.box("サッシ",u+.12,u+k-.12,y1+T,y1+T+.04,4.15,5.75,bottom=True); P.front("窓",u+.17,u+k/2-.02,4.2,5.7,y1+T+.042); P.front("窓",u+k/2+.02,u+k-.17,4.2,5.7,y1+T+.042)
    P.box("布_青",x0-T,x1+T,y1+T,y1+T+.1,3.0,3.95,bottom=True); s="ナシノゼミ"; q=.66; omote.text(P,"看板_白",s,x1-.35,3.80,q,y1+T+.104,bold=.15); P.box("看板_黄",x0-T,x1+T,y1+T+.1,y1+T+.11,3.03,3.11,bottom=True)
    if L<2: return
    P.box("看板灯_白",x0-T-.55,x0-T-.05,y1-.32,y1-.12,3.2,6.1,bottom=True); [omote.text(at,"布_青",s,.2,5.95,.42,.101,down=True,bold=.13) for at in(kit.Put(P.M,*P.p(x0-T-.3,y1-.22,0)[:2],math.atan2(P.s,P.c)+v,P.z) for v in(0,math.pi))]
    # 硝子の内がわの紙: 合格、講習
    for i in range(5): u=a+.12+(b-a-.4)*i/4.6; P.front("看板_赤" if i%2==0 else "看板_白",u,u+.36,1.95-.9*(i%3==1),2.36-.9*(i%3==1),y1+.012); omote.text(P,"看板_白" if i%2==0 else "看板_赤",("ゴウカク" if all(c in omote.K for c in "ゴウカク") else "ナシノ")[:4],u+.335,2.24-.9*(i%3==1),.085,y1+.015,bold=.12)
    if L<3: return
    lo,hi,b_,t_=x0+.005,x1-.005,y0+.005,y1-.005; q=[(lo,b_),(hi,b_),(hi,t_),(lo,t_)]; P.poly("床_診" if "床_診" in __import__("build").C else "側溝",[(*p,F) for p in q]); P.poly("内_白",[(*p,h-.02) for p in q][::-1]); from gakko import lamp
    xc=dx-1.2; P.box("内_白",xc-.05,xc+.05,b_,y1-2.3,F,h); P.box("木",xc+.05,hi-.9,y1-3.5,y1-3.05,F,1.05); P.box("看板_白",xc+.35,xc+.6,y1-3.4,y1-3.15,1.05,1.35)      # 教室とのしきり、受付
    P.box("木",hi-.36,hi,y1-2.9,y1-.6,F,1.1); [P.side(r.choice(("布_紺","看板_赤","看板_白","布_青")),y1-2.85+.27*i,y1-2.62+.27*i,.15+.3*j,.32+.3*j,hi-.363,-1) for i in range(8) for j in range(3)]
    P.box("葉_暗",lo+.5,xc-.5,b_,b_+.04,.95,2.15,bottom=True); P.box("木",lo+.45,xc-.45,b_+.04,b_+.1,.9,.95,bottom=True); P.box("車_銀",(lo+xc)/2-.4,(lo+xc)/2+.4,b_+.55,b_+.95,F,1.0); c=(lo+xc)/2; m=max(1,int((xc-lo-.5)/1.75)); y=b_+1.9
    while y<t_-.7: [(share.put(P,"塾の長机",nagatsukue,lo+(xc-lo)*(i+.5)/m,y,F,0),[share.put(P,"塾のいす",isu,lo+(xc-lo)*(i+.5)/m+e,y+.42,F,math.pi) for e in(-.36,.36)]) for i in range(m)]; y+=1.15
    [lamp(P,lo+(xc-lo)*(i+.5)/2,v,h-.02,1.) for i in range(2) for v in(b_+1.8,b_+4.8)]; lamp(P,dx,y1-1.6,h-.02,.8); [P.side("看板_白" if i%2 else "布_黄",y1-5.4+.5*i,y1-5.0+.5*i,1.3,1.86,lo+.006,1) for i in range(8) if y1-5.4+.5*i>b_+.2]
    [michi.bike(P,x0+.9+.62*i,y1+.95,1.5+.05*(i%3),r) for i in range(4)]
def takushi(P,m,x,y,a,k):
    """屋根に行灯をのせたセダン"""
    share.MARU["タクシー"+m]=36; share.put(P,"タクシー"+m,lambda Q:(kuruma.make(Q,"セダン",m),Q.box("鉄",-.2,.2,-.12,.12,1.43,1.47),Q.box("看板灯_黄",-.17,.17,-.09,.09,1.47,1.62)),x,y,.012,a)
def eigyousho(P,l,w,d,r,L):
    import shisetsu; r=random.Random("タクシー"); shisetsu.ground(P,"側溝",-w/2+.1,w/2-.1,-d/2+.1,d/2,.012); x1=w/2-.5; x0=x1-4.2; y0=-d/2+.6; y1=y0+min(d-4.5,8); O="壁_クリーム"; h=2.9; dx=x0+.85
    wall(P,"y",y1,x0,x1,0,h,[(dx-.45,dx+.45,F,2.1),(dx+.75,x1-.3,.95,2.1)],O,"内_白",T,"サッシ"); wall(P,"x",x0,y0,y1,0,h,[(y1-3.2,y1-1.0,.95,2.1)],"内_白",O,T,"サッシ"); wall(P,"x",x1,y0,y1,0,h,[],O,"内_白",T); wall(P,"y",y0,x0,x1,0,h,[],"内_白",O,T); [P.box(O,*sorted((x,x+o*T)),*sorted((y,y+k*T)),0,h) for x,o in((x0,-1),(x1,1)) for y,k in((y0,-1),(y1,1))]
    g="硝子" if L>2 else "窓_昼"; sash(P,"y",y1,dx+.75,x1-.3,.95,2.1,g,2,"サッシ"); sash(P,"x",x0,y1-3.2,y1-1.0,.95,2.1,g,2,"サッシ"); P.box(O,x0-T,x1+T,y0-T,y1+T,h,5.7,"屋上"); P.box("側溝",x0-T-.05,x1+T+.05,y0-T-.05,y1+T+.05,5.7,5.8,bottom=True)
    P.box("サッシ",x0+1.0,x1-1.0,y1+T,y1+T+.04,3.75,4.95,bottom=True); P.front("カーテン_白",x0+1.05,(x0+x1)/2-.02,3.8,4.9,y1+T+.042); P.front("窓",(x0+x1)/2+.02,x1-1.05,3.8,4.9,y1+T+.042)
    a=-w/2+.5; b=x0-T-.25; yb=y0; yf=min(d/2-3.6,y0+9); q=[(a,yb,2.7),(b,yb,2.7),(b,yf,3.25),(a,yf,3.25)]; P.poly("鉄板_青",q); P.poly("鉄_灰",[(x,y,z-.06) for x,y,z in q][::-1]); P.box("看板_黄",a,b,yf,yf+.1,3.0,3.75,bottom=True); s="ナシノタクシー"; k=min(.56,(b-a-.4)/(len(s)*.98)); omote.text(P,"看板_赤",s,(a+b)/2+omote.width(s,k)/2,3.375+k/2,k,yf+.104,bold=.15); [P.box("鉄_灰",x-.05,x+.05,y-.05,y+.05,0,2.7+.55*(y-yb)/(yf-yb)) for x in(a+.1,(a+b)/2,b-.1) for y in(yb+.1,yf-.15)]; P.front("鉄板_灰",a,b,0,2.65,yb)
    if L<2: return
    n=max(2,int((b-a)/2.7)); [takushi(P,("車_黒","看板_緑","看板_緑")[i%3],a+(b-a)*(i+.5)/n,yb+3.4,0,i) for i in range(n)]; [P.poly("線",[(u-.05,yb+.6,.016),(u+.05,yb+.6,.016),(u+.05,yb+5.6,.016),(u-.05,yb+5.6,.016)]) for i in range(1,n) for u in(a+(b-a)*i/n,) if "線" in __import__("build").C]
    takushi(P,"車_黒",x0+1.0,d/2-2.6,math.pi/2,9) if d/2-y1>4 else 0
    bar(P,"鉄_灰",(x1-.6,y0+.6,5.8),(x1-.6,y0+.6,11.5),.035,6); [bar(P,"鉄_灰",(x1-.6,y0+.6,11.4),(x1-.6+.8*math.cos(i*2.094),y0+.6+.8*math.sin(i*2.094),10.7),.012,4) for i in range(3)]      # 無線の柱
    if L<3: return
    lo,hi,b_,t_=x0+.005,x1-.005,y0+.005,y1-.005; q=[(lo,b_),(hi,b_),(hi,t_),(lo,t_)]; P.poly("側溝",[(*p,F) for p in q]); P.poly("内_白",[(*p,h-.02) for p in q][::-1]); from gakko import lamp,jimu; from yakuba import sofa,tokei,hari; lamp(P,(lo+hi)/2,y1-2,h-.02); share.put(P,"先生の机",jimu,hi-1.1,y1-2.2,F,0); share.put(P,"先生の机",jimu,hi-1.1,y1-3.7,F,0)
    P.box("車_銀",hi-1.5,hi-.8,y1-2.1,y1-1.85,.74,1.0); bar(P,"変圧器",(hi-1.3,y1-1.9,.74),(hi-1.3,y1-1.78,1.05),.012,5); P.box("葉_暗",lo+1.0,hi-.4,b_,b_+.03,1.0,2.1,bottom=True); [P.front("看板_白",lo+1.1+.3*i,lo+1.36+.3*i,1.85-.22*j,2.02-.22*j,b_+.033) for i in range(8) for j in range(4) if lo+1.4+.3*i<hi-.4]; P.box("看板_赤",lo+.05,lo+.5,b_+.4,b_+1.5,F,.45); P.box("看板_赤",lo+.05,lo+.18,b_+.4,b_+1.5,.45,.85)
    michi.vending(P,x0-T-.75,yf+.1,r) if d/2-yf>1.5 else 0
