"""私鉄の全線。都から梨野を通り、山の下の参詣の町まで、約53kmを1本の線で設計する。どの街も、この線を読むだけ（街の側では動かさない）
   梨野の中（x,y とも ±2000m と、その外の約150m）は、もうできている線路 chizu.json.gz をそのまま使い、両がわへ、同じ向き、同じ傾きで続ける
   直線、緩和曲線（曲がりが少しずつきつくなる所）、円の弧の3つだけで作る。曲がりの半径は、梨野の平地で400m以上、山のすそで250m以上
   python town/sekai/tetsudo.py            設計して決まりを確かめ、senro.json.gz に書く（約1分。地方の標高 takasa.py が要る）
   使う側: import tetsudo; L=tetsudo.sen()  L.at(道のり) → E,N,z,向き / L.latlon(道のり) / L.eki / L.hani(E0,E1,N0,N1) → その街にかかる道のり"""
import os,sys,json,gzip,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,"..")]
import chikyu
F=os.path.join(HERE,"senro.json.gz"); STEP=10.
# 曲がり角の点（E,N km）と、弧の半径（m）。都の側は梨野の南の端から、山の側は西の端から外へ
MIYAKO=[(1.86,-3.05,900),(1.62,-4.35,700),(3.05,-5.75,800),(5.35,-6.35,900),(7.35,-7.35,900),(8.75,-8.75,700),(10.35,-9.55,600),(11.75,-10.95,500),(13.2,-11.62,0)]
YAMA=[(-2.75,-.42,1200),(-4.75,-.12,900),(-6.35,.72,800),(-7.75,1.72,700),(-9.9,1.92,900),(-12.1,2.75,1000),(-15.2,3.05,1200),(-18.2,4.25,900),(-21.2,4.75,800),(-23.6,6.05,700),(-26.9,6.2,500),(-28.35,7.55,350),(-28.45,8.75,300),(-29.55,9.45,0)]
# 駅: 名（候補）, 梨野駅からの道のりのめやす（km。都の側が +）, 開いた年, なぜそこか
EKI=[("渡瀬",5.75,1926,"渡し場の村と、南の田の町の口"),("藪下",7.9,1927,"台地のすその村。野菜を都へ出した"),("多々良台",10.6,1931,"撮影所と、あとからの住宅地"),("諏訪前",12.7,1926,"古い街道の社の前"),("西久保",14.7,1926,"昭和の初めに家でうまった、都の外がわ"),("御蔵",16.7,1926,"都の外堀の、蔵の町"),("汐見",None,1927,"終点。本線の大きな駅のとなり"),
 ("湧井",-4.1,1926,"わき水と酒蔵の町"),("岡上",-6.6,1952,"丘の住宅地のために、あとから足した駅"),("遊園地前",-9.2,1928,"丘の遊園地。私鉄が自分で開いた"),("下小山田",-12.6,1926,"谷の田の村"),("車返",-16.2,1926,"坂がきつく、昔は荷車が引き返した所"),("織部",-20.0,1926,"糸をつむいだ村"),("青瀬",-25.6,1926,"川が山から出る口の、材木と織物の市"),("雲切山口",None,1926,"終点。お参りの人の町")]
# 駅のまわりに空けておく所（m）。線路の片がわの幅と、地下の深さ。何十年もつぎ足す駅のため。中身はまだ決めない（SEKAI.md「汐見の駅」）
YOCHI={"汐見":dict(長さ=[-120,320],左右=[70,70],地上=30,地下=28,わけ="終点。もとは2本の線路と木の駅舎。線路、デパート、地下街、あとからの地下の線を、年代ごとにつぎ足す")}
KOUBAI,EKI_KOUBAI=.025,.005; YAMA_KOUBAI=.033; TATE=3000.; NARASHI=110.       # 坂の限り（1000分の25、駅は5、山のすそは33）、坂の変わり目の丸み（半径m）
def machi():
    """梨野の線路を E,N,z で。都の側（南の端）から山の側（西の端）へ"""
    import city; r=city.rail(); return np.array([(-x,-y,z) for (x,y),z in zip(r.q,r.z)])[::-1]
