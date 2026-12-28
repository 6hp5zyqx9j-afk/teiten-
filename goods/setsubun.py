"""節分の豆と、小さすぎる鬼の面。靴箱の上の手前。2月1日と2日は、口を留めた豆の袋と、おまけの紙の面。
   3日は、一合枡に移した豆と、こぼれた数粒。4日は、枡の底に少しだけ残っている。
   面は幅12cm。1枚の厚紙を型で抜き、軽く反らせた物で、色は頂点ごとに塗る（少しずれた4色刷り、角の折れ、ゴムひも）。
   監視カメラ（CAM04）は上から見おろすので、面は顔を上に向け、頭をドアの側にして寝かせる"""
import math,random

HOME=["ふつう","就活","連絡待ち","督促状","風邪","夜勤"]                      # 勤めの週は、同じ場所に社員証と定期が出ると見て外す。留守のときも出さない
RULES=[{"type":"prop","name":n,"dates":d,"story":HOME} for n,d in(("PROP_鬼の面",["02-01","02-04"]),("PROP_節分_1",["02-01","02-02"]),("PROP_節分_2",["02-03","02-03"]),("PROP_節分_3",["02-04","02-04"]))]
TRY=[("2027-02-02","c4_empty_day",240,""),("2027-02-03","c4_empty_lit",410,""),("2027-02-04","c4_empty_day",240,"")]
TOP=.7302                                                              # 靴箱の上の面

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def grid(n,m): return [(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]
RED=(.58,.045,.027); INK=(.022,.018,.017); YEL=(.62,.36,.035); WHITE=(.60,.56,.47); CARD=(.36,.31,.23)
BEAN=(.50,.31,.125); HUSK=(.30,.155,.055); WOOD=(.50,.345,.185)

def edge(p):
    """面の輪郭。p は真上からの角度。頭の丸みに、短い角が2本"""
    a=abs((p+math.pi)%(2*math.pi)-math.pi); s,c=math.sin(a),math.cos(a); r=1/math.sqrt((s/.060)**2+((c/.062) if c>0 else (c/.071))**2)
    r-=.005*step(1.75,2.3,a)*(1-step(2.5,3.0,a)); return r+.034*max(0,1-abs(a-.56)/.20)**.85
def drawn(x,y,r):
    """面の絵。x は横、y は上（m）"""
    X=abs(x); c=lerp(RED,(.33,.020,.016),step(.035,.062,X)*.7+.4*step(-.03,-.075,y)); c=lerp(c,(.56,.10,.045),.6*(1-step(.006,.020,math.hypot(X-.035,(y+.018)*1.1))))
    a=math.atan2(X,y); R=math.hypot(x,y)
    if .30<a<.80 and R>.060:                                            # 角。黒い横じま
        c=YEL if math.sin((R-.060)*420)>-.55 else INK
    hair=.040+.006*math.cos(X*330)+.16*max(0,X-.03)
    if R<=.0655 and y>hair: c=INK if math.hypot((X*1000)%9-4.5,(y*1000+4*(int(X*1000/9)%2))%9-4.5)>2.0 else (.10,.085,.07)      # 縮れ毛
    b=y-(.0215+.36*(X-.008)); w=.0062*step(.004,.012,X)*(1-.55*step(.034,.050,X))
    if .006<X<.050 and abs(b)<w: c=INK                                   # つり上がった眉
    e=math.hypot((X-.0245)/.0150,(y-.0065-.12*(X-.0245))/.0098)
    if e<1.20: c=INK
    if e<.98: c=WHITE
    if math.hypot(X-.0225,y-.0060)<.0050: c=INK                           # ひとみ（のぞき穴）
    if abs(e-1.62)<.07 and y<.004: c=lerp(c,INK,.7)
    n=math.hypot(X/.0125,(y+.0165)/.0088)
    if n<1.13: c=INK
    if n<.97: c=lerp((.56,.075,.04),(.62,.20,.12),1-step(.1,.5,math.hypot((x+.004)/.012,(y+.013)/.008)))
    m=math.hypot(X/.0365,(y+.0425-.22*X**2/.0365)/.0140)
    if m<1.10: c=INK
    if m<.96:
        c=(.20,.010,.012); t=y+.0425
        if abs(t)>.0035: c=WHITE if (X*1000)%7.2>.7 else INK
        if t>-.009 and abs(X-.0235)<.0042*(t+.009)/.018: c=(.66,.55,.26)      # きば
        elif t>-.009 and abs(X-.0235)<.0042*(t+.009)/.018+.0011: c=INK
    if y<-.050 and X<.013 and m>1.10 and abs(math.sin(x*900))>.55: c=lerp(c,INK,.7)      # あごひげ
    return lerp(c,WHITE,1-step(.0009,.0017,r))                            # 断ち落としの白いふち

def mask(x,y,z,turn,tip,roll,seed):
    R=random.Random(seed); m,n=300,74; ct,st=math.cos(turn),math.sin(turn); out=[]; fold=R.uniform(-.0006,.0006)
    def place(u,v,h):
        h+=.0115*(1-(u/.060)**2)*(1-.25*(v/.07)**2)+.0010*math.sin(v*55+u*30+seed)+1.0*max(0,-(u+v)-.080)*.55+fold     # 左右へ丸く反る。あごの角が少し折れる
        q=v*math.cos(tip)-h*math.sin(tip); h=v*math.sin(tip)+h*math.cos(tip); p=u*math.cos(roll)-h*math.sin(roll); h=u*math.sin(roll)+h*math.cos(roll)
        return x-(p*ct-q*st),y-(p*st+q*ct),z+h                          # 写真の右が -X、上が -Y
    v=[]; col=[]
    for i in range(n+1):
        k=i/n
        for j in range(m+1):
            p=2*math.pi*j/m; e=edge(p); r=e*k; a,b=r*math.sin(p),r*math.cos(p); v.append(place(a,b,0)); c=drawn(a,b,e-r); s=.5+.5*math.sin(a*70+2)*math.sin(b*58+1); col.append(lerp(c,(.40,.33,.24),.05+.07*s))
    out.append(("鬼の面の紙",v,[q[::-1] for q in grid(n,m)],col,True)); v=[]; col=[]
    for i in range(13):
        for j in range(m+1): p=2*math.pi*j/m; r=edge(p)*(1-i/12); v.append(place(r*math.sin(p),r*math.cos(p),-.0007*min(1,i*3))); col.append(CARD)
    out.append(("鬼の面の紙",v,[q[::-1] for q in grid(12,m)],col,True))
    # 白いゴムひも。左右の穴から、たるんで上へ回る
    P=[]; T=(-.056,.004,.0045),(-.066,-.012,.004),(-.071,-.040,.003),(-.058,-.066,.003),(-.020,-.083,.003),(.022,-.081,.003),(.060,-.062,.003),(.072,-.034,.003),(.066,-.008,.004),(.056,.004,.0045)
    N=len(T)
    for i in range(N-1):
        A,B,C,E=T[max(0,i-1)],T[i],T[i+1],T[min(N-1,i+2)]
        for q in range(10): t=q/10; P.append(tuple(.5*(2*B[k]+(C[k]-A[k])*t+(2*A[k]-5*B[k]+4*C[k]-E[k])*t*t+(3*B[k]-A[k]-3*C[k]+E[k])*t**3) for k in range(3)))
    P.append(T[-1]); v=[]; col=[]
    for i,p in enumerate(P):
        a,b=P[max(0,i-1)],P[min(len(P)-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1
        for j in range(9): w=2*math.pi*j/8; q=.0010*math.cos(w); v.append((x-((p[0]-dy/L*q)*ct-(p[1]+dx/L*q)*st),y-((p[0]-dy/L*q)*st+(p[1]+dx/L*q)*ct),TOP+max(.0010,p[2]-.002)+.0010*math.sin(w))); col.append((.50,.47,.40))
    return out+[("鬼の面のひも",v,grid(len(P)-1,8),col,True)]

def bean(R,x,y,z,s=1):
    a,b=R.uniform(0,6.28),R.uniform(-.5,.5); ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b); v=[]; col=[]; n,m=8,12; A,B,C=.0053*s*R.uniform(.9,1.08),.0043*s,.0040*s; t=R.random(); split=R.random()<.35; f=R.uniform(0,6.28)
    for i in range(n+1):
        for j in range(m+1):
            p,q=math.pi*i/n,2*math.pi*j/m; X,Y,Z=A*math.cos(p),B*math.sin(p)*math.cos(q),C*math.sin(p)*math.sin(q); X,Z=X*cb-Z*sb,X*sb+Z*cb; v.append((x+X*ca-Y*sa,y+X*sa+Y*ca,z+Z)); c=lerp(BEAN,HUSK,.55*t+.25*math.sin(3*p+f)*math.sin(q+f)); c=lerp(c,(.66,.50,.27),.8*(split and abs(math.sin(q-f))<.28)); col.append(c)
    return v,grid(n,m),col
def beans(L):
    v=[]; f=[]; col=[]
    for a,b,c in L: k=len(v); v+=a; col+=c; f+=[tuple(k+i for i in q) for q in b]
    return ("煎り豆",v,f,col,True)

def masu(x,y,turn,level,seed):
    """一合枡。板を組んだ角の継ぎ目、濡れて黒ずんだ角"""
    R=random.Random(seed); W,H,T=.0425,.0560,.0068; ct,st=math.cos(turn),math.sin(turn); out=[]; put=lambda a,b,c:(x+a*ct-b*st,y+a*st+b*ct,TOP+c); N=36
    def wall(k,W0,flip,z0):
        v=[]; col=[]; d=((1,0),(0,1),(-1,0),(0,-1))[k]
        for i in range(19):
            z=z0+(H-z0)*i/18; r=.0012*step(H-.0016,H,z)
            for j in range(N+1):
                s=-1+2*j/N; e=W0-(r if not flip else -r); a,b=d[0]*e-d[1]*s*e,d[1]*e+d[0]*s*e; v.append(put(a,b,z)); g=.5+.5*math.sin(z*900+3*math.sin(s*2.2+k)+1.5*math.sin(s*9+k*2)); c=lerp(WOOD,(.37,.225,.105),.45*g+.12*R.random())
                if not flip and abs(s)>1-2*T/W0/2 and int(z/H*5)%2==k%2: c=lerp(c,(.27,.16,.075),.55)             # 組み継ぎの木口
                c=lerp(c,(.16,.105,.06),.35*(1-step(0,.010,z))+.25*step(H-.006,H,z)*R.random()); col.append(lerp(c,(.10,.06,.03),.5*flip*(1-(z-z0)/(H-z0))))
        f=grid(18,N); return v,f if not flip else [q[::-1] for q in f],col
    for k in range(4):
        for a,g,z0 in((W,False,0),(W-T,True,.007)): v,f,c=wall(k,a,g,z0); out.append(("枡の木",v,f,c,False))
    v=[]; col=[]                                                       # ふちの面
    for e in(W-.0012,W-T+.0012):
        for a,b in((1,1),(-1,1),(-1,-1),(1,-1),(1,1)): v.append(put(a*e,b*e,H)); col.append(lerp(WOOD,(.60,.43,.25),.5))
    out.append(("枡の木",v,[q[::-1] for q in grid(1,4)],col,False)); q=W-T; out.append(("枡の木",[put(-q,-q,.007),put(q,-q,.007),put(q,q,.007),put(-q,q,.007)],[(0,1,2,3)],[(.30,.19,.095)]*4,False))
    L=[]; q-=.0050
    if level>.3:
        out.append(("枡の木",[put(a*(q+.005),b*(q+.005),H*level-.006) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],[(.10,.055,.025)]*4,False))
        for i in range(10):
            for j in range(10):
                a,b=-q+2*q*(i+.25*R.uniform(-1,1)+.25*(j%2))/9.25,-q+2*q*(j+.25*R.uniform(-1,1))/9; L.append(bean(R,*put(max(-q,min(q,a)),max(-q,min(q,b)),H*level-.003+R.uniform(-.0015,.0045)+.004*(1-(a*a+b*b)/q/q/2))))
    else:
        for i in range(11): L.append(bean(R,*put(R.uniform(-q,q)*.95,-q+2*q*((i*.618)%1),.0112)))
    return out+[beans(L)]

def bag(x,y,turn,seed):
    """豆の袋。透ける袋に豆の粒が浮き、上を赤い台紙で留めてある"""
    R=random.Random(seed); W,L,n,m=.047,.066,150,110; ct,st=math.cos(turn),math.sin(turn); out=[]; put=lambda a,b,c:(x-(a*ct-b*st),y-(a*st+b*ct),TOP+c)
    P=[]; s=.0088
    for i in range(-7,8):
        for j in range(-9,9): P.append((i*s+(j%2)*s/2+R.uniform(-.0014,.0014),j*s*.87+R.uniform(-.0014,.0014),R.uniform(0,1),R.uniform(.8,1.1)))
    cell={}
    for p in P: cell.setdefault((int(p[0]//.012),int(p[1]//.012)),[]).append(p)
    v=[]; col=[]
    for i in range(n+1):
        b=-L+2*L*i/n
        for j in range(m+1):
            a=-W+2*W*j/m; A,B=abs(a)/W,abs(b)/L; h=.026*max(0,(1-A**3.2)*(1-B**3.6))**.62*(1-.18*step(.0,.06,b)); d=9; t=0
            for q in(-1,0,1):
                for w in(-1,0,1):
                    for p in cell.get((int(a//.012)+q,int(b//.012)+w),()):
                        e=math.hypot(a-p[0],b-p[1])/p[3]
                        if e<d: d=e; t=p[2]
            fill=step(.0035,.012,h); k=math.sqrt(max(0,1-(d/.0056)**2)); c=lerp((.17,.085,.030),lerp(BEAN,HUSK,.5*t),min(1,k*1.5)); c=lerp((.36,.33,.27),c,fill); crease=max(0,math.sin(a*420+9*math.sin(b*40)))**6*step(.70,1,B)
            c=lerp(c,(.62,.58,.50),.45*crease+.10); v.append(put(a*(1-.035*(1-B**4)),b,.0012+h+.0024*k*fill+.0012*crease)); col.append(c)
    out.append(("豆の袋",v,[q[::-1] for q in grid(n,m)],col,True))
    # 二つ折りの台紙。赤地に白い枠と豆の絵。文字は入れない
    v=[]; col=[]; N,M=44,120
    for i in range(N+1):
        b=.044+.030*i/N
        for j in range(M+1):
            a=-.049+.098*j/M; B=min(1,b/L); h=.026*max(0,(1-(abs(a)/.049)**3.2)*(1-B**3.6))**.62*.82; v.append(put(a,b,.0040+h+.0009*math.sin(a*60))); u,w=.049-abs(a),min(b-.044,.074-b); c=RED
            if .0028<min(u,w)<.0040: c=WHITE
            for o in range(-2,3):
                q=math.hypot((a-o*.0155)/.0058,(b-.059)/.0072)
                if q<1: c=YEL if o%2 else WHITE
            if min(math.hypot(a-.021,(b-.0685)*3),math.hypot(a+.021,(b-.0685)*3))<.0045 and abs(b-.0685)<.0006: c=(.30,.30,.30)      # 針
            col.append(lerp(c,(.42,.33,.24),.08+.05*math.sin(a*90)))
    out.append(("鬼の面の紙",v,[q[::-1] for q in grid(N,M)],col,True)); return out

def loose(P,seed):
    R=random.Random(seed); return [beans([bean(R,x,y,TOP+.0042) for x,y in P])]
def parts():
    return {"PROP_鬼の面":mask(.232,-3.262,TOP+.0015,math.radians(9),0,0,2),"PROP_節分_1":bag(.360,-3.262,math.radians(-7),4),
            "PROP_節分_2":masu(.362,-3.258,math.radians(14),.80,5)+loose([(.318,-3.190),(.334,-3.196),(.400,-3.193),(.310,-3.334),(.410,-3.318),(.386,-3.336)],8),
            "PROP_節分_3":masu(.364,-3.264,math.radians(-9),.14,5)+loose([(.322,-3.198),(.312,-3.347)],9)}

def build():
    import bpy,fittings as F
    def paint(n,rough):
        m=F.mat("節分｜"+n,(.4,.2,.1),rough,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if not b.inputs["Base Color"].links: a=T.nodes.new("ShaderNodeAttribute"); a.attribute_name="色"; T.links.new(a.outputs["Color"],b.inputs["Base Color"])
        return m
    rough={"鬼の面の紙":.46,"豆の袋":.20,"煎り豆":.62,"枡の木":.78,"鬼の面のひも":.85}
    for k,L in parts().items():
        c=F.coll(k)
        for n,v,f,col,smooth in L:
            me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); at=me.color_attributes.new("色","FLOAT_COLOR","POINT")
            for i,q in enumerate(col): at.data[i].color=(*q,1)
            F.put(n,me,paint(n,rough[n]),c,smooth)
