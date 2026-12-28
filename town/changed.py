"""main とくらべて、段階が上がったます・作り込んだますを4つまで。無ければ見本のます"""
import json,subprocess,os,re
new=json.load(open("town/tiles.json"))
try: old=json.loads(subprocess.run(["git","show","origin/main:town/tiles.json"],capture_output=True,text=True).stdout or "{}")
except Exception: old={}
c=[k for k,v in new.items() if old.get(k)!=v]+[m[1] for f in open("changed_files.txt").read().split() if (m:=re.match(r"town/special/(-?\d+_-?\d+)\.py$",f))]
D=["0_-2","1_-1","2_-1","-1_-1","0_3"]                                    # 見本: 駅、銭湯、アパート、谷川、梨野川
print(" ".join(sorted(dict.fromkeys(c),key=lambda k:D.index(k) if k in D else 9)[:4] or D[:4]))