def ls(R): return max(40.,min(120.,60*600/R))                    # 緩和曲線の長さ
def clothoid(s,L,R):
    """曲がりが 0 から 1/R まで増える曲線の、始まりからの (進み, 横)"""
    a=s*s/(2*R*L); return s*(1-a*a/10+a**4/216),s*(a/3-a**3/42+a**5/1320)
def hiku(p0,u0,P):
    """始点 p0 と向き u0 から、角の点 P=[(E,N,R)…]（m）を直線と弧でつなぐ。1つ目の直線は u0 の向きに出る。[(E,N,曲がり 1/R)] を STEP ごとに"""
    Q=[np.array(p0,float)]+[np.array(p[:2],float) for p in P]; R=[0]+[p[2] for p in P]; q=Q[1]-Q[0]; d=q@u0; Q[1]=Q[0]+np.array(u0)*d                       # 1つ目の角は、出ていく向きの上に置きなおす
    out=[]; pos=Q[0]; el=[]
    for i in range(1,len(Q)-1):
        a=Q[i]-Q[i-1]; b=Q[i+1]-Q[i]; la,lb=np.hypot(*a),np.hypot(*b); a=a/la; b=b/lb; de=math.atan2(a[0]*b[1]-a[1]*b[0],a@b); D=abs(de); s=1 if de>0 else -1; r=R[i]; L=min(ls(r),D*r*.8)
        X,Y=clothoid(L,L,r); th=L/(2*r); T=X-r*math.sin(th)+(Y+r*math.cos(th))*math.tan(D/2); arc=(D-2*th)*r; A=Q[i]-a*T; n=np.array((-a[1],a[0]))*s
        free=(A-pos)@a; assert free>-.01,("直線が足りない",i,[round(v) for v in Q[i]],round(free))
        el.append(("直",pos.copy(),a.copy(),free,0,0)); el.append(("曲",A.copy(),a.copy(),2*L+arc,s*r,L)); pos=Q[i]+b*T
    b=Q[-1]-pos; l=np.hypot(*b); el.append(("直",pos,b/l,l,0,0)); return el
def ten(e,s):
    """要素 e の中の、始まりから s m の (E,N,曲がり)"""
    k,p,a,L,r,l=e
    if k=="直": q=p+a*s; return q[0],q[1],0.
    g=1 if r>0 else -1; r=abs(r); n=np.array((-a[1],a[0]))*g
    def first(s):
        if s<=l: x,y=clothoid(s,l,r); return x,y,s/(l*r)
        X,Y=clothoid(l,l,r); th=l/(2*r); f=th+(s-l)/r; return X+r*(math.sin(f)-math.sin(th)),Y+r*(math.cos(th)-math.cos(f)),1/r
    if s<=L-l: x,y,c=first(s)
    else:                                                        # 出口は、入口を裏返した形
        xe,ye,_=first(L-l); D=l/r+(L-2*l)/r; X,Y=clothoid(l,l,r); u=np.array((math.cos(D),math.sin(D))); v=np.array((-u[1],u[0])); x_,y_=clothoid(L-s,l,r); q=np.array((xe,ye))+u*(X-x_)-v*(Y-y_); x,y,c=q[0],q[1],(L-s)/(l*r)
    q=p+a*x+n*y; return q[0],q[1],g*c
def narabe(el):
    s=[];o=0.
    for e in el:
        n=max(1,int(round(e[3]/STEP))); s+=[ten(e,e[3]*i/n) for i in range(n)]
    e=el[-1]; s.append(ten(e,e[3])); return np.array(s)
def michi():
    """全線の (E,N,曲がり, 梨野のzか nan) を、都（終点 汐見）から山の側へ"""
    M=machi(); u=lambda a,b:(a-b)[:2]/np.hypot(*(a-b)[:2]); km=lambda P:[(a*1000,b*1000,r) for a,b,r in P]
    A=narabe(hiku(M[0,:2],u(M[0],M[12]),km(MIYAKO)))[::-1]; B=narabe(hiku(M[-1,:2],u(M[-1],M[-13]),km(YAMA))); A[:,2]*=-1
    d=np.diff(M[:,:2],axis=0); h=np.unwrap(np.arctan2(d[:,1],d[:,0])); l=np.hypot(*d.T); c=np.r_[0,np.diff(h)/((l[1:]+l[:-1])/2),0]; c=np.convolve(np.pad(c,5,"edge"),np.ones(11)/11,"valid")
    f=lambda P,z:np.c_[P[:,:3],np.full(len(P),np.nan)]; return np.vstack([f(A[:-1],0),np.c_[M[:,:2],c,M[:,2]],f(B[1:],0)])
