"""草と土。道ばた、線路ぎわ、空き地、川の草は、ぜんぶここの形を share.py で使い回す（ますの三角形は増えない）
   tuft が1株、meadow が空き地1つ分。細い葉を何十枚も束ね、枯れ葉を混ぜる。大きな葉を数枚だけにすると、南国の草に見える
   材質: 草、草_若、草_枯、穂（葉は ki.surface）と、土、畑土、地面（soil）"""
import math,random,share
from city import R
LEAF=("草","草_若","草_枯","穂","落葉_茶","落葉_朽","落葉_黄","笹の葉","厚い葉"); SOIL=("土","畑土","地面","砕石")
C={"落葉_茶":(.168,.112,.066),"落葉_朽":(.098,.070,.046),"落葉_黄":(.255,.200,.105),"笹の葉":(.092,.150,.046),"厚い葉":(.036,.088,.028),"草":(.078,.105,.036),"草_若":(.125,.158,.052),"草_枯":(.225,.196,.128),"穂":(.27,.235,.165),"畑土":(.118,.088,.060)}
def blade(P,m,x,y,z,a,l,w,lean,droop,n=3,broad=False):
    """1枚の葉。根もとから立ち上がり、先へ行くほど垂れて細くなる。broad は、菜っぱのように先が広くて丸い葉"""
    c,s=math.cos(a),math.sin(a); e=lean; p=(0.,0.); Q=[]
    for i in range(n+1):
        k=i/n; t=w*((.28+.72*math.sin(1.75*min(1,k*1.15)))*(1-k**7*.72) if broad else 1-k**1.7)+.0003; Q.append(((x+c*p[0]-s*t,y+s*p[0]+c*t,z+p[1]),(x+c*p[0]+s*t,y+s*p[0]-c*t,z+p[1]))); p=(p[0]+math.sin(e)*l/n,max(.004-z,p[1]+math.cos(e)*l/n)); e+=droop/n
    for u,v in zip(Q,Q[1:]): P.poly(m,[u[0],u[1],v[1],v[0]])
def spot(r,R0): a=r.uniform(0,6.283); k=R0*r.random()**.6; return k*math.cos(a),k*math.sin(a),a+r.gauss(0,.7)
def tone(r,dry=.2,young=.25): q=r.random(); return "草_枯" if q<dry else "草_若" if q<dry+young else "草"
def stem(P,m,x,y,a,l,w,lean): t=(x+math.sin(lean)*math.cos(a)*l,y+math.sin(lean)*math.sin(a)*l,math.cos(lean)*l); import ki; ki.rod(P,m,(x,y,0),t,w,w*.6,3); return t
# ---- 株の形。大きさは実物どおり（m）
def fine(P,r):
    """メヒシバのような細い草。外へ寝ながら広がる"""
    for _ in range(95): x,y,a=spot(r,.085); blade(P,tone(r,.17),x,y,0,a,r.uniform(.09,.27),r.uniform(.0014,.0027),r.uniform(.15,1.05),r.uniform(.4,1.3))
    for _ in range(r.randint(3,6)):
        x,y,a=spot(r,.05); X=stem(P,"草_若",x,y,a,r.uniform(.2,.33),.0012,r.uniform(.1,.5))
        for i in range(4): blade(P,"穂",*X,a+1.57*i+r.uniform(-.4,.4),r.uniform(.05,.08),.0012,.7,.7,2)
