"""散歩アプリへ渡す。家1軒を、扉と窓の穴を空けた形で、まわりの地面といっしょに書き出す
   python town/watasu.py 出力フォルダ x,y [半径]   x,y にいちばん近い「家」が入れる建物になる
   machi.blend … 地面と街（コレクション「街」）、家の外（「家」）、扉の板（「扉」）、硝子（「硝子」）。 ie.json … 間取りを作るための数（W,D,floors,ceil,open,置く場所の 4x4）"""
import sys,os,math,json,random; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
import city,kit,build as B,doboku,michi,ie,omote,share
from city import R
TH=.12                                                                      # 外の壁の厚み
class Rec(kit.Put):
    """面を、敷地の座標のまま覚えておく"""
    def __init__(s,*a): kit.Put.__init__(s,*a); s.F=[]
    def poly(s,m,P): s.F.append((m,[tuple(q) for q in P]))
def span(P,i): return min(q[i] for q in P),max(q[i] for q in P)
def openings(F,x0,x1,y0,y1):
    """硝子と扉の面から、壁の穴を見つける: [階, 面 F/B/L/R, a0,a1, z0,z1, 種類]。a は敷地の座標"""
    out=[]
    for m,P in F:
        if m not in("窓","すりガラス","玄関戸") or len(P)!=4: continue
        X,Y,Z=(span(P,i) for i in range(3))
        if Z[1]-Z[0]<.5: continue
        if Y[1]-Y[0]<.02 and X[1]-X[0]>.6: sd="F" if abs(Y[0]-y1)<.12 else "B" if abs(Y[0]-y0)<.12 else None; a=X
        elif X[1]-X[0]<.02 and Y[1]-Y[0]>.6: sd="R" if abs(X[0]-x1)<.12 else "L" if abs(X[0]-x0)<.12 else None; a=Y
        else: continue
        if not sd: continue
        k=[int((Z[0]-.45+.05)/2.85),sd,a[0],a[1],Z[0],Z[1],"door" if m=="玄関戸" else "window"]
        if not any(o[1]==sd and min(o[3],k[3])-max(o[2],k[2])>.1 and min(o[5],k[5])-max(o[4],k[4])>.1 for o in out): out.append(k)
    return out
def holed(P,m,sd,at,a,b,z0,z1,H,d=0,out=1):
    """穴のある壁の面"""
    U=sorted({a,b,*(v for h in H for v in h[2:4] if a<v<b)}); V=sorted({z0,z1,*(v for h in H for v in h[4:6] if z0<v<z1)}); f=(lambda u,z:(u,at,z)) if sd in "FB" else (lambda u,z:(at,u,z)); flip=(sd in "FL")^(out<0)
    for u,v in zip(U,U[1:]):
        for s,t in zip(V,V[1:]):
            if any(h[2]<=(u+v)/2<=h[3] and h[4]<=(s+t)/2<=h[5] for h in H): continue
            q=[f(u,s),f(v,s),f(v,t),f(u,t)]; P.poly(m,q[::-1] if flip else q)
