"""路地の置き物。家と家の間の細い道（幅3.2mまで）の、塀や壁のきわに、暮らしの物が少しずつはみ出している
   植木鉢の列、発泡スチロールの畑、ネギのプランター、ほうきとちりとり、じょうろ、灯油の缶、猫よけの水のびん、ビールの箱、自転車、縁台、洗い場
   どの家が何を出すかは、敷地の番号で決まる（同じ家は、いつも同じ）。玄関のある側では、敷地のはしだけに置く
   形は、背を +y（壁の側）に向けて作り、share で使い回す"""
import math,random
import share,michi,city
from michi import bar,drum,bush
MAX=3.2
def happa(P,k,x,y,z,s,r):
    """鉢に植わっている物"""
    import kusa
    if k=="ネギ": [kusa.blade(P,"草_若" if r.random()<.3 else "葉_明",x+r.gauss(0,.03),y+r.gauss(0,.03),z,r.uniform(0,6.283),r.uniform(.22,.36)*s,.005,r.uniform(.02,.25),r.uniform(.05,.5),3) for _ in range(16)]
    elif k=="アロエ": [kusa.blade(P,"厚い葉" if i%3 else "葉_明",x,y,z,i*2.4+r.uniform(-.2,.2),r.uniform(.16,.30)*s,.016,.25+.05*(12-i),r.uniform(-.35,.2),4) for i in range(13)]
    elif k=="花":
        bush(P,x,y,z,.12*s,r,26,"葉"); m=r.choice(("看板_赤","布_桃","看板_黄","看板_白")); 
        for _ in range(11): a,q=r.uniform(0,6.283),r.uniform(0,.11)*s; u,v,w=x+q*math.cos(a),y+q*math.sin(a),z+r.uniform(.13,.21)*s; [P.poly(m,[(u,v,w),(u+.022*math.cos(g),v+.022*math.sin(g),w+.006),(u+.03*math.cos(g+.6),v+.03*math.sin(g+.6),w),(u+.022*math.cos(g+1.2),v+.022*math.sin(g+1.2),w+.006)]) for g in[1.257*i for i in range(5)]]
    elif k=="木": bar(P,"幹",(x,y,z),(x+.02,y,z+.30*s),.011,6); bush(P,x+.02,y,z+.24*s,.24*s,r,44,r.choice(("葉","葉_暗","葉_明")))
    elif k=="シソ": bush(P,x,y,z,.17*s,r,30,"葉_明")
    else: [kusa.blade(P,"草_枯",x+r.gauss(0,.03),y+r.gauss(0,.03),z,r.uniform(0,6.283),r.uniform(.08,.2),.004,r.uniform(.2,1.1),.6,3) for _ in range(14)]      # 枯れたまま
NAE=("花","木","アロエ","シソ","花","ネギ","枯れ")
def hachi(P,x,y,r,k,z=0):
    """1つの鉢と、受け皿"""
    m=r.choice(("素焼き","素焼き","素焼き","壁_茶","看板_白","鼻_茶")); a=r.uniform(.085,.15); h=a*r.uniform(1.5,1.95); drum(P,m,x,y,a*.7,a,z+.012,z+h,14,False); drum(P,m,x,y,a*1.09,a*1.09,z+h-.028,z+h,14,False); P.poly("畑土",[(x+a*.97*math.cos(math.tau*i/14),y+a*.97*math.sin(math.tau*i/14),z+h-.018) for i in range(14)]); r.random()<.5 and drum(P,"壁_茶",x,y,a*.95,a*1.0,z,z+.022,14); happa(P,k,x,y,z+h-.02,a/.12,r); return a
def retsu(n):
    """鉢が n こ。大きさも中身もばらばら"""
    def f(P):
        r=random.Random(f"鉢{n}"); x=-.62
        while x<.6: a=hachi(P,x,r.uniform(-.03,.05),r,r.choice(NAE)); x+=2*a+r.uniform(.02,.11)
    return f
def tana(n):
    """板を渡した2段の棚に、小さい鉢"""
    def f(P):
        r=random.Random(f"棚{n}"); [P.box("塀_ブロック",u,u+.19,-.02,.13,0,.38) for u in(-.5,.31)]; P.box("木",-.62,.62,-.05,.15,.38,.41,bottom=True); [hachi(P,-.48+.24*i,.05,r,r.choice(NAE),.41) for i in range(5)]; [hachi(P,-.45+.3*i,-.2,r,r.choice(NAE)) for i in range(4) if r.random()<.8]
    return f
