"""小物干しの丸い洗濯ハンガー。ベランダの竿の手前、干し柿の無い日の同じ所に。晴れた日だけ、18日ごとの6日間。
   1 洗った日。靴下2足、軍手、手ぬぐいで満員
   2 はく靴下と手ぬぐいから減っていく。たたんでしまわずに、ここから取って使う
   3 軍手だけが、まだ残っている
   日に焼けた水色の樹脂の輪。割れた洗濯ばさみ1つは、木の洗濯ばさみを針金でくくって代わりにしている。
   竿の X1.02 から先は洗濯物のタオルと靴下が掛かるので、足先の出る靴下は手すりと部屋の側へ向ける。
   樹脂は日なたで白く飛ぶので暗めに、布はカメラの側が日かげになるので明るめに塗ってある"""
import math,random

RULES=[{"type":"prop","name":"PROP_洗濯ハンガーの本体","weather":"晴れ","season":["冬","春"],"cycle":[18,6],"start":"2027-01-09"},
       {"type":"prop","name":"PROP_小物干し_1","stages":[f"PROP_小物干し_{k}" for k in range(1,4)],"stage_days":2,"weather":"晴れ","season":["冬","春"],"cycle":[18,6],"start":"2027-01-09"}]
TRY=[("2027-01-10","c3_empty_day",240,""),("2027-01-11","c3_laundry_day",240,""),("2027-01-13","c3_empty_day",240,"")]
CX,CY,PZ,PR=.835,3.72,1.96,.018                                          # 竿の中心と半径
R=.100; RZ=1.790; PINS=8; OFF=math.radians(10); LEAN=.045                  # 輪の半径と高さ、洗濯ばさみの数、傾き
BLUE=(.150,.215,.235); PALE=(.300,.310,.290); PINK=(.250,.120,.110); WOOD=(.200,.125,.060)

