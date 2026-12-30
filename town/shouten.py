"""街道ぞいの古い商店。名は l["name"]（下の KIND）。1階の店は中まで歩ける。奥と2階は住まい
   外の形は3つ: 町家（昭和のはじめまで。瓦の屋根と格子）、看板（昭和のはじめ。木の家の表だけを洋館に見せた看板建築）、塗り（昭和30年代から。塗り壁と日よけ）
   店の中は、部屋の左右と奥の棚、まん中の台、奥の帳場で組む。棚は at で向きを変え、+y が部屋の側"""
import math,random
import kit,omote,share,michi,tenpo,hashira
from michi import bar,drum
from ichiba import at,denkyu
F=.06; ZC=2.72; K=omote.K
_G={"米":(((.5,.98),(.5,.02)),((.05,.55),(.95,.55)),((.16,.92),(.34,.66)),((.84,.92),(.66,.66)),((.46,.52),(.08,.10)),((.54,.52),(.92,.10))),
"花":(((.05,.86),(.95,.86)),((.32,.98),(.32,.74)),((.68,.98),(.68,.74)),((.36,.68),(.05,.30)),((.22,.50),(.22,.02)),((.88,.56),(.56,.40)),((.56,.70),(.56,.08),(.92,.08),(.95,.22))),
"古":(((.05,.72),(.95,.72)),((.5,.98),(.5,.46)),((.2,.46),(.8,.46),(.8,.05),(.2,.05),(.2,.46))),
"靴":(((.02,.86),(.48,.86)),((.14,.98),(.14,.70),(.36,.70),(.36,.98)),((.06,.60),(.44,.60),(.44,.40),(.06,.40),(.06,.60)),((.25,.70),(.25,.02)),((.0,.22),(.5,.22)),((.70,.98),(.52,.56)),((.62,.74),(.62,.02)),((.94,.80),(.74,.50)),((.76,.96),(.76,.10),(.98,.10),(1.,.24)))}
for k_,v_ in _G.items(): K.setdefault(k_,v_)
for a_,b_ in(("パ","ハ"),("プ","フ"),("ゴ","コ"),("ガ","カ"),("ゲ","ケ"),("ダ","タ")):
    if a_ not in K and b_ in K: K[a_]=K[b_]+(omote.T if a_ not in "パプ" else (tuple((.92+.09*math.cos(math.tau*i/10),.96+.09*math.sin(math.tau*i/10)) for i in range(11)),))
# 名: (外の形, 看板の地, 字の色, 大きい字, 小さい字, 日よけの2色, 窓の下の高さ)
KIND={"米屋":("町家","鼻_茶","看板_黄","米","シオ",None,.12),"そば屋":("町家","鼻_茶","看板_黄","ソバ","ウドン",None,.8),"和菓子屋":("町家","看板_白","鉄","ワガシ","ナシモナカ",None,.6),"呉服屋":("町家","鼻_茶","看板_黄","ゴフク","キモノ",None,.5),"金物屋":("看板","壁_石","鉄","カナモノ","",None,.12),
"写真館":("看板","壁_石","鉄","シャシン","",None,.6),"時計屋":("看板","壁_石","鉄","トケイ","メガネ",None,.6),"古本屋":("看板","鉄板_緑","看板_白","古本","",None,.12),"パン屋":("塗り","看板_黄","看板_赤","パン","ケーキ",("看板_赤","看板_白"),.6),"電器店":("塗り","看板_青","看板_白","デンキ","テレビ",None,.12),"文房具屋":("塗り","看板_緑","看板_白","ブング","ノート",("看板_緑","看板_白"),.5),
"花屋":("塗り","看板_白","看板_緑","花","",("看板_緑","看板_白"),.12),"レコード店":("塗り","鉄","看板_黄","レコード","ギター",None,.5),"おもちゃ屋":("塗り","看板_赤","看板_白","オモチャ","プラモデル",("看板_青","看板_黄"),.5),"靴屋":("塗り","看板_白","看板_赤","クツ","",("看板_青","看板_青"),.5),"すし屋":("町家","鼻_茶","看板_黄","スシ","",None,.9)}
HAKO=("看板_赤","看板_白","看板_黄","看板_青","看板_緑","布_桃","壁_茶","布_紺"); HON=("布_白","壁_茶","布_紺","看板_赤","壁_薄緑","看板_黄","布_青","看板_白","戸袋")
import mise2; KIND.update(mise2.KIND)
# ---- 棚と、のせる物。f(Q,x,z,r) は1つ置いて、使った幅を返す
def tana(Q,n,Z,dep,f,r,m="木",yoko=True):
    [Q.box(m,-n/2,n/2,0,dep,z-.03,z,bottom=True) for z in Z]; yoko and [Q.box(m,u-.02,u+.02,0,dep,F,max(Z)+.35) for u in(-n/2,n/2)]
    for z in Z:
        x=-n/2+.05
        while x<n/2-.12: x+=f(Q,x,z,r,dep)+.008
def hon(Q,x,z,r,d): w=r.uniform(.02,.05); r.random()<.96 and Q.box(r.choice(HON),x,x+w,.03,d-r.uniform(.03,.08),z,z+r.uniform(.18,.27)); return w
def hako(Q,x,z,r,d): w=r.uniform(.14,.34); h=r.uniform(.08,.24); m=r.choice(HAKO); Q.box(m,x,x+w,.03,d-.03,z,z+h); Q.front(r.choice(HAKO),x+w*.15,x+w*.7,z+h*.3,z+h*.75,d-.027); return w
def komono(Q,x,z,r,d): w=r.uniform(.05,.12); drum(Q,r.choice(HAKO),x+w/2,d-.12,w*.45,w*.4,z,z+r.uniform(.06,.16),7); return w
def bin_(Q,x,z,r,d): drum(Q,r.choice(("瓶","瓶","壁_茶")),x+.045,d*.5,.04,.04,z,z+.22,7); drum(Q,"変圧器",x+.045,d*.5,.015,.014,z+.22,z+.3,6); return .1
def kutsu(Q,x,z,r,d):
    m=r.choice(("鉄","壁_茶","看板_白","看板_赤","布_紺"))
    for o in(0,.1): Q.box(m,x+o,x+o+.085,d-.3,d-.04,z,z+.05); Q.box(m,x+o,x+o+.085,d-.3,d-.18,z+.05,z+.11)
    return .24
