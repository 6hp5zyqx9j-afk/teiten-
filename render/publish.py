# 撮れた写真を加工して days ブランチ用のフォルダにまとめる: publish.py <生写真> <plan.json> <days フォルダ> <版>
import sys,os,json,glob,shutil,subprocess,datetime
raw,plan,dst,rev=sys.argv[1:5]; P=json.load(open(plan)); os.makedirs(dst,exist_ok=True); here=os.path.dirname(os.path.abspath(__file__))
ix=os.path.join(dst,"index.json"); I=json.load(open(ix)) if os.path.exists(ix) else {"days":{}}
need={}; SEE={}
for f in glob.glob(f"{raw}/seen-*.json"): SEE.update(json.load(open(f)))
for d,n in P["shots"]: need.setdefault(d,set()).add(n)
for d,names in need.items():
    got={os.path.basename(f)[:-4] for f in glob.glob(f"{raw}/{d}/*.png")}
    if not got: print(d,"写真なし"); continue
    path=f"{d}-{rev}"; subprocess.run([sys.executable,os.path.join(here,"grade.py"),f"{raw}/{d}",os.path.join(dst,path)],check=True)
    before=I["days"].get(d,{}); old=before.get("path"); s=P["days"][d]; vis={n for n in got if SEE.get(f"{d}/{n}")}
    if old and old!=path:   # 前の写真に足す。足りない分だけ撮った回は全部、撮り直した回は、途中で止まった機械の分だけ
        for n in set(before["frames"])-got if s.get("partial") else (set(before["frames"])&names)-got:
            if all(os.path.exists(os.path.join(dst,old,k,n+".jpg")) for k in "ws"):
                for k in "ws": shutil.copy2(os.path.join(dst,old,k,n+".jpg"),os.path.join(dst,path,k,n+".jpg"))
                got.add(n); (n in before["vis"] if "vis" in before else "_x_" in n) and vis.add(n)
    I["days"][d]=dict(path=path,frames=sorted(got),vis=sorted(vis),sky=s["sky"],ripe=s["ripe"],story=s["story"])
    if old and old!=path: shutil.rmtree(os.path.join(dst,old),ignore_errors=True)
    if names-got: print(d,"足りない場面は撮り置きを使う:",len(names-got))
limit=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=9)-datetime.timedelta(days=2)).date().isoformat()   # 日本時間で一昨日より前は消す
for d in list(I["days"]):
    if d<limit: shutil.rmtree(os.path.join(dst,I["days"].pop(d)["path"]),ignore_errors=True)
keep={x["path"] for x in I["days"].values()}
for f in os.listdir(dst):
    if os.path.isdir(os.path.join(dst,f)) and f!=".git" and f not in keep: shutil.rmtree(os.path.join(dst,f))
rp=os.path.join(raw,"report.json")
if os.path.exists(rp):   # モデルを作る側への返事。見本の写真の場所も添える
    r=json.load(open(rp)); base="https://raw.githubusercontent.com/"+os.environ.get("GITHUB_REPOSITORY","")+"/days/"
    for u in r["使った足し物"].values():
        d,n=u["example"]; u["example"]=base+I["days"][d]["path"]+"/w/"+n+".jpg" if d in I["days"] else None
    r["撮影した日時"]=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=9)).strftime("%Y-%m-%d %H:%M"); json.dump(r,open(os.path.join(dst,"report.json"),"w"),ensure_ascii=False,indent=1)
I["rain"]=[d for d in sorted((set(I.get("rain",[]))|{d for d,x in P["days"].items() if x.get("sky")})-{d for d,x in P["days"].items() if not x.get("sky")}) if d>=(datetime.date.today()-datetime.timedelta(days=90)).isoformat()]   # 雨や雪の日の記録
json.dump(I,open(ix,"w"),ensure_ascii=False); print({d:len(x["frames"]) for d,x in I["days"].items()})
