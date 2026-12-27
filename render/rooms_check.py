"""部屋の改良の前と後を並べる。真っ暗や真っ白、失敗、撮影が遅くなりすぎたものは不合格"""
import sys,json,glob,os,re,time
from PIL import Image,ImageStat
a,b,names,out=sys.argv[1:5]; os.makedirs(out,exist_ok=True); r=json.load(open(b+"/report.json"))["足した小さいファイル"]; bad={}; info={}
for n in open(names).read().split():
    v=r.get("rooms/"+n); info[n]=v
    if os.path.exists(f"rooms/{n}.py") and (v is None or str(v).startswith("失敗")): bad[n]=v or "読まれませんでした"
A=sorted(glob.glob(a+"/2*/*.png")); s=Image.new("RGB",(1536,364*len(A))); diff={}
for i,f in enumerate(A):
    k="/".join(f.split("/")[-2:]); g=f"{b}/{k}"
    if not os.path.exists(g): bad[k]="撮れませんでした"; continue
    x,y=[Image.open(q).convert("RGB").resize((768,364)) for q in(f,g)]; s.paste(x,(0,364*i)); s.paste(y,(768,364*i)); m0,m1=[sum(ImageStat.Stat(q).mean)/3 for q in(x,y)]; diff[k]=[round(m0,1),round(m1,1)]
    if not .6<(m1+4)/(m0+4)<1.7: bad[k]=f"明るさが変わりすぎ {m0:.0f} → {m1:.0f}"
t0,t1=[float(open(q+"/sec").read()) for q in(a,b)]
if t1>t0*1.35+20: bad["時間"]=f"撮影が遅くなりすぎ {t0:.0f}秒 → {t1:.0f}秒"
s.save(out+"/rooms.jpg",quality=90); json.dump({"info":info,"bad":bad,"明るさ":diff,"秒":[t0,t1]},open(out+"/result-rooms.json","w"),ensure_ascii=False,indent=1); print(json.dumps(bad,ensure_ascii=False)); sys.exit(1 if bad or not A else 0)