def mat(P,r):
    """低い草の敷物。差し渡し1mほど。端はまばら"""
    H=[(r.uniform(-.3,.3),r.uniform(-.3,.3),r.uniform(.10,.24)) for _ in range(6)]
    for _ in range(1500): a,b,k=r.choice(H); x,y=r.gauss(a,k*.62),r.gauss(b,k*.62); blade(P,tone(r,.24,.30),x,y,0,r.uniform(0,6.283),r.uniform(.025,.085),r.uniform(.0012,.0024),r.uniform(.1,1.1),r.uniform(.2,.9),2)
    for _ in range(230):                                                  # クローバーのような丸い葉
        a,b,k=H[0] if r.random()<.7 else H[1]; x,y=r.gauss(a,k*.5),r.gauss(b,k*.5); z=r.uniform(.02,.055); g=r.uniform(0,6.283)
        for i in range(3): t=g+2.094*i; u=r.uniform(.006,.010); c,s=math.cos(t),math.sin(t); P.poly("草_若" if r.random()<.3 else "草",[(x,y,z),(x+c*u-s*u*.8,y+s*u+c*u*.8,z+.003),(x+c*u*1.9,y+s*u*1.9,z),(x+c*u+s*u*.8,y+s*u-c*u*.8,z+.003)])
def foxtail(P,r):
    """エノコログサ。立った葉と、垂れた穂"""
    for _ in range(62): x,y,a=spot(r,.075); blade(P,tone(r,.24),x,y,0,a,r.uniform(.16,.40),r.uniform(.0020,.0040),r.uniform(.06,.55),r.uniform(.3,1.3),4)
    for _ in range(r.randint(8,14)):
        x,y,a=spot(r,.06); m=r.choice(("草","草_枯","草_枯")); X=stem(P,m,x,y,a,r.uniform(.34,.56),.0012,r.uniform(.04,.30)); c,s=math.cos(a),math.sin(a); l=r.uniform(.045,.075)
        for i in range(26): k=i/26; q=(X[0]+c*l*k*(.4+.5*k),X[1]+s*l*k*(.4+.5*k),X[2]+l*(k-.55*k*k)); blade(P,"穂",*q,r.uniform(0,6.283),.013*(1-.5*k),.0010,r.uniform(.5,1.4),.2,1)
def tall(P,r):
    """ヨモギやアワダチソウのような、茎の立つ草"""
    for _ in range(r.randint(5,8)):
        x,y,a=spot(r,.12); h=r.uniform(.40,.95); dry=r.random()<.3; e=r.uniform(.02,.16); X=stem(P,"草_枯" if dry else "幹",x,y,a,h,.0032,e); n=int(h/.021)
        for i in range(n):
            k=(i+.5)/n
            if k<.12: continue
            q=tuple(v+(u-v)*k for v,u in zip((x,y,0),X)); low=k<.38; l=r.uniform(.055,.10)*(1.15-.65*k); blade(P,"草_枯" if dry or low and r.random()<.6 else tone(r,.03,.3+.4*(k>.8)),*q,i*2.4+r.uniform(-.3,.3),l,l*.085,r.uniform(.6,1.15)+(.7 if low else 0),r.uniform(.3,1.0),3)
def rosette(P,r):
    """タンポポやオオバコのように、地面に張りつく葉"""
    for i in range(r.randint(11,17)): l=r.uniform(.05,.12); blade(P,tone(r,.1,.4),0,0,.004,i*2.4+r.uniform(-.3,.3),l,l*r.uniform(.10,.17),r.uniform(.75,1.25),r.uniform(.2,.6),4)
def straw(P,r):
    """去年の枯れ草。倒れて重なる"""
    g=r.uniform(0,6.283)
    for _ in range(85): x,y,_a=spot(r,.13); blade(P,"草_枯" if r.random()<.86 else "草",x,y,0,g+r.gauss(0,1.0),r.uniform(.14,.42),r.uniform(.0014,.0028),r.uniform(.5,1.3),r.uniform(.2,.9),3)
