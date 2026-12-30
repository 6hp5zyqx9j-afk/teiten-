"""銀行「汐見銀行 梨野支店」。昭和7年、梨の出荷のお金をあつかうために建った、石ばりの小さい洋館。柱が4本、上に横の帯、たて長の窓。中は天井の高い広間で、木と大理石の長い窓口。中まで歩ける
   横に、昭和60年ごろ足した、現金の機械の小部屋。裏に金庫の部屋（丸い厚い扉が、窓口の奥に見える）"""
import math,random
import kit,omote,share,michi,hashira
from michi import bar,drum
from yakuba import F,T
from yuya import wall,sash
omote.K.setdefault("銀",(((.24,.98),(.0,.66)),((.24,.98),(.46,.70)),((.10,.62),(.38,.62)),((.04,.42),(.44,.42)),((.24,.62),(.24,.10)),((.08,.30),(.12,.16)),((.40,.30),(.35,.16)),((.0,.06),(.46,.12)),((.54,.94),(.90,.94),(.90,.50),(.54,.50)),((.54,.72),(.90,.72)),((.54,.94),(.54,.06),(.70,.14)),((.96,.42),(.74,.28)),((.66,.50),(.78,.22),(1.,.02))))
omote.K.setdefault("行",(((.30,.98),(.04,.74)),((.32,.72),(.0,.42)),((.18,.54),(.18,.0)),((.46,.88),(.94,.88)),((.40,.60),(1.,.60)),((.76,.60),(.76,.06),(.60,.12))))
def hashi(P,x,y,h,s=.26):
    """石の柱。下に台、上に四角い頭。みぞのある丸い柱"""
    P.box("基礎",x-s-.08,x+s+.08,y-s-.08,y+s+.08,0,.75); drum(P,"壁_石",x,y,s,s*.86,.75,h-.35,20,False); drum(P,"壁_石",x,y,s+.05,s+.02,.75,.87,20); P.box("壁_石",x-s-.06,x+s+.06,y-s-.06,y+s+.06,h-.35,h,bottom=True); drum(P,"壁_石",x,y,s*.88,s+.04,h-.47,h-.35,20,False)
