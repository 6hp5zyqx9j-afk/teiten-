"""向かいの家の暮らし。窓ごとに住人が決まっていて、カーテン、洗濯物、布団、暗い日の灯りが、日付と時刻と天気で変わる"""
import bpy,math,random,datetime
D=bpy.data; UNITS=[(x,f) for x in(-10,-7,-4,-1,2,5,8) for f in(0,1)]; C=None; M={}
RAIL=lambda x,f: ((x+10)//3+f)%2==1   # 手すりのある窓
def mat(n,col,emit=0,rough=.9,coat=0):
    if n in M: return M[n]
    m=D.materials.new("向かい｜"+n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.06
    if emit: b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=emit
    M[n]=m; return m
def mesh(n,v,f,m,back=True):
    d=D.meshes.new(n); d.from_pydata(v,[],f); d.materials.append(m); o=D.objects.new(n,d); C.objects.link(o)
    for p in d.polygons: p.use_smooth=True
    return o
def grid(n,nx,nz,fn,m): return mesh(n,[fn(i/nx,j/nz) for j in range(nz+1) for i in range(nx+1)],[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)],m)
def curtain(x0,x1,z,m,y=10.468):   # 窓ガラスのすぐ内側に見える布。ひだだけ付ける
    k=max(2,int((x1-x0)/.11)); grid("向かいのカーテン",k*6,1,lambda u,v:(x0+(x1-x0)*u,y+.006*math.sin(u*k*2*math.pi),z-.55+1.1*v),m)
def cloth(kind,x,z,R,m,s_=1):   # 竿に掛かった洗濯物
    w,h={"タオル":(.34,.62),"シャツ":(.46,.60),"ズボン":(.36,.82),"シーツ":(1.15,.95)}[kind]; w*=s_; h*=s_; a,b=R.uniform(0,6),R.uniform(.01,.03); y=10.2
    P=lambda u,v:(x+(u-.5)*w,y+b*math.sin(u*7+a)*(1-v)+.012*math.sin(v*9+a),z-h*(1-v))
    grid("向かいの洗濯物",10,6,P,m)
    if kind=="シャツ":
        for s in(-1,1): mesh("袖",[(x+s*w*.5,y,z),(x+s*w*.82,y+.01,z-.22),(x+s*w*.62,y+.01,z-.30),(x+s*w*.5,y,z-.20)],[(0,1,2,3)],m)
    if kind=="ズボン": mesh("股",[(x-.03,y-.02,z-h),(x+.03,y-.02,z-h),(x,y-.02,z-h*.35)],[(0,1,2)],mat("すき間",(.03,.03,.035)))
def futon(x,z,R,m):   # 手すりに干した布団
    w=R.uniform(1.0,1.25); q=R.uniform(-.2,.2); a=R.uniform(0,6); L=[(10.44,-.42),(10.43,-.2),(10.40,.0),(10.35,.07),(10.28,.075),(10.22,.02),(10.19,-.15),(10.18,-.4),(10.19,-.66)]
    def P(u,v):
        t=v*(len(L)-1); i=min(int(t),len(L)-2); t-=i; y=L[i][0]*(1-t)+L[i+1][0]*t; h=L[i][1]*(1-t)+L[i+1][1]*t
        return (x+q+(u-.5)*w,y-.02*math.sin(u*9+a)*(v>.5),z+h+.015*math.sin(u*5+a))
    o=grid("向かいの布団",14,16,P,m); s=o.modifiers.new("厚み","SOLIDIFY"); s.thickness=.055; b=o.modifiers.new("丸み","SUBSURF"); b.levels=b.render_levels=1
CUR=[("生成り",(.62,.57,.46)),("白レース",(.74,.75,.74)),("緑",(.20,.29,.24)),("えんじ",(.33,.13,.12)),("紺",(.12,.16,.25)),("からし",(.52,.38,.15)),("花柄あせ",(.55,.42,.40))]
FUT=[("布団白",(.78,.77,.73)),("布団桃",(.66,.40,.40)),("布団青",(.30,.40,.55)),("布団茶",(.45,.33,.22))]
CLO=[("白",(.80,.80,.78)),("水色",(.45,.58,.66)),("灰",(.38,.38,.39)),("紺地",(.10,.13,.22)),("赤",(.50,.12,.10)),("黄",(.68,.57,.25)),("緑地",(.24,.36,.27))]
import events,basho
def clear():
    global C
    C=D.collections.get("向かいの暮らし")
    if not C: C=D.collections.new("向かいの暮らし"); bpy.context.scene.collection.children.link(C)
    for o in list(C.objects):
        d=o.data; D.objects.remove(o,do_unlink=True)
        if isinstance(d,bpy.types.Mesh) and not d.users: D.meshes.remove(d)
def apply(iso,minute,sky,cloud,dusk):
    """昼の写真だけに足す。夜は、モデルにもとからある灯る窓に任せる"""
    clear()
    if not basho.at("向かい"): return
    t=720 if minute is None else minute; wet=sky in("雨","台風","雪"); dark=wet or dusk>.35
    for x,f in UNITS:
        H=random.Random(f"家{x}/{f}"); R=random.Random(f"{iso}/{x}/{f}"); who=H.choices(["会社員","家族","年寄り","空き部屋"],[4,4,3,2])[0]; z=-2+3*f
        if who=="空き部屋": continue
        gone=events.trip(1,x,f,iso)   # 帰省で留守。カーテンは閉めたまま
        col=mat(*H.choice(CUR),coat=.6); up=R.randrange(*{"会社員":(380,450),"家族":(350,420),"年寄り":(290,350)}[who]); home=who!="会社員" or R.random()<.25 or t<up+50
        lit=dark and not gone and home and t>up and R.random()<{"会社員":.35,"家族":.5,"年寄り":.55}[who]
        if lit: g=H.randrange(3); curtain(x-.76,x+.76,z,mat(f"灯り{g}",[(1,.60,.25),(1,.70,.38),(.80,.88,.86)][g],[.42,.48,.36][g]))
        elif gone or t<up or (not home and R.random()<.5): curtain(x-.76,x+.76,z,col)      # 閉めたまま
        else: a=H.uniform(.18,.34); curtain(x-.76,x-.76+a,z,col); curtain(x+.76-a*R.uniform(.7,1.1),x+.76,z,col)
        if gone or not RAIL(x,f) or wet or cloud>.8 or f==0 and R.random()<.5: continue
        out=R.randrange(490,600); back=R.randrange(880,960)
        if not out<t<back: continue
        k=R.random(); rail=z-.2
        if k<{"会社員":.15,"家族":.45,"年寄り":.5}[who]: futon(x,rail,R,mat(*H.choice(FUT)))
        elif k<{"会社員":.35,"家族":.92,"年寄り":.85}[who]:
            mesh("竿",[(x-.95,10.2,z+.545),(x+.95,10.2,z+.545),(x+.95,10.2,z+.575),(x-.95,10.2,z+.575)],[(0,1,2,3)],mat("竿",(.45,.55,.60),rough=.4)); u=x-.72
            if (x,f)==(2,1) and iso>="2027-04-10":   # ある春から、小さな服が混じる。季節ごとに少しずつ大きくなる
                g=min(.80,.36+.045*((datetime.date.fromisoformat(iso)-datetime.date(2027,4,10)).days//91))
                for c in((.80,.80,.78),(.68,.57,.25)): cloth("シャツ",u+.31*g+.05,z+.55,R,mat("小さな服"+str(c),c),g); u+=.62*g+.12
            while u<x+.6:
                kind=R.choices(["タオル","シャツ","ズボン","シーツ"],[4,4,2,1])[0]; w={"タオル":.34,"シャツ":.62,"ズボン":.36,"シーツ":1.15}[kind]
                if u+w>x+.95: kind,w="タオル",.34
                cloth(kind,u+w/2,z+.55,R,mat(*R.choice(CLO))); u+=w+R.uniform(.03,.16)
