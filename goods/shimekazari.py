"""しめ飾り。玄関ドアの外、梨の手が届く低い所に、少し傾けて掛けてある。手引きの見本を兼ねる"""
import math,random
import fittings as F

RULES=[{"type":"prop","name":"PROP_しめ飾り","dates":["12-28","01-07"],"door":True}]
TRY=[("2026-12-29","c5_empty_day",240,""),("2026-12-29","c5_empty_lit",410,"")]

def build():
    c=F.coll("PROP_しめ飾り"); R=random.Random(7); X,Y,Z=1.30,-4.062,.455; lean=math.radians(5)
    straw=F.mat("しめ縄の藁",(.55,.40,.17),.85,dirt=.35); pale=F.mat("しめ縄の若い藁",(.62,.50,.24),.85,dirt=.3); paper=F.mat("紙垂の紙",(.82,.80,.74),.8,dirt=.06)
    peel=F.mat("だいだいの皮",(.80,.27,.03),.42,dirt=.18); leaf=F.mat("だいだいの葉",(.07,.16,.04),.45,dirt=.25); clear=F.mat("吸盤",(.75,.78,.76),.15,dirt=0)
    def at(x,z,y=0): return (X+x*math.cos(lean)-z*math.sin(lean),Y+y,Z+x*math.sin(lean)+z*math.cos(lean))
    # 3本をよった輪。下が太く、上が細い
    for k in range(3):
        P=[]
        for i in range(97):
            t=2*math.pi*i/96; w=.0085+.0055*(1-math.cos(t+math.pi))*-.5+.0055; tw=t*11+k*2*math.pi/3; r=.078+w*math.cos(tw)
            P.append(at(r*math.sin(t),r*math.cos(t),w*math.sin(tw)))
        F.tube("しめ縄の輪",P,.0088,straw if k else pale,c)
    # 下がる藁
    for i in range(46):
        x=R.uniform(-.034,.034); L=R.uniform(.045,.078); s=x*.55+R.uniform(-.006,.006)
        F.tube("しめ飾りの藁",[at(x,-.080,R.uniform(-.008,.004)),at(x+s*.5,-.080-L*.55,-.006),at(x+s,-.080-L,R.uniform(-.012,.002))],.0011,R.choice((straw,pale)),c)
    # 紙垂。段々に折れた紙を左右に
    import bpy
    for s in(-1,1):
        v=[];f=[]; x0=s*.043; z0=-.052
        for k in range(4):
            a=len(v); x=x0+s*k*.011; z=z0-k*.021; y=-.0245-.003*(k%2)
            v+=[at(x-.011,z,y),at(x+.011,z,y),at(x+.011,z-.024,y-.002),at(x-.011,z-.024,y-.002)]; f.append((a,a+1,a+2,a+3))
        me=bpy.data.meshes.new("紙垂"); me.from_pydata(v,[],f); F.put("紙垂",me,paper,c)
    # だいだい。きれいな球にしない
    n=14; prof=[(max(1e-6,.0265*math.sin(math.pi*i/n)*(1+.02*math.sin(i*2.1))),-.0235*math.cos(math.pi*i/n)) for i in range(n+1)]
    F.lathe("だいだい",prof,at(0,-.063,-.030),peel,(.1,-.35,1),c); F.rod("だいだいのへた",at(0,-.040,-.036),at(.003,-.032,-.037),.0035,leaf,c)
    for s,q in((-1,.044),(1,.036)):
        v=[];f=[]
        for i in range(9):
            t=i/8; w=.0125*math.sin(math.pi*min(1,t*.94+.04)); u=(s*q*t,-.036+.017*math.sin(t*2.2),-.036-.010*math.sin(t*3)); v+=[at(u[0],u[1]+w,u[2]),at(u[0],u[1],u[2]+.003),at(u[0],u[1]-w,u[2])]
        for i in range(8):
            for j in(0,1): a=i*3+j; f.append((a,a+1,a+4,a+3))
        me=bpy.data.meshes.new("だいだいの葉"); me.from_pydata(v,[],f); F.put("だいだいの葉",me,leaf,c,True)
    # 吸盤フックと、ひも
    F.lathe("吸盤",[(.017,0),(.014,.004),(.005,.008),(.004,.013)],(X-.006,-4.0405,Z+.118),clear,(0,-1,0),c); F.tube("しめ飾りのひも",[at(-.004,.082,0),(X-.010,-4.053,Z+.119),(X-.002,-4.053,Z+.119),at(.004,.082,0)],.0014,pale,c)
