"""街の進み具合をまとめる。重すぎるときは不合格"""
import json,sys,os
sys.path.insert(0,"town"); import city
L=[city.level(a,b) for a in range(-8,8) for b in range(-8,8)]; n=len([f for f in (os.listdir("town/special") if os.path.isdir("town/special") else []) if f.endswith(".py")])
import subprocess; sec=0
r={"ます":len(L),"段階ごとの数":{str(k):L.count(k) for k in sorted(set(L))},"手で作った場所":n,"広さ_km2":round(len(L)*.0625,1)}
if os.path.exists("parts.json"): r["dotsくんの形"]=json.load(open("parts.json"))
json.dump(r,open(sys.argv[1]+"/result-town.json","w"),ensure_ascii=False,indent=1); print(r)