def lerp(a,b,t): t=max(0,min(1,t)); return tuple(p+(q-p)*t for p,q in zip(a,b))
def step(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def grid(n,m,wrap=False):
    k=m if wrap else m+1; return [(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n) for j in range(m)]
def noise(seed):
    r=random.Random(seed); W=[(r.uniform(-1,1),r.uniform(-1,1),r.uniform(0,6.28)) for _ in range(8)]
    return lambda x,y,k: sum(math.sin(k*(a*x+b*y)*(1+.4*i)+p) for i,(a,b,p) in enumerate(W))/8*1.6
def pin(k):
    """k 番目の洗濯ばさみの、輪の上の点と向き。輪は荷の重い方へ少し傾く"""
    a=OFF+2*math.pi*k/PINS; x,y=R*math.cos(a),R*math.sin(a); return CX+x,CY+y,RZ+LEAN*(x*.5+y*.85),a
JAW=.052                                                                 # 輪から、布をはさむ口までの下がり
def place(L,x,y,z,yaw):
    """横 s、厚み n、上下 z の形を、向き yaw に立てて置く"""
    c,s=math.cos(yaw),math.sin(yaw); return [(x+p*c-q*s,y+p*s+q*c,z+h) for p,q,h in L]

def tube(path,half,thick,seed,paint,n=60,m=32,cuff=.0025):
    """つぶれた筒。path(t) は (横, 高さ)、half(t) は半分の幅、thick(t) は半分の厚み。口は開き、先は閉じる"""
    N=noise(seed); v=[]; c=[]; o=[]; L=0; last=path(0)
    for i in range(n+1):
        t=i/n; p=path(t); a=path(max(0,t-.01)); b=path(min(1,t+.01)); d=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; tx,tz=(b[0]-a[0])/d,(b[1]-a[1])/d; nx,nz=-tz,tx; L+=math.hypot(p[0]-last[0],p[1]-last[1]); last=p
        for j in range(m):
            g=2*math.pi*j/m; e=math.cos(g); f=math.sin(g); w=half(t)*(1+.05*N(L,.3,45)); sag=.010*e*e*(1-step(0,.16,t))                     # はさんだ所から、口の両わきが少し垂れる
            q=thick(t)*(abs(f)**.8)*(1 if f>0 else -1)+(.0050*N(L*1.0,e*w*1.3,48)+.0022*N(L,e*w+.2,130))*step(.02,.25,t)
            s=e*w; v.append((p[0]+nx*s,q,p[1]+nz*s-sag)); c.append(paint(t,L,e,f,N)); o.append((s if f>0 else s+.2,L,0))
    k=len(v); v.append((path(1)[0],0,path(1)[1])); c.append(c[-1]); o.append((0,L,0)); inner=len(v)                              # 先を閉じ、口の中に暗い裏を付ける
    F=grid(n,m,True)+[(n*m+j,n*m+(j+1)%m,k) for j in range(m)]
    for i in range(4):
        for j in range(m): x,y,z=v[i*m+j]; g=2*math.pi*j/m; v.append((x*(1-.03),y*.62,z-.0004)); c.append(tuple(.55*h for h in c[i*m+j])); o.append(o[i*m+j])
    F+=[tuple(inner+q for q in p[::-1]) for p in grid(3,m,True)]+[(j,inner+j,inner+(j+1)%m,(j+1)%m) for j in range(m)]
    return v,F,c,o

def sock(seed,main,heel,stripes,leg=.165,foot=.150,w=.041,droop=.95):
    """はき口をはさんで下げた靴下。かかとで曲がり、足先は重みで斜め下を向く"""
    r=random.Random(seed); th=math.pi/2-droop*.62+r.uniform(-.06,.06); B=.052; P=[(0,0)]; tilt=.12+r.uniform(-.03,.05); a=-math.pi/2-tilt; x=y=0; N=240; total=leg+B*th+foot
    for i in range(N):                                                   # 向きを少しずつ変えながら進む
        s=total*i/N; a=-math.pi/2-tilt+(th*step(leg-.01,leg+B*th+.01,s)); x+=math.cos(a)*total/N; y+=math.sin(a)*total/N; P.append((x,y))
    path=lambda t: (lambda q,k: (P[k][0]+(P[min(N,k+1)][0]-P[k][0])*(q-k),P[k][1]+(P[min(N,k+1)][1]-P[k][1])*(q-k)))(t*N,min(N,int(t*N)))
    H=(leg+B*th*.5)/total
    def half(t):
        rib=.88+.12*step(.05,.24,t); h=1+.17*math.exp(-((t-H)/.075)**2); d=(1-t)*total; return w*rib*h*(math.sqrt(max(.0004,1-(1-min(1,d/.036))**2)))
    thick=lambda t: (.0022+.0058*step(0,.18,t)+.0030*math.exp(-((t-H)/.10)**2))*(.25+.75*step(0,.09,1-t))
    def paint(t,L,e,f,N):
        c=main
        for a,b,k in stripes:
            if a<L<b: c=k
        d=(1-t)*total
        if heel: c=lerp(c,heel,max(1-step(.040,.043,d),(1-step(.040,.043,math.hypot((t-H)*total,(e+1)*w*.85)))))                 # つま先と、かかとの当て
        c=lerp(c,tuple(1.5*q for q in c),.20*max(0,N(L,e*.05,60))); c=lerp(c,(.16,.14,.115),.35*(1-step(.0,.035,abs(d-.055)))*(1 if f<0 else .3))     # 足の裏のすれ
        if f>0 and .075<L<.09: c=lerp(c,tuple(.8*q for q in c),.4)
        return c
    return tube(path,half,thick,seed,paint)

def glove(seed,side):
    """軍手。手首のゴムをはさんで、指を下に。片方の指先は土の色が落ちきっていない"""
    r=random.Random(seed); out=[]; COT=(.600,.580,.510); DIRT=(.250,.185,.115); YEL=(.520,.320,.050)
    def paint(k):
        def p(t,L,e,f,N):
            c=lerp(COT,DIRT,.10+.10*N(L,e*.03+k,70)+(.62*step(.35,1,t)*(.65+.5*N(L,k,40)) if k else .30*step(.45,1,t)))
            if not k and L<.0042: c=YEL                                      # 口のかがり糸
            return c
        return p
    body=.158; wid=lambda t: (.034+.0135*step(.34,.52,t))*(1-.16*step(.86,1,t)); out.append(tube(lambda t:(0,-body*t),wid,lambda t:(.0024+.0062*step(0,.3,t)),seed,paint(0),n=46,m=30))
    for i,(x,l,w) in enumerate(((-.0345,.066,.0105),(-.0118,.078,.0112),(.0118,.083,.0115),(.0345,.075,.0112))):                              # 小指から人さし指
        g=(x*.9)*3.2+r.uniform(-.06,.06); b=r.uniform(-.25,.25); out.append(tube(lambda t,x=x,l=l,g=g,b=b:(side*(x+math.sin(g*.6+b*t*.5)*l*t),-(body-.016)-l*1.12*t*math.cos(g*.6)),lambda t,w=w,l=l: w*math.sqrt(max(.0004,1-(1-min(1,(1-t)*l/w))**2)),lambda t:.0068*(.3+.7*step(0,.2,1-t)),seed+i+1,paint(i+1),n=22,m=16))
    out.append(tube(lambda t:(side*(.030+.036*t-.010*t*t),-.090-.062*t),lambda t:.0125*math.sqrt(max(.0004,1-(1-min(1,(1-t)*5))**2)),lambda t:.0072*(.3+.7*step(0,.2,1-t)),seed+9,paint(5),n=20,m=16))
    return out

def tenugui(gap,seed=5):
    """二つに折って、両はしをはさんだ手ぬぐい。まん中がたるみ、下は折り目のくせで開く。白地に藍の豆絞り（柄は材質で描く）"""
    N=noise(seed); v=[]; c=[]; o=[]; F=[]; W,H=.172,.335; n,m=64,56
    for lay in(-1,1):
        b=len(v)
        for i in range(n+1):
            for j in range(m+1):
                u=j/m*2-1; t=i/n; h=H*t*(1-(.035 if lay>0 else 0)); pull=abs(u); near=max(0,1-t/.45)
                sag=.030*(1-(min(1,pull/(gap/W)))**2)*(1-.55*t) if pull<gap/W else -.0-.020*(pull-gap/W)*2*near
                fold=.0125*math.sin(u*7.5+.6+1.2*t)*step(0,.5,t)+.0065*N(u*W/2,h*.35,42)*step(0,.3,t); wide=W/2*(1-.050*math.sin(math.pi*min(1,t*1.4))-.02*(1-t))
                q=fold+lay*(.0010+.0065*step(.15,1,t)*(1+.5*math.sin(3*u+1)))
                v.append((u*wide,q,-sag-h+.006)); o.append((u*W/2,h+(0 if lay>0 else .4),0)); c.append(lerp((.560,.545,.480),(.450,.400,.300),.30+.35*N(u*.1,h,30)))
        F+=[tuple(b+q for q in p) for p in grid(n,m)]
    top=[(j,j+1,(n+1)*(m+1)+j+1,(n+1)*(m+1)+j) for j in range(m)]; return v,F+top,c,o

def clip(x,y,z,yaw,tone,open_=.0024):
    """樹脂の洗濯ばさみ。口を下に。2枚の板と、まん中のばね"""
    out=[]; n=14
    for s in(-1,1):
        v=[]; c=[]
        for i in range(n+1):
            t=i/n; h=.030-.046*t; q=open_+.0070*max(0,1-t/.62)**1.1+.0016*math.sin(math.pi*min(1,max(0,(t-.55)/.45))); w=.0052-.0010*t+.0006*math.cos(t*9)
            for a,b in((-w,0),(w,0),(w*.86,.0030),(-w*.86,.0030)): v.append((a,s*(q+b),h)); c.append(lerp(tone,tuple(1.35*k for k in tone),.35*(1-t)+(.25 if b else 0)))
        f=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(n) for j in range(4)]+[(0,1,2,3),tuple(n*4+j for j in(3,2,1,0))]
        out.append(("樹脂" if tone is not WOOD else "木",place(v,x,y,z,yaw),f,c,[(p[0],p[2],0) for p in v],False))
    v=[]; m=8                                                             # ばね
    for i in range(37):
        a=2*math.pi*i/12; X=-.0062+.0124*i/36
        for j in range(m): b=2*math.pi*j/m; e=.0036+.0007*math.cos(b); v.append((X+.0007*math.sin(b),e*math.cos(a),.0085+e*math.sin(a)))
    out.append(("針金",place(v,x,y,z,yaw),grid(36,m,True),[(.17,.15,.125)]*len(v),[(0,0,0)]*len(v),True)); return out
