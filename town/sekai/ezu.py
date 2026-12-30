"""地方の地図を1枚にかく。上: まわり約150km。下: 梨野と、となりの街。使い方: python town/sekai/ezu.py 出力.jpg [拡大]"""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(__file__)); import takasa as T,chihou as C
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import map_coordinates,gaussian_filter
OUT=sys.argv[1]; Q=float(sys.argv[2]) if len(sys.argv)>2 else 1; W=int(1800*Q); FN="/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf"; F=lambda s:ImageFont.truetype(FN,int(s*Q))
z,sea,A=T.load(); KW=T.kawa(); UM=T.umi()
IRO=[(0,(206,222,184)),(12,(214,226,184)),(35,(230,228,190)),(80,(226,214,170)),(200,(212,195,152)),(600,(188,172,134)),(1300,(168,155,132)),(2200,(196,192,186)),(2900,(246,246,246)),(3776,(255,255,255))]
def at(a,e,n,o=1): return map_coordinates(a,[(n-C.N0)/C.D,(e-C.E0)/C.D],order=o,mode="nearest")
def machi_iro(e,n):
    """家の建てこんだ所のめやす"""
    d=0
    for _,x,y,p,_ in C.MACHI: r=.62*p**.42; d=d+1.5*np.exp(-(np.hypot(e-x,n-y)/r)**1.6)
    for k,P in C.TETSU.items():
        p=T.smooth(P,.8); q=np.full(e.shape,9.); 
        for a in p: q=np.minimum(q,np.hypot(e-a[0],n-a[1]))
        d=d+np.exp(-(q/1.6)**2)*np.exp(-np.hypot(e-13.6,n+12)/16)*1.1
    return d
class Zu:
    def __init__(s,e0,e1,n0,n1,o):
        s.e0,s.n1=e0,n1; s.k=W/(e1-e0); s.h=int((n1-n0)*s.k); s.Z=2; w,h=W,s.h; e,n=np.meshgrid(e0+(np.arange(w)+.5)/s.k,n1-(np.arange(h)+.5)/s.k); g=at(z if o==1 else np.where(sea,gaussian_filter(z,1.3),gaussian_filter(z,1.3)),e,n,o); f=1.
        q=np.load(os.path.join(os.path.dirname(__file__),"../takasa.npz"))["z"][::-1,::-1]/50.
        if s.k>30: q=gaussian_filter(q,1000/s.k/5/2.2); v=map_coordinates(q,[n*200+420,e*200+420],order=1,mode="nearest"); m=np.clip((2.05-np.maximum(abs(e),abs(n)))/.15,0,1); g=g*(1-m)+v*m; f=3.2
        gy,gx=np.gradient(g,1000/s.k); sh=np.clip((.93 if s.k<30 else .97)+(-gx*.7-gy*.7)*-1*2.0*f*(.55 if s.k<30 else .8),.45,1.16); im=np.stack([np.interp(g,[p[0] for p in IRO],[p[1][k] for p in IRO]) for k in range(3)],-1)
        d=machi_iro(e,n); r=np.random.default_rng(3); t=gaussian_filter(r.standard_normal(d.shape),max(1.2,.12*s.k)); t/=t.std(); a=np.clip((d-.55+t*.16)*3.2,0,.62)[...,None]*(g<330)[...,None]; im=im*(1-a)+np.array((206,186,176))*a; im=im*sh[...,None]; s.im=Image.fromarray(np.clip(im,0,255).astype("u1")).resize((w*2,h*2)); s.d=ImageDraw.Draw(s.im)
        P=[UM] if UM.geom_type=="Polygon" else [p for p in UM.geoms if p.geom_type=="Polygon"]
        for p in P: s.d.polygon([s.p(*c) for c in p.exterior.coords],fill=(150,190,214)); s.sen(list(p.exterior.coords),1.6,(110,150,176))
        for k,p in KW.items():
            c=p[:,:2] if k!="梨野川" or s.k<30 else p[:,:2]; b={"梨野川":2.6,"真菰川":5,"相根川":3.4,"汐見の川":2}[k]*(1 if s.k<30 else 1.8)
            for i in range(0,len(c)-1): s.sen(c[i:i+2],b*(.35+.65*i/len(c)),(96,148,190))
    def p(s,e,n): return ((e-s.e0)*s.k*2,(s.n1-n)*s.k*2)
    def sen(s,P,w,c):
        P=[s.p(*q[:2]) for q in P]; w=max(1,int(w*Q*2)); s.d.line(P,fill=c,width=w,joint="curve")
    def tetsu(s,P,w,c):
        p=T.smooth(P,.05); s.sen(p,w+2.2,(255,255,255)); s.sen(p,w,c)
    def ji(s,e,n,t,size,c=(40,36,32),an="mm",dx=0,dy=0,edge=(255,253,246),w=3.4):
        x,y=s.p(e,n); s.d.text((x+dx*Q*2,y+dy*Q*2),t,font=F(size*2),fill=c,anchor=an,stroke_width=int(w*Q*2),stroke_fill=edge)
    def ten(s,e,n,r,c,o=(255,255,255)): x,y=s.p(e,n); r*=Q*2; s.d.ellipse([x-r-3*Q,y-r-3*Q,x+r+3*Q,y+r+3*Q],fill=o); s.d.ellipse([x-r,y-r,x+r,y+r],fill=c)
    def yama(s,e,n,r=9): x,y=s.p(e,n); r*=Q*2; s.d.polygon([(x-r,y+r*.8),(x+r,y+r*.8),(x,y-r)],fill=(120,72,40),outline=(255,255,255),width=int(3*Q))
    def mono(s,km): x,y=60*Q,s.im.height-50*Q; s.d.line([(x,y),(x+km*s.k*2,y)],fill=(40,36,32),width=int(8*Q)); s.d.text((x+km*s.k*2+16*Q,y),f"{km}km",font=F(44),fill=(40,36,32),anchor="lm",stroke_width=int(6*Q),stroke_fill=(255,253,246))
    def end(s): return s.im.resize((W,s.h),Image.LANCZOS)