def tate(P):
    """縦の設計: 地面に近く、坂の変わりが少なく、坂の限りと丸みを守り、駅は平ら、川と街道と本線はまたぐ高さ。線形計画で解く。戻り: z, 地面の高さ, 駅の道のり, またぐ物"""
    import takasa as T,chihou as C; from scipy.ndimage import map_coordinates; from scipy.optimize import linprog; from scipy.sparse import lil_matrix; from shapely.geometry import LineString
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; H,_,_=T.load(); g=map_coordinates(H,[(P[:,1]/1000-C.N0)/C.D,(P[:,0]/1000-C.E0)/C.D],order=1); inn=~np.isnan(P[:,3]); g[inn]=P[inn,3]
    line=LineString(P[:,:2]); X=[]
    def cross(q,kind,name,up):
        r=line.intersection(LineString([(a*1000,b*1000) for a,b in q]))
        for p in getattr(r,"geoms",[r]):
            if p.is_empty: continue
            s=line.project(p)
            if not np.isnan(P[int(np.searchsorted(d,s)).__index__() if s<d[-1] else -1,3]): continue
            X.append([round(s,1),kind,name,up])
    for k,q in T.kawa().items(): cross(q[:,:2],"川",k,4.8)
    for k,q in C.TETSU.items(): k=="私鉄" or cross(q,"本線",k,7.2)
    for k,q in C.KAIDO.items(): cross(q,"街道",k,5.6)
    X.sort(); s0=float(d[inn][np.argmin(np.hypot(P[inn,0]+168,P[inn,1]-277))]); E=[["梨野",s0]]
    ok=np.abs(P[:,2])<1/2000.                                              # ホームは、まっすぐな所に置く（長さ170m分）
    for n,km,*_ in EKI:
        t=(0+95 if n==EKI[6][0] else d[-1]-95) if km is None else s0-km*1000; c=[s for s in np.arange(t-700,t+701,10) if 90<s<d[-1]-90 and ok[(d>s-85)&(d<s+85)].all() and all(abs(s-x[0])>130 for x in X)]; assert c or km is None,n; E.append([n,float(min(c,key=lambda s:abs(s-t))) if km is not None else float(t)])
    E.sort(key=lambda e:e[1]); a_,b_=d[inn][0],d[inn][-1]; K=np.concatenate([np.linspace(u,v,max(2,round((v-u)/50)+1))[:-1] for u,v in((0,a_),(a_,b_),(b_,d[-1]))]+[[d[-1]]]); n=len(K); G=np.interp(K,d,g); zi=np.interp(K,d,np.where(inn,P[:,3],0)); I=(K>=d[inn][0]-1)&(K<=d[inn][-1]+1)
    # 変数: z[n], u[n]=|z-目あて|
    ro=[];b=[]
    def le(c,v): ro.append(c); b.append(v)
    st=np.zeros(n,bool)
    for _,s in E: st|=abs(K-s)<=135
    yama=K>d[-1]-6500; up=np.zeros(n); aim=G+1.0; aim[I]=zi[I]
    for s,k,nm,h in X:
        i=abs(K-s)<=(160 if k=="川" else 40); j=int(np.argmin(abs(K-s))); base=G[j]; aim[i]=np.maximum(aim[i],base+h); up[i]=np.maximum(up[i],base+h)
    for i in range(n):
        le({i:1,n+i:-1},aim[i]); le({i:-1,n+i:-1},-aim[i])
        if up[i] and not I[i]: le({i:-1},-up[i])
    for i in range(n-1):
        if I[i] and I[i+1]: continue
        a=(K[i+1]-K[i])*(EKI_KOUBAI if st[i] and st[i+1] else YAMA_KOUBAI if yama[i] else KOUBAI)*.98; le({i+1:1,i:-1},a); le({i+1:-1,i:1},a)
    for i in range(1,n-1):
        if I[i-1] and I[i+1]: continue
        a,c=K[i]-K[i-1],K[i+1]-K[i]; q=(a+c)/2/TATE; le({i+1:1/c,i:-1/c-1/a,i-1:1/a},q); le({i+1:-1/c,i:1/c+1/a,i-1:-1/a},q)
    for i in range(1,n-1):                                                                 # 坂の変わりを減らす（地面の小さなでこぼこには付き合わない）
        a,c=K[i]-K[i-1],K[i+1]-K[i]; q={i+1:50/c,i:-50/c-50/a,i-1:50/a}; le({**q,2*n+i:-1},0); le({**{k:-v for k,v in q.items()},2*n+i:-1},0)
    A=lil_matrix((len(ro),3*n))
    for r,c in enumerate(ro):
        for k,v in c.items(): A[r,k]=v
    lim=[(zi[i],zi[i]) if I[i] else (None,None) for i in range(n)]+[(0,None)]*2*n; Z=P[inn,3]; D=d[inn]
    for i,j,u in((int(np.where(I)[0][0])-1,0,8),(int(np.where(I)[0][-1])+1,-1,-9)):            # 梨野の端のすぐ外は、中と同じ傾きで出る
        v=Z[j]+(Z[u]-Z[j])/(D[u]-D[j])*(K[i]-D[j]); lim[i]=(v,v)
    o=linprog(np.r_[np.zeros(n),np.ones(n),np.full(n,NARASHI)],A_ub=A.tocsr(),b_ub=b,bounds=lim,method="highs"); assert o.status==0,o.message
    z=P[:,3].copy()
    for u,v in((0,a_),(b_,d[-1])):                                                             # 折れ線を、前後25mの平均でならす（坂の変わり目が、なめらかな弧になる）。両はしの高さは動かない
        t=np.arange(-30,v-u+31); e0,e1=np.interp([u,v],K,o.x[:n]); w=np.where(t<0,2*e0-np.interp(u-t,K,o.x[:n]),np.where(t>v-u,2*e1-np.interp(2*v-(u+t),K,o.x[:n]),np.interp(u+t,K,o.x[:n])))
        c=np.r_[0,np.cumsum((w[1:]+w[:-1])/2)]; q=d[(d>=u)&(d<=v)]-u; m=(np.interp(q+25,t,c)-np.interp(q-25,t,c))/50; j=(d>=u)&(d<=v); z[j]=m
    z[inn]=P[inn,3]; return d,z,g,E,X
