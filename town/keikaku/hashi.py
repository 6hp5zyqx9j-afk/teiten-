"""街の端の受けわたし表。となりの街は、この表の線をそのまま受けて、続きを引く（hashi.json）。
   街の端（まん中から 2000m）を通る道、線路、川、送電線の、場所、向き、標高、幅。向きは外へ出ていく方へ。座標は街の座標（x=西、y=南）"""
import os,sys,json,math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,".."))
import kit,city
H=2000
def cross(q,z,**k):
    """折れ線が、街の端の四角を外へ出る所"""
    out=[]; f=lambda p:max(abs(p[0]),abs(p[1]))
    for i,(a,b) in enumerate(zip(q,q[1:])):
        for u,v,p in((a,b,(i,i+1)),(b,a,(i+1,i))):
            if f(u)<H<=f(v):
                c=min(((s*H-u[j])/(v[j]-u[j]) for j in(0,1) for s in(1,-1) if abs(v[j]-u[j])>1e-9 and 0<=(s*H-u[j])/(v[j]-u[j])<=1),default=1); x,y=(u[j]+(v[j]-u[j])*c for j in(0,1))
                out.append(dict(k,辺="西" if x>=H-.5 else "東" if x<=-H+.5 else "南" if y>0 else "北",x=round(x,2),y=round(y,2),向き=round(math.atan2(v[1]-u[1],v[0]-u[0]),4),**({"z":round(z[p[0]]+(z[p[1]]-z[p[0]])*c,2)} if z else {})))
    return out
def table():
    C=city.chizu(); O=[]
    for l in city.roads():
        k=dict(種類="道",名前=l.name,幅=l.w,歩道=l.walk); o=cross(l.q,l.z,**k); O+=o; f=[max(abs(p[0]),abs(p[1])) for p in l.q]
        if not o and H<=min(f)<H+30 and max(f)>H+60: q,z=(l.q,l.z) if f[0]<f[-1] else (l.q[::-1],l.z[::-1]); p=(q[0][0]-(q[1][0]-q[0][0])*9,q[0][1]-(q[1][1]-q[0][1])*9); O+=cross([p,*q],[z[0],*z],**k)      # 端がちょうど交差点の中
    O+=cross(C["線路"]["q"],C["線路"]["z"],種類="線路",名前="",幅=0)
    O+=cross(C["川"],None,種類="川",名前="梨野川",幅=0)
    for i,s in enumerate(C["送電線"]): O+=cross([p[:2] for p in s],[p[2] for p in s],種類="送電線",名前="",幅=0)
    return sorted(O,key=lambda o:(o["辺"],o["種類"],o["x"],o["y"]))
if __name__=="__main__":
    O=table(); json.dump(O,open(os.path.join(HERE,"hashi.json"),"w"),ensure_ascii=False,indent=0); from collections import Counter
    print(len(O),Counter((o["辺"],o["種類"]) for o in O)); print([(o["辺"],o["名前"],o["幅"],o["z"]) for o in O if o["名前"] and "z" in o])
