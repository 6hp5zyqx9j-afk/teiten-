"""産業道路ぞいの、車で行く店。昭和50年代から。`KIND` の名で形が決まる。1階は中まで歩ける
   ファミレス（下が駐車場の高床で、階段を上がる）、ハンバーガー、家電の大きい店、ドラッグストア、回転ずし、中古車の店、洗車場、駅前の機械の立体駐車場"""
import math,random
import kit,omote,share,michi,kuruma,hashira
from michi import bar,drum
from yuya import wall,sash
from ichiba import at
T=.14
KIND={k:(k,) for k in("ファミレス","ハンバーガー","家電","ドラッグ","回転ずし","中古車","洗車場","立体駐車場")}
def pole(P,x,y,h,s,bg,ink,w=1.9,sub=None):
    """遠くから見える、柱の上の光る看板。両面"""
    drum(P,"鉄_灰",x,y,.16,.14,0,h-1.9,12); P.box("鉄_灰",x-w/2-.06,x+w/2+.06,y-.2,y+.2,h-1.96,h+.06,bottom=True)
    for o in(0,math.pi): Q=at(P,x,y,o); Q.front(bg,-w/2,w/2,h-1.9,h,.205); k=min(.75,(w-.3)/(len(s)*.98)); omote.text(Q,ink,s,omote.width(s,k)/2,h-.55+k/2-.15,k,.209,bold=.15); sub and omote.text(Q,ink,sub,omote.width(sub,.34)/2,h-1.2,.34,.209,bold=.13)
def hako(P,x0,x1,y0,y1,z0,h,O,door,front,L,side=()):
    """四角い店の壁と硝子。床は z0"""
    g="硝子" if L>2 else "窓_昼"; a,b=door; wall(P,"y",y1,x0,x1,z0-.1,h,[(a,b,z0,z0+2.35)]+[(u,v,z0+s,z0+t) for u,v,s,t in front],O,"内_白",T,"サッシ"); wall(P,"y",y0,x0,x1,z0-.1,h,[],"内_白",O,T); [wall(P,"x",x,y0,y1,z0-.1,h,[(u,v,z0+s,z0+t) for u,v,s,t in side],*(("内_白",O) if o<0 else (O,"内_白")),T,"サッシ") for x,o in((x0,-1),(x1,1))]; [P.box(O,*sorted((x,x+o*T)),*sorted((y,y+k*T)),z0-.1,h) for x,o in((x0,-1),(x1,1)) for y,k in((y0,-1),(y1,1))]
    for u,v,s,t in front: sash(P,"y",y1,u,v,z0+s,z0+t,g,max(1,round((v-u)/1.6)),"サッシ")
    for u,v,s,t in side: [sash(P,"x",x,u,v,z0+s,z0+t,g,max(1,round((v-u)/1.6)),"サッシ") for x in(x0,x1)]
    k=(b-a)/2; sash(P,"y",y1+.03,a,a+k*.95,z0,z0+2.35,g,1,"サッシ")
def yuka(P,x0,x1,y0,y1,z,zc,m="店の床"): e=.005; P.poly(m,[(x0+e,y0+e,z),(x1-e,y0+e,z),(x1-e,y1-e,z),(x0+e,y1-e,z)]); P.poly("内_白",[(x0+e,y0+e,zc),(x1-e,y0+e,zc),(x1-e,y1-e,zc),(x0+e,y1-e,zc)][::-1])
def boxseki(m): return lambda P:(P.box("木",-.6,.6,-.38,.38,.68,.72,bottom=True),drum(P,"鉄",0,0,.05,.05,0,.68,8),[(P.box(m,-.62,.62,*sorted((o*.55,o*1.0)),.12,.46),P.box(m,-.62,.62,*sorted((o*.98,o*1.12)),.12,1.05)) for o in(-1,1)],P.box("看板_赤",.38,.52,-.05,.05,.72,.82),P.box("看板_白",.2,.34,-.06,.06,.72,.86))
def rack(P,seed):
    """両面の商品の棚。長さ 2.4m（x）、高さ 1.5m"""
    r=random.Random(seed); P.box("壁_白",-1.2,1.2,-.42,.42,0,.12); P.box("壁_白",-1.2,1.2,-.02,.02,.12,1.55)
    for z in(.12,.5,.88,1.22):
        P.box("壁_白",-1.2,1.2,-.4,.4,z-.02,z,bottom=True)
        for o in(-1,1):
            x=-1.17
            while x<1.1: w=r.uniform(.09,.22); h=r.uniform(.12,.28); P.box(r.choice(omote.GOODS+("看板_白","看板_黄")),x,min(x+w,1.18),*sorted((o*.08,o*.37)),z,z+h); x+=w+.01
