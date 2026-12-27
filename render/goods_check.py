"""試し撮りの結果をまとめる。壊れた小物があれば失敗にする"""
import sys,json,glob,os
from PIL import Image
names=open(sys.argv[1]).read().split(); raw,plan,out=sys.argv[2:5]; os.makedirs(out,exist_ok=True); r=json.load(open(f"{raw}/report.json")); P=json.load(open(plan)); bad={}
for n in names:
    v=r["足した小さいファイル"].get("goods/"+n)
    if not isinstance(v,list): bad[n]=v or "読まれませんでした"
    elif not set(v)&set(r["使った足し物"]): bad[n]="TRY のどの場面にも出ませんでした（RULES の日付や時刻と TRY を合わせてください）"
lines=[x for x in r["使えなかった行"] if any(n in str(x) for n in names)]
F=sorted(glob.glob(raw+"/2*/*.png")); 
for n in names:
    if not F: break
    s=Image.new("RGB",(768,364*len(F)))
    for i,f in enumerate(F): s.paste(Image.open(f).convert("RGB").resize((768,364)),(0,364*i))
    s.save(f"{out}/{n}.jpg",quality=90)
json.dump({"names":names,"photos":["/".join(f.split("/")[-2:]) for f in F],"bad":bad,"rules":lines},open(f"{out}/result.json","w"),ensure_ascii=False,indent=1); print(json.dumps(bad,ensure_ascii=False)); sys.exit(1 if bad or not F else 0)
