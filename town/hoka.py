"""台帳の残りの、小さい場所の組。名は l["name"]。
   テニスコート、釣り堀、ビニールハウス、貸し農園、墓石の店、トラックの会社、ガスの店、リサイクルの置き場、貸しビデオの店（もう閉店）、宅配の営業所、印刷の工場、会社の寮（いまは空き）、古い墓地、見晴らしの広場"""
import math,random
import kit,omote,share,michi,kuruma,hashira
from michi import bar,drum
from yuya import wall,sash
from ichiba import at
from ohmise import hako,yuka,pole,T
from goraku import kuruma_
import yokocho                                             # 字（ヘ）
omote.K.setdefault("ヅ",omote.K["ツ"]+omote.T); omote.K.setdefault("ペ",omote.K["ヘ"]+omote.K["プ"][len(omote.K["フ"]):]) if "プ" in omote.K else None
def saku(P,L,x0,x1,y0,y1,h,ana=None):
    """金あみの柵。ana は表（y1）で空ける x の幅"""
    E=[((x0,y0),(x1,y0)),((x0,y0),(x0,y1)),((x1,y0),(x1,y1))]+([((x0,y1),(ana[0],y1)),((ana[1],y1),(x1,y1))] if ana else [((x0,y1),(x1,y1))])
    for a,b in E:
        n=max(1,round(math.dist(a,b)/2.5)); [bar(P,"鉄_灰",(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,0),(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,h),.028,5) for i in range(n+1)]; [bar(P,"鉄_灰",(*a,z),(*b,z),.02,4) for z in(.1,h)]
        if L>2: m=int(math.dist(a,b)/.35); [bar(P,"葉_暗",(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m,.1),(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m,h),.004,3) for i in range(m)]; [bar(P,"葉_暗",(*a,.1+.35*j),(*b,.1+.35*j),.004,3) for j in range(int(h/.35))]
def tenisu(P,w,d,r,L):
    n=max(1,int((w-3)/15)); y0=-d/2+1.5; y1=min(y0+30,d/2-5); m=(y0+y1)/2; X=n*7.5; P.poly("葉_暗",[(-X,y0,.02),(X,y0,.02),(X,y1,.02),(-X,y1,.02)]); saku(P,L,-X,X,y0,y1,3.2,(-1,1)); k=min(1,(y1-y0-3)/23.8)
    for i in range(n):
        c=-X+7.5+15*i; ln=lambda x0,x1,a,b: P.poly("看板_白",[(c+x0,m+a*k,.026),(c+x1,m+a*k,.026),(c+x1,m+b*k,.026),(c+x0,m+b*k,.026)]); [ln(x-.03,x+.03,-11.9,11.9) for x in(-5.5,-4.1,4.1,5.5)]; [ln(-5.5,5.5,y-.03,y+.03) for y in(-11.9,11.9)]; [ln(-4.1,4.1,y-.03,y+.03) for y in(-6.4,6.4)]; ln(-.03,.03,-6.4,6.4); [bar(P,"葉_暗",(c+o*6.2,m,0),(c+o*6.2,m,1.07),.04,8) for o in(-1,1)]; bar(P,"看板_白",(c-6.2,m,1.05),(c+6.2,m,1.05),.035,5); L>1 and [bar(P,"鉄",(c-6.2,m,.15*j),(c+6.2,m,.15*j),.004,3) for j in range(1,7)]
    d/2-y1>4 and kuruma_(P,-w/2+2,w/2-3,d/2-2.8,r,.3)
def tsuribori(P,w,d,r,L):
    X=w/2-2.5; y0=-d/2+2; y1=d/2-7; [P.box("側溝",*q,0,.45) for q in((-X,X,y0,y0+.3),(-X,X,y1-.3,y1),(-X,-X+.3,y0+.3,y1-.3),(X-.3,X,y0+.3,y1-.3))]; P.poly("池",[(-X+.3,y0+.3,.25),(X-.3,y0+.3,.25),(X-.3,y1-.3,.25),(-X+.3,y1-.3,.25)]); P.poly("葉_暗",[(-X+.3,y0+.3,.245),(X-.3,y0+.3,.245),(X-.3,y1-.3,.245),(-X+.3,y1-.3,.245)])
    P.box("木",-.6,.6,y0+3,y1,.40,.48,bottom=True); [bar(P,"木",(o*.55,y,0),(o*.55,y,.42),.05,6) for o in(-1,1) for y in(y0+3.2,(y0+y1)/2,y1-.6)]; r2=random.Random(2)
    if L>=2:
        for i in range(int((y1-y0-2)/1.6)):
            for o in(-1,1): y=y0+1.2+1.6*i; P.box(r2.choice(("箱_青","箱_赤","箱_黄")),*sorted((o*(X+.25),o*(X+.6))),y,y+.4,0,.38); r2.random()<.5 and bar(P,"壁_茶",(o*(X+.1),y+.2,.6),(o*(X-2.4),y+.5,1.5),.012,4)
    x1=w/2-1; hako(P,x1-5,x1,y1+.6,y1+4.2,.1,2.9,"板壁",(x1-4.6,x1-3.2),[(x1-2.8,x1-.4,.9,2.0)],L); P.box("鉄板_緑",x1-5.4,x1+.3,y1+.3,y1+4.9,2.9,3.02,bottom=True); P.box("看板_白",x1-5,x1,y1+4.9,y1+4.95,3.02,3.7,bottom=True); omote.text(P,"看板_青","ツリボリ",x1-2.5+omote.width("ツリボリ",.5)/2,3.6,.5,y1+4.954,bold=.15); L>1 and tenpo_nobori(P,-w/2+1,d/2-.6,"看板_青","ツリボリ",r)