def pan(Q,x,z,r,d):
    k=r.randrange(4); Q.box("戸袋",x,x+.42,.04,d-.02,z,z+.025)
    for i in range(3):
        for j in range(2): u=x+.08+.13*i; v=.12+j*(d-.2)/2; tenpo.ball(Q,("素焼き","壁_茶","橙","素焼き")[k],u,v,z+.05,(.055,.05,.045,.06)[k],(.75,.8,.9,.6)[k],7)
    return .45
def tokei_(Q,x,z,s,m="看板_白"):
    """壁の時計。壁の面 y=0、+y を向く"""
    n=16; P2=[(x+s*math.cos(math.tau*i/n),.035,z+s*math.sin(math.tau*i/n)) for i in range(n)]; Q.poly("木",[(a+(a-x)*.16,.02,c+(c-z)*.16) for a,_,c in P2][::-1]); Q.poly(m,P2[::-1]); t=(2.6+x*3.3)%6.28; [bar(Q,"鉄",(x,.042,z),(x+q*s*math.sin(e),.042,z+q*s*math.cos(e)),.006,3) for q,e in((.8,t),(.55,t/12+1))]
def terebi(Q,x,y,z,s,on):
    Q.box("鉄",x-s*.62,x+s*.62,y-.38,y,z,z+s*.95); Q.front("スクリーン" if on else "鏡",x-s*.5,x+s*.5,z+s*.14,z+s*.84,y+.003)
def hanaoke(P,c):
    """花のおけ"""
    r=random.Random(c); m=("看板_赤","布_桃","看板_黄","看板_白","橙","看板灯_赤")[c%5]; drum(P,"車_銀",0,0,.12,.15,0,.32,12,False); P.poly("池",[(.13*math.cos(math.tau*i/10),.13*math.sin(math.tau*i/10),.26) for i in range(10)])
    for i in range(14): a,q=r.uniform(0,6.28),r.uniform(.02,.2); h=r.uniform(.5,.72); x,y=q*math.cos(a),q*math.sin(a); bar(P,"葉_暗",(x*.4,y*.4,.2),(x,y,h),.004,3); tenpo.ball(P,m,x,y,h,r.uniform(.028,.045),.8,5); i%2 or P.poly("葉",[(x*.7,y*.7,h*.6),(x*.7+.06*math.cos(a+1),y*.7+.06*math.sin(a+1),h*.66),(x*.8,y*.8,h*.78)]); i%2 or P.poly("葉",[(x*.7,y*.7,h*.6),(x*.7+.06*math.cos(a+1),y*.7+.06*math.sin(a+1),h*.66),(x*.8,y*.8,h*.78)][::-1])
def gitaa(Q,x,z,m):
    """壁にかけたギター"""
    e=lambda cx,cz,a,b: [(x+cx+a*math.cos(math.tau*i/14),.09,cz+z+b*math.sin(math.tau*i/14)) for i in range(14)][::-1]; Q.poly(m,e(0,.18,.19,.17)); Q.poly(m,e(0,.44,.145,.13)); [Q.poly(m,[(a,.02,c) for a,_,c in e(0,s,u,v)][::-1]) for s,u,v in((.18,.19,.17),(.44,.145,.13))]; Q.poly("鉄",[(a,.093,c) for a,_,c in e(0,.36,.05,.05)]); Q.box("壁_茶",x-.025,x+.025,.085,.11,z+.36,z+.98); Q.box("壁_茶",x-.035,x+.035,.08,.105,z+.98,z+1.12)
def choba(P,x,y,w=1.3,m="木",reji=True):
    """帳場。お金の機械"""
    P.box(m,x-w/2,x+w/2,y-.25,y+.25,F,.88); P.box("看板_白" if m!="木" else "木",x-w/2-.03,x+w/2+.03,y-.28,y+.28,.88,.92,bottom=True); reji and (P.box("変圧器",x-.2,x+.18,y-.18,y+.16,.92,1.12),P.box("鉄",x-.16,x+.14,y-.16,y-.1,1.12,1.26))
def garasudai(P,x,y,w,r,f=None):
    """硝子の台"""
    P.box("木",x-w/2,x+w/2,y-.28,y+.28,F,.5); [P.box("車_銀",x+a*(w/2)-.012,x+a*(w/2)+.012,y+b*.27-.012,y+b*.27+.012,.5,.98) for a in(-1,1) for b in(-1,1)]; P.box("硝子",x-w/2,x+w/2,y-.28,y+.28,.98,1.0,bottom=True); P.front("硝子",x-w/2,x+w/2,.5,.98,y+.28); P.box("看板_白",x-w/2+.02,x+w/2-.02,y-.26,y+.2,.72,.735,bottom=True)
    for z in(.5,.735):
        u=x-w/2+.08
        while u<x+w/2-.15: g=r.uniform(.1,.16); (f or (lambda P,u,v,z,g:P.box(r.choice(HAKO),u,u+g*.8,v,v+.14,z,z+.05)))(P,u,y-.1,z,g); u+=g+.03
