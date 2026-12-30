"""コインランドリー。銭湯のはす向かいの小さい土地に、昭和58年に建った。風呂のない家やアパートの人が、湯に入る間に洗濯を回す。
   夜どおし明かりがついている、暗い道でただ1軒の明るい店"""
import math,random
import kit,omote,michi,ura,hashira
from michi import bar,drum
omote.K.update({k:v for k,v in {"ジ":omote.K["シ"]+omote.T,"セ":(((.04,.58),(.92,.72),(.70,.42)),((.34,.94),(.34,.18),(.44,.07),(.90,.08)))}.items() if k not in omote.K})
H,C=2.95,2.55                                                                # 建物の高さ、天井の高さ
def wa(P,m,x,y,z,r,o,n=20,r0=0.):
    """横の壁を向いた丸（r0 があれば輪）。o は向く側（+x なら 1）"""
    T=[(math.cos(math.tau*i/n),math.sin(math.tau*i/n)) for i in range(n)]
    if not r0: P.poly(m,[(x,y+r*a,z+r*b) for a,b in T][::o]); return
    for (a,b),(c,d) in zip(T,T[1:]+T[:1]): P.poly(m,[(x,y+r0*a,z+r0*b),(x,y+r*a,z+r*b),(x,y+r*c,z+r*d),(x,y+r0*c,z+r0*d)][::o])
def tama(P,x,y,z,r,o,t,m,futa="サッシ"):
    """丸い扉。t だけ出っぱる輪の中に、暗い硝子"""
    n=20; T=[(math.cos(math.tau*i/n),math.sin(math.tau*i/n)) for i in range(n)]
    [P.poly(futa,[(x,y+r*a,z+r*b),(x,y+r*c,z+r*d),(x+o*t,y+r*c,z+r*d),(x+o*t,y+r*a,z+r*b)][::o]) for (a,b),(c,d) in zip(T,T[1:]+T[:1])]
    wa(P,futa,x+o*t,y,z,r,o,n,r*.74); wa(P,m,x+o*t*.6,y,z,r*.76,o,n)
def sentaku(P,x,y,o,k,L):
    """洗濯機。上から入れる古い形が3台、丸い扉の大きいのが2台。x は壁、o は部屋の向き"""
    r=random.Random(f"洗濯{k}")
    if k<3:                                                                 # 上のふたを開ける形。お金の箱が奥に立つ
        P.box("看板_白",*sorted((x,x+o*.58)),y-.29,y+.29,.14,1.0); P.box("看板_青",*sorted((x+o*.02,x+o*.16)),y-.27,y+.27,1.0,1.24,"看板_白"); P.box("車_銀",*sorted((x+o*.16,x+o*.2)),y+.06,y+.24,1.03,1.2)
        if r.random()<.6: P.box("看板_白",*sorted((x+o*.2,x+o*.55)),y-.24,y+.24,1.0,1.03)
        else: P.box("看板_白",*sorted((x+o*.18,x+o*.21)),y-.24,y+.24,1.0,1.36,bottom=True); P.poly("鉄",[(x+o*.24,y-.18,1.004),(x+o*.52,y-.18,1.004),(x+o*.52,y+.18,1.004),(x+o*.24,y+.18,1.004)][::o])
        return
    P.box("車_銀",*sorted((x,x+o*.74)),y-.36,y+.36,.14,1.55); P.box("看板_青",*sorted((x+o*.7,x+o*.755)),y-.34,y+.34,1.27,1.5,bottom=True); tama(P,x+o*.74,y,.78,.27,o,.07,"窓"); P.box("看板_白",*sorted((x+o*.755,x+o*.77)),y+.1,y+.28,1.31,1.46,bottom=True)
def kanso(P,x,y,o,k):
    """乾燥機。丸い扉が、上と下に2つ"""
    P.box("看板_白",*sorted((x,x+o*.82)),y-.4,y+.4,.14,2.12)
    for z in(.68,1.62): tama(P,x+o*.82,y,z,.29,o,.05,"窓"); P.box("看板_黄",*sorted((x+o*.82,x+o*.835)),y-.38,y+.38,z+.33,z+.45,bottom=True); P.box("車_銀",*sorted((x+o*.835,x+o*.86)),y+.18,y+.33,z+.345,z+.435,bottom=True)
def nuno(P,m,x,y,z,w,d,h=.034):
    """たたんだタオル1枚。折り目の側が丸い"""
    n=5; A=[(d/2-h/2+math.sin(math.pi*i/n)*h/2,h/2-math.cos(math.pi*i/n)*h/2) for i in range(n+1)]; S=[(-d/2,0)]+A+[(-d/2,h),(-d/2,h*.56),(-d/2+.01,h*.5),(-d/2,h*.44)]
    [P.poly(m,[(x-w/2,y+a,z+b),(x-w/2,y+c,z+e),(x+w/2,y+c,z+e),(x+w/2,y+a,z+b)][::-1]) for (a,b),(c,e) in zip(S,S[1:]+S[:1])]; [P.poly(m,[(x+o*w/2,y+a,z+b) for a,b in S][::o]) for o in(1,-1)]