def katachi(d,z,g,X,inn):
    """作りの種類ごとの区間: 地上, 築堤, 高架, 切通し, トンネル, 橋"""
    h=z-g; k=np.where(h>7,"高架",np.where(h>1.8,"築堤",np.where(h<-13,"トンネル",np.where(h<-1.5,"切通し","地上")))).astype(object)
    for s,t,nm,_ in X: k[abs(d-s)<(90 if t=="川" else 25)]="橋"
    k[inn]="梨野"; o=[]
    for i,q in enumerate(k):
        if o and o[-1][2]==q: o[-1][1]=round(float(d[i]),1)
        else: o.append([o[-1][1] if o else 0.,round(float(d[i]),1),q])
    return o
def tsukuru():
    P=michi(); d,z,g,E,X=tate(P); inn=~np.isnan(P[:,3]); LL=[chikyu.latlon(e,n) for e,n in P[:,:2]]; info={e[0]:e for e in EKI}
    J=dict(名="私鉄 本線（名は後で）",決まり="道のりは都の終点 汐見から（m）。点は [道のり, 緯度, 経度, 標高（レールの下の地面）, 曲がり 1/m, もとの地面の標高]。どの街も読むだけ",軌間=1.067,線の数="汐見〜梨野は2本、梨野から先は1本で駅ですれ違う",点=[[round(float(a),2),round(b[0],9),round(b[1],9),round(float(c),3),round(float(k),7),round(float(h),2)] for a,b,c,k,h in zip(d,LL,z,P[:,2],g)],
        駅=[dict(名=n,道のり=round(s,1),年=1926 if n=="梨野" else info[n][2],わけ="宿場と梨の町" if n=="梨野" else info[n][3],**({"余地":YOCHI[n]} if n in YOCHI else {})) for n,s in E],またぐ=[dict(道のり=s,種類=k,名=n) for s,k,n,_ in X],作り=katachi(d,z,g,X,inn),梨野=[round(float(d[inn][0]),2),round(float(d[inn][-1]),2)])
    open(F,"wb").write(gzip.compress(json.dumps(J,ensure_ascii=False,separators=(",",":")).encode(),9,mtime=0)); return J