# ---- 店の中。a,b 左右、Y 奥、y 表、c 扉のまん中
def naka(P,k,a,b,Y,y,c,r):
    if k in mise2.KIND: return mise2.naka(P,k,a,b,Y,y,c,r)
    n=y-Y; m=(y+Y)/2; hd=at(P,a,m-.15,-math.pi/2); mg=at(P,b,m-.15,math.pi/2); ok=at(P,(a+b)/2,Y,0); L=n-1.1; o=b-a; free=[(a+.55,c-.95),(c+.95,b-.55)]
    if k=="米屋":
        tana(hd,L,(1.35,1.75),.34,bin_,r); [[hd.box(("看板_白","カーテン_白","布_黄")[(i+j)%3],-L/2+.55*i,-L/2+.55*i+.5,.06,.75,F+.17*j,F+.16+.17*j) for j in range(r.randint(3,6))] for i in range(int(L/.55))]
        for i in range(int(L/.75)): u=-L/2+.4+.75*i; mg.box("木",u-.34,u+.34,.02,.7,F,.82); mg.poly("看板_白" if i%2 else "カーテン_白",[(u-.3,.06,.80),(u+.3,.06,.80),(u+.3,.66,.72),(u-.3,.66,.72)][::1]); mg.box("看板_白",u-.12,u+.12,.6,.61,.9,1.1,bottom=True); mg.box("看板_赤",u-.09,u+.09,.611,.613,.93,.99,bottom=True)
        P.box("鉄_灰",b-1.1,b-.3,Y+.1,Y+.9,F,1.5); drum(P,"車_銀",b-.7,Y+.5,.14,.36,1.5,1.95,14); choba(P,c-.3,Y+1.1)
    elif k=="そば屋":
        for i in range(max(1,int(n/1.5))):
            for u in((a+.75,b-.75) if o>4.6 else (a+.75,)): v=y-1.0-1.45*i; v>Y+1.2 and (P.box("木",u-.6,u+.6,v-.36,v+.36,.68,.72,bottom=True),[P.box("木",u+p*.52-.03,u+p*.52+.03,v+q*.3-.03,v+q*.3+.03,F,.68) for p in(-1,1) for q in(-1,1)],[P.box("木",u-.55,u+.55,v+q*.6-.14,v+q*.6+.14,.38,.42,bottom=True) for q in(-1,1)],[P.box("木",u+p*.45-.03,u+p*.45+.03,v+q*.6-.1,v+q*.6+.1,F,.38) for p in(-1,1) for q in(-1,1)],drum(P,"壁_茶",u+.45,v,.035,.03,.72,.84,8),drum(P,"箱_赤",u+.35,v+.08,.03,.03,.72,.78,8))
        P.box("木",a+.1,b-1.3,Y+.75,Y+1.1,F,1.0); P.box("木",a+.1,b-1.3,Y+.7,Y+1.15,1.0,1.04,bottom=True); [ok.front("看板_白",-o/2+.3+.26*i,-o/2+.5+.26*i,1.75,2.4,.01) for i in range(int((o-.6)/.26))]; [ok.front("鉄",-o/2+.37+.26*i,-o/2+.43+.26*i,1.85,2.32,.013) for i in range(int((o-.6)/.26))]; tenpo.noren(P,b-1.2,b-.2,Y+.05,"布_紺",r)
    elif k=="和菓子屋":
        g=lambda P,u,v,z,w:[tenpo.ball(P,("布_桃","カーテン_白","壁_茶","葉_明","素焼き")[int(u*7)%5],u+w*.4,v+.13*j,z+.03,.035,.7,7) for j in range(2)]
        garasudai(P,(a+b)/2-.3,Y+1.5,o-1.6,r,g); garasudai(at(P,b-.4,y-1.5,math.pi/2),0,0,1.6,r,g) if o>4.4 else 0; tana(ok,o-1.8,(1.2,1.6,2.0),.3,hako,r); tana(hd,min(L,2.4),(.5,.9,1.3),.36,hako,r)
    elif k=="呉服屋":
        P.box("木",a,b,Y,Y+n*.52,F,.42); P.poly("畳",[(a,Y,.425),(b,Y,.425),(b,Y+n*.52-.08,.425),(a,Y+n*.52-.08,.425)]); maki=lambda Q,x,z,r,d:(Q.box(r.choice(("布_紺","布_桃","看板_赤","布_青","壁_茶","葉_暗","カーテン_白","布_黄")),x,x+.12,.03,d-.03,z,z+.1),Q.front("看板_白",x+.03,x+.09,z+.02,z+.06,d-.027),.125)[-1]; tana(ok,o-.6,(.55,.8,1.05,1.3,1.55,1.8),.42,maki,r)
        for i,q in enumerate((a+1.0,b-1.0)): v=y-.9; bar(P,"木",(q,v,F),(q,v,1.7),.02,6); bar(P,"木",(q-.75,v,1.55),(q+.75,v,1.55),.016,5); t=("布_桃","布_紺")[i]; P.box(t,q-.7,q+.7,v-.02,v+.02,.95,1.54,bottom=True); P.box(t,q-.32,q+.32,v-.025,v+.025,.2,1.54,bottom=True); P.box("看板_黄",q-.32,q+.32,v+.026,v+.03,.92,1.12,bottom=True)
        P.box("木",a+.7,a+1.5,Y+.8,Y+1.3,.75,.79,bottom=True); [P.box("木",a+.75+.7*i,a+.79+.7*i,Y+.85,Y+1.25,.42,.75) for i in(0,1)]
    elif k=="金物屋":
        tana(hd,L,(.4,.8,1.2,1.6,2.0),.38,komono,r); tana(mg,L,(.4,.8,1.2,1.6),.38,hako,r); [drum(P,r.choice(("車_銀","看板_青","看板_黄","車_銀")),a+.9+.42*i,y-.45-.42*j,.13,.18,F+.0,F+.26+.05*j,12,False) for i in range(int((c-a-1.6)/.42)) for j in range(2)]; [(bar(P,"鉄",(u,v,ZC),(u,v,2.3),.004,3),drum(P,r.choice(("車_銀","鉄","看板_黄")),u,v,.13,.15,2.05,2.3,12)) for u in[a+.9+.45*i for i in range(int((o-1.6)/.45))] for v in(y-.8,)]
        [bar(P,"木",(b-.9-.12*i,Y+.12,F),(b-.9-.12*i,Y+.03,1.6),.014,4) for i in range(7)]; choba(P,c-.2,Y+1.1); [ok.box("車_銀",-o/2+.6+.16*i,-o/2+.66+.16*i,.01,.03,1.5+.05*(i%4),1.9,bottom=True) for i in range(int((o-1.4)/.16))]
    elif k=="写真館":
        ok.front("壁_灰",-o/2+.3,o/2-.3,F,2.6,.015); ok.box("鉄_灰",-o/2+.2,o/2-.2,.02,.1,2.5,2.58,bottom=True); P.poly("壁_灰",[(a+.3,Y,F+.003),(b-.3,Y,F+.003),(b-.3,Y+1.6,F+.003),(a+.3,Y+1.6,F+.003)]); P.box("箱_赤",(a+b)/2-.3,(a+b)/2+.3,Y+.8,Y+1.25,F+.35,F+.45,bottom=True); P.box("箱_赤",(a+b)/2-.3,(a+b)/2+.3,Y+.72,Y+.8,F+.35,F+1.1); [P.box("木",(a+b)/2+p*.27-.02,(a+b)/2+p*.27+.02,Y+.8+q*.4,Y+.84+q*.4,F,F+.35) for p in(-1,1) for q in(0,1)]
        x,v=(a+b)/2,Y+3.0; [bar(P,"木",(x+.5*math.cos(t),v+.5*math.sin(t),F),(x,v,1.25),.018,4) for t in(1.57,3.67,5.76)]; P.box("壁_茶",x-.16,x+.16,v-.1,v+.2,1.25,1.6); at(P,x,v-.1,math.pi).box("鉄",-.06,.06,0,.12,1.36,1.48,bottom=True); P.box("布_紺",x-.18,x+.18,v+.18,v+.28,1.1,1.66,bottom=True)
        for s in(-1,1): u=x+s*min(1.5,o/2-.5); v2=Y+2.2; bar(P,"鉄",(u,v2,F),(u,v2,1.9),.014,5); [bar(P,"鉄",(u,v2,.25),(u+.3*math.cos(t),v2+.3*math.sin(t),F),.01,4) for t in(0,2.1,4.2)]; at(P,u,v2,math.pi+s*.6).box("看板_白",-.3,.3,-.02,.06,1.75,2.3,bottom=True)
        [(Q.box("木",-L/2+.7*i,-L/2+.7*i+.5,0,.03,1.2,1.85,bottom=True),Q.front("カーテン_白",-L/2+.7*i+.04,-L/2+.7*i+.46,1.24,1.81,.032),Q.front(("布_桃","布_紺","看板_赤","壁_茶")[i%4],-L/2+.7*i+.14,-L/2+.7*i+.36,1.3,1.55,.034),Q.front("素焼き",-L/2+.7*i+.2,-L/2+.7*i+.3,1.56,1.68,.034)) for Q in(hd,mg) for i in range(int(L/.7))]
    elif k=="時計屋":
        for Q,q in((hd,L),(mg,L),(ok,o-.8)):
            u=-q/2+.25
            while u<q/2-.2: [tokei_(Q,u+r.uniform(-.03,.03),z,r.uniform(.11,.19)) for z in(1.45,1.9,2.35)]; u+=.48
        garasudai(P,(a+b)/2,Y+1.4,o-2.0,r); [garasudai(at(P,q,m+.2,s*math.pi/2),0,0,min(2.4,L),r) for q,s in((a+.32,-1),(b-.32,1))]; P.box("木",b-.62,b-.2,Y+.1,Y+.4,F,2.0); tokei_(at(P,b-.41,Y+.4,0),0,1.7,.15); P.front("鏡",b-.52,b-.3,.4,1.35,Y+.402)
    elif k=="古本屋":
        [tana(Q,q,(.12,.45,.78,1.11,1.44,1.77,2.1),.3,hon,r) for Q,q in((hd,L),(mg,L),(ok,o-1.4))]; w=min(1.0,o-3.0)
        if o>4.2: [tana(at(P,c,m+.15,s*math.pi/2),L-1.0,(.12,.45,.78,1.11,1.44),.26,hon,r) for s in(1,-1)]
        for i in range(6): u,v=r.uniform(a+.45,a+.7),Y+.7+.5*i; [P.box(r.choice(HON),u-.1,u+.1,v-.07,v+.07,F+.035*j,F+.034+.035*j) for j in range(r.randint(3,12))]
        P.box("木",b-1.2,b-.3,Y+.5,Y+1.0,F,.75)
    elif k=="パン屋":
        [tana(Q,q,(.55,.95,1.35),.46,pan,r,"木") for Q,q in((hd,L),(mg,L))]; q=m+.35; P.box("木",c-.7,c+.7,q-.5,q+.5,.7,.75,bottom=True); [P.box("木",c+s*.62-.03,c+s*.62+.03,q+t*.42-.03,q+t*.42+.03,F,.7) for s in(-1,1) for t in(-1,1)]; [pan(at(P,c-.65+.46*i,q-.45+.47*j,0),0,.75,r,.42) for i in range(3) for j in range(2)] if n>3.6 else 0
        garasudai(P,(a+b)/2-.4,Y+1.0,o-2.4,r,lambda P,u,v,z,g:(P.box("カーテン_白",u,u+.1,v,v+.12,z,z+.07),tenpo.ball(P,"看板_赤",u+.05,v+.06,z+.085,.02,1,6))); choba(P,b-.75,Y+1.0,.9)
    elif k=="電器店":
        for i in range(int(L/.95)): u=-L/2+.45+.95*i; terebi(hd,u,.45,.55,.62,i%2==0); hd.box("木",u-.45,u+.45,.02,.5,F,.55); terebi(hd,u,.4,1.35,.42,i%3==1); hd.box("木",u-.45,u+.45,0,.44,1.31,1.35,bottom=True)
        for i,(h,t) in enumerate(((1.7,"看板_白"),(1.45,"壁_薄緑"),(1.0,"看板_白"),(1.0,"看板_白"),(1.75,"看板_白"))): u=-L/2+.4+.72*i; u<L/2-.3 and (mg.box(t,u-.3,u+.3,.03,.65,F,F+h),mg.front("鉄",u-.26,u+.26,F+h*.62,F+h*.63,.653),mg.box("車_銀",u+.2,u+.23,.65,.68,F+h*.68,F+h*.85,bottom=True)) 
        [drum(P,"看板_白",a+.8+.6*i,Y+.6+.9*j,.2,.05,ZC-.12,ZC,16) or drum(P,"店の灯",a+.8+.6*i,Y+.6+.9*j,.17,.17,ZC-.15,ZC-.12,16) for i in range(int((o-1.2)/.6)) for j in range(2) if (i+j)%2]; choba(P,c,Y+.9,1.4,"壁_白"); tana(ok,o-1.4,(1.3,1.7,2.1),.28,hako,r)
    elif k=="文房具屋":
        tana(hd,L,(.35,.7,1.05,1.4,1.75),.32,hon,r,"壁_白"); tana(mg,L,(.35,.7,1.05,1.4,1.75),.32,komono,r,"壁_白"); tana(ok,o-1.6,(1.2,1.55,1.9),.3,hako,r,"壁_白"); q=m+.3
        P.box("壁_白",c-.6,c+.6,q-.6,q+.6,F,.72); [P.box(r.choice(HAKO),c-.56+.16*i,c-.43+.16*i,q-.54+.28*j,q-.3+.28*j,.72,.72+r.uniform(.03,.13)) for i in range(7) for j in range(4)] if n>3.6 else 0
        choba(P,c-.3,Y+.9,1.5,"壁_白")
    elif k=="花屋":
        [share.put(P,f"花のおけ{(i+j)%5}",lambda Q,q=(i+j)%5:hanaoke(Q,q),u+.42*i*s,y-.45-.45*j,F+.18*j,0) for u,s in((a+.35,1),(b-.35,-1)) for i in range(max(1,int((o/2-1.3)/.42))) for j in range(3)]; [P.box("木",*sorted((u,u+s*max(.5,(o/2-1.2)))),y-.68-.45*j,y-.23-.45*j,F,F+.18*j,) for u,s in((a+.05,1),(b-.05,-1)) for j in(1,2)]
        P.box("鉄_灰",a+.1,a+1.7,Y+.1,Y+.8,F,2.1); at(P,a+.9,Y+.8,0).front("硝子",-.75,.75,.3,2.0,.0); P.front("店の灯",a+.2,a+1.6,1.92,2.0,Y+.803); [share.put(P,f"花のおけ{i+1}",lambda Q,q=i+1:hanaoke(Q,q),a+.4+.5*i,Y+1.05,F,0) for i in range(3)]; choba(P,b-1.1,Y+1.0,1.4); michi.pots(P,b-.9,b-.2,m,r)
    elif k=="レコード店":
        q=max(1,int(L/.8))
        for Q in(hd,mg):
            Q.box("木",-L/2,L/2,.05,.75,.3,.75); [Q.box(r.choice(HAKO+("鉄","戸袋")),-L/2+.06+.4*i,-L/2+.38+.4*i,.1+.035*j,.125+.035*j,.75,.98+.02*(j%2)) for i in range(int((L-.1)/.4)) for j in range(16)]; [Q.front(r.choice(HAKO+("鉄","布_紺")),-L/2+.1+.42*i,-L/2+.41+.42*i,1.35,1.66,.01) for i in range(int((L-.1)/.42)) if Q is hd]
        [gitaa(mg,-L/2+.35+.5*i,1.2,("壁_茶","看板_赤","素焼き","鉄","戸袋")[i%5]) for i in range(int((L-.3)/.5))]; choba(P,c,Y+1.0,1.8); tana(ok,o-1.6,(1.4,1.75,2.1),.2,hon,r); v=m+.2
        if o>4.6: P.box("木",c-.35,c+.35,v-L*.3,v+L*.3,.3,.75); [P.box(r.choice(HAKO),c-.3,c+.02,v-L*.3+.05+.04*j,v-L*.3+.075+.04*j,.75,1.0) or P.box(r.choice(HAKO),c+.04,c+.33,v-L*.3+.05+.04*j,v-L*.3+.075+.04*j,.75,1.0) for j in range(int((L*.6-.1)/.04))]
    elif k=="おもちゃ屋":
        [tana(Q,q,(.12,.5,.88,1.26,1.64,2.02,2.4),.42,hako,r,"壁_白") for Q,q in((hd,L),(mg,L),(ok,o-1.4))]; v=m+.3; P.box("壁_白",c-.65,c+.65,v-.6,v+.6,F,.6); [P.box(r.choice(HAKO),c-.6+.3*i,c-.34+.3*i,v-.55+.4*j,v-.2+.4*j,.6+.09*z,.685+.09*z) for i in range(4) for j in range(3) for z in range(r.randint(1,4))] if n>3.6 else 0
        choba(P,c-.2,Y+1.0,1.3,"壁_白"); [(bar(P,"鉄",(u,y-1.3,ZC),(u,y-1.3,2.35),.003,3),P.box(q,u-.35,u+.35,y-1.34,y-1.26,2.25,2.3,bottom=True),P.box(q,u-.05,u+.05,y-1.6,y-1.0,2.26,2.34,bottom=True)) for u,q in((c-1.1,"看板_青"),(c+1.1,"看板_赤"))]
    elif k=="靴屋":
        [tana(Q,q,(.3,.65,1.0,1.35,1.7),.36,kutsu,r,"壁_白") for Q,q in((hd,L),(mg,L),(ok,o-1.6))]; v=m+.1; P.box("布_青",c-.7,c+.7,v-.22,v+.22,F+.3,F+.42,bottom=True); [P.box("車_銀",c+s*.6-.02,c+s*.6+.02,v-.18,v+.18,F,F+.3) for s in(-1,1)]; choba(P,c,Y+1.0,1.3,"壁_白"); P.box("鏡",a+.4,a+.42,y-.5,y-.2,F,F+.5)
    else:                                                                    # すし屋
        P.box("木",a+.3,b-.9,Y+1.5,Y+1.95,F,.95); P.box("木",a+.25,b-.85,Y+1.45,Y+2.05,.95,1.0,bottom=True); [P.box("硝子",a+.5+1.3*i,a+1.7+1.3*i,Y+1.5,Y+1.75,1.0,1.24) for i in range(int((o-2)/1.3))]; [P.box(r.choice(("橙","看板_赤","看板_白","布_桃")),a+.56+.14*i,a+.67+.14*i,Y+1.55,Y+1.7,1.01,1.06) for i in range(int((o-2.1)/.14))]; [ok.front("木",-o/2+.4+.24*i,-o/2+.56+.24*i,1.7,2.35,.012) for i in range(int((o-1)/.24))]; [ok.front("看板_白",-o/2+.45+.24*i,-o/2+.51+.24*i,1.78,2.28,.015) for i in range(int((o-1)/.24))]
        import yokocho; [share.put(P,"飲み屋の丸いす",yokocho.isu,a+.6+.62*i,Y+2.45,F,0) for i in range(int((o-1.6)/.62))]; [drum(P,q,a+.7+.62*i,Y+1.85,.035,.03,1.0,1.1,8) for i in range(int((o-1.6)/.62)) for q in("壁_薄緑",)]; tenpo.noren(P,b-.8,b-.1,Y+.05,"布_紺",r)