def happou(n):
    """魚屋でもらった発泡スチロールの箱の畑"""
    def f(P):
        r=random.Random(f"箱{n}")
        for i in range(r.choice((1,2,2))):
            x=-.3+.62*i; k=r.choice(("ネギ","シソ","ネギ","枯れ")); P.box("看板_白",x-.28,x+.28,-.17,.17,0,.22); P.poly("畑土",[(x-.255,-.145,.2225),(x+.255,-.145,.2225),(x+.255,.145,.2225),(x-.255,.145,.2225)]); [P.box("看板_白",*q,.22,.25) for q in((x-.28,x+.28,-.17,-.145),(x-.28,x+.28,.145,.17),(x-.28,x-.255,-.145,.145),(x+.255,x+.28,-.145,.145))]; [happa(P,k,x-.17+.17*j,r.uniform(-.05,.05),.222,.9,r) for j in range(3)]; [bar(P,"木",(x+u,.1,.2),(x+u,.12,.95),.006,4) for u in(-.18,.18)] if k=="シソ" else 0
    return f
def planter(n):
    def f(P):
        r=random.Random(f"プ{n}"); m=("素焼き","看板_白","壁_茶")[n%3]; q0=[(-.29,-.08),(.29,-.08),(.29,.08),(-.29,.08)]; q1=[(-.33,-.11),(.33,-.11),(.33,.11),(-.33,.11)]
        for i in range(4): a,b=q0[i],q0[(i+1)%4]; c,d=q1[(i+1)%4],q1[i]; P.poly(m,[(*a,.02),(*b,.02),(*c,.19),(*d,.19)])
        P.poly("畑土",[(-.31,-.095,.17),(.31,-.095,.17),(.31,.095,.17),(-.31,.095,.17)]); k=r.choice(("花","ネギ","花","シソ")); [happa(P,k,-.22+.146*j,0,.17,.9,r) for j in range(4)]
    return f
def neko(P):
    """猫よけに並べた、水の入ったペットボトル"""
    r=random.Random(5)
    for i in range(6): x=-.55+.22*i+r.uniform(-.03,.03); y=r.uniform(-.02,.03); drum(P,"硝子",x,y,.044,.044,0,.21,12,False); drum(P,"硝子",x,y,.044,.014,.21,.285,12,False); drum(P,"硝子",x,y,.036,.036,.004,.17 if i%4 else .1,10); drum(P,("看板_白","看板_青","看板_白")[i%3],x,y,.016,.016,.285,.305,8)
def houki(P):
    """壁に立てかけた竹ぼうきと、ちりとり"""
    bar(P,"木",(-.12,-.05,.32),(-.05,.14,1.35),.012,6); r=random.Random(3); [bar(P,"草_枯",(-.12,-.05,.36),(-.13+r.gauss(0,.045),-.09+r.gauss(0,.035),r.uniform(0,.06)),.0025,3) for _ in range(60)]; bar(P,"鉄",(-.128,-.066,.30),(-.118,-.046,.36),.022,7)
    P.poly("鉄板_緑",[(.05,-.12,.01),(.33,-.12,.01),(.33,.1,.06),(.05,.1,.06)]); P.poly("鉄板_緑",[(.05,.1,.06),(.33,.1,.06),(.33,.12,.17),(.05,.12,.17)]); P.poly("鉄板_緑",[(.33,.12,.17),(.33,.1,.06),(.05,.1,.06),(.05,.12,.17)]); bar(P,"木",(.19,.11,.15),(.19,.14,.72),.01,6)
def jouro(P):
    """じょうろ、バケツ、巻いたホース"""
    drum(P,"箱_青",-.25,0,.10,.10,0,.2,14,False); drum(P,"箱_青",-.25,0,.10,.10,.0,.17,14); bar(P,"箱_青",(-.16,0,.05),(.02,0,.24),.014,7); drum(P,"箱_青",.03,0,.02,.035,.235,.265,10); [bar(P,"箱_青",(-.25+.1*math.cos(a),0,.2+.09*math.sin(a)),(-.25+.1*math.cos(a+.45),0,.2+.09*math.sin(a+.45)),.009,5) for a in[.45*i for i in range(7)]]
    for k in range(5): R=.17-.012*(k%2); z=.018+.024*k; [bar(P,"鉄板_緑",(.38+R*math.cos(math.tau*i/20),R*math.sin(math.tau*i/20),z),(.38+R*math.cos(math.tau*(i+1)/20),R*math.sin(math.tau*(i+1)/20),z),.0105,5) for i in range(20)]
def touyu(P,K=("箱_赤","箱_青")):
    """灯油のポリタンク"""
    for i,m in enumerate(K):
        x=-.165*(len(K)-1)+.33*i; y=.02*(i%2); P.box(m,x-.15,x+.15,y-.085,y+.085,0,.31); P.box(m,x-.15,x-.07,y-.07,y+.07,.31,.345); [P.box(m,x+a,x+a+.022,y-.02,y+.02,.31,.36) for a in(-.02,.115)]; P.box(m,x-.02,x+.137,y-.02,y+.02,.36,.385,bottom=True); drum(P,"看板_白" if m!="箱_青" else "箱_赤",x-.11,y,.026,.026,.345,.375,10)