def wire(P,r,col,kind="針金",m=10,closed=False):
    """折れ線にそった丸い線"""
    from mathutils import Vector
    P=[Vector(p) for p in P]; v=[]; n=len(P); up=Vector((.31,.17,.93))
    for i,p in enumerate(P):
        d=((P[(i+1)%n]-P[i-1]) if closed else (P[min(n-1,i+1)]-P[max(0,i-1)])).normalized(); a=d.cross(up).normalized(); b=d.cross(a)
        for j in range(m): g=2*math.pi*j/m; v.append(tuple(p+a*(r*math.cos(g))+b*(r*math.sin(g))))
    f=grid(n-1,m,True)+([((n-1)*m+j,(n-1)*m+(j+1)%m,(j+1)%m,j) for j in range(m)] if closed else [tuple(range(m))[::-1],tuple((n-1)*m+j for j in range(m))])
    return kind,v,f,[col]*len(v),[(q[0],q[1],0) for q in v],True

def frame():
    out=[]; hub=RZ+.074; q=lambda x,y,h=0: (CX+x,CY+y,RZ+LEAN*(x*.5+y*.85)+h)
    G=[2*math.pi*i/72 for i in range(72)]; out.append(wire([q(R*math.cos(a),R*math.sin(a)) for a in G],.0046,BLUE,"樹脂",12,True)); out.append(wire([q(R*.42*math.cos(a),R*.42*math.sin(a)) for a in G[::2]],.0032,BLUE,"樹脂",10,True))
    for k in range(4): a=OFF+math.pi/8+k*math.pi/2; out.append(wire([q(R*t*math.cos(a),R*t*math.sin(a)) for t in(0,.25,.5,.75,1)],.0034,BLUE,"樹脂"))
    for k in range(4):                                                    # 輪をつる、細い鎖。中心へ集まる
        a=OFF+math.pi/8+k*math.pi/2; A=q(R*math.cos(a),R*math.sin(a),.004); B=(CX+.006*math.cos(a),CY+.006*math.sin(a),hub-.004); L=math.dist(A,B); n=int(L/.0085)
        ux=[(B[i]-A[i])/L for i in range(3)]; t1=(-math.sin(a),math.cos(a),0); t2=(ux[1]*t1[2]-ux[2]*t1[1],ux[2]*t1[0]-ux[0]*t1[2],ux[0]*t1[1]-ux[1]*t1[0])
        for i in range(n):
            s=(i+.5)/n*L; w=t1 if i%2 else t2; out.append(wire([tuple(A[d]+ux[d]*(s+.0062*math.cos(g))+w[d]*.0026*math.sin(g) for d in range(3)) for g in[2*math.pi*h/10 for h in range(10)]],.0008,PALE,"樹脂",6,True))
    out.append(wire([(CX,CY,hub-.012),(CX,CY,hub-.004),(CX,CY,hub+.004),(CX,CY,hub+.014)],.0082,BLUE,"樹脂",14))                           # つり具の胴
    K=[(CX,CY,hub+.010),(CX,CY,hub+.030),(CX+.002,CY-.004,PZ-PR-.018)]+[(CX+.004*math.sin(g),CY+(PR+.0034)*math.cos(g),PZ+(PR+.0034)*math.sin(g)) for g in[math.radians(-118+x) for x in range(-0,-251,-12)]]
    out.append(wire(K,.0028,BLUE,"樹脂",10))
    for k in range(PINS):                                                 # 洗濯ばさみと、つなぎの輪
        x,y,z,a=pin(k); w=WOOD if k==4 else PINK if k in(1,6) else BLUE if k in(0,3) else PALE; yaw=YAW.get(k,a+math.pi/2)
        if k==4: out.append(wire([(x+.0062*math.cos(g+i*.2)*math.cos(a),y+.0062*math.cos(g+i*.2)*math.sin(a),z-.008+.0135*math.sin(g)+.0005*i) for i in range(3) for g in[2*math.pi*h/12 for h in range(12)]],.0007,(.12,.085,.055)))
        else: out.append(wire([(x+.0045*math.cos(g)*math.cos(a),y+.0045*math.cos(g)*math.sin(a),z-.009+.0105*math.sin(g)) for g in[2*math.pi*h/16 for h in range(16)]],.0011,PALE,"樹脂",6,True))
        out+=clip(x,y,z-JAW+.014,yaw,w)
    return out
