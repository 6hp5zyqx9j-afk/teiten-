"""暦と時刻で起きる、小さな出来事。説明はどこにも出さない。同じ日時なら、どのカメラでも同じになる。
   夜の向かいの窓、年末年始とお盆の留守、ごみの収集日、切れかけの廊下灯、自販機、少しずれたカメラ"""
import bpy,random,datetime,math
from mathutils import Matrix
import fittings as F,basho
D=bpy.data; BASE={}
def who(side,x,f): return random.Random(("家" if side>0 else "北家")+f"{x}/{f}").choices(["会社員","家族","年寄り","空き部屋"],[4,4,3,2])[0]   # 南側は昼の暮らし（across）と同じ住人
def trip(side,x,f,iso):
    """帰省で留守の日か。出る日と戻る日は、家ごと年ごとに違う"""
    d=datetime.date.fromisoformat(iso); w=who(side,x,f)
    if w=="空き部屋": return True
    for a,b,p in(((d.year if d.month>6 else d.year-1,12,28),(d.year+1 if d.month>6 else d.year,1,2),.65),((d.year,8,11),(d.year,8,15),.45)):
        R=random.Random(f"帰省{side}/{x}/{f}/{a[0]}/{a[1]}")
        if R.random()<{"家族":p,"会社員":p,"年寄り":0}[w] and datetime.date(*a)+datetime.timedelta(R.randrange(3))<=d<=datetime.date(*b)+datetime.timedelta(R.randrange(3)): return True
    return False
def awake(side,x,f,iso,t):
    """夜、その窓に灯りがついているか。0 時すぎは前の晩の続き"""
    if trip(side,x,f,iso): return False
    d=datetime.date.fromisoformat(iso); eve=d-datetime.timedelta(1) if t<300 else d; m=t+1440 if t<300 else t; w=who(side,x,f); R=random.Random(f"夜{side}/{x}/{f}/{eve}")
    late=60 if eve.weekday() in(4,5) else 0; late+=110 if (eve.month,eve.day)==(12,31) else 0   # 週末と大晦日は夜ふかし
    if t>=300 and t<720: return t>=R.randrange(*{"家族":(345,400),"会社員":(370,440),"年寄り":(280,340)}[w])
    home={"家族":0,"会社員":R.randrange(1140,1350),"年寄り":0}[w]; bed=R.randrange(*{"家族":(1350,1440),"会社員":(1430,1530),"年寄り":(1250,1310)}[w])+late
    return home<=m<bed
def windows(iso,minute):
    t=1320 if minute is None else minute
    for o in list(D.collections["NIGHT_CITY"].all_objects):
        if F.base(o)!="灯る窓": continue
        p=o.matrix_world.translation; o.hide_render=not awake(1 if p.y>0 else -1,round((p.x+10)/3)*3-10,1 if p.z>-.5 else 0,iso,t)
def rubbish(iso,minute):
    """収集は月・水・金の朝。年末は 30 日まで、年始は 4 日から。それでも年越しに 1 袋だけ出ている"""
    d=datetime.date.fromisoformat(iso); t=1320 if minute is None else minute; B=sorted((o for o in D.objects if F.base(o)=="冬至｜結んだごみ袋"),key=lambda o:o.name); md=(d.month,d.day); rest=md==(12,31) or d.month==1 and d.day<4
    n=1 if rest else random.Random("袋"+iso).randrange(2,5) if d.weekday() in(0,2,4) and 330<=t<530+random.Random("車"+iso).randrange(50) else 0
    for i,o in enumerate(B): o.hide_render=i!=2 if rest else i>=n
    for o in list(F.coll("年末の収集のお知らせ").objects): o.hide_render=not(d.month==12 and d.day>=26 or d.month==1 and d.day<4)
def hall(iso,minute):
    """202 の前の廊下灯: 1 月に切れかけて、20 日に替えられる。新しい管だけ、少し白い"""
    o=D.objects.get("共用灯.001")
    if not o or o.type!="LIGHT": return
    e,c=BASE.setdefault("廊下灯",(o.data.energy,tuple(o.data.color))); o.data.energy=e; o.data.color=c
    if "2027-01-13"<=iso<"2027-01-20" and minute is not None: o.data.energy=e*random.Random(f"ちらつき{iso}/{minute//3}").choice((1,1,.8,.35,.12,.03))
    if iso>="2027-01-20": o.data.color=(c[0]*.80,c[1]*.95,min(1.2,c[2]*1.22)); o.data.energy=e*1.15
def shift(iso):
    """大家が拭いた日から、玄関のカメラが 1 度だけずれたままになる"""
    c=D.objects.get("CAM04")
    if c: m=BASE.setdefault("CAM04",c.matrix_world.copy()); c.matrix_world=m@Matrix.Rotation(math.radians(1.1),4,"Z")@Matrix.Rotation(math.radians(.7),4,"Y") if iso>="2027-03-09" else m
