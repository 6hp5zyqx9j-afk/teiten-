"""地球の骨組み。梨野が地球のどこにあるか、太陽と季節、遠くまで広げる時の座標。くわしくは ../SEKAI.md
   地球は本物のまま（大きさ、傾き、自転、暦）。外の道具はいらない。`python town/sekai/chikyu.py` で、季節ごとの日の表が出る
   E=東、N=北（m）。街の座標は x=-E, y=-N"""
import math,datetime
LAT,LON=35+41/60,139+36/60                      # 梨野の原点（街の (0,0)）。東京と同じ緯度。北緯35度41分、東経139度36分
A,F=6378137.0,1/298.257222101                   # 地球の楕円体（GRS80。日本の測量と同じ）
R=6371000.; REF=.87                             # 遠くを見る時、光が空気で少し曲がる分（地球の丸みの約13%を打ち消す）
E2=F*(2-F); EP2=E2/(1-E2); rad,deg=math.radians,math.degrees
def _m(p): return A*((1-E2/4-3*E2**2/64-5*E2**3/256)*p-(3*E2/8+3*E2**2/32+45*E2**3/1024)*math.sin(2*p)+(15*E2**2/256+45*E2**3/1024)*math.sin(4*p)-(35*E2**3/3072)*math.sin(6*p))
def en(lat,lon,lat0=LAT,lon0=LON):
    """緯度経度 → 図面の (E,N)。横メルカトル。原点での縮みは 1（梨野の寸法を変えないため）"""
    p=rad(lat); s,c,t=math.sin(p),math.cos(p),math.tan(p); n=A/math.sqrt(1-E2*s*s); T,C,a=t*t,EP2*c*c,rad(lon-lon0)*c
    return n*(a+(1-T+C)*a**3/6+(5-18*T+T*T+72*C-58*EP2)*a**5/120),_m(p)-_m(rad(lat0))+n*t*(a*a/2+(5-T+9*C+4*C*C)*a**4/24+(61-58*T+T*T+600*C-330*EP2)*a**6/720)
def latlon(e,n,lat0=LAT,lon0=LON):
    """図面の (E,N) → 緯度経度"""
    lat,lon=lat0+deg(n/R),lon0+deg(e/R/math.cos(rad(lat0)))
    for _ in range(6): u,v=en(lat,lon,lat0,lon0); lat+=deg((n-v)/R); lon+=deg((e-u)/R/math.cos(rad(lat)))
    return lat,lon
def shizumi(d): return d*d/(2*R)*REF             # d m 先の物が、地球の丸みで低く見える分（m）
def chihei(h): return math.sqrt(2*R*h/REF)       # 目の高さ h m から見える水平線までの遠さ（m）
def kakudo(d,h,me): return deg(math.atan2(h-me-shizumi(d),d))    # d m 先の、標高 h の物が見える高さ（度）。me は目の標高
def sun(t,lat=LAT,lon=LON):
    """日本時間 t の太陽。(方位: 北0 東90 の度, 高さの度（空気で浮いて見える分を足す）)"""
    j=(t-datetime.datetime(2000,1,1,21)).total_seconds()/86400; T=j/36525
    L=rad((280.46646+36000.76983*T)%360); M=rad(357.52911+35999.05029*T); lam=L+rad((1.914602-.004817*T)*math.sin(M)+.019993*math.sin(2*M)+.000289*math.sin(3*M)-.00569-.00478*math.sin(rad(125.04-1934.136*T))); ob=rad(23.439291-.0130042*T+.00256*math.cos(rad(125.04-1934.136*T)))
    de=math.asin(math.sin(ob)*math.sin(lam)); ra=math.atan2(math.cos(ob)*math.sin(lam),math.cos(lam)); h=rad((280.46061837+360.98564736629*j+lon)%360)-ra; p=rad(lat)
    el=deg(math.asin(math.sin(p)*math.sin(de)+math.cos(p)*math.cos(de)*math.cos(h))); az=(deg(math.atan2(math.sin(h),math.cos(h)*math.sin(p)-math.tan(de)*math.cos(p)))+180)%360
    return az,el+(1.02/math.tan(rad(el+10.3/(el+5.11)))/60 if el>-1 else 0)
def hi(day,lat=LAT,lon=LON):
    """その日の (日の出, 方位, 南中, 高さ, 日の入り, 方位)。日の出は、太陽の上のふちが地平線に出る時"""
    t0=datetime.datetime(day.year,day.month,day.day); S=lambda m:sun(t0+datetime.timedelta(minutes=m),lat,lon); f=lambda m:S(m)[1]+.2667
    noon=max(range(660,760),key=lambda m:S(m)[1])
    def cut(a,b):
        for _ in range(30):
            c=(a+b)/2
            if (f(a)>0)==(f(c)>0): a=c
            else: b=c
        return a
    r,s=cut(180,noon),cut(noon,1260); return r,S(r)[0],noon,S(noon)[1],s,S(s)[0]
hm=lambda m:f"{int(m+.5)//60}:{int(m+.5)%60:02d}"
FUJI=(35.3606,138.7274,3776)                    # 富士山は本物のまま、本物の場所に
if __name__=="__main__":
    print("日付 | 日の出 方位 | 南中 高さ | 日の入り 方位")
    for m,d in((1,1),(2,4),(3,21),(5,5),(6,21),(8,7),(9,23),(11,7),(12,22)): r=hi(datetime.date(2027,m,d)); print(f"{m}/{d} | {hm(r[0])} {r[1]:.1f} | {hm(r[2])} {r[3]:.1f} | {hm(r[4])} {r[5]:.1f}")
    e,n=en(*FUJI[:2]); D=math.hypot(e,n); az=deg(math.atan2(e,n))%360; k=kakudo(D,FUJI[2],32); print(f"富士山 E{e/1000:.1f} N{n/1000:.1f} km 遠さ{D/1000:.1f}km 方位{az:.1f} 見える高さ{k:.2f}度")
    b=[]
    for i in range(365):                         # 富士山のてっぺんに日が沈む日
        t=datetime.datetime(2027,1,1)+datetime.timedelta(days=i,hours=15); q=min((abs(sun(t+datetime.timedelta(minutes=j))[1]-k),j) for j in range(0,300)); b.append((abs(sun(t+datetime.timedelta(minutes=q[1]))[0]-az),(t+datetime.timedelta(minutes=q[1])).strftime("%m/%d %H:%M")))
    print("富士山に日が沈む:",sorted(b)[:4])