def naka(P,x0,x1,y0,y1,L):
    c=(x0+x1)/2; Q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; P.poly("店の床",[(*q,.14) for q in Q]); P.poly("内_白",[(*q,C) for q in Q][::-1]); P.front("内_白",x0,x1,.14,C,y0); [P.side("内_白",y0,y1,.14,C,x,o) for x,o in((x0,1),(x1,-1))]
    for y in(y0+1.1,y0+2.9,y1-1.1): [P.box("看板_白",c+u-.11,c+u+.11,y-.62,y+.62,C-.06,C,bottom=True) for u in(-.85,.85)]; [P.poly("店の灯",[(c+u-.09,y-.6,C-.062),(c+u+.09,y-.6,C-.062),(c+u+.09,y+.6,C-.062),(c+u-.09,y+.6,C-.062)][::-1]) for u in(-.85,.85)]
    if L<2: return
    y=y1-.75
    for k in range(5):
        g=.31 if k<3 else .38; y-=g
        if y-g<y0+.1: break
        sentaku(P,x0,y,1,k,L); y-=g
    [kanso(P,x1,y1-1.25-.83*k,-1,k) for k in range(4) if y1-1.25-.83*k-.42>y0+.75]
    # 奥の壁: 使い方と値段の板、流し、両替と洗剤の機械
    P.box("看板_白",c-1.0,c+.35,y0,y0+.015,1.35,2.2,bottom=True); P.front("看板_青",c-.97,c+.32,1.98,2.17,y0+.017); s="ツカイカタ"; s="コインランドリー"; h=.12; omote.text(P,"看板_白",s,c-.32+omote.width(s,h)/2,2.135,h,y0+.019)
    [(P.front("看板_赤",c+.12,c+.28,1.86-.13*i,1.92-.13*i,y0+.017),P.front("鉄_灰",c+.06-random.Random(i).uniform(.45,.95),c+.06,1.865-.13*i,1.91-.13*i,y0+.017)) for i in range(4)]
    P.box("看板_白",c+.5,c+1.0,y0,y0+.42,.68,.86); P.poly("鉄_灰",[(c+.55,y0+.05,.863),(c+.95,y0+.05,.863),(c+.95,y0+.37,.863),(c+.55,y0+.37,.863)]); bar(P,"車_銀",(c+.75,y0+.02,1.05),(c+.75,y0+.2,1.05),.012,6); bar(P,"車_銀",(c+.75,y0+.2,1.05),(c+.75,y0+.2,.98),.012,6); bar(P,"変圧器",(c+.75,y0+.12,.14),(c+.75,y0+.12,.68),.03,6)
    P.box("看板_赤",c-.9,c-.45,y0,y0+.28,.75,1.27); P.front("看板_白",c-.86,c-.49,1.05,1.23,y0+.282); P.front("鉄",c-.72,c-.6,.82,.9,y0+.282)
    # まん中のたたむ台、丸いす、忘れ物のかご、くず入れ
    a,b=y0+1.35,y0+2.75; P.box("内_白",c-.36,c+.36,a,b,.84,.88,bottom=True); [P.box("鉄_灰",c+u-.02,c+u+.02,v-.02,v+.02,.14,.84) for u in(-.31,.31) for v in(a+.06,b-.06)]; [nuno(P,m,c+u,a+v,.88+.036*i,.3+.012*(i%2),.24) for i,(m,u,v) in enumerate((("布_青",-.04,.34),("布_白",-.035,.342),("布_桃",-.045,.336),("布_白",.16,.62),("布_青",.155,.625))[:3])]; nuno(P,"布_白",c+.12,a+.72,.88,.26,.2); [P.box("看板_白",c-.28+.0*i,c-.05,b-.42,b-.2,.88+.006*i,.884+.006*i) for i in range(5)]
    for u,v,m in((c-.05,b+.55,"看板_赤"),(c+.1,b+1.05,"看板_青")): drum(P,m,u,v,.16,.16,.56,.61,14); [bar(P,"車_銀",(u+.1*i,v+.1*j,.57),(u+.15*i,v+.15*j,.14),.011,5) for i in(-1,1) for j in(-1,1)]
    drum(P,"看板_青",x1-.28,y0+.3,.15,.18,.14,.5,14,False); P.box("看板_緑",x0+.08,x0+.46,y0+.08,y0+.42,.14,.42)
    drum(P,"看板_白",c+.62,y0+.0,.0,.0,0,0,4) if False else None; q=(x0+.012,y0+.45,1.95); wa(P,"看板_白",q[0],q[1],q[2],.15,1); wa(P,"鉄",q[0]+.001,q[1],q[2],.16,1,20,.145); bar(P,"鉄",(q[0]+.006,q[1],q[2]),(q[0]+.006,q[1]+.05,q[2]+.07),.005,4); bar(P,"鉄",(q[0]+.008,q[1],q[2]),(q[0]+.008,q[1]-.09,q[2]+.05),.004,4)