def soto(P,k,a,b,c,y,e,r):
    """店の前に出した物。y は店の表、e は道のふち"""
    if k in mise2.KIND: return mise2.soto(P,k,a,b,c,y,e,r)
    v=y+.35; big=(a+.2,c-1.) if c-a>b-c else (c+1.,b-.2)
    if k=="古本屋": [(P.box("木",x-.42,x+.42,v-.2,v+.2,.35,.62),[P.box(r.choice(HON),x-.4+.035*i,x-.372+.035*i,v-.16,v+.12,.5,.72) for i in range(23)],[bar(P,"木",(x+s*.38,v,0),(x+s*.38,v,.35),.02,4) for s in(-1,1)],P.box("看板_黄",x-.12,x+.12,v+.2,v+.205,.4,.56,bottom=True)) for x in(big[0]+.45,big[0]+1.4) if x+.4<big[1]]
    elif k=="花屋": [share.put(P,f"花のおけ{i%5}",lambda Q,q=i%5:hanaoke(Q,q),big[0]+.2+.4*i,v,.02,0) for i in range(int((big[1]-big[0])/.4))]; michi.pots(P,a+.1,c-1,v+.25,r)
    elif k=="金物屋": [drum(P,q,big[0]+.3+.5*i,v,.2,.24,.02,.55,14) for i,q in enumerate(("看板_青","看板_青","車_銀")) if big[0]+.5*i<big[1]-.4]; [bar(P,"木",(a+.12+.09*i,y+.04,1.7),(a+.12+.09*i,y+.18,.02),.012,4) for i in range(6)]
    elif k in("そば屋","すし屋","和菓子屋"): tenpo.noren(P,c-.85,c+.85,y+.14,{"そば屋":"布_紺","すし屋":"看板_白","和菓子屋":"壁_茶"}[k],r); michi.pots(P,big[0]+.1,big[0]+1.1,v,r); k=="そば屋" and share.put(P,"見本の棚",tenpo.sample,big[1]-.5,y+.25,.02)
    elif k=="米屋": [P.box("看板_白",a+.3+.5*i,a+.72+.5*i,v-.2,v+.15,.02+.16*j,.17+.16*j) for i in range(2) for j in range(3-i)]; tenpo.nobori(P,b-.2,e-.1,"看板_赤","コメ",r)
    elif k=="おもちゃ屋": [share.put(P,f"カプセルの機械{i}",lambda Q,i=i:tenpo.gacha(Q,i),big[0]+.2+.38*i,y+.26,.02) for i in range(3)]; tenpo.nobori(P,b-.2,e-.1,"看板_青","プラモデル",r)
    elif k=="パン屋": share.put(P,"立て看板パン",lambda Q:tenpo.aboard(Q,"看板_黄","パン"),big[0]+.5,v+.05,.02,.1); michi.pots(P,c+1.0,b-.2,v,r)
    elif k=="電器店": P.box("看板_白",big[0]+.1,big[0]+.7,v-.28,v+.3,.02,.9); P.front("看板_赤",big[0]+.18,big[0]+.6,.6,.8,v+.303); tenpo.nobori(P,b-.2,e-.1,"看板_青","エアコン",r)
    elif k=="レコード店": share.put(P,"立て看板レコ",lambda Q:tenpo.aboard(Q,"鉄","レコード"),big[0]+.5,v+.05,.02,.1)
    elif k=="靴屋": share.put(P,"特売の台1",lambda Q:tenpo.wagon(Q,1),big[0]+.6,v+.05,.02)
    else: michi.pots(P,big[0]+.1,big[1]-.3,v,r)