def naraberu(P,n,x0,x1,y,r,a=0,kind=None):
    for i in range(n): kit.car(P,x0+(x1-x0)*(i+.5)/n,y,r)
def make(P,l,w,d,r,L):
    import shisetsu; from gakko import lamp; k=l.get("name") if l.get("name") in KIND else "ドラッグ"; r=random.Random("沿道"+k+str(l.get("s"))); shisetsu.ground(P,"道_古い",-w/2+.1,w/2-.1,-d/2+.1,d/2,.010); y0=-d/2+1.2
    def shiro(a,b,y,n,dy=5.):                                                # 駐車場の白い線
        [P.poly("線",[(a+(b-a)*i/n-.06,y-dy/2,.015),(a+(b-a)*i/n+.06,y-dy/2,.015),(a+(b-a)*i/n+.06,y+dy/2,.015),(a+(b-a)*i/n-.06,y+dy/2,.015)]) for i in range(n+1)]
    if k=="ファミレス":
        W=min(w-3,19); D=min(d*.55,12); x0,x1=-W/2,W/2; y1=y0+D; z=2.75; h=z+3.3; O="壁_クリーム"; dx=x1-1.8
        hako(P,x0,x1,y0,y1,z,h,O,(dx-.95,dx+.95),[(x0+.4,dx-1.3,.55,2.55)],L,[(y0+D*.45,y1-.5,.55,2.55)]); P.box("側溝",x0-T,x1+T,y0-T,y1+T,z-.45,z-.1,bottom=True); n=max(3,round(W/5)); [P.box("側溝",x-.22,x+.22,y-.22,y+.22,0,z-.45) for x in[x0+.3+(W-.6)*i/(n-1) for i in range(n)] for y in(y0+.3,y1-.3)]
        q=1.1; P.poly("屋根_茶",[(x1+q,y1+q,h-.1),(x0-q,y1+q,h-.1),(x0+1.2,y1-1.2,h+1.7),(x1-1.2,y1-1.2,h+1.7)][::1]); P.poly("屋根_茶",[(x0-q,y0-q,h-.1),(x1+q,y0-q,h-.1),(x1-1.2,y0+1.2,h+1.7),(x0+1.2,y0+1.2,h+1.7)]); P.poly("屋根_茶",[(x1+q,y0-q,h-.1),(x1+q,y1+q,h-.1),(x1-1.2,y1-1.2,h+1.7),(x1-1.2,y0+1.2,h+1.7)]); P.poly("屋根_茶",[(x0-q,y1+q,h-.1),(x0-q,y0-q,h-.1),(x0+1.2,y0+1.2,h+1.7),(x0+1.2,y1-1.2,h+1.7)]); P.poly("屋上",[(x0+1.2,y0+1.2,h+1.7),(x1-1.2,y0+1.2,h+1.7),(x1-1.2,y1-1.2,h+1.7),(x0+1.2,y1-1.2,h+1.7)]); P.poly("軒裏",[(x0-q,y0-q,h-.11),(x0-q,y1+q,h-.11),(x1+q,y1+q,h-.11),(x1+q,y0-q,h-.11)])
        # 外の階段。右のはしから上がる
        m=16; s=z/m; [P.box("側溝",dx-1.1,dx+1.1,y1+1.5+.28*(m-1-i),y1+1.5+.28*(m-i),s*i,s*(i+1),bottom=True) for i in range(m)]; P.box("側溝",dx-1.1,dx+1.1,y1+T,y1+1.5,z-.2,z-.004,bottom=True); [bar(P,"鉄_灰",(dx+o*1.05,y1+1.5+.28*m,.95),(dx+o*1.05,y1+1.5,z+.95),.03,6) for o in(-1,1)]; [bar(P,"鉄_灰",(dx+o*1.05,y1+1.5+.28*(m-i),s*i),(dx+o*1.05,y1+1.5+.28*(m-i),s*i+.95),.02,5) for o in(-1,1) for i in range(0,m+1,3)]
        s="ナシノキッチン"; P.box("看板_赤",x0+.6,x0+6.6,y1+T,y1+T+.12,z+2.62,z+3.15,bottom=True); omote.text(P,"看板_白",s,x0+3.6+omote.width(s,.42)/2,z+3.1,.42,y1+T+.124,bold=.14); pole(P,-w/2+1.4,d/2-1.2,9.5,"キッチン","看板_赤","看板_白",2.8,"24ジカン" if all(c in omote.K for c in "24ジカン") else "ナシノ")
        if L<2: return
        n=max(2,int((W-1)/2.7)); naraberu(P,n,x0+.4,x1-3.4,y0+3.4,r); n=int((w-6)/2.7); shiro(-w/2+3,w/2-3,d/2-3.4,n) if d/2-y1>9 else 0; [r.random()<.6 and kit.car(P,-w/2+3+(w-6)*(i+.5)/n,d/2-3.4,r) for i in range(n) if d/2-y1>9 and -w/2+3+(w-6)*(i+.5)/n<dx-2.6]
        if L<3: return
        yuka(P,x0,x1,y0,y1,z,z+2.9,"木"); [lamp(P,x,y,z+2.9,1.) for x in[x0+2+3.2*i for i in range(int((W-3)/3.2)+1)] for y in(y0+2.4,(y0+y1)/2+.6,y1-1.6)]; P.box("壁_茶",x0,x1-5,y0+2.6,y0+2.7,z,z+2.9); P.box("木",x1-4.2,x1-2.8,y1-3.6,y1-3.0,z,z+1.0)
        [share.put(P,f"ボックス席{j%2}",boxseki(("箱_赤","葉_暗")[j%2]),x0+1.1+1.55*i,y,z,0) for i in range(int((dx-2.6-x0)/1.55)) for j,y in enumerate((y1-1.4,y1-4.2)) if y-1.2>y0+2.7]
    elif k in("ハンバーガー","ドラッグ","家電","回転ずし"):
        big=k in("家電","ドラッグ"); W=min(w-3,{"ハンバーガー":13,"ドラッグ":24,"家電":30,"回転ずし":18}[k]); D=min(d*(.62 if big else .5),{"ハンバーガー":10,"ドラッグ":20,"家電":24,"回転ずし":12}[k]); x0,x1=-W/2,W/2; y1=y0+D; h=5.2 if big else 3.7; z=.06; dx=x0+W*(.5 if big else .3); O={"ハンバーガー":"れんが","ドラッグ":"壁_白","家電":"壁_白","回転ずし":"壁_クリーム"}[k]; import build; O=O if O in build.C else "タイル_茶"
        zc=4.2 if big else 2.95; hako(P,x0,x1,y0,y1,z,h,O,(dx-1.3,dx+1.3),[(a,b,.4,2.5) for a,b in((x0+.5,dx-1.7),(dx+1.7,x1-.5)) if b-a>1],L); P.box("側溝",x0-T-.05,x1+T+.05,y0-T-.05,y1+T+.05,h,h+.3,"屋上",bottom=True)
        bg,ink,s,sub={"ハンバーガー":("看板_赤","看板_黄","バーガー","ポテト"),"ドラッグ":("看板_黄","看板_赤","クスリ","ドラッグナシノ"),"家電":("看板_青","看板_黄","デンキ","ナシノデンキ"),"回転ずし":("看板_白","看板_赤","カイテンズシ","100エン")}[k]
        P.box(bg,x0-T,x1+T,y1+T,y1+T+.25,h-1.55 if big else h-.95,h+.28,bottom=True); q=1.05 if big else .62; omote.text(P,ink,s,dx+omote.width(s,q)/2,h-.1 if big else h+.08,q,y1+T+.254,bold=.16); W>16 and all(c in omote.K for c in sub) and omote.text(P,ink,sub,x0+omote.width(sub,.5)+.6,h-.15,.5,y1+T+.254,bold=.13); [P.box({"ハンバーガー":"看板_黄","ドラッグ":"看板_赤","家電":"看板_赤","回転ずし":"布_青"}[k],x0-T,x1+T,y1+T+.25,y1+T+.26,h-1.53 if big else h-.93,h-1.4 if big else h-.83,bottom=True)]
        P.box("側溝",dx-2.4,dx+2.4,y1+T,y1+1.7,2.62,2.8,bottom=True); pole(P,-w/2+1.4,d/2-1.2,8.5,s if len(s)<6 else "スシ",bg,ink,2.6,sub if len(sub)<6 and all(c in omote.K for c in sub) else None)
        if L<2: return
        n=max(1,int((w-6)/2.7)); y=d/2-3.4
        if y-2.6>y1+2.2: shiro(-w/2+3,w/2-3,y,n); [r.random()<.62 and kit.car(P,-w/2+3+(w-6)*(i+.5)/n,y,r) for i in range(n)]
        import tenpo; [tenpo.nobori(P,x0+.8+1.6*i,y1+1.2,("看板_赤","看板_黄")[i%2],"セール" if all(c in omote.K for c in "セール") else "ナシノ",r) for i in range(3) if big]; michi.vending(P,x1-.8,y1+T+.45,r)
        if L<3: return
        yuka(P,x0,x1,y0,y1,z,z+zc); [lamp(P,x,y,z+zc,1.4) for x in[x0+1.8+3.4*i for i in range(int((W-2)/3.4)+1)] for y in[y0+2+3.4*j for j in range(int((D-2)/3.4)+1)]]
        if k=="ドラッグ":
            [share.put(P,f"店の両面の棚{(i+j)%4}",lambda Q,c=(i+j)%4:rack(Q,c),x0+2.6+2.45*i,y0+2.4+2.1*j,z,0) for i in range(int((W-4)/2.45)) for j in range(int((D-6)/2.1)+1)]; [P.box("壁_白",x0+1+2.2*i,x0+2.2+2.2*i,y1-3.0,y1-2.4,z,.95) for i in range(int((dx-1.6-x0-1)/2.2))]
        elif k=="家電":
            import shouten
            for i in range(int((W-2)/1.0)): u=x0+1.3+1.0*i; shouten.terebi(P,u,y0+.55,1.0,.8,i%3!=1); shouten.terebi(P,u,y0+.5,2.0,.7,i%4==1)
            P.box("壁_白",x0+.6,x1-.6,y0+.02,y0+.6,z,1.0); P.box("壁_白",x0+.6,x1-.6,y0+.02,y0+.55,1.94,2.0,bottom=True)
            for j in range(int((D-7)/3)):
                for i in range(int((W-4)/.8)): u=x0+2+.8*i; v=y0+3.5+3*j; hh=(1.75,.95,1.3,.55)[j%4]; P.box("看板_白",u,u+.66,v,v+.65,z,z+hh); P.front("鉄",u+.05,u+.61,z+hh*.6,z+hh*.61+.01,v+.653); P.box("看板_黄",u+.2,u+.46,v+.3,v+.31,z+hh,z+hh+.18,bottom=True)
            P.box("壁_白",x1-5,x1-1.5,y1-3.4,y1-2.7,z,1.0)
        elif k=="ハンバーガー":
            P.box("看板_赤",x0+.6,x1-.6,y0+3.2,y0+3.8,z,1.05); P.box("車_銀",x0+.55,x1-.55,y0+3.15,y0+3.85,1.05,1.09,bottom=True); [(P.box("看板灯_黄" if i%2 else "看板灯_白",x0+.9+1.8*i,x0+2.6+1.8*i,y0+2.6,y0+2.68,2.0,2.75,bottom=True),[P.front(r.choice(("看板_赤","素焼き","葉_明")),x0+1.0+.4*j+1.8*i,x0+1.3+.4*j+1.8*i,2.3,2.6,y0+2.683) for j in range(4)]) for i in range(int((W-2)/1.8))]; [share.put(P,"ボックス席0",boxseki("箱_赤"),x0+1.4+1.6*i,y1-1.5,z,0) for i in range(int((W-2)/1.6)) if abs(x0+1.4+1.6*i-dx)>1.9]
        else:                                                                # 回るレーン
            c=(x0+x1)/2+1; ry=y0+D*.42; P.box("木",c-W*.32,c+W*.32,ry-1.5,ry+1.5,z,.98); P.box("側溝",c-W*.32+.55,c+W*.32-.55,ry-.95,ry+.95,.98,1.0); P.box("車_銀",c-W*.32+.2,c+W*.32-.2,ry-1.42,ry-1.12,.98,1.1); P.box("車_銀",c-W*.32+.2,c+W*.32-.2,ry+1.12,ry+1.42,.98,1.1)
            for o in(-1,1):
                for i in range(int(W*.62/.34)): u=c-W*.31+.3+.34*i; drum(P,r.choice(("看板_白","看板_黄","看板_赤","布_青")),u,ry+o*1.27,.11,.08,1.10,1.13,12); r.random()<.8 and P.box(r.choice(("橙","看板_赤","看板_白","布_桃")),u-.05,u+.05,ry+o*1.27-.03,ry+o*1.27+.03,1.13,1.18)
                import koukyo; [share.put(P,"医院の丸いす",koukyo.maru,c-W*.31+.5+.72*i,ry+o*1.95,z,0) for i in range(int((W*.62-.6)/.72))]
    elif k=="中古車":
        x1=w/2-.8; x0=x1-5.2; y1=y0+4.6; hako(P,x0,x1,y0,y1,.2,3.0,"壁_白",(x0+.4,x0+2.0),[(x0+2.4,x1-.3,.6,2.2)],L); P.box("側溝",x0-.4,x1+.3,y0-.3,y1+.9,3.0,3.2,"屋上",bottom=True); P.box("側溝",x0,x1,y0,y1,0,.196); s="ナシノモータース"; P.box("看板_黄",x0-.4,x1+.3,y1+.9,y1+.95,3.2,4.0,bottom=True); h=min(.5,(x1-x0)/(len(s)*.98)); omote.text(P,"看板_赤",s,(x0+x1)/2+omote.width(s,h)/2,3.6+h/2,h,y1+.954,bold=.15); pole(P,-w/2+1.2,d/2-1.2,7.,"クルマ","看板_黄","看板_赤",2.4)
        if L<2: return
        for j,(y,a,b) in enumerate(((d/2-3.3,-w/2+2.8,w/2-1.2),(d/2-10.6,-w/2+1.2,w/2-1.2),(d/2-17.6,-w/2+1.2,x0-1.2))):
            if y-2.4<-d/2 or j and y-2.5<y1+1 and b>x0-1: b=min(b,x0-1.2)
            if y-2.4<-d/2+.5: continue
            n=int((b-a)/2.7)
            for i in range(n): u=a+(b-a)*(i+.5)/n; kit.car(P,u,y,r); P.box("看板_白",u-.45,u+.45,y+.55,y+.6,1.52,1.86,bottom=True); P.front("看板_赤",u-.38,u+.38,1.6,1.78,y+.603)
        for o in(-1,1):                                                      # 三角の旗をつるす
            y=d/2-.6+.006*o; N=int((w-4)/.45); X=-w/2+2
            [P.poly(("看板_赤","看板_黄","看板_青","看板_白")[i%4],[(X+.45*i,y,4.2-.5*math.sin(math.pi*i/N)),(X+.45*i+.3,y,4.2-.5*math.sin(math.pi*i/N)),(X+.45*i+.15,y,3.85-.5*math.sin(math.pi*i/N))][::o]) for i in range(N)]
        [drum(P,"鉄_灰",o*(w/2-1.8),d/2-.6,.05,.05,0,4.3,8) for o in(-1,1)]
        if L>=3: yuka(P,x0,x1,y0,y1,.2,2.95); lamp(P,(x0+x1)/2,(y0+y1)/2,2.95,1.2); from gakko import jimu; share.put(P,"先生の机",jimu,x1-1.4,y0+1.2,.2,0)
    elif k=="洗車場":
        n=max(2,int((w-4)/4.6)); a=-n*2.3; yb=y0+.5; yf=yb+min(7.,d-8)
        for i in range(n+1): x=a+4.6*i; P.box("壁_白",x-.08,x+.08,yb,yf,0,2.1); P.box("看板_青",x-.09,x+.09,yb,yf,.9,1.05); P.box("鉄_灰",x-.07,x+.07,yf-.14,yf,2.1,3.1)
        P.box("鉄板_青",a-.4,a+4.6*n+.4,yb-.3,yf+.5,3.1,3.3,"屋上",bottom=True); P.box("看板_黄",a-.4,a+4.6*n+.4,yf+.5,yf+.58,2.85,3.7,bottom=True); s="センシャ"; s=s if all(c in omote.K for c in s) else "ナシノ"; omote.text(P,"看板_青",s,omote.width(s,.66)/2,3.62,.66,yf+.584,bold=.16); pole(P,-w/2+1.2,d/2-1.2,6.5,s,"看板_青","看板_白",2.6)
        if L<2: return
        for i in range(n): x=a+4.6*i+2.3; P.poly("鉄ぶた",[(x-1.6,(yb+yf)/2-.15,.016),(x+1.6,(yb+yf)/2-.15,.016),(x+1.6,(yb+yf)/2+.15,.016),(x-1.6,(yb+yf)/2+.15,.016)]); P.box("看板_青",x+1.75,x+2.15,yb+1,yb+1.5,0,1.6); P.front("看板_黄",x+1.8,x+2.1,1.1,1.4,yb+1.503); bar(P,"鉄",(x+1.9,yb+1.2,1.6),(x+1.2,yb+1.8,2.7),.02,5); i%2==0 and kit.car(P,x,(yb+yf)/2,r)
        [(drum(P,"看板_赤",-w/2+3+1.6*i,d/2-1.6,.28,.28,0,1.3,14),drum(P,"車_銀",-w/2+3+1.6*i,d/2-1.6,.3,.12,1.3,1.5,14)) for i in range(2)]; michi.vending(P,w/2-1.5,d/2-1.8,r)
    else:                                                                    # 機械の立体駐車場。細長い塔
        W=min(w-1.4,7.6); D=min(d-5,8.); x0,x1=-W/2,W/2; y1=y0+D; H=24.; O="鉄板_灰"; [P.side(O,y0,y1,0,H,x,s) for x,s in((x0,-1),(x1,1))]; P.front(O,x0,x1,0,H,y0,-1); P.front(O,x0,x1,3.3,H,y1); P.front(O,x0,-1.35,0,3.3,y1); P.front(O,1.35,x1,0,3.3,y1); P.poly("屋上",[(x0,y0,H),(x1,y0,H),(x1,y1,H),(x0,y1,H)]); [P.box("看板_青",x-.02,x+.02,y0,y1+.02,H-1.2,H-.6) for x in(x0,x1)]; P.box("看板_青",x0,x1,y1,y1+.03,H-1.2,H-.6,bottom=True); s="チュウシャジョウ"; omote.text(P,"看板_青",s,.75,H-2.,1.5,y1+.02,down=True,bold=.15); P.box("看板_黄",-1.6,1.6,y1,y1+.2,3.35,3.95,bottom=True); omote.text(P,"鉄","P",.2,3.9,.5,y1+.204,bold=.16) if "P" in omote.K else 0
        P.poly("鉄ぶた",[(-1.35,y1-6,.05),(1.35,y1-6,.05),(1.35,y1+.4,.05),(-1.35,y1+.4,.05)]); [P.side("鉄_灰",y1-6,y1,0,3.3,s*1.35,-s) for s in(-1,1)]; P.front("鉄_灰",-1.35,1.35,0,3.3,y1-6); P.poly("鉄_灰",[(-1.35,y1-6,3.3),(-1.35,y1,3.3),(1.35,y1,3.3),(1.35,y1-6,3.3)]); L>=2 and (kit.car(P,0,y1-3.0,r),P.box("壁_白",x1-1.4,x1,y1+.4,y1+1.8,0,2.4,"屋上"),P.front("硝子",x1-1.3,x1-.1,.9,2.0,y1+1.803),P.box("看板_黄",1.6,1.9,y1+.3,y1+.4,1.0,1.6,bottom=True))