T2=((0,1),)                                                              # 手ぬぐいは、2つの洗濯ばさみに渡す
YAW={2:math.radians(118),3:math.radians(146),4:math.radians(152),5:math.radians(134),6:math.radians(330),7:math.radians(300)}      # 靴下と軍手は、つなぎの輪で回って、部屋の側へ面を向ける
a0,a1=OFF,OFF+math.pi/4; YAW[0]=YAW[1]=math.atan2(math.sin(a1)-math.sin(a0),math.cos(a1)-math.cos(a0))

def clothes():
    """洗濯ばさみの番号ごとの物。(材質, 点, 面, 色, 元の座標, なめらか)"""
    MOSS=(.085,.125,.082); GREY=(.250,.245,.230); OAT=(.480,.410,.295); RUST=(.270,.070,.038); out={}
    def hang(k,L,kind,size):                                              # 靴下は、柵や竿にある片方（長さ約15cm）と同じ大きさにそろえる
        x,y,z,_=pin(k); out.setdefault(k,[]).extend((kind,place([tuple(q*size for q in p) for p in v],x,y,z-JAW+.004,YAW[k]),f,c,[tuple(q*size for q in p) for p in o],True) for v,f,c,o in L)
    hang(2,[sock(21,OAT,None,((.030,.040,RUST),(.048,.058,RUST)),.150,.145,.046,.75)],"編み",.72); hang(3,[sock(22,OAT,None,((.031,.041,RUST),(.049,.059,RUST)),.150,.145,.046,1.05)],"編み",.72)
    hang(4,[sock(31,MOSS,GREY,(),.175,.140,.040,.90)],"編み",.72); hang(5,[sock(32,MOSS,GREY,(),.175,.140,.040,.62)],"編み",.72)
    hang(6,glove(41,1),"編み",.80); hang(7,glove(51,-1),"編み",.80)
    A,B=pin(0),pin(1); v,f,c,o=tenugui(math.dist(A[:2],B[:2])); out[0]=[("手ぬぐい",place(v,(A[0]+B[0])/2,(A[1]+B[1])/2,(A[2]+B[2])/2-JAW+.004,YAW[0]),f,c,o,True)]
    return out
