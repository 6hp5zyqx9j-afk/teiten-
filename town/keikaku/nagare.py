"""一方通行を決める（nagare.json）。駅前、本町、栄町、東町の、車がすれちがいにくい道だけ。となりの筋と向きを互いちがいにして、ぐるりと回って出られるようにする。
   決めるたびに、その筋のどこからでも元の所へ戻れるか、回り道が長すぎないかを車の身になって調べて、だめなら両方向のままにする。
   nagare.json は {道の名ふだ: 1 か -1}。1 は道の点の並びの向き、-1 はその逆"""
import os,sys,json,math,heapq,collections
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,".."))
import kit,city
MACHI={"駅前":.75,"本町":.5,"栄町":.6,"東町":.4}; MAWARI=420                     # 町ごとの割合の目安と、戻るまでの長さの上限（m）
def kimeru():
    R=city.roads(); N=city.chizu()["交差点"]; X=lambda n:N[n]["c"]
    def m(r): import hashira; return hashira.machi(*r.at(r.L/2))
    kuruma=[r for r in R if r.kind in("道","高","奥") and None not in r.ends and r.w>=2.7]; K={r.no for r in kuruma}
    D={r.no:0 for r in kuruma}; A=collections.defaultdict(list)
    for r in kuruma: A[r.ends[0]].append((r.ends[1],r.no,1,r.L)); A[r.ends[1]].append((r.ends[0],r.no,-1,r.L))
    def saki(u,v,lim):
        """今の決まりで、u から v まで車で行く長さ"""
        S={u:0.}; Q=[(0.,u)]
        while Q:
            d,n=heapq.heappop(Q)
            if n==v: return d
            if d>S.get(n,9e9) or d>lim: continue
            for t,e,k,l in A[n]:
                if D[e] in(0,k) and d+l+6<S.get(t,9e9): S[t]=d+l+6; heapq.heappush(Q,(d+l+6,t))
        return 9e9
    C={r.no:m(r) for r in kuruma if r.kind=="道" and 3.2<=r.w<=6 and not r.name and max(abs(r.q[0][0]),abs(r.q[0][1]))<900}; C={k:v for k,v in C.items() if v in MACHI}
    def u(r,i): a,b=r.at(0 if i==0 else r.L),r.at(min(6,r.L) if i==0 else max(0,r.L-6)); return math.atan2(b[1]-a[1],b[0]-a[0])
    def tsugi(k,i):
        """端 i の先に、まっすぐ続く道"""
        r=R[k]; n=r.ends[i]; o=[(-math.cos(u(R[e],j)-u(r,i)),e,j) for e,j in N[n]["e"] if e in C and e!=k and abs(R[e].w-r.w)<1.1]; o=max(o,default=(0,0,0)); return o[1:] if o[0]>.94 else None
    done=set(); S=[]
    for k in sorted(C):
        if k in done: continue
        L=[(k,1)]; done.add(k)
        for i in(1,0):
            e,j=k,i
            while True:
                t=tsugi(e,j)
                if not t or t[0] in done: break
                e,q=t; done.add(e); d=1 if (q==0)==(i==1) else -1; L.append((e,d)) if i==1 else L.insert(0,(e,d)); j=1-q
        l=sum(R[e].L for e,_ in L)
        if l>=70: S.append((L,l))
    S.sort(key=lambda t:-t[1]); out={}; G=collections.defaultdict(list); tot=collections.Counter(); use=collections.Counter()
    for L,l in S: tot[C[L[0][0]]]+=l
    def yoi(L,s):
        for e,d in L: D[e]=d*s
        E=[k for k,v in D.items() if v]; near=[k for k in E if math.dist(R[k].q[0][:2],R[L[len(L)//2][0]].q[0][:2])<600]
        ok=all(saki(*(R[k].ends if D[k]<0 else R[k].ends[::-1]),MAWARI)<=MAWARI for k in near)
        if not ok:
            for e,_ in L: D[e]=0
        return ok
    for L,l in S:
        t=C[L[0][0]]
        if use[t]>=MACHI[t]*tot[t]: continue
        a=R[L[0][0]] ; a=a.at(0 if L[0][1]>0 else a.L); b=R[L[-1][0]]; b=b.at(b.L if L[-1][1]>0 else 0); h=math.atan2(b[1]-a[1],b[0]-a[0]); c=((a[0]+b[0])/2,(a[1]+b[1])/2)
        w=[]                                                                  # いちばん近い、同じ向きの筋の、反対にする
        for (x,y),g in G[0]:
            if abs(math.cos(g-h))>.9: w.append((abs(-(x-c[0])*math.sin(h)+(y-c[1])*math.cos(h))+.2*math.dist((x,y),c),-1 if math.cos(g-h)>0 else 1))
        s=min(w)[1] if w else 1
        for s in(s,-s):
            if yoi(L,s):
                use[t]+=l; G[0].append((c,h if s>0 else h+math.pi)); break
    return {R[k].id:v for k,v in sorted(D.items()) if v},{t:(round(use[t]),round(tot[t])) for t in tot}
if __name__=="__main__":
    O,u=kimeru(); json.dump(O,open(os.path.join(HERE,"..","nagare.json"),"w"),ensure_ascii=False,indent=0); print(len(O),"本",u)
