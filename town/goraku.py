"""大きめの施設の組。名は l["name"]、形は KIND の関数。1階の広間は中まで歩ける
   ボウリング場（昭和47年。屋根に大きいピン）、バッティングセンター、市民体育館、市民プール、葬儀場、教会（昭和25年の木の小さい建物）、旅館（宿場から残る木の2階建て）、ビジネスホテル、農協"""
import math,random
import kit,omote,share,michi,kuruma,hashira
from michi import bar,drum
from yuya import wall,sash
from ichiba import at,denkyu
from ohmise import hako,yuka,pole,T
omote.K.setdefault("ィ",(((.80,.60),(.48,.34),(.18,.20)),((.52,.36),(.52,.0))))
def sen(P,a,b,y,n,dy=5.): [P.poly("線",[(a+(b-a)*i/n-.06,y-dy/2,.015),(a+(b-a)*i/n+.06,y-dy/2,.015),(a+(b-a)*i/n+.06,y+dy/2,.015),(a+(b-a)*i/n-.06,y+dy/2,.015)]) for i in range(n+1)]
def kuruma_(P,a,b,y,r,p=.5): n=max(1,int((b-a)/2.7)); sen(P,a,b,y,n); [r.random()<p and kit.car(P,a+(b-a)*(i+.5)/n,y,r) for i in range(n)]
def pin(P,x,y,z,h):
    """ボウリングのピン。高さ h"""
    V=((0,.055),(.06,.075),(.3,.155),(.42,.14),(.62,.062),(.72,.06),(.85,.085),(.95,.065),(1.0,.01)); [drum(P,"看板_赤" if i in(4,) else "看板_白",x,y,a[1]*h,b[1]*h,z+a[0]*h,z+b[0]*h,20,False) for i,(a,b) in enumerate(zip(V,V[1:]))]
def bowling(P,w,d,r,L):
    W=min(w-3,34); D=min(d-9,27); x0,x1=-W/2,W/2; y0=-d/2+1.2; y1=y0+D; H=7.2; z=.1; dx=x1-3.; O="壁_クリーム"; hako(P,x0,x1,y0,y1,z,H,O,(dx-1.4,dx+1.4),[(x0+1,dx-1.9,.5,2.6)],L); P.box("側溝",x0-T-.1,x1+T+.1,y0-T-.1,y1+T+.1,H,H+.4,"屋上",bottom=True); P.box("看板_赤",x0-T,x1+T,y1+T,y1+T+.1,4.2,4.6,bottom=True); P.box("看板_黄",x0-T,x1+T,y1+T,y1+T+.1,4.7,4.85,bottom=True); s="ナシノボウル"; omote.text(P,"看板_赤",s,x0+1+omote.width(s,1.5),6.8,1.5,y1+T+.01,bold=.15); P.box("側溝",dx-2.4,dx+2.4,y1+T,y1+2.4,2.9,3.1,bottom=True)
    pin(P,x1-5,y1-3,H+.4,7.5); [bar(P,"鉄_灰",(x1-5+a,y1-3+b,H+.4),(x1-5,y1-3,H+4.2),.05,5) for a,b in((1.6,1.2),(-1.6,1.2),(0,-1.8))]
    if L<2: return
    kuruma_(P,-w/2+2,w/2-2,d/2-3.4,r)
    if L<3: return
    from gakko import lamp; yuka(P,x0,x1,y0,y1,z,4.3); [lamp(P,x,y,4.3,1.4) for x in[x0+2+4*i for i in range(int((W-2)/4)+1)] for y in(y1-2,y1-6)]; n=int((W-7)/1.85); a=x0+.6; yl=y0+1.2; ys=y1-7.4
    for i in range(n):
        u=a+.3+1.85*i; P.poly("木" if i%2 else "板_脱衣",[(u,yl,z+.006),(u+1.05,yl,z+.006),(u+1.05,ys,z+.006),(u,ys,z+.006)]); P.poly("側溝",[(u+1.05,yl,z+.004),(u+1.28,yl,z+.004),(u+1.28,ys-1.,z+.004),(u+1.05,ys-1.,z+.004)]); share.put(P,"ピン10本",lambda Q:[pin(Q,(j-k/2)*.3,-.26*k,0,.38) for k in range(4) for j in range(k+1)],u+.52,yl+1.1,z+.006)
    P.box("看板_青",x0,a+1.85*n,yl+.0,yl+.12,1.2,2.6,bottom=True); P.box("看板_白",x0,a+1.85*n,yl+.12,yl+.14,1.3,1.5,bottom=True); P.box("内_白",a+1.85*n+.1,a+1.85*n+.25,y0,ys,z,4.3)
    for i in range(0,n-1,2): u=a+1.2+1.85*i; P.box("鉄",u-.12,u+.6,ys+1.0,ys+2.3,z,.75); [drum(P,q,u+.1+.28*(j%2),ys+1.15+.24*j,.11,.02,.75,.93,12) or drum(P,q,u+.1+.28*(j%2),ys+1.15+.24*j,.05,.11,.72,.78,12,False) for j,q in enumerate(("看板_赤","看板_青","鉄","看板_緑"))]; P.box("看板_黄",u-.9,u+1.4,ys+3.0,ys+3.4,z+.3,z+.42,bottom=True); P.box("看板_黄",u-.9,u+1.4,ys+3.4,ys+3.46,z+.42,z+.9); P.box("鉄_灰",u+.1,u+.3,ys+3.1,ys+3.3,z,z+.3)
    P.box("木",dx-1.8,dx-1.1,y1-5,y1-2,z,1.05); P.box("看板_白",a+.2,a+4.,y1-.5,y1-.1,z,1.9); [P.front(r.choice(("看板_赤","看板_青","看板_白")),a+.3+.24*i,a+.5+.24*i,.3+.3*j,.5+.3*j,y1-.505,-1) for i in range(15) for j in range(5)]
