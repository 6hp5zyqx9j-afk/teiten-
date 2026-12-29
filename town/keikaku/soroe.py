"""坂の家の、門の所の高さを石段の段数（3、6、10段）に合わせる直しの表 soroe.json を作る。tsukuru.sh を1回通して chizu.json.gz ができた後に走らせ、
   もう一度 tsukai.py と kakidasu.py を走らせる。使い方: python town/keikaku/soroe.py（bpy が要る）"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,"..")); F=os.path.join(H,"soroe.json")
import kit,city,saka
old=json.load(open(F)) if os.path.exists(F) and "--new" not in sys.argv else {}; out={}
for l in city.chizu()["敷地"]:
    f=saka.foot(l) if l["use"]=="家" else None
    if not f or f["hata"] or not f.get("mono"): continue
    h=f["h"]; s=1 if h>0 else -1; v=min(saka.SOROE,key=lambda v:abs(v-abs(h))); d=s*v-h
    if abs(d)<=.23: out[l["s"]]=round(d+old.get(l["s"],0),3)
json.dump(out,open(F,"w"),ensure_ascii=False,separators=(",",":")); print("そろえた家",len(out),round(os.path.getsize(F)/1e3),"KB")