def make(P,l,w,d,r,L):
    r=random.Random("洗濯"); x0,x1=-min(w/2-.3,2.6),min(w/2-.3,2.6); y1=d/2-1.15; y0=max(-d/2+.35,y1-6.4); wl="壁_クリーム"; c=(x0+x1)/2; t=.12
    [P.side(wl,y0,y1,0,H,x,o) for x,o in((x0,-1),(x1,1))]; P.front(wl,x0,x1,0,H,y0,-1); P.poly("屋根_灰",[(x0,y0,H),(x1,y0,H),(x1,y1,H),(x0,y1,H)]); [P.box("車_銀",a-.05,b+.05,e-.05,f+.05,H-.02,H+.1,bottom=True) for a,b,e,f in((x0,x1,y0,y0+.08),(x0,x0+.08,y0,y1),(x1-.08,x1,y0,y1))]
    P.box("歩道",x0,x1,y0,y1,-.3,.13)
    # 看板。中から光る箱
    P.box("看板_青",x0-.02,x1+.02,y1-.02,y1+.2,2.3,H+.42,bottom=True); P.front("看板灯_青",x0+.05,x1-.05,2.37,H+.35,y1+.203); s="コインランドリー"; h=min(.46,(x1-x0-.5)/(len(s)*.98)); omote.text(P,"看板灯_白",s,c+omote.width(s,h)/2,(2.37+H+.35)/2+h/2+.08,h,y1+.207,bold=.14)
    P.front("看板_黄",x0+.05,x1-.05,2.37,2.47,y1+.206)
    if L<2: P.front("窓",x0,x1,.1,2.3,y1); return
    naka(P,x0+t,x1-t,y0+t,y1-.06,L)
    [P.box(wl,u,v,y1-.1,y1,0,2.3) for u,v in((x0,x0+t),(x1-t,x1))]; P.box("サッシ",x0+t,x1-t,y1-.1,y1-.02,2.18,2.3,bottom=True)
    e0,e1=c-.95,c+.95; [P.box("サッシ",u-.025,u+.025,y1-.09,y1-.03,.13,2.18) for u in(x0+t+.02,e0,e1,x1-t-.02)]
    for u,v in((x0+t,e0),(e1,x1-t)): P.box(wl,u,v,y1-.1,y1-.01,.0,.5); P.box("サッシ",u,v,y1-.09,y1-.03,.5,.55,bottom=True); P.front("硝子",u+.03,v-.03,.55,2.18,y1-.06)
    m=.95                                                                    # 引き戸2枚。片方をあけたまま
    for u,y in((e0+.02,y1-.045),(e0+.1,y1-.085)): P.front("硝子",u+.05,u+m-.05,.2,2.13,y); [P.box("サッシ",a,b,y-.012,y+.012,p,q,bottom=True) for a,b,p,q in((u,u+.05,.13,2.18),(u+m-.05,u+m,.13,2.18),(u,u+m,.13,.22),(u,u+m,2.1,2.18))]
    s="24ジカン"; h=.13; omote.text(P,"看板_赤",s,x1-t-.06+0,1.95,.12,y1-.055,w=.7) if x1-t-e1>.6 else omote.text(P,"看板_赤",s,e0+.02+.45+omote.width(s,h)/2,1.75,h,y1-.03)
    P.box("側溝",e0-.1,e1+.1,y1-.02,y1+.42,0,.07)
    if L<3: return
    # 店の前: 自販機、灰皿のかん、自転車、とび出した札
    michi.vending(P,x0+.62,y1+.42,random.Random(5)); drum(P,"看板_赤",x1-.35,y1+.3,.09,.09,0,.24,10,False); michi.bike(P,x1+.0-.75,y1+.62,1.45,r)
    Q=kit.Put(P.M,*P.p(x1+.02,y1-.02,0)[:2],math.atan2(P.s,P.c)-math.pi/2,P.z); z0,z1=2.3,3.75
    P.box("看板_白",x1+.03,x1+.09,y1-.02,y1+.5,H+.5,H+1.8,bottom=True); [P.side("看板灯_青",y1+.0,y1+.48,H+.52,H+1.78,x,o) for x,o in((x1+.092,1),(x1+.028,-1))]
    for o in(1,-1):
        T=kit.Put(P.M,*P.p(x1+.06+o*.034,y1+.24,0)[:2],math.atan2(P.s,P.c)-o*math.pi/2,P.z); omote.text(T,"看板灯_白","センタク",.13,H+1.71,.26,.003,down=True,bold=.15)
    # 裏と横: 湯をわかす機械、排気の筒、メーター
    [drum(P,"変圧器",x1-.7-.83*k,y0+.9,.09,.09,H,H+.55,10) for k in range(2)]; [drum(P,"変圧器",x1-.7-.83*k,y0+.9,.15,.02,H+.55,H+.68,10) for k in range(2)]
    P.box("変圧器",x0+.35,x0+.95,y0-.0-.26,y0,.5,1.35,bottom=True); [bar(P,"鉄_灰",(x0+.45+.1*i,y0-.1,.02),(x0+.45+.1*i,y0-.1,.5),.014,5) for i in range(4)]; P.box("変圧器",x0-.12,x0,y1-1.2,y1-.95,1.4,1.75,bottom=True)