STAGE={1:(0,2,3,4,5,6,7),2:(2,3,6,7),3:(6,7)}

def build():
    import bpy,fittings as F
    def paint(n):
        m=F.mat("洗濯ハンガー｜"+n,(.3,.3,.3),{"樹脂":.42,"針金":.5,"木":.8}.get(n,.94),.6 if n=="針金" else 0,dirt=0); T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED")
        if b.inputs["Base Color"].links: return m
        N=T.nodes.new; L=T.links.new; a=N("ShaderNodeAttribute"); a.attribute_name="色"; col=a.outputs["Color"]; g=N("ShaderNodeAttribute"); g.attribute_name="元"; X=N("ShaderNodeSeparateXYZ"); L(g.outputs["Vector"],X.inputs[0])
        def M(op,p,q=0):
            k=N("ShaderNodeMath"); k.operation=op
            for i,x in enumerate((p,q)):
                if isinstance(x,(int,float)): k.inputs[i].default_value=x
                else: L(x,k.inputs[i])
            return k.outputs[0]
        def bump(h,s,d): u=N("ShaderNodeBump"); u.inputs["Strength"].default_value=s; u.inputs["Distance"].default_value=d; L(h,u.inputs["Height"]); L(u.outputs["Normal"],b.inputs["Normal"])
        def mul(c,f): k=N("ShaderNodeMix"); k.data_type="RGBA"; k.blend_type="MULTIPLY"; k.inputs[0].default_value=1; L(c,k.inputs[6]); L(f,k.inputs[7]); return k.outputs[2]
        x,y=X.outputs[0],X.outputs[1]
        if n=="編み":                                                      # 編み目。たての畝と、細かい横の目
            rib=M("SINE",M("MULTIPLY",x,2*math.pi/.0027)); row=M("SINE",M("ADD",M("MULTIPLY",y,2*math.pi/.0019),M("MULTIPLY",M("ABSOLUTE",rib),1.4))); h=M("ADD",M("MULTIPLY",rib,.65),M("MULTIPLY",row,.35)); bump(h,.45,.0006); col=mul(col,M("ADD",.90,M("MULTIPLY",h,.13)))
        if n=="手ぬぐい":                                                   # 豆絞り。少しにじんだ藍の丸を、互いちがいに
            P=.0215; w=N("ShaderNodeTexNoise"); w.inputs["Scale"].default_value=130; L(g.outputs["Vector"],w.inputs["Vector"]); wob=M("MULTIPLY",M("SUBTRACT",w.outputs[0],.5),.0042); row=M("FLOOR",M("DIVIDE",y,P)); sh=M("MULTIPLY",M("MODULO",row,2),P/2)
            u=M("SUBTRACT",M("MULTIPLY",M("FRACT",M("DIVIDE",M("ADD",M("ADD",x,sh),1),P)),P),P/2); v=M("SUBTRACT",M("MULTIPLY",M("FRACT",M("DIVIDE",y,P)),P),P/2); d=M("ADD",M("SQRT",M("ADD",M("MULTIPLY",u,u),M("MULTIPLY",v,v))),wob)
            f=N("ShaderNodeMapRange"); f.inputs["From Min"].default_value=.0060; f.inputs["From Max"].default_value=.0072; f.inputs["To Min"].default_value=.90; f.inputs["To Max"].default_value=0; L(d,f.inputs["Value"]); k=N("ShaderNodeMix"); k.data_type="RGBA"; L(f.outputs[0],k.inputs[0]); L(col,k.inputs[6]); k.inputs[7].default_value=(.030,.050,.125,1); col=k.outputs[2]
            t=M("ADD",M("SINE",M("MULTIPLY",x,2*math.pi/.0011)),M("SINE",M("MULTIPLY",y,2*math.pi/.0011))); bump(t,.18,.0002)
        if n in("樹脂","木"):                                               # 日に焼けた粉ふきと、砂ぼこり
            w=N("ShaderNodeTexNoise"); w.inputs["Scale"].default_value=90; tc=N("ShaderNodeTexCoord"); L(tc.outputs["Object"],w.inputs["Vector"]); col=mul(col,M("ADD",.72,M("MULTIPLY",w.outputs[0],.55))); bump(w.outputs[0],.12,.0005)
        L(col,b.inputs["Base Color"]); return m
    def lay(name,parts):
        c=F.coll(name)
        for n in dict.fromkeys((p[0],p[5]) for p in parts):
            V,Q,C,E=[],[],[],[]
            for kind,v,f,col,org,s in parts:
                if (kind,s)==n: b=len(V); V+=v; C+=col; E+=org; Q+=[tuple(b+q for q in p) for p in f]
            me=bpy.data.meshes.new(n[0]); me.from_pydata(V,[],Q); at=me.color_attributes.new("色","FLOAT_COLOR","POINT"); og=me.attributes.new("元","FLOAT_VECTOR","POINT")
            for i,(q,e) in enumerate(zip(C,E)): at.data[i].color=(*(max(.003,h) for h in q),1); og.data[i].vector=e
            import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); F.put("洗濯ハンガー｜"+n[0],me,paint(n[0]),c,n[1])
    lay("PROP_洗濯ハンガーの本体",frame()); W=clothes()
    for s,ks in STAGE.items(): lay(f"PROP_小物干し_{s}",[p for k in ks for p in W[k]])
