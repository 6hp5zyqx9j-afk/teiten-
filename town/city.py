"""梨野の街。約 4km 四方（16km²、渋谷区と同じくらい）を、250m のますに分けて作る。
   201号室の部屋と同じ座標（m、+X 西、+Y 南、2階の床が Z=0、地面が Z=-3）。同じ所はいつも同じ形になる"""
import math,random,json,os,runpy,functools
HERE=os.path.dirname(os.path.abspath(__file__)); T=250; N=8; G=-3.0       # ますは -8〜7
HOME=(-34,34,-24,30)                                                      # 部屋のモデルにもう作ってある範囲。街はここを空ける
STATION=(-720,6.5); CENTERS=((-720,-60,420,34),(980,-1150,300,20),(-1300,1250,280,18),(1250,900,240,14))   # 中心、広さ、いちばん高い建物
RIVER=1120
def R(*k): return random.Random("梨野"+"/".join(map(str,k)))
def warp(x,y):
    """まっすぐな升目を、ゆるく曲げる。アパートの近くは曲げない"""
    d=math.hypot(x,y); f=max(0,min(1,(d-90)/700)); f=f*f*(3-2*f)
    return x+f*(70*math.sin(y/410+.6)+34*math.sin(x/230+y/310)),y+f*(62*math.sin(x/520+.2)+30*math.sin(y/260-x/350))
def turn(x,y):
    a,b=warp(x-2,y),warp(x+2,y); return math.atan2(b[1]-a[1],b[0]-a[0])
@functools.lru_cache(None)
def lines(axis):
    """道の中心線（位置、幅）。大通り、ふつうの道、細い道が混ざる"""
    r=R("道",axis); out=[]; fixed=[(-7.2,3.7),(16.8,4.0)] if axis=="y" else [(-31.5,4.0),(38,4.0)]
    lo,hi=min(p for p,_ in fixed),max(p for p,_ in fixed); out+=fixed
    for s,p in((1,hi),(-1,lo)):
        k=0
        while abs(p)<T*N+80: k+=1; p+=s*(r.uniform(27,41) if axis=="y" else r.uniform(48,86)); out.append((p,r.choice((14,16,18)) if k%8==5 else r.choice((6,6.5,8)) if k%3==0 else r.choice((4,4,4.5,5))))
    return sorted(out)
def rail(y): return abs(y-6.55)<5.2
def tall(x,y):
    h=0
    for cx,cy,w,top in CENTERS: h=max(h,top*math.exp(-((x-cx)**2+(y-cy)**2)/(2*w*w)))
    return h
def zone(x,y,i,j):
    r=R("用途",i,j); h=tall(x,y); q=r.random()
    if q<.035: return "公園"
    if q<.05 and h<8: return "学校"
    if q<.06 and h<8: return "神社"
    if h>9: return "繁華街"
    if h>3.2: return "商店街"
    return "団地" if q>.965 else "住宅"
def lots(tx,ty):
    """このますの敷地: (中心x,中心y,幅,奥行,向き,用途,乱数の種,道に面した向き)"""
    X,Y=lines("x"),lines("y"); x0,x1,y0,y1=tx*T,(tx+1)*T,ty*T,(ty+1)*T
    for i in range(len(X)-1):
        for j in range(len(Y)-1):
            a,b=X[i][0]+X[i][1]/2+.6,X[i+1][0]-X[i+1][1]/2-.6; c,d=Y[j][0]+Y[j][1]/2+.6,Y[j+1][0]-Y[j+1][1]/2-.6; mx,my=(a+b)/2,(c+d)/2
            if not(x0<=mx<x1 and y0<=my<y1): continue
            z=zone(mx,my,i,j); r=R("区画",i,j)
            if z in("公園","学校","神社"): yield(mx,my,b-a,d-c,0,z,f"{i}.{j}",1); continue
            rows=[(c,(c+d)/2,-1),((c+d)/2,d,1)] if d-c>17 else [(c,d,1)]
            for u,v,face in rows:
                p=a
                while p<b-5:
                    w=r.uniform(8,13) if z=="住宅" else r.uniform(9,17) if z=="商店街" else r.uniform(13,28) if z=="繁華街" else r.uniform(30,48)
                    if b-(p+w)<7: w=b-p
                    yield(p+w/2,(u+v)/2,w,v-u,0,z,f"{i}.{j}.{face}.{p:.0f}",face); p+=w
def free(x,y,w,d):
    """部屋のモデル、線路、川と重ならないか"""
    if x+w/2>HOME[0] and x-w/2<HOME[1] and y+d/2>HOME[2] and y-d/2<HOME[3]: return False
    if y+d/2>6.55-5.4 and y-d/2<6.55+5.4: return False
    return abs(y-RIVER)>d/2+13
def level(tx,ty):
    L=json.load(open(os.path.join(HERE,"tiles.json"))); return int(L.get(f"{tx}_{ty}",3))
def special(tx,ty):
    """手で作った場所。town/special/<tx>_<ty>.py の build(kit,put,ground) と、空けておく範囲 CLEAR=[(x0,x1,y0,y1),…]"""
    f=os.path.join(HERE,"special",f"{tx}_{ty}.py"); return runpy.run_path(f,run_name="town") if os.path.exists(f) else None