def make(P,l,w,d,r,L):
    import shisetsu,build; r=random.Random("銀行"); O="壁_石"; shisetsu.ground(P,"歩道",-w/2+.1,w/2-.1,-d/2+.1,d/2,.012); side=w>13; W=min(w-(4. if side else 1.),12.5); x0=-w/2+.5; x1=x0+W; y1=d/2-1.5; y0=max(-d/2+.6,y1-12); H=7.4; c=(x0+x1)/2; h=5.4
    n=5; k=(W-.8)/n; X=[x0+.4+k*(i+.5) for i in range(n)]; hd=(c-.8,c+.8,F,2.9); wi=[(x-.55,x+.55,1.35,4.4) for i,x in enumerate(X) if i!=2]
    wall(P,"y",y1,x0,x1,0,H,[hd,(c-.55,c+.55,3.5,4.4)]+wi,O,"内_白",.32,"壁_石"); wall(P,"y",y0,x0,x1,0,H,[],"内_白",O,T); [wall(P,"x",x,y0,y1,0,H,[(y0+3+3.2*i,y0+4.1+3.2*i,1.35,4.4) for i in range(int((y1-y0-4)/3.2)+1)] if o<0 or not side else [],*(("内_白",O) if o<0 else (O,"内_白")),T,"壁_石") for x,o in((x0,-1),(x1,1))]; [P.box(O,*sorted((x,x+o*T)),*sorted((y,y+k_*q)),0,H) for x,o in((x0,-1),(x1,1)) for y,k_,q in((y0,-1,T),(y1,1,.32))]
    g="硝子" if L>2 else "窓"; [sash(P,"y",y1+.05,*q,g,2,"鉄") for q in wi+[(c-.55,c+.55,3.5,4.4)]]; [sash(P,"x",x0,y0+3+3.2*i,y0+4.1+3.2*i,1.35,4.4,g,2,"鉄") for i in range(int((y1-y0-4)/3.2)+1)]
    if L>=2: [bar(P,"鉄",(a+(b-a)*i/5,y1+.12,1.4),(a+(b-a)*i/5,y1+.12,2.6),.012,4) for a,b,_,_ in wi for i in range(6)]; [bar(P,"鉄",(a,y1+.12,z),(b,y1+.12,z),.014,4) for a,b,_,_ in wi for z in(1.45,2.0,2.55)]
    yo=y1+.32; P.box("基礎",x0-T-.06,c-.95,y1,yo+.07,0,.8); P.box("基礎",c+.95,x1+T+.06,y1,yo+.07,0,.8)
    for i in range(4): hashi(P,x0+.4+k*(i+1),yo+.22,6.0) if L>=2 else P.box(O,x0+.4+k*(i+1)-.26,x0+.4+k*(i+1)+.26,yo,yo+.5,0,6.0)
    P.box(O,x0-T-.12,x1+T+.12,y1+.3,yo+.62,6.0,6.75,bottom=True); P.box(O,x0-T-.3,x1+T+.3,y1+.2,yo+.85,6.75,6.95,bottom=True); P.box(O,x0-T-.05,x1+T+.05,y0-T-.05,yo+.4,6.95,H+.45,"屋上",bottom=True); P.box(O,c-1.7,c+1.7,y1+.1,yo+.45,H+.45,H+.95)
    s="銀行"; q=.5; omote.text(P,"鉄",s,c+omote.width(s,q)/2,6.62,q,yo+.626,bold=.14); P.box("側溝",c-1.35,c+1.35,yo-.3,yo+.95,0,.06)
    u=x0+.12; P.box("鉄_灰",u-.12,u+.12,yo+.1,yo+.86,3.3,5.0,bottom=True)
    for o in(1,-1): Q=kit.Put(P.M,*P.p(u,yo+.48,0)[:2],math.atan2(P.s,P.c)-o*math.pi/2,P.z); Q.front("看板灯_白",-.34,.34,3.36,4.94,.122); omote.text(Q,"布_青","銀行",.24,4.8,.52,.124,down=True,bold=.13)
    if side:                                                                 # 現金の機械の小部屋
        a,b=x1+T+.25,w/2-.45; ya=y1-3.2; P.box("壁_白",a,b,ya,y1-.1,2.75,3.1,"屋上",bottom=True); P.side("壁_白",ya,y1-.1,0,2.75,b,1); P.side("内_白",ya,y1-.1,0,2.75,b-.03,-1); P.side("壁_白",ya,y1-.1,0,2.75,a,-1); P.side("内_白",ya,y1-.1,0,2.75,a+.03,1); P.front("壁_白",a,b,0,2.75,ya,-1); P.front("内_白",a,b,0,2.75,ya+.03); m=(a+b)/2; sash(P,"y",y1-.12,a+.03,m-.45,F,2.75,g,1,"サッシ"); sash(P,"y",y1-.12,m+.45,b-.03,F,2.75,g,1,"サッシ"); P.box("布_青",a,b,y1-.1,y1+.02,2.75,3.1,bottom=True); s="キャッシュ" if all(q_ in omote.K for q_ in "キャッシュ") else "コーナー"; q=.23; omote.text(P,"看板_白",s,m+omote.width(s,q)/2,3.04,q,y1+.024,bold=.13); P.poly("側溝",[(a,ya,F),(b,ya,F),(b,y1-.1,F),(a,y1-.1,F)])
        if L>=3:
            from gakko import lamp; lamp(P,m,ya+1.6,2.74,.7)
            for i in range(2): u=a+.55+1.0*i; (P.box("壁_灰",u-.4,u+.4,ya+.05,ya+.75,F,1.0),P.box("壁_灰",u-.4,u+.4,ya+.05,ya+.35,1.0,1.75),P.front("看板灯_青",u-.22,u+.22,1.15,1.5,ya+.353),P.front("鉄",u-.2,u+.2,1.58,1.66,ya+.353)) if u+.4<b else 0
    if L<3: return
    lo,hi,b_,t_=x0+.005,x1-.005,y0+.005,y1-.005; q=[(lo,b_),(hi,b_),(hi,t_),(lo,t_)]; P.poly("内_白",[(*p,h) for p in q][::-1]); st=.6; nx=int((hi-lo)/st)+1; ny=int((t_-b_)/st)+1; [P.poly("看板_白" if (i+j)%2 else "側溝",[(lo+i*st,b_+j*st,F),(min(hi,lo+(i+1)*st),b_+j*st,F),(min(hi,lo+(i+1)*st),min(t_,b_+(j+1)*st),F),(lo+i*st,min(t_,b_+(j+1)*st),F)]) for i in range(nx) for j in range(ny) if lo+i*st<hi and b_+j*st<t_]      # 市松の床
    yc=y1-5.0; P.box("木",lo+.2,hi-1.6,yc-.55,yc,F,1.05); P.box("看板_白",lo+.15,hi-1.55,yc-.6,yc+.12,1.05,1.10,bottom=True); u=lo+.6
    while u<hi-1.9: P.box("木",u-.03,u+.03,yc-.25,yc-.19,1.1,2.0); u+=1.5
    P.box("木",lo+.55,hi-1.8,yc-.27,yc-.17,1.95,2.05,bottom=True); [P.box("看板灯_白",u-.2,u+.2,yc-.24,yc-.2,2.1,2.4,bottom=True) or omote.text(P,"看板_赤",str(i+1),u+.07,2.36,.22,yc-.198,bold=.15) for i,u in enumerate([lo+1.35+1.5*j for j in range(int((hi-lo-3)/1.5))])]
    from gakko import jimu; from yakuba import sofa,tokei; [share.put(P,"先生の机",jimu,lo+1.4+2.1*i,yc-2.2-1.7*j,F,0) for i in range(int((hi-lo-1)/2.1)) for j in range(2) if yc-2.2-1.7*j>b_+.8]
    # 金庫の丸い扉
    v=b_+.02; m=hi-1.7; P.front("壁_灰",m-1.3,m+1.3,F,2.7,v); [P.poly("車_銀",[(m+R*math.cos(math.tau*i/24),v+e,1.35+R*math.sin(math.tau*i/24)) for i in range(24)][::-1]) for R,e in((1.0,.08),)]; [P.poly("鉄_灰",[(m+1.0*math.cos(math.tau*i/24),v,1.35+1.0*math.sin(math.tau*i/24)),(m+1.0*math.cos(math.tau*(i+1)/24),v,1.35+1.0*math.sin(math.tau*(i+1)/24)),(m+1.0*math.cos(math.tau*(i+1)/24),v+.08,1.35+1.0*math.sin(math.tau*(i+1)/24)),(m+1.0*math.cos(math.tau*i/24),v+.08,1.35+1.0*math.sin(math.tau*i/24))]) for i in range(24)]; [bar(P,"看板_黄",(m-.32*math.cos(a),v+.16,1.35-.32*math.sin(a)),(m+.32*math.cos(a),v+.16,1.35+.32*math.sin(a)),.022,6) for a in(0,math.pi/3,2*math.pi/3)]; bar(P,"看板_黄",(m,v+.08,1.35),(m,v+.18,1.35),.05,8)
    # 広間: 長いす、記帳台、つり下げの丸い灯り、上のまわり廊下の手すり
    [P.box("木",a,a+2.2,y1-2.6,y1-2.15,F+.36,F+.42,bottom=True) for a in(lo+.7,)]; [P.box("木",lo+.75+u_,lo+.85+u_,y1-2.55,y1-2.2,F,F+.36) for u_ in(0,2.0)]; m=hi-1.5; P.box("木",m-.7,m+.7,y1-2.3,y1-1.9,1.0,1.05,bottom=True); [P.box("木",m+a*.6-.03,m+a*.6+.03,y1-2.13,y1-2.07,F,1.0) for a in(-1,1)]; import tenpo
    for x in(c-W*.25,c+W*.25):
        for y in(y1-2.4,yc-2.5): bar(P,"鉄",(x,y,h),(x,y,h-1.3),.012,4); tenpo.ball(P,"店の灯",x,y,h-1.5,.2,1.,12)
    P.box("木",c-.9,c+.9,y1-.02,y1,2.9,3.0,bottom=True)