def reed(P,r):
    """ススキやヨシの大きな株"""
    for _ in range(210): x,y,a=spot(r,.15); blade(P,tone(r,.16,.24),x,y,0,a,r.uniform(.5,1.25),r.uniform(.0025,.0050),r.uniform(.04,.42),r.uniform(.4,1.7),6)
    for _ in range(r.randint(6,10)):
        x,y,a=spot(r,.10); X=stem(P,"草_枯",x,y,a,r.uniform(1.05,1.45),.0026,r.uniform(.03,.17))
        for i in range(22): blade(P,"穂",X[0],X[1],X[2]-.012*i*.5,a+r.gauss(0,.9),r.uniform(.12,.22),.0016,r.uniform(.12,.5),r.uniform(.5,1.1),4)
def pebbles(P,r):
    """散らばった小石。差し渡し1m"""
    for _ in range(46):
        x,y=r.gauss(0,.27),r.gauss(0,.27); k=.004+.017*r.random()**3; n=5; o=r.uniform(0,6.28); q=[(x+k*r.uniform(.7,1.2)*math.cos(o+1.2566*i),y+k*r.uniform(.7,1.2)*math.sin(o+1.2566*i)) for i in range(n)]; t=(x+r.uniform(-.2,.2)*k,y+r.uniform(-.2,.2)*k,k*r.uniform(.7,1.1)); m=r.choice(("側溝","塀_ブロック","壁_灰","塀_白"))
        for a,b in zip(q,q[1:]+q[:1]): c=lambda u:((u[0]*.62+t[0]*.38),(u[1]*.62+t[1]*.38),t[2]*.8); P.poly(m,[(*a,-.004),(*b,-.004),c(b),c(a)]); P.poly(m,[c(a),c(b),t])
# ---- 林の地面
def litter(P,r,R0=.78,n=620):
    """積もった落ち葉。差し渡し1.6mほど。端はまばらで、となりの山と重なる"""
    import ki
    H=[(r.uniform(-.4,.4)*R0,r.uniform(-.4,.4)*R0,r.uniform(.22,.42)*R0) for _ in range(6)]
    for i in range(n):
        a,b,k=r.choice(H); x,y=r.gauss(a,k),r.gauss(b,k); d=math.hypot(x,y)
        if d>R0*1.15: continue
        m=r.choices(("落葉_茶","落葉_朽","落葉_黄","葉_暗"),(50,34,13,3))[0]; ki.leaf(P,m,(x,y,.006+.030*r.random()**1.6*(1-.6*min(1,d/R0))),ki.unit((r.gauss(0,.42),r.gauss(0,.42),1)),r.uniform(.022,.048),r,0)
def swept(P,r):
    """段のすみに吹き寄せられた落ち葉。x に沿って55cm、+y の側に壁"""
    import ki
    for i in range(70): e=abs(r.gauss(0,.075)); ki.leaf(P,r.choices(("落葉_茶","落葉_朽","落葉_黄"),(5,4,1))[0],(r.gauss(0,.15),.0-min(e,.22),.006+.026*r.random()*(1-min(1,e/.2))),ki.unit((r.gauss(0,.4),r.gauss(0,.4)-.2,1)),r.uniform(.020,.040),r,0)
def seam(P,r):
    """際の草。側溝のふたと塀のすき間に、一列に生える。x に沿って60cm、+y の側に壁。葉は壁をよけて、道の方へ寝る"""
    H=[(r.uniform(-.26,.26),r.uniform(.25,1.)) for _ in range(r.randint(3,6))]
    for _ in range(150):
        c,k=r.choice(H); a=r.gauss(-1.571,.95); x=c+r.gauss(0,.035); blade(P,tone(r,.26,.24),x,-abs(r.gauss(0,.006)),0,a if math.sin(a)<.12 else -a,r.uniform(.05,.21)*(.45+.55*k),r.uniform(.0013,.0027),r.uniform(.08,.85),r.uniform(.3,1.3),3)
    c,k=r.choice(H)
    for i in range(9): a=-.2-2.75*i/8+r.uniform(-.15,.15); l=r.uniform(.04,.09); blade(P,tone(r,.1,.4),c,-.004,.003,a,l,l*r.uniform(.10,.17),r.uniform(.7,1.2),r.uniform(.2,.6),4)