class Sen:
    """設計した線を読む。道のり s は都から（m）"""
    def __init__(s,f=F,lat0=chikyu.LAT,lon0=chikyu.LON):
        s.J=json.load(gzip.open(f)); s.eki=s.J["駅"]; T=np.array(s.J["点"]); s.d,s.z,s.k,s.g=T[:,0],T[:,3],T[:,4],T[:,5]; s.ll=T[:,1:3]; q=np.array([chikyu.en(a,b,lat0,lon0) for a,b in s.ll]); s.e,s.n=q.T; s.L=s.d[-1]
    def at(s,q): i=int(np.clip(np.searchsorted(s.d,q)-1,0,len(s.d)-2)); t=(q-s.d[i])/(s.d[i+1]-s.d[i]); f=lambda v:float(v[i]+(v[i+1]-v[i])*t); return f(s.e),f(s.n),f(s.z),math.atan2(s.n[i+1]-s.n[i],s.e[i+1]-s.e[i])
    def latlon(s,q): return float(np.interp(q,s.d,s.ll[:,0])),float(np.interp(q,s.d,s.ll[:,1]))
    def hani(s,e0,e1,n0,n1): i=np.where((s.e>=e0)&(s.e<=e1)&(s.n>=n0)&(s.n<=n1))[0]; return (float(s.d[i[0]]),float(s.d[i[-1]])) if len(i) else None
def sen(lat0=chikyu.LAT,lon0=chikyu.LON): return Sen(F,lat0,lon0)
def tameshi():
    """本物の鉄道の決まりに合うか、梨野の線路と端で合うか"""
    S=sen(); d,z,k=S.d,S.z,S.k; M=machi(); a,b=S.J["梨野"]; i=(d>=a-.01)&(d<=b+.01); e=np.hypot(S.e[i]-M[:,0],S.n[i]-M[:,1]).max(); assert e<.005 and abs(z[i]-M[:,2]).max()<.002,e
    h=np.unwrap(np.arctan2(np.diff(S.n),np.diff(S.e))); L=np.diff(d); c=np.abs(np.diff(h))/((L[1:]+L[:-1])/2); g=np.diff(z)/L; out=~i
    for nm,s in(("都がわの端",a),("山がわの端",b)):
        j=int(np.argmin(abs(d-s))); print(nm,"向きの差",round(math.degrees(abs(h[j]-h[j-1])),3),"度 坂の差 1000分の",round(1000*abs(g[j]-g[j-1]),2))
    print("全長",round(S.L/1000,2),"km  いちばんきつい曲がり 半径",round(1/np.abs(k[out]).max()),"m  いちばん急な坂 1000分の",round(1000*abs(g).max(),1),"  駅",len(S.eki)); assert np.abs(k[out]).max()<=1/250+1e-6 and abs(g).max()<=YAMA_KOUBAI+1e-3
    for q in S.eki:
        s=q["道のり"]; j=(d>s-80)&(d<s+80); G=np.interp([s-80,s+80],d,z); q_=abs(G[1]-G[0])/160; r=np.abs(k[j]).max(); assert q["名"]=="梨野" or r<=1/400,(q,r); assert q_<=EKI_KOUBAI+.0012,(q,q_)
    t={}
    for a,b,n in S.J["作り"]: t[n]=t.get(n,0)+b-a
    print("作り",{n:round(v/1000,2) for n,v in t.items()}); [print(q["名"],round((S.eki[[x["名"] for x in S.eki].index("梨野")]["道のり"]-q["道のり"])/1000,2),"E%.2f N%.2f z%.1f"%(S.at(q["道のり"])[0]/1000,S.at(q["道のり"])[1]/1000,S.at(q["道のり"])[2]),q["年"],end=" / ") for q in S.eki]; print(); print("またぐ",[(q["名"],round(q["道のり"]/1000,1)) for q in S.J["またぐ"]])
if __name__=="__main__": "--dake" in sys.argv or tsukuru(); tameshi()