def tenpo_nobori(*a): import tenpo; tenpo.nobori(*a)
def hausu(P,w,d,r,L):
    n=max(1,int((w-1.5)/6.6)); y0=-d/2+1.2; y1=d/2-2.5; g=5.6
    for i in range(n):
        c=-w/2+1+6.6*i+g/2; N=12; A=[(c-g/2*math.cos(math.pi*j/N),2.9*math.sin(math.pi*j/N)**.75) for j in range(N+1)]
        for (a,p),(b,q) in zip(A,A[1:]): e=[(a,y0,p),(b,y0,q),(b,y1,q),(a,y1,p)]; P.poly("硝子",e); L>1 and P.poly("硝子",[(x,y,z-.02) for x,y,z in e][::-1])
        if L>1: m=int((y1-y0)/(1. if L>2 else 3.)); [[bar(P,"鉄_灰",(a,y0+(y1-y0)*k/m,p),(b,y0+(y1-y0)*k/m,q),.014,4) for (a,p),(b,q) in zip(A,A[1:])] for k in range(m+1)]; bar(P,"鉄_灰",(c,y0,2.9),(c,y1,2.9),.016,4); P.box("サッシ",c-.75,c-.7,y1-.02,y1+.03,0,2.1); P.box("サッシ",c+.7,c+.75,y1-.02,y1+.03,0,2.1); P.box("サッシ",c-.75,c+.75,y1-.02,y1+.03,2.05,2.1,bottom=True)
        for u in(-1.7,-.6,.6,1.7) if L>1 else ():
            P.box("土",c+u-.35,c+u+.35,y0+.8,y1-1.,0,.18)
            if L>2: [michi.bush(P,c+u,y0+1.2+.7*k,.15,.22,r,9,"葉_明" if (i+k)%5 else "葉") for k in range(int((y1-y0-2.4)/.7))]
def nouen(P,w,d,r,L):
    P.poly("土",[(-w/2+.3,-d/2+.3,.02),(w/2-.3,-d/2+.3,.02),(w/2-.3,d/2-.6,.02),(-w/2+.3,d/2-.6,.02)]); a=max(2,int((w-1)/3.4)); b=max(1,int((d-2.4)/4.6)); C=("葉","葉_明","葉_暗")
    for i in range(a):
        for j in range(b):
            x=-w/2+.8+(w-1.6)*i/a; y=-d/2+.8+(d-3)*j/b; W=(w-1.6)/a-.7; D=(d-3)/b-.8; k=r.randrange(5)
            for q in range(3): u=x+W*(q+.5)/3; P.box("土",u-.3,u+.3,y,y+D,.02,.17)
            if L<2: continue
            P.box("木",x-.03,x+.03,y+D,y+D+.03,0,.7); P.box("看板_白",x-.13,x+.13,y+D+.03,y+D+.04,.45,.68,bottom=True)
            if k<3: [michi.bush(P,x+W*(q+.5)/3,y+.35+.55*m,.15,(.16,.22,.28)[k],r,8 if L>2 else 4,C[k]) for q in range(3) for m in range(int((D-.3)/.55))]
            elif k==3: [(bar(P,"木",(x+W*q/2,y+.4+.9*m,0),(x+W*q/2,y+.4+.9*m,1.7),.012,4),michi.bush(P,x+W*q/2,y+.4+.9*m,.3,.3,r,14,"葉")) for q in(0,1,2) for m in range(int((D-.3)/.9))]
    P.box("鉄板_緑",w/2-2.2,w/2-.5,d/2-2.2,d/2-.9,.02,1.9); bar(P,"車_銀",(w/2-2.8,d/2-1.2,0),(w/2-2.8,d/2-1.2,.8),.02,5); P.box("看板_緑",-w/2+.8,-w/2+3.,d/2-.7,d/2-.65,.9,1.6,bottom=True); omote.text(P,"看板_白","ノウエン",-w/2+1.9+omote.width("ノウエン",.4)/2,1.47,.4,d/2-.646,bold=.14); [P.box("木",-w/2+u,-w/2+u+.06,d/2-.7,d/2-.65,0,.9) for u in(1.,2.75)]