# ---- 外の形
def make(P,l,w,d,r,L):
    import shisetsu; from yuya import wall,sash; T=.12; k=l.get("name") if l.get("name") in KIND else "米屋"; st,bg,ink,word,sub,tent,low=KIND[k]; r=random.Random("商店"+k); shisetsu.ground(P,"歩道",-w/2+.1,w/2-.1,-d/2+.1,d/2,.012); car=w>12.2 and st=="塗り"
    W=min(w-(3.5 if car else .7),8.8 if w>9 else 8); x0=(-w/2+.4 if car else -W/2); x1=x0+W; y1=d/2-(1.15 if d>8.5 else .85); D=min(d-1.6,11.); y0=y1-D; H=5.6; dep=min(D-.5,5.8); yb=y1-dep; c=x0+W*(.5 if W>6 else .62); I="内_白" if st!="町家" else "軒裏"; wl={"町家":"板壁","看板":"板壁","塗り":r.choice(("壁_クリーム","壁_白","壁_ベージュ","壁_薄緑"))}[st]; fr="サッシ" if st=="塗り" else "木"
    hs=[(a,b,F+low,2.3) for a,b in((x0+.35,c-1.0),(c+1.0,x1-.35)) if b-a>.6]; dr=(c-.85,c+.85,F,2.3)
    wall(P,"y",y1,x0,x1,0,2.95,[dr]+hs,"板壁" if st=="町家" else ("壁_石" if st=="看板" else wl),I,T,fr); [wall(P,"x",x,y0,y1,0,H,[],*((I,wl) if o<0 else (wl,I)),T) for x,o in((x0,-1),(x1,1))]; P.front(wl,x0-T,x1+T,0,H,y0,-1); [P.box(wl if st!="看板" else "壁_石",*sorted((x,x+o*T)),y1,y1+T,0,2.95) for x,o in((x0,-1),(x1,1))]
    g="硝子" if L>2 else "窓_昼"; [sash(P,"y",y1,*q,g,max(1,round((q[1]-q[0])/1.1)),fr) for q in hs]; sash(P,"y",y1+.03,c-.85,c+.02,F,2.3,g,1,fr); P.box("側溝",c-1.0,c+1.0,y1+T,y1+.4,0,F-.005)
    Y1=y1+T; z2=2.95
    if st=="町家":
        ym=(y0+y1)/2-.6; h=H+1.9; rf="屋根_灰"; P.box(bg,x0+.3,x1-.3,Y1,Y1+.1,2.38,2.92,bottom=True); P.box("壁_白",x0-T,x1+T,y1,Y1,3.4,H,bottom=True); n=max(2,int((W-.6)/2.1)); gx=(W-.6)/n
        for i in range(n): u=x0+.3+gx*i; P.box("木",u+.15,u+gx-.15,Y1,Y1+.04,3.85,5.05,bottom=True); P.front("窓",u+.2,u+gx-.2,3.9,5.0,Y1+.042); L>=2 and [P.box("木",u+.2+(gx-.4)*j/9-.015,u+.2+(gx-.4)*j/9+.015,Y1+.043,Y1+.075,3.9,5.0) for j in range(10)]
        def ya(ax,ay,bx,by,za,zb,m=rf): q=[(ax,by,zb),(bx,by,zb),(bx,ay,za),(ax,ay,za)]; P.poly(m,q if by>ay else q[::-1]); P.poly("木",[(x,y,z-.07) for x,y,z in(q if by>ay else q[::-1])][::-1])
        e=.35; ya(x0-T-e,ym,x1+T+e,Y1+.75,h,H-.05); ya(x0-T-e,ym,x1+T+e,y0-.6,h,H-.25); ya(x0-T-.05,y1+.02,x1+T+.05,Y1+.85,3.5,3.0); bar(P,"屋根_灰",(x0-T-e,ym,h+.06),(x1+T+e,ym,h+.06),.13,8)
        [P.poly(wl,[(x,y0,H),(x,y1,H),(x,ym,h-.05)][::o]) for x,o in((x1+T,1),(x0-T,-1))]
        if L>=3: [(bar(P,rf,(u,ym,h+.03),(u,Y1+.76,H-.02),.045,5),bar(P,rf,(u,y1+.04,3.53),(u,Y1+.86,3.03),.045,5)) for u in[x0-T-.3+.3*i for i in range(int((W+.9)/.3)+1)]]
        P.front("木",x0-T-e,x1+T+e,H-.17,H-.04,Y1+.752); P.front("木",x0-T-.05,x1+T+.05,2.9,3.01,Y1+.852); ty=Y1+.104; tz=2.65; th=.5
    elif st=="看板":
        m=bg; ht=H+1.0; P.box(m,x0-T,x1+T,y1,Y1,2.95,ht,bottom=True); cc=(x0+x1)/2; sh={"金物屋":0,"写真館":1,"時計屋":2,"古本屋":3,"古道具屋":0,"貸し衣装":1}[k]
        A=[[(-2.4,.35),(-1.5,.35),(-1.5,.75),(1.5,.75),(1.5,.35),(2.4,.35)],[(1.7*math.cos(math.pi*(1-q/14)),.95*math.sin(math.pi*(1-q/14))) for q in range(15)],[(-1.3,.5),(-.65,.85),(.65,.85),(1.3,.5)],[(-W/2-T,.28),(-.5,.28),(0,.75),(.5,.28),(W/2+T,.28)]][sh]
        for (u,p),(v,q) in zip(A,A[1:]): v-u>.01 and [P.poly(m,[(cc+u,y,ht),(cc+v,y,ht),(cc+v,y,ht+q),(cc+u,y,ht+p)][::o]) for y,o in((Y1,-1),(y1,1))]; P.poly("壁_石",[(cc+u,Y1+.03,ht+p+.03),(cc+u,y1-.03,ht+p+.03),(cc+v,y1-.03,ht+q+.03),(cc+v,Y1+.03,ht+q+.03)][::1])
        [P.box("壁_石",x0-T-.08,x1+T+.08,Y1,Y1+q,z,z+.12,bottom=True) for z,q in((3.62,.14),(ht-.14,.2))]; n=3; gx=(W-.8)/n
        for i in range(n): u=x0+.4+gx*i+gx/2; P.box("壁_石",u-.52,u+.52,Y1,Y1+.07,3.95,5.65,bottom=True); P.box("木",u-.42,u+.42,Y1+.07,Y1+.09,4.05,5.55,bottom=True); [P.front("窓",u+a,u+a+.35,z,z+.66,Y1+.092) for a in(-.38,.03) for z in(4.1,4.84)]
        [P.box("壁_石",x-.16,x+.16,Y1,Y1+.12,0,ht-.14) for x in(x0+.05,x1-.05)]; [P.poly(q,v) for q,v in(("屋根_茶",[(x0-T,y0-.3,H-.4),(x1+T,y0-.3,H-.4),(x1+T,y1,H+.6),(x0-T,y1,H+.6)]),(wl,[(x1+T,y0,H-.35),(x1+T,y1,H-.35),(x1+T,y1,H+.6)]),(wl,[(x0-T,y1,H-.35),(x0-T,y0,H-.35),(x0-T,y1,H+.6)]))]; ty=Y1+.004; tz=3.33; th=.44
    else:
        P.box(wl,x0-T,x1+T,y1,Y1,2.95,H+.7,bottom=True); P.box(bg,x0-T,x1+T,Y1,Y1+.14,2.7,3.45,bottom=True); n=r.choice((2,2,3)); gx=(W-.6)/n; e=min(gx/2-.14,r.choice((.6,.86,1.1))); lo=r.choice((3.75,3.95,4.0)); hi=r.choice((5.15,5.3))
        for i in range(n): u=x0+.3+gx*(i+.5); P.box("サッシ",u-e,u+e,Y1,Y1+.04,lo,hi,bottom=True); P.front("窓",u-e+.06,u-.02,lo+.05,hi-.05,Y1+.042); P.front(r.choice(("窓","窓","カーテン_白")),u+.02,u+e-.06,lo+.05,hi-.05,Y1+.042); L>=2 and r.random()<.5 and [bar(P,"鉄_灰",(u-e,Y1+.16,z),(u+e,Y1+.16,z),.014,4) for z in(lo+.05,lo+.3,lo+.55)]
        if r.random()<.6: u=x1-.2 if r.random()<.5 else x0+.2; P.box(bg,u-.09,u+.09,Y1+.12,Y1+.72,3.75,H+.4,bottom=True); [omote.text(at(P,u,Y1+.42,-o*math.pi/2),ink,word,.17,H+.28,min(.4,(H-3.6)/(len(word)*1.12)),.094,down=True,bold=.13) for o in(1,-1)]; [bar(P,"鉄_灰",(u,Y1,z),(u,Y1+.14,z),.02,4) for z in(4.0,H+.1)]
        if L>=2 and r.random()<.5: u=x0+.3+gx; P.box("室外機",u-.38,u+.38,Y1+.02,Y1+.3,3.5,4.05,bottom=True)
        P.poly("屋上",[(x0-T,y0,H),(x1+T,y0,H),(x1+T,y1,H),(x0-T,y1,H)]); [P.box("側溝",*q,z,z+.08,bottom=True) for q,z in(((x0-T-.02,x1+T+.02,y1-.02,Y1+.04),H+.7),((x0-T-.02,x1+T+.02,y0-.04,y0+.14),H+.02))]; ty=Y1+.144; tz=3.075; th=.52
        if tent:
            for i in range(N:=max(6,round(W/.34))):
                u,v=x0+W*i/N,x0+W*(i+1)/N; q=[(u,Y1+.02,2.68),(v,Y1+.02,2.68),(v,Y1+.95,2.3),(u,Y1+.95,2.3)]; P.poly(tent[i%2],q[::-1]); P.poly(tent[i%2],q); P.box(tent[i%2],u,v,Y1+.95,Y1+.962,2.12,2.31,bottom=True)
    t=min(th,(W-1.2-(omote.width(sub,.22)+.35 if sub else 0))/(len(word)*.98)); q=omote.width(word,t)+(.35+omote.width(sub,.22) if sub else 0); cx=(x0+x1)/2+q/2; omote.text(P,ink,word,cx,tz+t/2,t,ty,bold=.14); sub and L>=2 and omote.text(P,ink,sub,cx-omote.width(word,t)-.35,tz+.06,.22,ty,bold=.12)
    if L<2: return
    if k=="時計屋": tokei_(at(P,(x0+x1)/2,Y1,0),0,H+1.38,.40)
    car and kit.car(P,(x1+w/2)/2+.1,d/2-2.7,r)
    if L<3: P.front("店の窓",c-.85,c+.85,F,2.3,y1-.05); return
    a,b=x0+.005,x1-.005; fl={"町家":"側溝","看板":"木","塗り":"店の床"}[st]; P.poly(fl,[(a,yb,F),(b,yb,F),(b,y1,F),(a,y1,F)]); P.poly("内_白" if st!="町家" else "木",[(a,yb,ZC),(b,yb,ZC),(b,y1,ZC),(a,y1,ZC)][::-1]); P.front(I,a,b,F,ZC,yb)
    if st=="町家": [P.box("木",a,b,v-.06,v+.06,ZC-.14,ZC,bottom=True) for v in(yb+1.4,yb+3.0,yb+4.6) if v<y1-.2]; [denkyu(P,x,v,2.15) for x in((a+c)/2,(b+c)/2) for v in(yb+1.9,y1-1.3)]; [P.box("店の灯",x-.16,x+.16,v-.16,v+.16,ZC-.12,ZC-.05,bottom=True) for x in(c,) for v in(yb+2.2,y1-1.)]
    else: from gakko import lamp; [lamp(P,x,v,ZC,1.) for x in((a+c)/2,(b+c)/2) for v in(yb+1.3,y1-1.4)]
    naka(P,k,a,b,yb,y1,c,r); soto(P,k,x0,x1,c,Y1,d/2,r)