def drift(P,r):
    """吹きだまり。壁ぎわに細く長くたまった落ち葉と、小枝。x に沿って1.1m、+y の側に壁"""
    import ki; H=[(r.uniform(-.38,.38),r.uniform(.06,.19)) for _ in range(4)]
    for i in range(120):
        c,k=r.choice(H); e=min(abs(r.gauss(0,.050)),.24); ki.leaf(P,r.choices(("落葉_茶","落葉_朽","落葉_黄"),(5,4,1))[0],(r.gauss(c,k),-.012-e,.005+.022*r.random()*(1-min(1,e/.12))),ki.unit((r.gauss(0,.4),r.gauss(0,.4)-.15,1)),r.uniform(.013,.031),r,0)
    for _ in range(5): x,y,a=r.uniform(-.4,.4),-r.uniform(.02,.12),r.gauss(0,.5); l=r.uniform(.04,.11); ki.rod(P,"幹",(x,y,.006),(x+l*math.cos(a),y+l*math.sin(a)*.4,.008),.0016,.0010,3)
def collar(P,r):
    """電柱の根もと。半径17cmの柱のまわりに、草と落ち葉。片がわに多い"""
    import ki; g=r.uniform(0,6.283)
    H=[(g+r.gauss(0,.75),r.uniform(.3,1.)) for _ in range(6)]
    for _ in range(150):
        a,t=r.choice(H); a+=r.gauss(0,.13); k=.172+abs(r.gauss(0,.012)); b=a+r.gauss(0,.55); blade(P,tone(r,.24,.25),k*math.cos(a),k*math.sin(a),0,b,r.uniform(.05,.23)*(.4+.6*t),r.uniform(.0013,.0028),r.uniform(.10,.85),r.uniform(.3,1.3),3)
    for _ in range(26): a=g+r.gauss(.5,.9); k=.185+abs(r.gauss(0,.05)); ki.leaf(P,r.choice(("落葉_茶","落葉_朽")),(k*math.cos(a),k*math.sin(a),.005+.012*r.random()),ki.unit((r.gauss(0,.35),r.gauss(0,.35),1)),r.uniform(.013,.030),r,0)
def bamboo(P,r):
    """笹。細い茎の先に、長い葉が手のひらのように付く"""
    for _ in range(26):
        x,y,a=spot(r,.36); h=r.uniform(.26,.72); X=stem(P,"草_枯",x,y,a,h,.0022,r.uniform(.03,.34)); g=r.uniform(0,6.283)
        for q in range(r.randint(1,3)):
            k=1-.24*q; Y=tuple(v+(u-v)*k for v,u in zip((x,y,0),X))
            for i in range(r.randint(3,5)): l=r.uniform(.12,.21); blade(P,"草_枯" if r.random()<.09 else "笹の葉",*Y,g+q*2+(i-2)*.85+r.uniform(-.2,.2),l,l*r.uniform(.075,.10),r.uniform(.7,1.35),r.uniform(.25,.8),4)
def fern(P,r):
    """シダ。弓なりの葉の軸に、左右の小さな葉がならぶ"""
    n=r.randint(8,12)
    for i in range(n):
        a=6.283*i/n+r.uniform(-.25,.25); l=r.uniform(.36,.66); e=r.uniform(.25,.6); dry=r.random()<.12; x=z=0.; m=17; c,s=math.cos(a),math.sin(a)
        for j in range(m):
            k=j/m; u,v=x,z; x+=math.sin(e)*l/m; z=max(.02,z+math.cos(e)*l/m); e+=.092; w=l*.27*math.sin(3.0*min(1,k*.88+.13))**.8; P.poly("草_枯" if dry else "草",[(c*u-s*.002,s*u+c*.002,v),(c*u+s*.002,s*u-c*.002,v),(c*x+s*.002,s*x-c*.002,z),(c*x-s*.002,s*x+c*.002,z)])
            if j>1: [blade(P,"草_枯" if dry else "草" if r.random()<.7 else "草_若",c*x,s*x,z,a+g*1.25,w,w*.095,1.35,.5,2) for g in(-1,1)]