def hakaishi(P,x,y,r,s=1.,m="壁_灰"): P.box("側溝",x-.45*s,x+.45*s,y-.45*s,y+.45*s,0,.2*s); P.box(m,x-.33*s,x+.33*s,y-.33*s,y+.33*s,.2*s,.45*s); P.box(m,x-.24*s,x+.24*s,y-.24*s,y+.24*s,.45*s,.62*s); P.box(m,x-.145*s,x+.145*s,y-.145*s,y+.145*s,.62*s,1.3*s); [P.box("車_銀",x+o*.3*s-.03,x+o*.3*s+.03,y+.2*s,y+.26*s,.45*s,.62*s) for o in(-1,1)]
def boseki(P,w,d,r,L):
    x1=w/2-1; x0=x1-min(8,w*.5); y0=-d/2+1.; y1=y0+min(6,d*.4); hako(P,x0,x1,y0,y1,.1,3.4,"壁_クリーム",(x0+.5,x0+2.1),[(x0+2.6,x1-.4,.7,2.3)],L); P.box("側溝",x0-.4,x1+.3,y0-.3,y1+.8,3.4,3.6,"屋上",bottom=True); P.box("鉄",x0-.4,x1+.3,y1+.8,y1+.86,3.4,4.2,bottom=True); s="ナシノイシザイ"; h=min(.55,(x1-x0)/(len(s)*.98)); omote.text(P,"看板_白",s,(x0+x1)/2+omote.width(s,h)/2,3.8+h/2,h,y1+.864,bold=.14); M=("壁_灰","鉄","側溝","タイル_灰")
    for i in range(int((x0-1.2+w/2)/1.5)):
        for j in range(max(1,int((d-3)/2.2))): hakaishi(P,-w/2+1.2+1.5*i,d/2-1.4-2.2*j,r,r.uniform(.8,1.1),M[(i*3+j)%4])
    if L<2: return
    P.box("側溝",x0,x0+1.2,y1+1.4,y1+2.2,0,.5); [P.box("側溝",x0+1.6+.3*i,x0+1.8+.3*i,y1+1.3,y1+2.6,0,1.1) for i in range(5)]; d/2-y1>7 and kit.car(P,x1-1.6,d/2-2.8,r); z=lambda x: (P.box("側溝",x-.3,x+.3,d/2-.9,d/2-.3,0,.5),drum(P,"側溝",x,d/2-.6,.09,.09,.5,1.4,8),P.box("側溝",x-.25,x+.25,d/2-.85,d/2-.35,1.4,1.75),P.box("側溝",x-.38,x+.38,d/2-.98,d/2-.22,1.75,1.85,bottom=True)); z(x0-.2)
def torakku(P,x,y,a,m,r):
    """箱を積んだ4トン車"""
    Q=at(P,x,y,a); W=1.1; Q.box("鉄",-.45,.45,-3.9,3.4,.55,.8,bottom=True); Q.box("看板_白",-W,W,-3.9,1.6,.95,3.3,bottom=True); Q.box(m,-W-.005,W+.005,-3.85,1.55,1.9,2.15,bottom=True); Q.box("看板_白",-W+.05,W-.05,1.8,3.6,.75,2.0,bottom=True); q=[(-W+.05,3.6,2.0),(W-.05,3.6,2.0),(W-.12,3.25,2.75),(-W+.12,3.25,2.75)]; Q.poly("車_窓",[q[1],q[0],q[3],q[2]]); Q.poly("看板_白",[(-W+.12,1.8,2.75),(W-.12,1.8,2.75),(W-.12,3.25,2.75),(-W+.12,3.25,2.75)])
    for o in(-1,1): e=[(o*(W-.05),1.8,2.0),(o*(W-.05),3.6,2.0),(o*(W-.12),3.25,2.75),(o*(W-.12),1.8,2.75)]; Q.poly("看板_白",e[::o]); f=[(o*(W-.045),2.0,2.05),(o*(W-.045),3.3,2.05),(o*(W-.105),3.1,2.65),(o*(W-.105),2.0,2.65)]; Q.poly("車_窓",f[::o]); Q.box("前照灯",*sorted((o*.65,o*.95)),3.6,3.62,.95,1.15,bottom=True); Q.box("鉄",*sorted((o*1.15,o*1.3)),3.3,3.4,1.9,2.4,bottom=True)
    Q.poly("看板_白",[(-W+.05,1.8,2.0),(-W+.12,1.8,2.75),(W-.12,1.8,2.75),(W-.05,1.8,2.0)][::1]); Q.box("鉄",-W+.05,W-.05,3.6,3.66,.45,.8,bottom=True); [drum_x(Q,o*(W-.2),v) for o in(-1,1) for v in(2.7,-2.4)]
def drum_x(P,x,y,R=.42,t=.13):
    n=16; C=[(y+R*math.cos(math.tau*i/n),R+R*math.sin(math.tau*i/n)) for i in range(n)]; [P.poly("タイヤ",[(x+o*t,u,v) for u,v in C][::o]) for o in(1,-1)]; [P.poly("タイヤ",[(x-t,*a),(x-t,*b),(x+t,*b),(x+t,*a)][::-1]) for a,b in zip(C,C[1:]+C[:1])]; [P.poly("車_銀",[(x+o*(t+.004),y+.22*math.cos(math.tau*i/n),R+.22*math.sin(math.tau*i/n)) for i in range(n)][::o]) for o in(1,-1)]