AKA,KURO,CHA,AO=(196,44,34),(66,62,60),(196,112,48),(38,84,130)
a=Zu(-92,52,-46,46,1)
for p in C.KAIDO.values(): a.sen(T.smooth(p,.2),2,CHA)
for k,p in C.TETSU.items(): a.tetsu(p,3.6 if k=="私鉄" else 2.6,AKA if k=="私鉄" else KURO)
for n,e,m,ex in(("富士山 3776m",*C.FUJI[:2],46),("雲切山 1940m",-60,20,40),("御霊岳 1600m",-54,-25,40)): a.yama(e,m); a.ji(e,m,n,30,(96,54,28),dy=ex*.72)
a.yama(-36.5,9.2,6); a.ji(-36.5,9.2,"梨野川の源",25,AO,dx=-20,dy=-24)
a.ji(31,2,"汐見湾",44,(40,88,124),edge=(170,204,224)); a.ji(-10,-43.4,"外の海（太平洋へ）",36,(40,88,124),edge=(170,204,224)); a.ji(45.6,-27,"東の半島",28); a.ji(-4,14.5,"梨野台地",32,(70,92,40)); a.ji(-9,-19,"多々良の丘",32,(110,80,40)); a.ji(-63,2,"西の山地",36,(96,54,28)); a.ji(14,28.4,"真菰川",30,AO); a.ji(-30,-21.8,"相根川",30,AO); a.ji(-17.5,-3.4,"梨野川",30,AO)
for n,e,m,p,_ in C.MACHI:
    if n in("梨野","鷺島"): continue
    a.ten(e,m,11 if p>100 else 6,(70,60,56)); a.ji(e,m,"都 汐見" if p>100 else n,40 if p>100 else 27,an="mm" if p>100 else "lm",dx=0 if p>100 else 13,dy=32 if p>100 else 0)
x0,y0=a.p(-2,2); x1,y1=a.p(2,-2); a.d.rectangle([x0,y0,x1,y1],outline=AKA,width=int(9*Q)); a.ji(0,2,"梨野",44,AKA,dy=-30); a.ji(-28.5,10.6,"参詣の山",25,dx=22,dy=-14); a.mono(20)
b=Zu(-13,17.6,-8.6,7.4,3)
for k,p in C.KAIDO.items(): b.sen(T.smooth(p,.1),4,CHA)
for k,p in C.TETSU.items(): b.tetsu(p,6.5 if k=="私鉄" else 5,AKA if k=="私鉄" else KURO)
for n,e,m,h in C.TONARI:
    x0,y0=b.p(e-2,m+2); x1,y1=b.p(e+2,m-2); b.d.rectangle([x0,y0,x1,y1],outline=(120,104,90),width=int(5*Q))
x0,y0=b.p(-2,2); x1,y1=b.p(2,-2); b.d.rectangle([x0,y0,x1,y1],outline=AKA,width=int(12*Q)); b.ten(-.17,.28,9,AKA)
SETSU={"湧井":"わき水と酒蔵","野火原":"まっすぐな新田、飛行場のあと","鷺島":"田の中の小高い村","渡瀬":"川の渡し場"}; D={"湧井":(0,-.75),"野火原":(0,.45),"鷺島":(.1,-.55),"渡瀬":(-.35,-.3)}
b.ji(0,-.35,"梨野",56,AKA,dy=-6)
for n,e,m,h in C.TONARI: b.ji(e+D[n][0],m+D[n][1],n,44); b.ji(e+D[n][0],m+D[n][1],SETSU[n],24,(90,76,62),dy=38)
b.ten(-8.9,1.75,9,AKA); b.ji(-8.9,2.2,"丘の遊園地",34,dy=-22); b.ji(-8.9,1.2,"昭和3年",24,(90,76,62),dy=8); b.ji(16.6,3.9,"海",48,(40,88,124),edge=(170,204,224)); b.ji(-9.6,-1.3,"梨野川",34,AO,dy=30); b.ji(9.3,-3.1,"梨野川",34,AO,dy=6); b.ji(11.7,-7.7,"都 汐見へ",36,AKA,dx=30); b.ji(9.5,5.4,"北の街道",26,CHA); b.ji(-1.7,6.6,"梨野街道",26,CHA,dx=8); b.ji(13.6,2.4,"本線",28,KURO,dx=-52); b.ji(-5.6,.9,"私鉄",30,AKA,dy=-8); b.ji(-10,-5.1,"西への本線",26,KURO,dy=34); b.mono(5)
A1,B1=a.end(),b.end(); H1,G=int(150*Q),int(96*Q); O=Image.new("RGB",(W,H1+A1.height+G+B1.height),(250,247,240)); d=ImageDraw.Draw(O); d.text((44*Q,40*Q),"梨野のある地方",font=F(62),fill=(40,36,32),stroke_width=int(1.5*Q),stroke_fill=(40,36,32)); d.text((W-40*Q,82*Q),"上が北。まわり約150km",font=F(34),fill=(96,88,80),anchor="rm"); O.paste(A1,(0,H1)); d.text((44*Q,H1+A1.height+26*Q),"梨野と、となりの4つの街",font=F(46),fill=(40,36,32),stroke_width=int(1*Q),stroke_fill=(40,36,32)); O.paste(B1,(0,H1+A1.height+G)); O.save(OUT,quality=90); print(O.size)
