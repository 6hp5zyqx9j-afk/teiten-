import os; TOWN=os.environ.get("TOWN_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","town")
import sys,heapq,math; sys.path.insert(0,TOWN); import kit,city
from collections import defaultdict
G={}; key=lambda p:(round(p[0]),round(p[1]))
for r in city.roads():
    if math.dist(r.at(0),(440,-160))>700: continue
    n=max(2,int(r.L/8)); P=[key(r.at(r.L*k/n)) for k in range(n+1)]
    for a,b in zip(P,P[1:]):
        for u,v in((a,b),(b,a)): G.setdefault(u,{})[v]=(math.dist(a,b),r.no)
K=list(G); C=defaultdict(list); [C[(k[0]//12,k[1]//12)].append(k) for k in K]
for k in K:
    for i in(-1,0,1):
        for j in(-1,0,1):
            for q in C[(k[0]//12+i,k[1]//12+j)]:
                if q!=k and math.dist(q,k)<10: G[k].setdefault(q,(math.dist(q,k)*1.3+1,-1))
near=lambda p:min(K,key=lambda k:math.dist(k,p))
s,e=near((717,-85)),near((190,-225)); D={s:0}; B={}; Q=[(0,s)]
while Q:
    d,u=heapq.heappop(Q)
    if d>D[u]: continue
    for v,(w,no) in G[u].items():
        if d+w<D.get(v,1e9): D[v]=d+w; B[v]=(u,no); heapq.heappush(Q,(d+w,v))
if e not in D: e=min(D,key=lambda k:math.dist(k,(190,-225)))
L=[e]
while L[-1]!=s: L.append(B[L[-1]][0])
L=L[::-1]; print(round(D[e]),s,e); acc=0; last=-99
for i,a in enumerate(L[:-1]):
    if i: acc+=math.dist(L[i-1],a)
    if acc-last>=45: b=next((q for q in L[i+1:] if math.dist(a,q)>14),L[-1]); print("%d,%d 目=%d,%d,%d,%d,75"%(a[0]//250,a[1]//250,*a,*b)); last=acc