def unsou(P,w,d,r,L,s="ナシノウンソウ",bg="看板_青",m="看板_青",taku=False):
    W=min(w-4,30); D=min(d*.4,12); x0,x1=-W/2,W/2; y0=-d/2+1; y1=y0+D; z=1.0; H=5.6; n=max(2,int((W-5)/3.8)); wall(P,"y",y1,x0,x1,0,H,[(x0+.5+3.8*i,x0+3.5+3.8*i,z,z+3.) for i in range(n)]+[(x1-3.4,x1-2.4,.1,2.2)],"鉄板_灰","内_白",T,"サッシ"); wall(P,"y",y0,x0,x1,0,H,[],"内_白","鉄板_灰",T); [wall(P,"x",x,y0,y1,0,H,[],*(("内_白","鉄板_灰") if o<0 else ("鉄板_灰","内_白")),T) for x,o in((x0,-1),(x1,1))]; P.box("鉄板_青",x0-.3,x1+.3,y0-.3,y1+.3,H,H+.35,"屋上",bottom=True); P.box("側溝",x0,x1-4,y0,y1+1.2,0,z-.004); P.box("鉄板_青",x0,x1-4,y1+T,y1+3.2,z+3.2,z+3.35,bottom=True); P.box(bg,x0-T,x1+T,y1+T,y1+T+.08,H-.85,H,bottom=True); omote.text(P,"看板_白",s,omote.width(s,.62)/2,H-.1,.62,y1+T+.084,bold=.15)
    if L<2: return
    for i in range(n):
        if d/2-y1>10.5: r.random()<.65 and torakku(P,x0+2+3.8*i,y1+5.3,0,m,r)
    [P.box("タイヤ",x0+.6+3.8*i+q,x0+.85+3.8*i+q,y1+1.2,y1+1.3,.45,.9,bottom=True) for i in range(n) for q in(0,2.6)]; kit.car(P,x1-1.8,y1+3.2,r)
    if L<3: return
    from gakko import lamp; yuka(P,x0,x1-4,y0,y1,z,z+3.9,"側溝"); yuka(P,x1-4,x1,y0,y1,.1,2.7); P.box("内_白",x1-4.05,x1-3.95,y0,y1,0,H); [lamp(P,x0+2+4*i,(y0+y1)/2,z+3.9,1.4) for i in range(int((W-5)/4))]; [P.box(r.choice(("段ボール","段ボール","木")),u,u+.55,v,v+.5,z+.5*k,z+.48+.5*k) for u in[x0+.6+.75*i for i in range(int((W-6)/.75))] for v in(y0+.6,y0+1.6,y0+3.8) for k in range(r.randint(0,4))]
def takuhai(P,w,d,r,L): unsou(P,w,d,r,L,"タクハイ ナシノ".replace(" ",""),"看板_緑","看板_緑")
def gasu(P,w,d,r,L):
    x0=-w/2+1; x1=x0+min(7,w*.5); y0=-d/2+1.; y1=d/2-2.4; hako(P,x0,x1,y0,y1,.1,3.2,"壁_クリーム",(x1-2.2,x1-.6),[(x0+.4,x1-2.6,.5,2.3)],L); P.box("壁_クリーム",x0-T,x1+T,y0-T,y1+T,3.2,6.,"屋上",bottom=True); P.box("橙",x0-T,x1+T,y1+T,y1+T+.12,2.75,3.4,bottom=True); s="ナシノガス"; omote.text(P,"看板_白",s,(x0+x1)/2+omote.width(s,.5)/2,3.3,.5,y1+T+.124,bold=.15); [P.box("サッシ",u,u+1.6,y1+T,y1+T+.03,4.,5.2,bottom=True) or P.front("窓",u+.05,u+1.55,4.05,5.15,y1+T+.032) for u in(x0+.6,x1-2.2)]
    a=x1+1.2; b=w/2-.8
    if b-a>2: [P.box("壁_灰",*q,0,1.8) for q in((a,b,y0,y0+.15),(a,a+.15,y0+.15,y0+4.5),(b-.15,b,y0+.15,y0+4.5))]; P.box("鉄板_灰",a-.2,b+.2,y0-.1,y0+5,2.7,2.8,bottom=True); [P.box("鉄_灰",x-.04,x+.04,y-.04,y+.04,1.8 if y<y0+4 else 0,2.7) for x in(a+.1,b-.1) for y in(y0+.1,y0+4.7)]; [(drum(P,"側溝",a+.45+.42*i,y0+.6+.45*j,.16,.16,.02,1.15,12),drum(P,"鉄_灰",a+.45+.42*i,y0+.6+.45*j,.1,.08,1.15,1.32,8)) for i in range(int((b-a-.6)/.42)) for j in range(8 if L>1 else 3) if (i*5+j)%7]; P.box("看板_白",a+.3,a+1.5,y0+5,y0+5.03,2.0,2.6,bottom=True); omote.text(P,"看板_赤","カキゲンキン",a+.9+omote.width("カキゲンキン",.18)/2,2.42,.18,y0+5.034,bold=.15); L>1 and kit.car(P,(a+b)/2,d/2-2.8,r)
    if L>2: from gakko import lamp,jimu; yuka(P,x0,x1,y0,y1,.1,3.); lamp(P,(x0+x1)/2,y1-2,3.,1.); share.put(P,"先生の机",jimu,x0+1.4,y1-3,.1); [P.box("看板_白",x0+.4+.8*i,x0+1.+.8*i,y0+.1,y0+.6,.1,1.0) for i in range(3)]
def risaikuru(P,w,d,r,L):
    saku(P,L,-w/2+.6,w/2-.6,-d/2+.6,d/2-1.,2.0,(-3,3)); m=("車_銀","箱_青","葉_暗","段ボール","看板_白","壁_茶"); s=("カン","ビン","ペット","ダンボール","カミ","テツ"); n=max(3,min(6,int((w-3)/3.6))); g=(w-3)/n; y=-d/2+1.2
    for i in range(n):
        x=-w/2+1.5+g*i; [P.box("側溝",*q,0,1.6) for q in((x,x+.15,y,y+4),(x+.15,x+g,y,y+.15))]; P.box("看板_緑",x+g/2-.7,x+g/2+.7,y+.15,y+.18,1.2,1.55,bottom=True); all(c in omote.K for c in s[i]) and omote.text(P,"看板_白",s[i],x+g/2+omote.width(s[i],.24)/2,1.5,.24,y+.184,bold=.14)
        if L>1: [P.box(m[i],u,u+.7,v,v+.6,.45*k,.44+.45*k) for u in[x+.4+.8*q for q in range(int((g-.5)/.8))] for v in(y+.5,y+1.3,y+2.2) for k in range(r.randint(0,3))]
    P.box("側溝",w/2-1.5,w/2-1.35,y,y+4,0,1.6); L>1 and (P.box("看板_黄",w/2-4.5,w/2-2.9,d/2-6,d/2-3.6,.5,1.6),P.box("鉄",w/2-4.6,w/2-2.8,d/2-6.1,d/2-3.5,.1,.5),bar(P,"看板_黄",(w/2-3.7,d/2-3.6,.6),(w/2-3.7,d/2-2.4,.2),.08,5),kit.car(P,-w/2+3,d/2-4.4,r))