def shrub(P,r):
    """アオキのような、日かげの低い木。厚くて大きな葉が、枝先に集まる"""
    import ki
    for i in range(r.randint(6,9)):
        a=i*2.4+r.uniform(-.4,.4); h=r.uniform(.45,1.25); e=r.uniform(.08,.5); A=(.05*math.cos(a),.05*math.sin(a),-.1); B=(A[0]+math.sin(e)*math.cos(a)*h,A[1]+math.sin(e)*math.sin(a)*h,math.cos(e)*h); ki.rod(P,"葉_暗" if h>.8 else "幹",A,B,.010,.005,5)
        for t in range(r.randint(2,4)):
            b=a+r.uniform(-1.6,1.6); o=.55+.15*t; q=tuple(u+(v-u)*o for u,v in zip(A,B)) if t else B; T=(q[0]+.14*math.cos(b),q[1]+.14*math.sin(b),q[2]+r.uniform(.08,.18)) if t else B; t and ki.rod(P,"葉_暗",q,T,.004,.003,4)
            for f in range(9): l=r.uniform(.10,.17); blade(P,"厚い葉" if r.random()<.86 else "葉_明",T[0],T[1],T[2]-.022*(f//3),f*2.2+r.uniform(-.3,.3),l,l*r.uniform(.20,.26),.55+.09*f,r.uniform(.2,.75),5,True)
def fallen(P,r):
    """落ちた枝"""
    import ki; l=r.uniform(.7,1.5); A=(-l/2,0,.02); a=r.uniform(-.25,.25)
    for i in range(5):
        B=(A[0]+l/5,A[1]+r.uniform(-.07,.07),r.uniform(.015,.05)); w=.017*(1-.16*i); ki.rod(P,"幹",A,B,w,w*.84,6); A=B
        if i: b=r.choice((-1,1))*r.uniform(.5,1.1); k=r.uniform(.14,.4); C_=(A[0]+k*math.cos(b),A[1]+k*math.sin(b),r.uniform(.01,.10)); ki.rod(P,"幹",A,C_,w*.5,.002,4)
# ---- 畑
def daikon(P,r):
    """大根。長い葉が四方へ開く"""
    for i in range(15): a=i*2.4+r.uniform(-.2,.2); l=r.uniform(.20,.34); blade(P,"葉" if r.random()<.6 else "葉_明",.015*math.cos(a),.015*math.sin(a),0,a,l,l*r.uniform(.10,.15),.15+.055*i*.9,r.uniform(.5,1.1),6,True)
def cabbage(P,r):
    """白菜やキャベツ。外の葉が開き、中は巻く"""
    for i in range(20): k=i/20; a=i*2.4; l=.12+.12*k+r.uniform(-.01,.01); blade(P,"葉_明" if k<.35 else "葉",.02*k*math.cos(a),.02*k*math.sin(a),0,a,l,l*r.uniform(.30,.38),.10+.95*k,(-1.2+1.5*k)+r.uniform(-.15,.15),6,True)
def greens(P,r):
    """小松菜。ひと所から数枚"""
    for i in range(11): x,y,a=spot(r,.045); l=r.uniform(.11,.19); blade(P,"葉_明" if r.random()<.3 else "葉",x,y,0,a,l,l*r.uniform(.15,.22),r.uniform(.1,.6),r.uniform(.2,.9),5,True)
def leek(P,r):
    """長ネギ。まっすぐな筒"""
    for i in range(3):
        x,y,a=spot(r,.03); X=stem(P,"塀_白",x,y,a,.045,.009,.04)
        for g in range(4): blade(P,"葉_暗" if g else "葉",*X,a+3.14*(g%2)+r.uniform(-.3,.3),r.uniform(.24,.42),.0075,r.uniform(.03,.35),r.uniform(0,.5),4)
def ridge(P,x,y0,y1,r):
    """畝。土のかたまりで、でこぼこし、両はしはなだらかに下りる"""
    n=max(8,int((y1-y0)/.28)); X=(-.42,-.33,-.22,-.08,.08,.22,.33,.42); Z=(0,.07,.145,.165,.165,.145,.07,0); G=[]
    for j in range(n+1):
        y=y0+(y1-y0)*j/n; k=min(1,min(j,n-j)/1.6); G.append([(x+u+(r.gauss(0,.014) if z else 0),y+(r.gauss(0,.03) if 0<j<n else 0),z*k+(r.gauss(0,.011) if z and k else 0)+.012) for u,z in zip(X,Z)])
    for p,q in zip(G,G[1:]): [P.poly("畑土",[p[i],p[i+1],q[i+1],q[i]]) for i in range(7)]
CROP=(("大根",.30),("葉物",.42),("小松菜",.13),("ネギ",.09))      # 名前と、植える間かく
def row(P,x,y0,y1,r,k):
    n,s=CROP[k]; y=y0+.35; r=random.Random(r.random()); g=r.uniform(.85,1.15)
    while y<y1-.3:
        if r.random()>.06: put(P,n,x+r.gauss(0,.015),y+r.gauss(0,.02),r,.172,g*r.uniform(.8,1.15))
        y+=s
KIND={"大根":(daikon,3),"葉物":(cabbage,3),"小松菜":(greens,3),"ネギ":(leek,3),"細い草":(fine,4),"敷き草":(mat,4),"穂の草":(foxtail,3),"茎の草":(tall,4),"根生え":(rosette,3),"枯れ草":(straw,3),"すすき":(reed,3),"小石":(pebbles,3),"落ち葉":(litter,5),"段の葉":(swept,4),"際の草":(seam,6),"吹きだまり":(drift,5),"柱の草":(collar,4),"笹":(bamboo,5),"しだ":(fern,4),"低い木":(shrub,4),"落ち枝":(fallen,4),"線路の砕石":(lambda Q,r:__import__("kidou").tsubu(Q,r),6)}      # 線路の砕石を置くのは kidou.py。ここにあるのは、毎日の写真で遠くの粒を間引くため
def lean(o,n,k=1.):
    """置いた形を、地面の傾き n に合わせて寝かせる。k は合わせる割合（草木は少し、落ち葉は全部）"""
    from mathutils import Vector,Quaternion
    if o is None: return      # 写真のために間引かれた
    a=o.rotation_euler[2]; o.rotation_euler=(Vector((0,0,1)).rotation_difference(Vector((n[0]*k,n[1]*k,n[2])))@Quaternion((0,0,1),a)).to_euler()
def put(P,name,x,y,r,z=0,size=1):
    f,n=KIND[name]; i=r.randrange(n); return share.put(P,f"{name}{i}",lambda Q: f(Q,R("草",name,i)),x,y,z,r.uniform(0,6.283),size)
def tuft(P,x,y,r,k=1,z=0):
    """草のひと株。k は大きさの目安: 0.5 = 敷石の目地、1 = 道ばた、1.4 から = 川の中州"""
    q=random.Random(r.random()); u=q.random(); s=q.uniform(.75,1.2)
    if k<.6: put(P,"根生え" if u<.35 else "細い草",x,y,q,z,s*(.62 if u<.35 else .42)); return
    if k>=1.4: put(P,"すすき" if k>=2.6 or u<.3 else "穂の草" if u<.6 else "茎の草" if u<.8 else "枯れ草",x,y,q,z,s*min(1.25,.75+k*.13)); return
    n="敷き草" if u<.30 else "細い草" if u<.64 else "穂の草" if u<.75 else "枯れ草" if u<.82 else "根生え" if u<.90 else "茎の草"; put(P,n,x,y,q,z,s*(.9*min(1,k) if n=="敷き草" else .72 if n=="茎の草" else .95))
def meadow(P,a,b,c,e,H,path,r):
    """空き地1つ分。人の通る所は土が出て、すみと奥ほど丈が高い。H(x,y) は地面の高さ、path(x,y) は通り道からの距離"""
    r=random.Random(r.random()); f=[r.uniform(0,6.283) for _ in range(6)]; big=lambda x,y: .5+.25*math.sin(x*.83+f[0]+1.1*math.sin(y*.47+f[1]))+.25*math.sin(y*.71+f[2]+1.3*math.sin(x*.52+f[3])); g=.62
    for i in range(int((b-a)/g)+1):
        for j in range(int((e-c)/g)+1):
            x,y=a+g*(i+r.random()),c+g*(j+r.random())
            if not(a+.12<x<b-.12 and c+.12<y<e-.2): continue
            t=min(1,max(0,(path(x,y)-.25)/.9)); rim=max(0,1-min(x-a,b-x,y-c)/1.3); d=t*(.30+.75*big(x,y))+.35*rim; z=H(x,y)-.004
            if r.random()<.30+.35*(1-t): put(P,"小石",x,y,r,z,r.uniform(.8,1.3))
            if r.random()<d*1.15: put(P,"敷き草",x,y,r,z,r.uniform(.8,1.25))
            if r.random()<d*.95: x1,y1=x+r.uniform(-.25,.25),y+r.uniform(-.25,.25); u=r.random(); put(P,"細い草" if u<.52 else "枯れ草" if u<.72 else "穂の草" if u<.88 else "根生え",x1,y1,r,z,r.uniform(.75,1.25))
            if d>.62 and r.random()<(d-.55)*1.25: put(P,"茎の草" if big(y,x)>.45 else "穂の草",x,y,r,z,r.uniform(.75,1.2))
            if rim>.35 and r.random()<.10: put(P,"すすき",min(b-.45,max(a+.45,x)),max(c+.45,y),r,z,r.uniform(.6,.9))
# ---- 材質
def soil(t,b,n,c):
    """土と砂利。湿ったむら、乾いた粉、混じった小石、日かげの薄い苔。凹凸は粒だけ"""
    from hosou import Net
    N=Net(t); grit=N.cell({"砕石":26,"地面":62}.get(n,85),"F1"); w=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(grit.outputs[1],w.inputs[0]); stony={"砕石":1.,"地面":.32,"畑土":.015}.get(n,.10)      # 小石の割合
    s=N.m("MULTIPLY",N.ramp(w.outputs[0],0,1,.70,1.26),N.ramp(grit.outputs[0],.25,.75,1.06,.72)); col=N.scale(c,N.m("MULTIPLY",s,N.ramp(N.noise(2.1,5,.68).outputs[0],.30,.70,.74,1.16)))
    col=N.mix(N.m("MULTIPLY",N.m("LESS_THAN",w.outputs[1],stony),.55 if stony>.2 else .7),col,N.scale((.30,.29,.265),s))
    wet=N.ramp(N.noise(.42,4,.62).outputs[0],.44,.66); col=N.mix(N.m("MULTIPLY",wet,.55),col,N.scale((c[0]*.52,c[1]*.50,c[2]*.50),s))
    if n in("土","地面"): col=N.mix(N.m("MULTIPLY",N.ramp(N.noise(.77,5,.70).outputs[0],.55,.70),.42),col,(.070,.080,.034))
    t.links.new(col,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.95; b.inputs["Specular IOR Level"].default_value=.2
    p=t.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value=.7; p.inputs["Distance"].default_value=.012 if n=="砕石" else .006; p.invert=True; t.links.new(grit.outputs[0],p.inputs["Height"]); t.links.new(p.outputs[0],b.inputs["Normal"])