def endai(P):
    """夕すずみの縁台と、灰皿の缶"""
    [P.box("木",-.6,.6,-.17+.085*i,-.10+.085*i,.36,.385,bottom=True) for i in range(4)]; [P.box("木",x-.025,x+.025,y-.02,y+.02,0,.36) for x in(-.5,.5) for y in(-.12,.12)]; [P.box("木",x-.02,x+.02,-.12,.12,.12,.16,bottom=True) for x in(-.5,.5)]; drum(P,"看板_赤",.42,.02,.045,.045,.385,.46,12)
def arai(P):
    """外の洗い場。コンクリートの受けと、立った蛇口"""
    [P.box("側溝",*q,0,.16) for q in((-.3,.3,-.25,-.2),(-.3,.3,.15,.2),(-.3,-.25,-.2,.15),(.25,.3,-.2,.15))]; P.box("側溝",-.25,.25,-.2,.15,0,.04); P.box("側溝",-.055,.055,.2,.3,0,.82); bar(P,"車_銀",(0,.2,.7),(0,.07,.7),.013,8); bar(P,"車_銀",(0,.075,.705),(0,.06,.64),.012,8); bar(P,"車_銀",(-.035,.13,.745),(.035,.13,.745),.007,6); bar(P,"車_銀",(0,.13,.70),(0,.13,.745),.006,6); drum(P,"箱_青",.02,-.02,.115,.15,.04,.22,16,False); drum(P,"箱_青",.02,-.02,.115,.115,.04,.06,14)