def bideo(P,w,d,r,L):
    W=min(w-3,18); D=min(d*.5,14); x0,x1=-W/2,W/2; y0=-d/2+1; y1=y0+D; hako(P,x0,x1,y0,y1,.08,4.6,"壁_クリーム",(x0+W*.4,x0+W*.4+2),[(x0+.5,x0+W*.4-.5,.5,2.5),(x0+W*.4+2.5,x1-.5,.5,2.5)],min(L,2)); P.box("看板_青",x0-T,x1+T,y1+T,y1+T+.2,3.1,4.6,bottom=True); s="ビデオ"; omote.text(P,"看板_黄",s,omote.width(s,1.1)/2,4.4,1.1,y1+T+.204,bold=.16); P.poly("屋上",[(x0-T,y0-T,4.6),(x1+T,y0-T,4.6),(x1+T,y1+T,4.6),(x0-T,y1+T,4.6)]); [P.box("シャッター",a,b,y1+T,y1+T+.04,.08,2.7) for a,b in((x0+.4,x0+W*.4-.4),(x0+W*.4+2.4,x1-.4))]; c=x0+W*.4+1; P.box("看板_白",c-.4,c+.4,y1+T,y1+T+.02,1.1,1.7,bottom=True); omote.text(P,"看板_赤","ヘイテン",c+omote.width("ヘイテン",.2)/2,1.55,.2,y1+T+.024,bold=.14); pole(P,-w/2+1.4,d/2-1.2,8,s,"看板_青","看板_黄",2.4)
    if L>1: [michi.bush(P,r.uniform(-w/2+1,w/2-1),r.uniform(y1+1,d/2-.6),0,r.uniform(.1,.3),r,14,"葉") for _ in range(30)]; P.box("鉄_灰",-w/2+.5,w/2-.5,d/2-.5,d/2-.44,.5,.56,bottom=True); [P.box("看板_黄",x-.08,x+.08,d/2-.55,d/2-.39,0,.75) for x in(-w/2+1,-w/6,w/6,w/2-1)]
def insatsu(P,w,d,r,L):
    W=min(w-2,14); D=min(d-4,14); x0,x1=-W/2,W/2; y1=d/2-2.6; y0=y1-D; hako(P,x0,x1,y0,y1,.08,4.2,"鉄板_灰",(x0+.6,x0+3.4),[(x0+4,x1-.5,1.,2.5)],L); kit.gable(P,"鉄板_青","鉄板_灰",x0-T,x1+T,y0-T,y1+T,4.2,1.5,.35); P.box("看板_白",x0+.4,x1-.4,y1+T,y1+T+.08,3.1,3.8,bottom=True); s="ナシノインサツ"; h=min(.55,(W-1.4)/(len(s)*.98)); omote.text(P,"看板_青",s,omote.width(s,h)/2,3.45+h/2,h,y1+T+.084,bold=.14)
    if L>1: [P.box("看板_白",x1-1.6,x1-.6,y1+.4,y1+1.2,.1+.16*k,.25+.16*k) for k in range(6)]; michi.bike(P,x0+4.6,y1+.9,.1,r)
    if L>2:
        from gakko import lamp; yuka(P,x0,x1,y0,y1,.08,4.,"側溝"); [lamp(P,x,y,3.4,1.4) for x in(x0+W*.3,x0+W*.75) for y in(y0+3,y1-3)]
        for i in range(max(1,int((D-5)/3.6))): y=y0+1+3.6*i; P.box("壁_薄緑",x1-5.4,x1-1,y,y+1.7,.08,1.3); [drum_x(P,x1-4.6+1.2*q,y+.85,.4,.35) for q in range(3)]; P.box("看板_白",x1-6.4,x1-5.4,y+.3,y+1.4,.5,.95)
        [P.box("看板_白",x0+.4+1.1*i,x0+1.3+1.1*i,y0+.5+1.*j,y0+1.2+1.*j,.2,.2+.2*r.randint(1,6)) for i in range(int((W-7)/1.1)) for j in range(4)]