def main(out,x,y,rad):
    C=[l for l in city.chizu()["敷地"] if l["use"]=="家" and "r" in l and math.dist(l["r"][:2],(x,y))<60]; l=min(C,key=lambda l:math.dist(l["r"][:2],(x,y))); X,Y,a,w,d=l["r"]; key=city.key(X,Y)
    col=lambda n:(lambda c:(bpy.context.scene.collection.children.link(c),c)[1])(bpy.data.collections.new(n)); S=bpy.context.scene
    T=col("街"); T.name="TOWN"; M=B.tile(*key,3,omit={l["s"]}); doboku.pad(M,l,3); T.objects.link(bpy.data.objects.new("地面と街",B.solid(M,"地面と街")))
    P=Rec(None,X,Y,a,l["z"]); P.era=l.get("y",1990); P.d=d; P.M=type("m",(),{"L":3})(); r=R(l["s"]); kit.house(P,min(w,17),d,r,3)
    base=next(q for m,q in P.F if m=="基礎"); W=[q for m,q in P.F if m=="基礎"][:4]; x0,x1=min(p[0] for q in W for p in q)+.03,max(p[0] for q in W for p in q)-.03; y0,y1=min(p[1] for q in W for p in q)+.03,max(p[1] for q in W for p in q)-.03
    wall=next((m,q) for m,q in P.F if m.startswith(("壁_","板壁")) and abs(min(p[2] for p in q)-.45)<1e-6 and max(p[2] for p in q)>2.9); wl=wall[0]; top=max(p[2] for p in wall[1]); n=round((top-.45)/2.85); H=openings(P.F,x0,x1,y0,y1)
    door=next(h for h in H if h[6]=="door"); keep=[];leaf=[];glass=[]; near=lambda v,u:abs(v-u)<1e-6
    for m,q in P.F:
        A=[span(q,i) for i in range(3)]; flat=near(*A[2]); vert=min(A[0][1]-A[0][0],A[1][1]-A[1][0])<.02
        if m==wl and near(A[2][0],.45) and near(A[2][1],top) and vert: continue                                   # もとの壁
        if flat and (A[0][1]-A[0][0])*(A[1][1]-A[1][0])>.5*(x1-x0)*(y1-y0) and A[2][0]<top-.1 and A[2][0]>.3: continue      # 家いっぱいの水平の面
        on=[h for h in H if (h[1] in "FB" and abs((A[1][0]+A[1][1])/2-(y1 if h[1]=="F" else y0))<.16 and A[0][0]>h[2]-.09 and A[0][1]<h[3]+.09 or h[1] in "LR" and abs((A[0][0]+A[0][1])/2-(x1 if h[1]=="R" else x0))<.16 and A[1][0]>h[2]-.09 and A[1][1]<h[3]+.09) and A[2][0]>h[4]-.09 and A[2][1]<h[5]+.09]
        if on:
            h=on[0]; i=0 if h[1] in "FB" else 1; big=(A[i][1]-A[i][0])>=(h[3]-h[2])*.98 and (A[2][1]-A[2][0])>=(h[5]-h[4])*.98 and vert
            if h[6]=="door":
                (leaf if A[0][0]>h[2]-.01 and A[0][1]<h[3]+.01 and A[2][0]>=.44 and A[2][1]<=h[5]+.01 else keep).append((m,q)) if not(m=="サッシ" and big) else 0; continue
            if m=="サッシ" and big: continue                                                                      # 硝子の裏の板
            if m.startswith("カーテン"): continue
            if m in("窓","すりガラス"): glass.append((m,q)); continue
        keep.append((m,q))
    P.F=[]; O=[]
    for sd,at,lo,hi in(("F",y1,x0,x1),("B",y0,x0,x1),("L",x0,y0,y1),("R",x1,y0,y1)):
        h=[o for o in H if o[1]==sd]; holed(P,wl,sd,at,lo,hi,.45,top,h); s=-1 if sd in "FR" else 1
        for o in h:                                                          # 穴のまわりの、壁の厚み
            u,v,z,t=o[2:6]; e=at+s*TH; g=(lambda c,k,q:(c,k,q)) if sd in "FB" else (lambda c,k,q:(k,c,q))
            for A,D in(((u,z),(u,t)),((v,t),(v,z)),((u,t),(v,t)),((v,z),(u,z))): q=[g(A[0],at,A[1]),g(D[0],at,D[1]),g(D[0],e,D[1]),g(A[0],e,A[1])]; P.poly("木",q); P.poly("木",q[::-1])
    keep+=P.F; xi,yi=x0+TH,y1-TH; wi,di=x1-x0-2*TH,y1-y0-2*TH
    for f,sd,u,v,z,t,k in H:
        u0,u1=(x1-TH-v,x1-TH-u) if sd in "FB" else (y1-TH-v,y1-TH-u); O.append(dict(f=f,side={"F":"F","B":"B","L":"R","R":"L"}[sd],u0=round(u0,3),u1=round(u1,3),z0=round(z,3),z1=round(t,3),kind=k))
    c,s=P.c,P.s; ox,oy,oz=kit.Put.p(P,x1-TH,y1-TH,0); mat=[[-c,s,0,ox],[-s,-c,0,oy],[0,0,1,oz],[0,0,0,1]]
    for name,F in(("家",keep),("扉",leaf),("硝子",glass)):
        Q=kit.Mesh(); Q.L=3; G=kit.Put(Q,X,Y,a,l["z"]); [G.poly(m,q) for m,q in F]; o=bpy.data.objects.new(name,B.solid(Q,name)); col(name).objects.link(o)
    for o in list(T.objects):                                                # 半径の外の細かい物は渡さない
        if o.name!="地面と街" and math.dist(o.location[:2],(X,Y))>rad: bpy.data.objects.remove(o)
    J=dict(id=f"家_{round(X)}_{round(Y)}",kind="家",W=round(wi,3),D=round(di,3),floors=[round(.45+2.85*f,3) for f in range(n)],ceil=[2.45]*n,open=O,matrix=mat,year=l.get("y"),lot=dict(z=l["z"],p=l["p"],r=l["r"]),hinge=dict(door_u=[O[H.index(door)]["u0"],O[H.index(door)]["u1"]]),apaato=dict(zip(("x","y"),city.place("梨くんのアパート"))),tile=list(key))
    os.makedirs(out,exist_ok=True); json.dump(J,open(out+"/ie.json","w"),ensure_ascii=False,indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out)+"/machi.blend",compress=True); print(json.dumps({k:J[k] for k in("id","W","D","floors","open")},ensure_ascii=False)); return J
if __name__=="__main__": bpy.ops.wm.read_factory_settings(use_empty=True); main(sys.argv[1],*map(float,sys.argv[2].split(",")),float(sys.argv[3]) if len(sys.argv)>3 else 70)