def notice(c,x,y,z):
    """網に結わえた、収集の板"""
    F.cube("お知らせの板",(x-.20,y-.006,z-.215),(x+.20,y,z+.215),F.mat("看板の板",(.62,.61,.57),.5),.002,c); F.face("お知らせの紙",(x,y+.0012,z),(0,1,0),.37,.40,"fit_nenmatsu.jpg",c)
    for a in(-.16,.16): F.tube("お知らせのひも",[(x+a,y+.002,z+.19),(x+a,y+.004,z+.24),(x+a+.01,y-.03,z+.235),(x+a,y-.012,z+.19)],.0022,F.mat("荷造りひも",(.60,.58,.52),.8),c)
def build():
    """収集のお知らせと、道ばたの自販機"""
    c=F.coll("年末の収集のお知らせ"); q=basho.at("お知らせ"); q and notice(c,*q)
    if not basho.at("自販機") or F.has("自販機","自動販売機"): return      # 新しい土地では、道ばたの自販機も街のコードが置く
    c=F.coll("自販機"); X0,X1,Y0,Y1,Z=basho.at("自販機"); b=F.mat("自販機の白",(.60,.60,.57),.35,.1,.2); k=F.mat("暗いすき間",(.03,.03,.028),.8,0,0)
    F.cube("自販機｜胴",(X0,Y0,Z+.06),(X1,Y1,Z+1.83),b,.012,c); F.cube("自販機｜台",(X0+.04,Y0+.04,Z-.02),(X1-.04,Y1-.04,Z+.07),F.mat("打った台",(.36,.35,.33),.9),0,c)
    p=F.cube("自販機｜光る窓",(X0+.07,Y1+.001,Z+.86),(X1-.07,Y1+.004,Z+1.70),F.mat("自販機の光",(.82,.90,1.0),.4,0,0,0,1.4),0,c); R=random.Random("缶"); col=[(.55,.10,.06),(.16,.30,.14),(.62,.44,.10),(.10,.16,.34),(.30,.17,.09),(.60,.58,.52)]
    for j in range(3):
        F.cube("自販機｜棚",(X0+.07,Y1+.004,Z+.895+j*.27),(X1-.07,Y1+.03,Z+.91+j*.27),b,0,c)
        for i in range(9):
            q=X0+.125+i*.0765; h=R.choice((.105,.125,.19)); n=R.randrange(6); F.lathe("自販機｜見本",[(.024,0),(.026,.006),(.026,h-.012),(.020,h)],(q,Y1+.034,Z+.912+j*.27),F.mat(f"見本 {n}",col[n],.35,0,0),c=c,seg=14)
            F.cube("自販機｜釦",(q-.016,Y1+.028,Z+.878+j*.27),(q+.016,Y1+.036,Z+.892+j*.27),F.mat("温かい釦",(.80,.12,.05),.4,0,0,0,.9) if j==2 else F.mat("冷たい釦",(.08,.28,.75),.4,0,0,0,.9),.001,c)
    F.cube("自販機｜取り出し口",(X0+.16,Y1+.001,Z+.26),(X1-.16,Y1+.010,Z+.46),k,.003,c); F.cube("自販機｜硬貨の口",(X1-.16,Y1+.001,Z+.66),(X1-.08,Y1+.012,Z+.80),F.mat("くすんだ鋼",(.42,.41,.39),.35,1,.15),.002,c)
    l=D.lights.new("設備｜自販機の明かり","AREA"); l.shape="RECTANGLE"; l.size=.72; l.size_y=.84; l.energy=16; l.color=(.80,.90,1.0); o=D.objects.new(l.name,l); o.location=((X0+X1)/2,Y1+.07,Z+1.28); o.rotation_euler=(math.radians(90),0,math.pi); c.objects.link(o)
def fireworks(iso,minute,L):
    """7 月最後の土曜の夜。音も花火も見えず、部屋に色だけが届く"""
    o=D.objects.get("設備｜遠い花火")
    if not o: l=D.lights.new("設備｜遠い花火","AREA"); l.size=1.2; o=D.objects.new(l.name,l); o.location=(1.9,4.35,1.15); o.rotation_euler=(math.radians(-108),0,0); bpy.context.scene.collection.objects.link(o)
    d=datetime.date.fromisoformat(iso); on=d.month==7 and d.weekday()==5 and d.day>24 and L!="day" and minute is not None and 1170<=minute<1245
    R=random.Random(f"花火{iso}/{(minute or 0)//3}"); o.hide_render=not on or R.random()<.25; o.data.color=R.choice(((1,.12,.08),(.10,1,.25),(.15,.35,1),(1,.65,.10),(1,.15,.75))); o.data.energy=R.choice((260,420,600))
def apply(iso,minute,L):
    if not iso: return
    if L!="day": windows(iso,minute)
    rubbish(iso,minute); hall(iso,minute); shift(iso); fireworks(iso,minute,L)
    o=D.objects.get("設備｜自販機の明かり")
    if o: o.hide_render=L=="day"