def biiru(n):
    def f(P):
        import ura; r=random.Random(f"ビ{n}"); [ura.crates(P,-.62+.48*i,-.16,r,4) for i in range(r.choice((1,2,2)))]; [P.box("車_銀",.42+.26*(i%2)-.115,.42+.26*(i%2)+.115,-.10,.13,.35*(i//2),.35*(i//2)+.345) for i in range(r.choice((1,2,3)))]
    return f
def poli(P):
    import ura; r=random.Random(9); [ura.bucket(P,-.35+.58*i,.0,r) for i in range(2)]; [P.box("段ボール",.52+.01*(k%2),1.02+.012*(k%2),-.2+.008*(k%3),.16,.004+.02*k,.02+.02*k) for k in range(6)]; bar(P,"看板_白",(.52,-.02,.126),(1.03,-.02,.126),.004,4); bar(P,"看板_白",(.77,-.205,.126),(.77,.165,.126),.004,4)      # ひもでしばった段ボール
def kawara(P):
    """屋根を直した残りの瓦と、あまったブロック"""
    [P.box("塀_ブロック",.12+.2*(i%2),.12+.2*(i%2)+.19,-.13,.26,.1*(i//2),.1*(i//2)+.097) for i in range(5)]
    for i in range(9): z=.02+.024*i; P.poly("屋根_灰",[(-.42,-.15,z),(-.12,-.15,z+.012),(-.12,.14,z+.012),(-.42,.14,z)]); P.box("屋根_灰",-.42,-.12,-.155,.145,z-.016,z-.002,bottom=True)
# 物: 名前, 作り方, 長さの半分, 壁からの奥行き。家で出す物と、店で出す物、集合住宅で出す物
MONO={**{f"路地の鉢{i}":(retsu(i),.72,.17) for i in range(6)},**{f"路地の棚{i}":(tana(i),.66,.3) for i in range(3)},**{f"路地の箱{i}":(happou(i),.62,.18) for i in range(4)},**{f"路地のプランター{i}":(planter(i),.36,.12) for i in range(6)},"路地の猫よけ":(neko,.62,.06),"路地のほうき":(houki,.36,.15),"路地のじょうろ":(jouro,.58,.18),"路地の灯油0":(touyu,.35,.1),"路地の灯油1":(lambda P:touyu(P,("箱_赤",)),.18,.1),"路地の灯油2":(lambda P:touyu(P,("箱_青",)),.18,.1),"路地の縁台":(endai,.62,.18),"路地の洗い場":(arai,.34,.3),**{f"路地のビール{i}":(biiru(i),.72,.2) for i in range(4)},"路地のポリバケツ":(poli,.9,.27),"路地の瓦":(kawara,.55,.2)}
IE=("鉢","鉢","鉢","棚","箱","プランター","プランター","猫よけ","ほうき","じょうろ","灯油","縁台","洗い場","自転車","瓦"); MISE=("ビール","ビール","ポリバケツ","鉢","自転車","ほうき","ビール","プランター"); SHUGO=("自転車","自転車","プランター","猫よけ","鉢","灯油")
def tonari(way):
    """道の右左の、壁ぎわの線。[(道のりの初め, 終わり, 横, 敷地, 表か)]"""
    from shapely.geometry import Point,Polygon
    from shapely.prepared import prep
    w=way.w/2; O=[]; S={}
    for q in(0,way.L/2,way.L):
        x,y=way.at(q)[:2]
        for i in(-1,0,1):
            for j in(-1,0,1):
                for l in city.lots(int(x//250)+i,int(y//250)+j):
                    if l.get("r") and l["s"] not in S and math.hypot(l["r"][0]-x,l["r"][1]-y)<way.L/2+40: S[l["s"]]=l
    G=[(l,Polygon([p[:2] for p in l["p"]])) for l in S.values() if len(l["p"])>2]; G=[(l,prep(g),g.bounds) for l,g in G if g.is_valid]
    for s in(-1,1):
        cur=None; n=int(way.L/.5)
        for i in range(n+1):
            q=way.L*i/max(1,n); hit=None
            for o in(.02,.15,.3,.45,.6,.8,1.):
                x,y=way.at(q,s*(w+o)); hit=next((l for l,g,b in G if b[0]<=x<=b[2] and b[1]<=y<=b[3] and g.contains(Point(x,y))),None)
                if hit: break
            k=(hit["s"],o) if hit else None
            if cur and (not k or cur[3]["s"]!=k[0]): O.append((cur[0],cur[1],s*(w+cur[2]),cur[3],cur[3].get("e")==way.no)); cur=None
            if k: cur=[q,q,o,hit] if not cur else [cur[0],q,min(cur[2],o),hit]
        if cur: O.append((cur[0],cur[1],s*(w+cur[2]),cur[3],cur[3].get("e")==way.no))
    return O
USE={"家":IE,"店":MISE,"ビル":MISE,"アパート":SHUGO,"横丁":MISE,"商店":MISE}
def okimono(M,way,a,b):
    if way.w>MAX or way.walk>0 or way.L<8: return
    for q0,q1,o,l,omote_ in tonari(way):
        if l["use"] not in USE or l.get("st") in("空き家","新築"): continue
        r=random.Random(f"路地{l['s']}|{way.id}"); s=1 if o>0 else -1; y=l.get("y") or 1980
        if r.random()>(.86 if y<1990 else .5): continue
        K=[(q0+.3,q1-.3)] if not omote_ else [(q0+.25,q0+min(1.9,(q1-q0)*.22)),(q1-min(1.9,(q1-q0)*.22),q1-.25)]      # 表は、門と車の口のじゃまにならない、はしだけ
        for u,v in K:
            q=u+r.uniform(0,.6)
            while q<v-.5:
                k=r.choice(USE[l["use"]])
                if k=="自転車":
                    if q+1.7<min(v,b) and q>a: P=michi.Way(M,way,q+.85,o-s*.24); michi.bike(P,0,0,0,r); 
                    q+=1.9
                else:
                    n=r.choice([m for m in MONO if m.startswith("路地の"+k)]); f,h,t=MONO[n]
                    if q+2*h>v: q+=.5; continue
                    if a<q+h<b: lean(share.put(michi.Way(M,way,q+h,o-s*(t+.03)),n,f,0,0,.012,0 if s>0 else math.pi,1),way,q+h,s)
                    q+=2*h+.08
                if r.random()<(.45 if omote_ or y>=1990 else .36): q+=r.uniform(.8,4.5)
def lean(o,way,q,s):
    """坂の道では、道の傾きに合わせる"""
    if o: d=.3; a,b=max(0,q-d),min(way.L,q+d); o.rotation_euler=(0,-math.atan2(way.h(b)-way.h(a),b-a)*s,o.rotation_euler[2])
def kabegiwa(P,a,b,y,r):
    """玄関わきの壁ぎわ。家ごとに、暮らしの物を1〜3つ"""
    q=random.Random(r.random()); K=["鉢","鉢","棚","箱","プランター","プランター","じょうろ","ほうき","灯油","縁台"]; q.shuffle(K); x=a; E=getattr(P,"era",1985)
    for k in K[:q.choice((1,2,2,3))]:
        if E>1995 and k in("箱","縁台","灯油","棚"): k="プランター"
        n=q.choice([m for m in MONO if m.startswith("路地の"+k)]); f,h,t=MONO[n]
        if x+2*h>b: continue
        share.put(P,n,f,x+h,y+t+.04,0,math.pi); x+=2*h+q.uniform(.05,.4)