def ryou(P,w,d,r,L):
    W=min(w-4,26); D=min(d-7,10); x0,x1=-W/2,W/2; y0=-d/2+1.4; y1=y0+D; H=9.; O="壁_灰"; P.box(O,x0,x1,y0,y1,0,H,"屋上"); n=int(W/3); g=W/n
    for f in range(3):
        for i in range(n):
            a=x0+g*i; z=3*f+.2
            if f==0 and i==n//2: P.box("木",a+.5,a+g-.5,y1,y1+.04,0,2.2,bottom=True); [P.box("板壁",a+.4,a+g-.4,y1+.04,y1+.07,.5+.6*k,.68+.6*k,bottom=True) for k in range(3)]; continue
            P.box("サッシ",a+.4,a+g-.4,y1,y1+.03,z+.8,z+2.2,bottom=True); q=r.random(); P.front("窓" if q<.6 else "板壁" if q<.8 or f==0 else "カーテン_茶",a+.45,a+g-.45,z+.85,z+2.15,y1+.032); P.box("サッシ",a+g/2-.03,a+g/2+.03,y1+.032,y1+.05,z+.85,z+2.15); P.box("側溝",a+.3,a+g-.3,y1,y1+.12,z+.68,z+.78,bottom=True); P.front("窓",a+.5,a+g-.5,z+.9,z+2.1,y0-.01,-1)
    P.box("側溝",x0-.1,x1+.1,y0-.1,y1+.1,H,H+.3,"屋上"); s="カンヅメリョウ"; omote.text(P,"側溝",s,omote.width(s,.6)/2,8.8,.6,y1+.006,bold=.12); saku(P,L,-w/2+.5,w/2-.5,-d/2+.5,d/2-.8,1.8)
    if L>1: [michi.bush(P,r.uniform(-w/2+1,w/2-1),r.uniform(y1+.4,d/2-1.2),0,r.uniform(.2,.5),r,20) for _ in range(26)]; P.box("看板_白",-.6,.6,d/2-.78,d/2-.76,.9,1.5,bottom=True); omote.text(P,"看板_赤","キケン",omote.width("キケン",.25)/2,1.4,.25,d/2-.755,bold=.15)
def bochi(P,w,d,r,L):
    P.poly("砕石",[(-w/2+.3,-d/2+.3,.02),(w/2-.3,-d/2+.3,.02),(w/2-.3,d/2-.4,.02),(-w/2+.3,d/2-.4,.02)]); M=("壁_灰","側溝","側溝","タイル_灰")
    for i in range(int((w-1.6)/1.45)):
        for j in range(int((d-2)/2.0)):
            if r.random()<.86: hakaishi(P,-w/2+1.3+1.45*i,-d/2+1.2+2.0*j,r,r.uniform(.6,1.),r.choice(M)); L>1 and r.random()<.4 and [bar(P,"木",(-w/2+1.0+1.45*i+.12*k,-d/2+.68+2.0*j,.2),(-w/2+1.0+1.45*i+.12*k,-d/2+.68+2.0*j,r.uniform(1.3,1.7)),.012,4) for k in range(r.randint(1,5))]
    L>1 and [P.box("側溝",-w/2+.3+.62*i-.18,-w/2+.3+.62*i+.18,d/2-1.05,d/2-.8,0,.55+.1*(i%3)) for i in range(1,min(7,int(w/.62)-1))]
def miharashi(P,w,d,r,L):
    P.poly("歩道",[(-w/2+.2,-d/2+.2,.02),(w/2-.2,-d/2+.2,.02),(w/2-.2,d/2-.3,.02),(-w/2+.2,d/2-.3,.02)]); import shisetsu
    for a,b in(((-w/2+.5,-d/2+.6),(w/2-.5,-d/2+.6)),((-w/2+.5,-d/2+.6),(-w/2+.5,d/2-2)),((w/2-.5,-d/2+.6),(w/2-.5,d/2-2))): n=max(2,round(math.dist(a,b)/1.6)); [bar(P,"木",(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,0),(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,1.15),.06,7) for i in range(n+1)]; [bar(P,"木",(*a,z),(*b,z),.045,6) for z in(.55,1.08)]
    [share.put(P,"ベンチ",lambda Q:shisetsu.bench(Q),x,-d/2+2.4,.02,math.pi) for x in(-w*.22,w*.22)]; P.box("側溝",-.45,.45,-d/2+1.1,-d/2+1.5,0,.8); P.poly("看板_白",[(-.6,-d/2+1.0,.8),(.6,-d/2+1.0,.8),(.6,-d/2+1.6,1.1),(-.6,-d/2+1.6,1.1)][::-1]); P.poly("看板_白",[(-.6,-d/2+1.0,.8),(.6,-d/2+1.0,.8),(.6,-d/2+1.6,1.1),(-.6,-d/2+1.6,1.1)]); drum(P,"鉄_灰",w*.36,-d/2+1.4,.06,.06,0,1.2,8); b=at(P,w*.36,-d/2+1.4,0); bar(b,"看板_青",(0,.25,1.42),(0,-.3,1.3),.11,10); L>1 and michi.leafy(P,-w/2+2,d/2-2.4,5.5,r,1,1)
