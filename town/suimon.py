"""谷川が梨野川の土手をくぐる所の水門。大水の時に、梨野川の水が谷へ逆に流れこまないように閉める（昭和13年に川をまっすぐにした時に作り、昭和46年に作り直した）。
   陸の側から、土手の下を通る2つの四角い穴、川の側に門の柱と鉄の扉、土手の道と同じ高さの台、扉を上げ下げする機械、水位のめもり、川へ出るコンクリートの水路。
   座標は梨野川の On と同じ: x は川の流れに沿って、横は川の中心からの距離 o（谷川の側を +）。高さは低地の地面から"""
import math,functools
import kit,city,michi,omote
from michi import bar,drum
OA,OB=62.2,47.6; HW=6.4; RIKU=5.6; ANA=4.3                                  # 陸の側の壁、川の側の壁の場所、水路の幅の半分、穴の端
@functools.lru_cache(None)
def basho():
    """(川の道のり, どちら側, 陸の壁での谷川の横のずれ, 川の壁でのずれ, 谷川を作る終わりの道のり)"""
    V,B=city.river(),city.brook(); e=V.near(*B.at(B.L))
    if e[2]>60: return None
    s=1 if e[1]>0 else -1; q=B.L; N=[]
    while q>B.L-60: N.append((q,V.near(*B.at(q)))); q-=.5
    f=lambda o:min(N,key=lambda t:abs(abs(t[1][1])-o)); a,b=f(OA),f(OB); q0=(a[1][0]+b[1][0])/2; return q0,s,a[1][0]-q0,b[1][0]-q0,f(OA+.4)[0]
def owari():
    """谷川を、ここまで作る（道のり）"""
    b=basho(); return b[4] if b else 1e9
def wareme(s):
    """河原と土手の、水路のために空ける所（川の道のり）: (河原の始め, 終わり, 土手の陸の側の始め, 終わり)"""
    b=basho(); return (b[0]-HW,b[0]+HW,b[0]+b[2]-RIKU-.2,b[0]+b[2]+RIKU+.2) if b and b[1]==s else None
def sec(S,T1,TOP,g,u,v):
    """水路の所だけ、壁と壁のあいだにした土手の断面。河原は水路なので無し"""
    if not g: return S
    z=lambda o,a,z0,b,z1:z0+(z1-z0)*(o-a)/(b-a); S=list(S); m,a,z0,b,z1=S[2]; n,c,y0,d,_=S[4]
    if g[2]-.01<=u and v<=g[3]+.01: S[4]=(n,c,y0,OA,z(OA,c,y0,d,0.))
    if g[0]-.01<=u and v<=g[1]+.01: S[2]=(m,OB,z(OB,a,z0,b,z1),b,z1); S=S[2:]
    return S