def batting(P,w,d,r,L):
    W=min(w-2,26); D=min(d-7,26); x0,x1=-W/2,W/2; y0=-d/2+1; y1=y0+D; H=9.; n=max(3,int(W/3.4)); g=W/n
    [P.box("鉄_灰",x-.07,x+.07,y-.07,y+.07,0,H) for x in[x0+g*i*max(1,n//3) for i in range(4) if x0+g*i*max(1,n//3)<=x1+.1]+[x1] for y in(y0,(y0+y1)/2,y1-4)]
    net=lambda A,B,z0,z1,s:( [bar(P,"葉_暗",(A[0]+(B[0]-A[0])*i/m,A[1]+(B[1]-A[1])*i/m,z0),(A[0]+(B[0]-A[0])*i/m,A[1]+(B[1]-A[1])*i/m,z1),.007,3) for m in(max(2,int(math.dist(A,B)/s)),) for i in range(m+1)],[bar(P,"葉_暗",(*A,z0+s*j),(*B,z0+s*j),.007,3) for j in range(int((z1-z0)/s)+1)]); s=.35 if L>2 else 1.
    if L>=2: net((x0,y0),(x1,y0),0,H,s); net((x0,y0),(x0,y1-4),0,H,s); net((x1,y0),(x1,y1-4),0,H,s); [bar(P,"葉_暗",(x0+.9*i,y0,H),(x0+.9*i,y1-4,H),.008,3) for i in range(int(W/.9)+1)]
    P.poly("葉",[(x0,y0,.016),(x1,y0,.016),(x1,y1-4,.016),(x0,y1-4,.016)]); P.box("鉄板_緑",x0-.3,x1+.3,y1-4.2,y1+.8,2.9,3.1,"屋上",bottom=True); [P.box("鉄_灰",x-.05,x+.05,y1+.6,y1+.7,0,2.9) for x in(x0,0,x1)]; P.box("看板_黄",x0-.3,x1+.3,y1+.8,y1+.9,2.9,3.9,bottom=True); s_="バッティング"; omote.text(P,"看板_赤",s_,omote.width(s_,.8)/2,3.8,.8,y1+.904,bold=.16)
    for i in range(n):
        x=x0+g*i; P.box("鉄_灰",x-.03,x+.03,y1-4,y1-.8,0,2.9) if L<2 else net((x,y1-4),(x,y1-.8),0,2.8,.3 if L>2 else 1.); P.poly("葉_暗",[(x+.4,y1-3.4,.02),(x+g-.4,y1-3.4,.02),(x+g-.4,y1-1.4,.02),(x+.4,y1-1.4,.02)]); L>=2 and (P.poly("看板_白",[(x+g/2-.22,y1-2.6,.024),(x+g/2+.22,y1-2.6,.024),(x+g/2+.22,y1-2.3,.024),(x+g/2,y1-2.1,.024),(x+g/2-.22,y1-2.3,.024)]),P.box("看板_青",x+.1,x+.35,y1-1.1,y1-.8,0,1.4),P.box("鉄",x+g/2-.3,x+g/2+.3,y0+1.5,y0+2.3,0,1.5),P.front(("看板灯_赤","看板灯_緑","看板灯_黄")[i%3],x+g/2-.2,x+g/2+.2,1.6,2.0,y0+2.3))
    P.box("看板_白",x0+1,x1-1,y0+.4,y0+.46,4.,6.4,bottom=True); P.box("看板_赤",-1.1,1.1,y0+.46,y0+.48,4.7,5.8,bottom=True); omote.text(P,"看板_白","ホームラン",omote.width("ホームラン",.42)/2,5.5,.42,y0+.484,bold=.15)
    L>=2 and (kuruma_(P,-w/2+1.5,w/2-1.5,d/2-3.,r,.4) if d/2-y1>6 else 0,michi.vending(P,x1-1,y1+.35,r))
def taiiku(P,w,d,r,L):
    W=min(w-4,38); D=min(d-10,28); x0,x1=-W/2,W/2; y0=-d/2+1.5; y1=y0+D; H=8.5; z=.12; O="壁_クリーム"; hako(P,x0,x1,y0,y1,z,H,O,(-1.8,1.8),[(a,b,.6,2.5) for a,b in((x0+1,-2.5),(2.5,x1-1))]+[(x0+1+q*i,x0+1+q*i+q-.6,5.6,7.4) for q in((W-2)/6,) for i in range(6)],L); n=10; R=[(x0-T-.3+(W+2*T+.6)*i/n,H+2.4*math.sin(math.pi*i/n)) for i in range(n+1)]
    for (a,p),(b,q) in zip(R,R[1:]): P.poly("鉄板_青",[(a,y0-.5,p),(b,y0-.5,q),(b,y1+.5,q),(a,y1+.5,p)]); P.poly("鉄_灰",[(a,y0-.5,p-.08),(b,y0-.5,q-.08),(b,y1+.5,q-.08),(a,y1+.5,p-.08)][::-1]); [P.poly(O,[(a,y,H-.02),(b,y,H-.02),(b,y,q-.05),(a,y,p-.05)][::-o]) for y,o in((y1+T,1),(y0-T,-1))]
    P.box("側溝",-4,4,y1+T,y1+3.6,3.2,3.5,"屋上",bottom=True); [P.box("側溝",x-.2,x+.2,y1+3,y1+3.4,0,3.2) for x in(-3.5,3.5)]; s="ナシノタイイクカン"; omote.text(P,"鉄",s,omote.width(s,.75)/2,5.2,.75,y1+T+.01,bold=.14)
    if L<2: return
    kuruma_(P,-w/2+2,-5,d/2-3.4,r); kuruma_(P,5,w/2-2,d/2-3.4,r)
    if L<3: return
    from gakko import lamp; yuka(P,x0,x1,y0,y1,z,H-.1,"板_脱衣"); [P.box("店の灯",x-.4,x+.4,y-.4,y+.4,H-.5,H-.35,bottom=True) for x in[x0+4+7*i for i in range(int((W-4)/7)+1)] for y in(y0+5,(y0+y1)/2,y1-5)]
    ln=lambda a,b,c,e,m="看板_白":[P.poly(m,[(p,q,z+.005),(u,q,z+.005),(u,v,z+.005),(p,v,z+.005)]) for p,u,q,v in((a,b,c,c+.06),(a,b,e-.06,e),(a,a+.06,c,e),(b-.06,b,c,e))]; m_=(y0+y1)/2; A=min(W/2-2,14); B=min(D/2-2,7.5); ln(-A,A,m_-B,m_+B); ln(-.03,.03,m_-B,m_+B); ln(-6,6,m_-min(B,3.2),m_+min(B,3.2),"看板_黄"); [drum(P,"木",0,m_,.02,.02,z,z+.001,6)]
    for o in(-1,1): Q=at(P,o*(A-1.),m_,o*math.pi/2); Q.box("看板_白",-.9,.9,-.04,.02,2.9,3.95,bottom=True); Q.box("看板_赤",-.3,.3,.02,.025,3.05,3.5,bottom=True); O_=[(.23*math.cos(math.tau*i/12),.3+.23*math.sin(math.tau*i/12),3.05) for i in range(13)]; [bar(Q,"橙",a,b,.012,4) for a,b in zip(O_,O_[1:])]; bar(Q,"鉄_灰",(0,-.1,3.4),(0,-1.4,.1),.09,6); Q.box("看板_青",-.5,.5,-1.9,-1.1,z,.5)
    P.box("木",x0+1,x1-1,y0+.4,y0+3.2,z,z+1.0); [P.box("箱_赤",x0+1+1.0*i,x0+1.95+1.0*i,y0+.35,y0+.5,z+1.0,H-2.5) for i in range(int((W-2)/1.0)) if abs(x0+1.5+1.0*i)>5]
def pool(P,w,d,r,L):
    X=min(w/2-3,14); y0=-d/2+2; y1=min(y0+27,d/2-9); m=(y0+y1)/2; P.box("側溝",-X,X,y0,y1,0,.5); q=.012; P.box("壁_薄緑",-X+2.2,X-2.2,y0+2.2,y1-2.2,.5,.502); P.poly("池",[(-X+2.4,y0+2.4,.5+q),(X-2.4,y0+2.4,.5+q),(X-2.4,y1-2.4,.5+q),(-X+2.4,y1-2.4,.5+q)]); P.poly("布_青",[(-X+2.4,y0+2.4,.5+q-.004),(X-2.4,y0+2.4,.5+q-.004),(X-2.4,y1-2.4,.5+q-.004),(-X+2.4,y1-2.4,.5+q-.004)])
    n=6; [[bar(P,("看板_赤","看板_白")[j%2],(-X+2.4+(2*X-4.8)*i/n,y0+2.4+(y1-y0-4.8)*j/24,.55),(-X+2.4+(2*X-4.8)*i/n,y0+2.4+(y1-y0-4.8)*(j+1)/24,.55),.05,6) for j in range(24)] for i in range(1,n)] if L>=2 else 0; [P.box("看板_白",x-.3,x+.3,y0+1.6,y0+2.3,.5,.95) or P.box("看板_青",x-.3,x+.3,y0+2.3,y0+2.31,.6,.85,bottom=True) for i in range(n) for x in(-X+2.4+(2*X-4.8)*(i+.5)/n,)]
    # まわりの柵、更衣室の建物、見張りの台、日よけ
    z=2.2; [bar(P,"鉄_灰",(a,c,.5),(a,c,z),.03,5) for a,c in[(s*X,y0+(y1-y0)*i/10) for s in(-1,1) for i in range(11)]+[(-X+2*X*i/10,y0) for i in range(11)]]; [bar(P,"鉄_灰",a,c,.025,4) for h in(1.0,1.6,z) for a,c in(((-X,y0,h),(X,y0,h)),((-X,y0,h),(-X,y1,h)),((X,y0,h),(X,y1,h)))]; x0,x1=-X,X; hako(P,x0,x1,y1+T,y1+5,.5,4.0,"壁_白",(-1.3,1.3),[(x0+1,-2,1.5,2.5),(2,x1-1,1.5,2.5)],L); P.box("側溝",x0-T,x1+T,y1+T-.02,y1+5+T-.005,0,.5); P.box("布_青",x0-T-.05,x1+T+.05,y1-.05,y1+5+T+.05,4.0,4.35,"屋上",bottom=True); s="ナシノプール"; omote.text(P,"布_青",s,omote.width(s,.55)/2,3.85,.55,y1+5+T+.01,bold=.15); [P.box("側溝",-1.6,1.6,y1+5+T,y1+5.4+.3*(2-i),0,.25*(i+1) if i<1 else .496,bottom=True) for i in range(2)]
    if L<2: return
    Q=at(P,X-1.2,m,math.pi/2); [bar(Q,"看板_白",(a*.4,b_*.4,.5),(a*.3,b_*.25,2.3),.03,5) for a in(-1,1) for b_ in(-1,1)]; Q.box("看板_赤",-.32,.32,-.3,.3,2.3,2.36,bottom=True); Q.box("看板_赤",-.32,.32,-.33,-.28,2.36,2.8); kuruma_(P,-w/2+2,w/2-2,d/2-2.9,r,.35) if d/2-y1>10 else 0
    if L>=3: from gakko import lamp; yuka(P,x0,x1,y1+T,y1+5,.5,3.6,"浴室床"); [lamp(P,x,y1+2.6,3.6,1.2) for x in(-X*.6,0,X*.6)]; [P.box("内_白",o*2.4-.05,o*2.4+.05,y1+T,y1+3.4,.5,3.6) for o in(-1,1)]; [P.box("看板_青" if o>0 else "看板_赤",o*2.4-.4,o*2.4+.4,y1+3.42,y1+3.46,2.3,2.7,bottom=True) for o in(-1,1)]
def sougi(P,w,d,r,L):
    W=min(w-3,26); D=min(d-11,18); x0,x1=-W/2,W/2; y0=-d/2+1.2; y1=y0+D; H=5.4; z=.08; O="壁_灰"; hako(P,x0,x1,y0,y1,z,H,O,(-1.8,1.8),[(x0+1,x0+W*.3,.9,2.7),(x1-W*.3,x1-1,.9,2.7)],L); P.box("側溝",x0-T-.5,x1+T+.5,y0-T-.3,y1+T+.8,H,H+.5,"屋上",bottom=True); P.box("側溝",-5,5,y1+T,y1+6.4,3.4,3.85,"屋上",bottom=True); [P.box("側溝",x-.25,x+.25,y1+5.7,y1+6.2,0,3.4) for x in(-4.4,4.4)]; s="ナシノサイジョウ"; omote.text(P,"鉄",s,omote.width(s,.6)/2,4.95,.6,y1+T+.01,bold=.13); pole(P,-w/2+1.5,d/2-1.2,6.5,"サイジョウ","看板_白","鉄",2.8)
    if L<2: return
    kuruma_(P,-w/2+3,w/2-2,d/2-2.9,r,.35); kuruma.put(P,"ミニバン","車_黒",0,y1+3.6,math.pi/2,r); [P.box("看板_白",x-.35,x+.35,y1+T+.3,y1+T+.36,.02,1.8) for x in(-3.2,3.2)]
    if L<3: return
    from gakko import lamp; from yakuba import sofa; yuka(P,x0,x1,y0,y1,z,3.4); [lamp(P,x,y,3.4,1.3) for x in(x0+3,x0+7.5,0,x1-7.5,x1-3) for y in(y0+2.4,(y0+y1)/2-1,y1-6.4,y1-2.5)]; P.box("内_白",x0+.1,-2.6,y1-5.2,y1-5.1,z,3.4); P.box("内_白",2.6,x1-.1,y1-5.2,y1-5.1,z,3.4); P.box("木",-4,4,y0+.6,y0+1.6,z,1.0); P.box("木",-3,3,y0+.3,y0+1.1,1.0,1.7); P.box("看板_白",-5,5,y0+.02,y0+.1,z,3.2)
    import tenpo; [tenpo.ball(P,("看板_白","看板_白","看板_黄","葉_明")[(i+j)%4],-4+.34*i,y0+.7+.24*j,1.12+.62*(j==0),.12,.9,6) for i in range(24) for j in range(3)]; [share.put(P,"式のいす",lambda Q:(Q.box("布_紺",-.22,.22,-.2,.2,.40,.45,bottom=True),Q.box("布_紺",-.22,.22,-.24,-.2,.5,.86,bottom=True),[bar(Q,"車_銀",(a*.2,b*.18,0),(a*.2,b*.18,.42 if b>0 else .86),.012,4) for a in(-1,1) for b in(-1,1)]),x,y,z,math.pi) for x in[o*(1.2+.56*i) for o in(-1,1) for i in range(5)] for y in[y0+3.4+.95*j for j in range(int((D-9.6)/.95))]]
def kyoukai(P,w,d,r,L):
    W=min(w-2.5,8.); D=min(d-4.5,13.5); x0,x1=-W/2,W/2; y0=-d/2+1; y1=y0+D; H=4.2; h=H+4.; O="壁_白"; wall(P,"y",y1,x0,x1,0,H,[(-.8,.8,.3,2.6)],O,"内_白",T,"木"); wall(P,"y",y0,x0,x1,0,H,[],"内_白",O,T); [wall(P,"x",x,y0,y1,0,H,[(y0+1+2.4*i,y0+1.9+2.4*i,1.3,3.4) for i in range(int((D-1.4)/2.4))],*(("内_白",O) if o<0 else (O,"内_白")),T,"木") for x,o in((x0,-1),(x1,1))]; [P.box(O,*sorted((x,x+o*T)),*sorted((y,y+k*T)),0,H) for x,o in((x0,-1),(x1,1)) for y,k in((y0,-1),(y1,1))]
    for x in(x0,x1): [sash(P,"x",x,y0+1+2.4*i,y0+1.9+2.4*i,1.3,3.4,"硝子" if L>2 else "窓",2,"木") for i in range(int((D-1.4)/2.4))]
    [P.poly(O,[(x0-T,y,H),(x1+T,y,H),(0,y,h)][::-o]) for y,o in((y1+T,1),(y0-T,-1))]; [(P.poly("屋根_茶",[(o*(x1+.55),y0-.4,H-.3),(o*(x1+.55),y1+.5,H-.3),(0,y1+.5,h+.12),(0,y0-.4,h+.12)][::o]),P.poly("木",[(o*(x1+.55),y0-.4,H-.37),(o*(x1+.55),y1+.5,H-.37),(0,y1+.5,h+.05),(0,y0-.4,h+.05)][::-o])) for o in(1,-1)]
    # 表の小さい塔と十字
    P.box(O,-1.3,1.3,y1+T,y1+2.2,3.0,h+1.2,bottom=True); [P.box(O,o*1.3-.12*(o>0),o*1.3+.12*(o<0),y1+T,y1+2.2,0,3.0) for o in(-1,1)]; ap=(0,y1+1.15,h+4.2); c=[(-1.55,y1-.1),(1.55,y1-.1),(1.55,y1+2.45),(-1.55,y1+2.45)]; [P.poly("屋根_茶",[(*c[i],h+1.15),(*c[(i+1)%4],h+1.15),ap]) for i in range(4)]; P.poly("木",[(*q,h+1.14) for q in c][::-1]); P.box("看板_白",-.05,.05,y1+1.1,y1+1.2,h+4.1,h+5.5); P.box("看板_白",-.4,.4,y1+1.1,y1+1.2,h+4.9,h+5.0,bottom=True); P.front("窓",-.4,.4,h-1.2,h+.4,y1+2.21); [P.box("木",a,b,y1+2.2,y1+2.24,h-1.26,h+.46,bottom=True) for a,b in((-.46,-.4),(.4,.46),(-.03,.03))]; [P.box("側溝",-1.6,1.6,y1+T,y1+2.6+.3*(1-i),0,.15*(i+1)) for i in range(2)]; sash(P,"y",y1+.03,-.8,0,.3,2.6,"すりガラス",1,"木")
    if L<2: return
    michi.pots(P,1.8,x1,y1+.7,r); P.box("木",x0+.1,x0+1.3,d/2-.6,d/2-.54,.7,1.6,bottom=True); [P.box("木",x0+u,x0+u+.08,d/2-.6,d/2-.54,0,.7) for u in(.15,1.15)]; P.box("看板_白",x0+.2,x0+1.2,d/2-.54,d/2-.535,.78,1.52,bottom=True); omote.text(P,"鉄","キョウカイ",x0+.7+omote.width("キョウカイ",.17)/2,1.45,.17,d/2-.532)
    if L<3: return
    yuka(P,x0,x1,y0,y1,.3,H,"木"); [bar(P,"木",(x0,y,H-.1),(x1,y,H-.1),.08,4) for y in[y0+1.5+2.4*i for i in range(int((D-1.5)/2.4)+1)]]; P.box("木",x0+.6,x1-.6,y0+.1,y0+2.0,.3,.5); P.box("木",-.7,.7,y0+.6,y0+1.2,.5,1.5); P.box("看板_白",-.75,.75,y0+.55,y0+1.25,1.5,1.53,bottom=True); P.box("木",-.05,.05,y0+.02,y0+.08,1.9,3.7); P.box("木",-.5,.5,y0+.02,y0+.08,3.0,3.1,bottom=True); [share.put(P,"教会の長いす",lambda Q:(Q.box("木",-1.2,1.2,-.2,.2,.42,.46,bottom=True),Q.box("木",-1.2,1.2,-.26,-.21,.46,.9),[Q.box("木",a*1.15-.03,a*1.15+.03,-.26,.2,0,.62) for a in(-1,1)]),o*(W/2-1.55),y0+3.2+1.0*i,.3,math.pi) for o in(-1,1) for i in range(int((D-5)/1.0))]; [denkyu(P,0,y,2.6) for y in(y0+3.5,y1-3)]; P.box("木",x1-1.6,x1-.3,y0+2.2,y0+2.8,.5,1.5)
def ryokan(P,w,d,r,L):
    W=min(w-2,14); D=min(d-5,10); x0,x1=-W/2,W/2; y1=d/2-2.6; y0=y1-D; H=6.2; O="板壁"; I="軒裏"; F=.35; dx=x0+W*.4; ce=2.95; Y1=y1+T
    wall(P,"y",y1,x0,x1,0,3.2,[(dx-1.4,dx+1.4,.08,2.3),(dx+1.9,x1-.4,.9,2.3)]+([(x0+.4,dx-1.9,.9,2.3)] if dx-2.3>x0+1 else []),O,I,T,"木"); [wall(P,"x",x,y0,y1,0,H,[],*((I,O) if o<0 else (O,I)),T) for x,o in((x0,-1),(x1,1))]; P.front(O,x0-T,x1+T,0,H,y0,-1); [P.box(O,*sorted((x,x+o*T)),y1,Y1,0,3.2) for x,o in((x0,-1),(x1,1))]
    for a,b in([(dx+1.9,x1-.4)]+([(x0+.4,dx-1.9)] if dx-2.3>x0+1 else [])): P.front("カーテン_白" if L<3 else "すりガラス",a,b,.9,2.3,y1+.03); [P.box("木",a+(b-a)*i/n-.018,a+(b-a)*i/n+.018,y1+.05,Y1,.9,2.3) for n in(int((b-a)/.12),) for i in range(n+1)]
    P.box("木",x0-T,x1+T,Y1,Y1+1.1,3.2,3.3,bottom=True); P.box(O,x0-T,x1+T,y1-.1,Y1,3.3,4.0); n=max(3,int(W/1.8)); g=W/n; [P.box("木",x0+g*i-.06,x0+g*i+.06,y1-.02,Y1+.04,3.3,H) for i in range(n+1)]; [P.front("カーテン_白" if (i*7)%3 else "窓",x0+g*i+.06,x0+g*(i+1)-.06,4.0,5.8,y1+.02) for i in range(n)]; P.box(O,x0-T,x1+T,y1-.1,Y1,5.8,H,bottom=True); [P.box("木",x0+g*i+g/2-.02,x0+g*i+g/2+.02,y1+.02,y1+.06,4.0,5.8) for i in range(n)]
    [bar(P,"木",(x0-T,Y1+1.0,z),(x1+T,Y1+1.0,z),.035,4) for z in(3.45,4.05)]; L>=2 and [bar(P,"木",(x0-T+.16*i,Y1+1.0,3.3),(x0-T+.16*i,Y1+1.0,4.05),.012,4) for i in range(int((W+2*T)/.16)+1)]; [P.box("木",x-.05,x+.05,Y1+.95,Y1+1.05,3.3,H) for x in(x0-T+.05,0,x1+T-.05)]
    ym=(y0+y1)/2; e=.6; rf="屋根_灰"
    for a,b,za,zb in((ym,Y1+1.7,H+2.4,H-.05),(ym,y0-.7,H+2.4,H-.1),(y1+.02,Y1+1.6,3.25,2.72)): q=[(x0-T-e,b,zb),(x1+T+e,b,zb),(x1+T+e,a,za),(x0-T-e,a,za)]; q=q if b>a else q[::-1]; P.poly(rf,q[::-1]); P.poly("木",[(x,y,z-.07) for x,y,z in q])
    bar(P,rf,(x0-T-e,ym,H+2.48),(x1+T+e,ym,H+2.48),.16,8); [P.poly(O,[(x,y0,H),(x,y1,H),(x,ym,H+2.3)][::o]) for x,o in((x1+T,1),(x0-T,-1))]; L>=3 and [bar(P,rf,(u,ym,H+2.44),(u,Y1+1.71,H-.01),.045,5) or bar(P,rf,(u,y1+.05,3.28),(u,Y1+1.61,2.75),.045,5) for u in[x0-T-e+.3*i for i in range(int((W+2*T+2*e)/.3)+1)]]
    P.box("木",dx-1.5,dx+1.5,Y1+.1,Y1+.2,2.36,2.7,bottom=True); s="リョカン ナシノヤ".replace(" ",""); omote.text(P,"看板_白",s,dx+omote.width(s,.27)/2,2.66,.27,Y1+.204,bold=.14); import tenpo,yokocho; tenpo.noren(P,dx-1.2,dx+1.2,y1+.02,"布_紺",r); [yokocho.chochin(P,dx+o*1.75,Y1+.45,2.45,.2,"看板灯_白") for o in(-1,1)]
    if L<2: return
    P.box("側溝",dx-1.5,dx+1.5,Y1,d/2-.1,0,.05); import niwaki; michi.pots(P,dx+2,x1-.3,Y1+.5,r); [michi.bush(P,x0+.5+.5*i,Y1+1.2,0,.35,r,60) for i in range(max(0,int((dx-2.2-x0)/.5)))]
    if L<3: return
    e=.005; P.poly("側溝",[(dx-2,y1-2,.08),(dx+2,y1-2,.08),(dx+2,y1-e,.08),(dx-2,y1-e,.08)]); P.box("木",x0+e,x1-e,y0+e,y1-2,.0,F); [P.box("木",a,b,y1-2,y1-e,0,F) for a,b in((x0+e,dx-2),(dx+2,x1-e))]; P.poly("木",[(x0+e,y0+e,ce),(x1-e,y0+e,ce),(x1-e,y1-e,ce),(x0+e,y1-e,ce)][::-1]); [bar(P,"木",(x0,y,ce-.08),(x1,y,ce-.08),.08,4) for y in[y0+1+1.8*i for i in range(int((D-1)/1.8)+1)]]; P.box("木",dx+2.2,dx+4.2,y1-3.4,y1-2.8,F,F+.95) if dx+4.3<x1 else 0; [denkyu(P,x,y,2.2) for x in(dx-1,dx+1) for y in(y1-1.2,y1-4)]; P.box("木",dx-1.9,dx-1.5,y1-1.9,y1-.3,.08,1.1)
    a=min(x1-1.4,dx+1.2); [P.box("木",a,a+1.1,y1-4.4-.27*i-.27,y1-4.4-.27*i,F+.2*i,F+.2*(i+1)) for i in range(13) if y1-4.7-.27*i>y0 and F+.2*(i+1)<ce-.05]; [P.box("カーテン_白",u,u+.86,y1-5.2,y1-5.17,F,2.2) for u in[x0+.1+.9*i for i in range(int((a-.3-x0)/.9))]]; P.box("看板_白",x0+.05,x0+.12,y1-4,y1-3,1.4,2.2)
def hotel(P,w,d,r,L):
    W=min(w-1.2,14); D=min(d-3,14); x0,x1=-W/2,W/2; y1=d/2-1.2; y0=y1-D; fl=8; fh=2.95; H=3.6+fh*(fl-1); O="タイル_灰" if W<11 else "壁_ベージュ"; dx=x0+W*.32; z=.06; hako(P,x0,x1,y0,y1,z,3.6,"タイル_茶",(dx-1.1,dx+1.1),[(dx+1.6,x1-.4,.4,2.7)],L); P.box(O,x0-T,x1+T,y0-T,y1+T,3.6,H,"屋上",bottom=True); [P.box("側溝",*q,H,H+.9) for q in((x0-T,x1+T,y1,y1+T),(x0-T,x1+T,y0-T,y0),(x0-T,x0,y0,y1),(x1,x1+T,y0,y1))]; n=max(3,int(W/2.3)); g=W/n
    for f in range(fl-1):
        for i in range(n): u=x0+g*(i+.5); a=3.6+fh*f; P.box("サッシ",u-.55,u+.55,y1+T,y1+T+.03,a+.85,a+2.15,bottom=True); P.front(r.choice(("窓","窓","カーテン_白")),u-.5,u+.5,a+.9,a+2.1,y1+T+.032); P.front("窓",u-.4,u+.4,a+1.,a+2.,y0-T-.01,-1)
    P.box("看板_青",x1+T,x1+T+.9,y1-.5,y1-.2,6,min(H,19),bottom=True) if x1+1.2<w/2 else P.box("看板灯_青",x1-.9,x1,y1+T+.05,y1+T+.3,H-9,H-.4,bottom=True); u=x1+T+.45 if x1+1.2<w/2 else x1-.45; yy=y1-.2 if x1+1.2<w/2 else y1+T+.3; s="ホテルナシノ"; zz=min(H,19)-.3 if x1+1.2<w/2 else H-.6; h=min(.7,8/(len(s)*1.12)); omote.text(P,"看板_白",s,u+h*.43,zz,h,yy+.004,down=True,bold=.15); P.box("看板_青",x0,x1,y1+T,y1+T+.1,3.0,3.55,bottom=True); omote.text(P,"看板_白",s,dx+omote.width(s,.4)/2,3.48,.4,y1+T+.104,bold=.14); P.box("変圧器",x0+1,x0+3,y0+1,y0+3,H,H+1.8)
    if L<3: return
    from gakko import lamp; from yakuba import sofa,uekibachi; yuka(P,x0,x1,y0,y1,z,3.0); [lamp(P,x,y,3.0,1.) for x in(dx,x1-2.5) for y in(y1-2,y1-5.5)]; P.box("内_白",x0,x1,y1-8.1,y1-8,z,3.0) if D>9 else 0; yb=max(y0+.3,y1-7.9); P.box("木",dx-1.2,min(dx+3.6,x1-.8),yb+1.0,yb+1.6,z,1.08); P.box("看板_白",dx-1.25,min(dx+3.65,x1-.75),yb+.95,yb+1.65,1.08,1.12,bottom=True); P.box("戸袋",x0+.1,dx-1.6,yb,yb+.3,z,2.3) if dx-1.7>x0+.6 else 0; [P.box("車_銀",dx-1+1.6*i,dx+.3+1.6*i,yb+.01,yb+.05,z,2.2) for i in range(2)]; share.put(P,"ホテルのいす",sofa("布_青",1.8),x1-2.,y1-1.6,z,math.pi); share.put(P,"植木鉢",uekibachi,x1-.5,y1-.6,z); [P.box(("看板_赤","看板_白")[i%2],x1-.5,x1-.1,y1-3.2-.75*i,y1-2.6-.75*i,z,1.85) for i in range(2)]
def noukyou(P,w,d,r,L):
    W=min(w-3,20); D=min(d-9,13); x0,x1=-W/2,W/2; y0=-d/2+1.2; y1=y0+D; H=7.; z=.08; dx=x0+W*.28; hako(P,x0,x1,y0,y1,z,H,"壁_白",(dx-1.4,dx+1.4),[(dx+1.9,x1-.6,.6,2.6)]+[(x0+.8+(W-1.2)*i/5,x0+.8+(W-1.2)*(i+1)/5-.5,4.4,6.) for i in range(5)],L); P.box("側溝",x0-T-.3,x1+T+.3,y0-T-.3,y1+T+.5,H,H+.4,"屋上",bottom=True); P.box("看板_緑",x0-T,x1+T,y1+T,y1+T+.1,3.1,4.0,bottom=True); s="ナシノノウキョウ"; omote.text(P,"看板_白",s,omote.width(s,.66)/2,3.9,.66,y1+T+.104,bold=.15); P.box("側溝",dx-2.2,dx+2.2,y1+T+.1,y1+2,2.75,2.95,bottom=True)
    if L<2: return
    kuruma_(P,-w/2+2,w/2-2,d/2-3.2,r); [P.box(("布_黄","看板_白","看板_緑")[(i+j)%3],x1-3.6+.9*i,x1-2.8+.9*i,y1+T+.3,y1+T+.9,.02+.14*j,.15+.14*j) for i in range(3) for j in range(r.randint(3,7))]; import tenpo; tenpo.nobori(P,x1-.2,y1+1.8,"看板_緑","ナシ",r)
    if L<3: return
    from gakko import lamp,jimu; from yakuba import sofa; yuka(P,x0,x1,y0,y1,z,3.05); [lamp(P,x,y,3.05,1.2) for x in[x0+2.5+4*i for i in range(int((W-2.5)/4)+1)] for y in(y0+3,y1-2.4)]; yc=y1-5; P.box("木",x0+.5,x1-5,yc-.6,yc,z,1.0); P.box("看板_白",x0+.45,x1-4.95,yc-.65,yc+.1,1.0,1.04,bottom=True); [share.put(P,"先生の机",jimu,x0+1.6+2.3*i,yc-2.6,z) for i in range(int((W-6)/2.3))]; share.put(P,"ホテルのいす",sofa("布_青",1.8),dx+3.4,y1-2.2,z,math.pi)
    import ohmise; [share.put(P,f"店の両面の棚{i}",lambda Q,i=i:ohmise.rack(Q,i),x1-2.4,y1-2.2-2.2*i,z) for i in range(int((D-3)/2.2))]
KIND={"ボウリング場":(bowling,),"バッティングセンター":(batting,),"市民体育館":(taiiku,),"市民プール":(pool,),"葬儀場":(sougi,),"教会":(kyoukai,),"旅館":(ryokan,),"ビジネスホテル":(hotel,),"農協":(noukyou,)}
def make(P,l,w,d,r,L):
    import shisetsu; k=l.get("name") if l.get("name") in KIND else "農協"; r=random.Random("大"+k); shisetsu.ground(P,{"旅館":"砕石","教会":"砕石","ビジネスホテル":"歩道"}.get(k,"道_古い"),-w/2+.1,w/2-.1,-d/2+.1,d/2,.010); KIND[k][0](P,w,d,r,L)