def goukou(P,w,d,r,L):
    P.poly("土",[(-w/2+.3,-d/2+.3,.02),(w/2-.3,-d/2+.3,.02),(w/2-.3,d/2-.3,.02),(-w/2+.3,d/2-.3,.02)]); y=-d/2+3.2; a=[(-w/2+.4,.3),(-w/4,2.4),(-1.6,3.3),(1.6,3.4),(w/4,2.2),(w/2-.4,.3)]      # 土の盛り上がりと、口
    for (x0,p),(x1,q) in zip(a,a[1:]): P.poly("土",[(x0,-d/2+.3,p*.9),(x1,-d/2+.3,q*.9),(x1,y,q),(x0,y,p)]); P.poly("土",[(x1,y+1.,0),(x0,y+1.,0),(x0,y,p),(x1,y,q)]) if not(x0<0<x1) else 0
    P.poly("土",[(1.6,y+.02,2.8),(-1.6,y+.02,2.8),(-1.6,y+.02,3.3),(1.6,y+.02,3.4)]); P.box("鉄",-.8,.8,y-.6,y+.3,0,2.1); P.box("側溝",-1.6,-.8,y-.6,y+1.1,0,2.1); P.box("側溝",.8,1.6,y-.6,y+1.1,0,2.1); P.box("側溝",-1.6,1.6,y-.6,y+1.1,2.1,2.9,bottom=True); P.box("鉄_灰",-.8,.8,y+.4,y+.48,0,2.1); [bar(P,"鉄",(-.7+.2*i,y+.5,0),(-.7+.2*i,y+.5,2.1),.02,5) for i in range(8)]; P.box("鉄",-.1,.1,y+.5,y+.6,1.0,1.2,bottom=True); P.box("木",2.2,3.4,y+2.,y+2.06,.8,1.5,bottom=True); [P.box("木",x,x+.07,y+2.,y+2.06,0,.8) for x in(2.3,3.2)]; P.box("看板_白",2.3,3.3,y+2.06,y+2.065,.88,1.42,bottom=True); omote.text(P,"鉄","ボウクウゴウ",2.8+omote.width("ボウクウゴウ",.15)/2,1.36,.15,y+2.068)
    if L>1: [michi.bush(P,r.uniform(-w/2+.6,w/2-.6),r.uniform(-d/2+.6,y),r.uniform(.6,2.2),r.uniform(.25,.6),r,24) for _ in range(28)]; [michi.leafy(P,o*w*.32,-d/2+1.6,r.uniform(5,7),r,1,1) for o in(-1,1)]
def denpa(P,w,d,r,L):
    """携帯の電波の塔。白い1本の柱に、3方向の細長い箱"""
    c=-d/2+3.4; H=32; saku(P,L,-3.2,3.2,c-2.6,c+3.2,1.9); drum(P,"側溝",0,c,.9,.9,0,.35,16); drum(P,"鉄板_灰",0,c,.42,.22,.35,H,16 if L>1 else 8)
    for z in(H-.6,H-4.2): drum(P,"車_銀",0,c,1.15,1.15,z-.08,z,14); [(lambda q:(bar(P,"鉄_灰",(0,c,z-.04),(1.1*math.cos(q),c+1.1*math.sin(q),z-.04),.05,5),bar(P,"看板_白",(1.15*math.cos(q),c+1.15*math.sin(q),z-1.5),(1.15*math.cos(q),c+1.15*math.sin(q),z+.7),.13,6)))(math.tau*i/6+.3) for i in range(6)]
    bar(P,"鉄_灰",(0,c,H),(0,c,H+2),.02,4); L>1 and [bar(P,"鉄_灰",(.5-.006*i,c-.15,2.+.4*i),(.5-.006*i,c+.15,2.+.4*i),.014,4) for i in range(int((H-7)/.4) if L>2 else 10)]; P.box("室外機",1.4,2.6,c-1.6,c+.2,.1,2.2); P.box("側溝",1.2,2.8,c-1.8,c+.4,0,.1); P.box("変圧器",-2.6,-1.6,c-1.4,c-.8,0,1.6); L>1 and [michi.bush(P,r.uniform(-w/2+.6,w/2-.6),r.uniform(c+3.6,d/2-.6),0,r.uniform(.12,.3),r,12) for _ in range(16)]
def shiro(P,w,d,r,L):
    """城のあと。土を盛った低い土手と、石の碑と、稲荷の小さい祠"""
    y=-d/2; a=[(-w/2+.4,.2),(-w/2+2.2,1.7),(-w*.1,2.0),(w*.18,1.5),(w/2-1.6,1.6),(w/2-.4,.2)]
    for (x0,p),(x1,q) in zip(a,a[1:]): P.poly("地面",[(x1,y+3.6,0),(x0,y+3.6,0),(x0,y+2.2,p),(x1,y+2.2,q)]); P.poly("地面",[(x1,y+2.2,q),(x0,y+2.2,p),(x0,y+1.2,p),(x1,y+1.2,q)]); P.poly("地面",[(x1,y+1.2,q),(x0,y+1.2,p),(x0,y+.2,0),(x1,y+.2,0)])
    P.box("側溝",-.9,.9,y+5,y+6,0,.4); P.box("壁_灰",-.34,.34,y+5.3,y+5.7,.4,2.5); t="ナシノジョウアト"; [omote.text(P,"鉄",c,omote.width(c,.19)/2,2.38-.24*i,.19,y+5.704,bold=.15) for i,c in enumerate(t)]; P.box("木",2.2,3.7,y+6.4,y+6.46,.9,1.7,bottom=True); [P.box("木",x,x+.08,y+6.38,y+6.4,0,1.7) for x in(2.4,3.42)]; P.box("看板_白",2.3,3.6,y+6.46,y+6.465,.98,1.62,bottom=True); L>1 and [P.box("鉄",2.42,3.5-.2*(i%3),y+6.465,y+6.468,1.5-.09*i,1.52-.09*i,bottom=True) for i in range(6)]
    X=-w/2+2.6; Y=y+5.2; [bar(P,"看板_赤",(X+o*.75,Y+2.2,0),(X+o*.68,Y+2.2,2.1),.06,8) for o in(-1,1)]; bar(P,"看板_赤",(X-1.05,Y+2.2,2.12),(X+1.05,Y+2.2,2.12),.07,8); bar(P,"看板_赤",(X-.72,Y+2.2,1.75),(X+.72,Y+2.2,1.75),.045,8); P.box("側溝",X-.6,X+.6,Y-.5,Y+.6,0,.5); P.box("板壁",X-.4,X+.4,Y-.35,Y+.3,.5,1.25); kit.gable(P,"屋根_茶","板壁",X-.4,X+.4,Y-.35,Y+.3,1.25,.35,.2); [P.box("看板_白",X+o*.5-.06,X+o*.5+.06,Y+.35,Y+.5,.5,.78) for o in(-1,1)]
    L>1 and ([michi.leafy(P,x,y+2.,h,r,1,1) for x,h in((-w*.28,8),(w*.3,6.5))],[michi.bush(P,r.uniform(-w/2+.8,w/2-.8),r.uniform(y+.6,y+3.),1.2,r.uniform(.2,.4),r,18) for _ in range(20)]); import shisetsu; share.put(P,"ベンチ",lambda Q:shisetsu.bench(Q),w*.3,d/2-2.6,.02,0)