def tateru(M,L):
    import oogawa; b=basho()
    if not b: return
    q0,s,ca,cb,_=b; P=oogawa.On(M,q0); LOW,FLOOD,TOP,W0=oogawa.LOW,oogawa.FLOOD,oogawa.TOP,oogawa.W0; c=lambda o:ca+(cb-ca)*(OA-o)/(OA-OB); m="側溝"
    box=lambda m,x0,x1,o0,o1,z0,z1,top=None:P.box(m,x0,x1,*sorted((s*o0,s*o1)),z0,z1,top,bottom=True)
    def men(m,A): P.poly(m,A); P.poly(m,A[::-1])
    f=lambda x,o,z:(x,s*o,z)
    # 陸の側の壁と、両わきの袖
    x=ca; box("護岸",-8,8,OA-.5,OA+.1,-.35,2.35); [box("護岸",*sorted((x+g*ANA,g*8)),OA-.5,OA+.1,-4.2,-.35) for g in(-1,1)]; box("護岸",x-.35,x+.35,OA-.5,OA+.5,-4.2,-.35); box(m,-8.1,8.1,OA-.6,OA+.2,2.35,2.5)
    for g in(-1,1):
        e=x+g*RIKU; men("護岸",[f(e,OA,-4.2),f(e,oogawa.T2+.3,-4.2),f(e,oogawa.T2+.3,.15),f(e,OA,2.1)]); men("護岸",[f(e+g*.4,OA,-1),f(e+g*.4,oogawa.T2+.3,-1),f(e+g*.4,oogawa.T2+.3,.15),f(e+g*.4,OA,2.1)]); men(m,[f(e,OA,2.1),f(e+g*.4,OA,2.1),f(e+g*.4,oogawa.T2+.3,.15),f(e,oogawa.T2+.3,.15)]); men("護岸",[f(e,oogawa.T2+.3,-1),f(e+g*.4,oogawa.T2+.3,-1),f(e+g*.4,oogawa.T2+.3,.15),f(e,oogawa.T2+.3,.15)])
    # 穴の中
    for g in(-1,1):
        men("煤",[f(ca+g*ANA,OA,-4.2),f(cb+g*ANA,OB-1.6,-4.2),f(cb+g*ANA,OB-1.6,-.35),f(ca+g*ANA,OA,-.35)]); [men("煤",[f(ca+g*.35,OA,-4.2),f(cb+g*.35,OB,-4.2),f(cb+g*.35,OB,-.35),f(ca+g*.35,OA,-.35)])]
    men("煤",[f(ca-ANA,OA,-.36),f(cb-ANA,OB,-.36),f(cb+ANA,OB,-.36),f(ca+ANA,OA,-.36)])
    W=[f(ca-ANA,OA+3,-3.02),f(ca+ANA,OA+3,-3.02),f(cb+ANA,OB-3,-3.12),f(cb-ANA,OB-3,-3.12)]; P.poly("川",W if s<0 else W[::-1])
    # 川の側の壁と門の柱
    x=cb; box("護岸",-8,8,OB-.1,OB+.5,-.35,1.25); [box("護岸",*sorted((x+g*ANA,g*8)),OB-.1,OB+.5,-4.6,-.35) for g in(-1,1)]; box(m,-8.1,8.1,OB-.2,OB+.6,1.25,1.4); o0,o1=OB-1.9,OB-.1
    for a,b_ in((x-ANA-.9,x-ANA),(x-.35,x+.35),(x+ANA,x+ANA+.9)): box("護岸",a,b_,o0,o1,-5,TOP-.35); [box("鉄_灰",*sorted((e,e+g*.05)),OB-1.25,OB-.85,-4.2,TOP-.4) for e,g in((a,-1),(b_,1))]
    for g in(-1,1):                                                          # 土手の切り口の袖
        e=g*HW; A=[f(e,OB,-4.6),f(e,oogawa.H1-.3,-4.6),f(e,oogawa.H1-.3,FLOOD+.35),f(e,OB,1.25)]; men("護岸",A); B=[f(e+g*.4,o,z) for _,o,z in[(0,OB,-1.4),(0,oogawa.H1-.3,-1.4),(0,oogawa.H1-.3,FLOOD+.35),(0,OB,1.25)]]; men("護岸",B); men(m,[A[3],B[3],B[2],A[2]]); men("護岸",[A[1],B[1],B[2],A[2]])
    zg=-.9                                                                   # 扉。いつもは上げてある
    for g in(-1,1):
        a,b_=sorted((x+g*.37,x+g*(ANA-.02))); box("屋根_青",a,b_,OB-1.08,OB-1.02,zg,zg+3.35); [box("屋根_青",a,b_,OB-1.24,OB-1.08,zg+.1+.62*i,zg+.2+.62*i) for i in range(6)]; [box("屋根_青",u-.05,u+.05,OB-1.2,OB-1.08,zg,zg+3.35) for u in(a+.06,(a+b_)/2,b_-.06)]; box("車_樹脂",a,b_,OB-1.14,OB-1.0,zg-.06,zg)
        y=(a+b_)/2; [drum(P,"鉄",u,s*(OB-1.12),.045,.045,zg+3.3,TOP+.9,8) for u in(y-.95,y+.95)]
        box("変圧器",y-1.35,y+1.35,OB-1.42,OB-.82,TOP+.02,TOP+.5); [box("変圧器",u-.28,u+.28,OB-1.4,OB-.84,TOP+.5,TOP+1.0) for u in(y-.95,y+.95)]; box("変圧器",y-.35,y+.35,OB-1.38,OB-.86,TOP+.5,TOP+1.15); bar(P,"鉄_灰",(y-.95,s*(OB-1.12),TOP+.75),(y+.95,s*(OB-1.12),TOP+.75),.04,8)
        if L>=3: n=16; C=[(y+.32*math.cos(math.tau*i/n),s*(OB-1.62),TOP+.82+.32*math.sin(math.tau*i/n)) for i in range(n)]; [bar(P,"看板_赤",u,v,.018,5) for u,v in zip(C,C[1:]+C[:1])]; [bar(P,"看板_赤",(y,s*(OB-1.62),TOP+.82),C[i],.013,4) for i in(0,4,8,12)]; bar(P,"鉄",(y,s*(OB-1.62),TOP+.82),(y,s*(OB-1.38),TOP+.82),.025,6)
    # 台と渡り。土手の道と同じ高さ
    box("側溝",x-ANA-1.2,x+ANA+1.2,OB-2.3,OB+.3,TOP-.35,TOP,"歩道"); box("側溝",x-1.6,x+1.6,OB+.3,oogawa.T0+.15,TOP-.3,TOP,"歩道")
    if L>=2:
        X0,X1,Y0,Y1=x-ANA-1.12,x+ANA+1.12,OB-2.22,OB+.22; R=[[(X0,Y1),(X0,Y0),(X1,Y0),(X1,Y1),(x+1.52,Y1),(x+1.52,oogawa.T0+.1)],[(X0,Y1),(x-1.52,Y1),(x-1.52,oogawa.T0+.1)]]
        for l in R:
            for p,q in zip(l,l[1:]):
                k=max(1,round(math.dist(p,q)/1.6)); [bar(P,"柵",(p[0],s*p[1],TOP+h),(q[0],s*q[1],TOP+h),.024,5) for h in(.55,1.08)]
                for i in range(k+1): u,v=p[0]+(q[0]-p[0])*i/k,p[1]+(q[1]-p[1])*i/k; drum(P,"柵",u,s*v,.026,.026,TOP,TOP+1.08,6)
        a=X0+.25; box("壁_クリーム",a,a+1.5,OB-1.9,OB-.3,TOP,TOP+2.35,"屋上"); box("側溝",a-.12,a+1.62,OB-2.02,OB-.18,TOP+2.35,TOP+2.47); T=Men(P,s,s*(OB-.29)); T.ita("鉄",a+.35,a+1.15,TOP+.02,TOP+1.95)
    # 川へ出る水路。コンクリートの斜めの岸
    o2=oogawa.H1-.3
    for g in(-1,1):
        A=[f(g*4.4,W0-1.2,LOW-.5),f(g*4.4,OB-1.9,LOW-.5),f(g*HW,OB-1.9,FLOOD+.2),f(g*HW,W0+3.5,FLOOD-.08),f(g*HW,W0-1.0,LOW-.4)]; men("護岸",A); men(m,[f(g*HW,W0+3.5,FLOOD-.06),f(g*HW,o2,FLOOD+.22),f(g*(HW+.45),o2,FLOOD+.24),f(g*(HW+.45),W0+3.5,FLOOD-.04)])
    W=[f(-5.0,W0-.3,LOW+.01),f(5.0,W0-.3,LOW+.01),f(5.0,OB-3,LOW+.01),f(-5.0,OB-3,LOW+.01)]; P.poly("川",W if s<0 else W[::-1]); box("護岸",-5.2,5.2,OB-3.2,OB-2.9,LOW-.6,-3.16)
    if L<3: return
    # 水位のめもり、名前の板、土手へ上がる階段
    T=Men(P,-s,s*(OB-1.91)); k=x+ANA+.45; T.ita("看板_白",k-.16,k+.16,-4.2,2.6)
    for i in range(34):
        z=-4.2+.2*i; u=k if i%2 else k-.16; T.ita("看板_赤" if i%10>=5 else "鉄",u,u+.16,z,z+.1,.004)
        if i%5==0: omote.text(T,"鉄","%d"%(i//5),-s*k+.05,z+.19,.14,.008)
    T=Men(P,-s,s*(OB-2.31)); n="ナシノスイモン"; h=.25; T.ita("看板_青",x-1.6,x+1.6,TOP-.34,TOP-.01); omote.text(T,"看板_白",n,-s*x+omote.width(n,h)/2,TOP-.05,h,.004)
    for g in(-1,1):
        e=ca+g*7.4; n=26; [box("側溝",e-.9,e+.9,oogawa.T2+(oogawa.T1-oogawa.T2)*i/n,oogawa.T2+(oogawa.T1-oogawa.T2)*(i+1)/n,TOP*(i+1)/n-.45,TOP*(i+1)/n+.04) for i in range(n)]; z=lambda o:TOP*(oogawa.T2-o)/(oogawa.T2-oogawa.T1); w=e+g*.95
        bar(P,"柵",(w,s*oogawa.T2,.9),(w,s*oogawa.T1,TOP+.95),.024,5); [drum(P,"柵",w,s*o,.026,.026,z(o)-.2,z(o)+.92,6) for o in(65.8,63,60,57.2)]
class Men:
    """縦の面に貼る。n は面の向き（+1 で y の + の側を向く）、Y は面の場所。中の座標は x が見る人の左へ、y が手前へ"""
    def __init__(t,P,n,Y): t.P,t.n,t.Y=P,n,Y
    def poly(t,m,A): t.P.poly(m,[(t.n*x,t.Y+t.n*y,z) for x,y,z in A])
    def ita(t,m,x0,x1,z0,z1,y=0.): x0,x1=sorted((t.n*x0,t.n*x1)); t.poly(m,[(x1,y,z0),(x0,y,z0),(x0,y,z1),(x1,y,z1)])