def yatai(P,x,y,a,t,r,L):
    """引いて歩ける屋台。赤いちょうちん、のれん、板の台、長いす"""
    Q=at(P,x,y,a); Q.box("木",-1.1,1.1,-.5,.45,.62,1.0,bottom=True); Q.box("木",-1.2,1.2,.45,.72,.97,1.02,bottom=True); [Q.box("木",*sorted((o*1.02,o*1.1)),v,v+.07,1.0,2.05) for o in(-1,1) for v in(-.48,.38)]; [Q.poly("鉄板_緑",[(1.35,o*.95,1.98),(-1.35,o*.95,1.98),(-1.35,0,2.4),(1.35,0,2.4)][::o]) for o in(1,-1)]; [Q.poly("木",[(1.35,o*.95,1.96),(-1.35,o*.95,1.96),(-1.35,0,2.38),(1.35,0,2.38)][::-o]) for o in(1,-1)]
    [drum_x(Q,o*1.2,-.05,.38,.04) for o in(-1,1)]; [Q.box("木",*sorted((o*.9,o*.98)),.3,.38,0,.62) for o in(-1,1)]; [bar(Q,"木",(o*.8,-.5,.8),(o*.8,-1.7,.95),.03,6) for o in(-1,1)]; bar(Q,"木",(-.8,-1.7,.95),(.8,-1.7,.95),.03,6); import tenpo; tenpo.noren(Q,-1.,1.,.8,"看板_赤",r); omote.text(Q,"看板_白",t,omote.width(t,.16)/2,1.945,.16,.858,bold=.15); yokocho.chochin(Q,1.28,.75,1.7,.17); yokocho.chochin(Q,-1.28,.75,1.7,.17); [drum(Q,"車_銀",u,-.05,.2,.2,1.0,1.16,14) for u in(-.55,0,.55)]
    L>2 and michi.DENKYU.append(Q.p(0,.25,1.74))
    L>1 and ([drum(Q,"看板_白",-.8+.4*i,.57,.05,.07,1.02,1.09,10) for i in range(5)],Q.box("木",-1.,1.,1.15,1.42,.40,.44,bottom=True),[Q.box("木",u,u+.05,1.18,1.4,0,.40) for u in(-.9,.85)],Q.box("看板灯_白",-.12,.12,-.08,.04,1.82,1.94,bottom=True))
def yatai_ba(P,w,d,r,L):
    n=max(1,min(3,int((w-2)/4.4))); [yatai(P,-w/2+(w)*(i+.5)/n,-d/2+4.2+.5*(i%2),0,("ラーメン","オデン","ヤキトリ")[i],r,L) for i in range(n)]; [drum(P,"箱_青",-w/2+1+.6*i,-d/2+1.4,.24,.24,0,.75,14) for i in range(3)]
    if d>13 and w>8: kuruma_(P,-w/2+1.5,w/2-1,d/2-2.9,r,.25)
KIND={"電波の塔":(denpa,),"城あと":(shiro,),"屋台":(yatai_ba,),"テニスコート":(tenisu,),"釣り堀":(tsuribori,),"ビニールハウス":(hausu,),"貸し農園":(nouen,),"墓石の店":(boseki,),"運送会社":(unsou,),"宅配":(takuhai,),"ガスの店":(gasu,),"リサイクル":(risaikuru,),"貸しビデオ":(bideo,),"印刷所":(insatsu,),"会社の寮":(ryou,),"古い墓地":(bochi,),"見晴らし":(miharashi,),"防空ごう":(goukou,)}
TOCHI={"城あと":"地面","電波の塔":"砕石","テニスコート":"歩道","ビニールハウス":"土","釣り堀":"砕石","墓石の店":"砕石","見晴らし":"歩道","古い墓地":"砕石","会社の寮":"砕石","リサイクル":"側溝"}
def make(P,l,w,d,r,L):
    import shisetsu; k=l.get("name") if l.get("name") in KIND else "貸し農園"; r=random.Random("ほか"+k+str(l.get("s"))); k in("貸し農園","防空ごう") or shisetsu.ground(P,TOCHI.get(k,"道_古い"),-w/2+.1,w/2-.1,-d/2+.1,d/2,.010); KIND[k][0](P,w,d,r,L)
