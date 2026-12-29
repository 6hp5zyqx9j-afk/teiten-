"""モデルを作る側が書き添えるメモ Additions.json を読み、服・持ち物・姿勢・小物を場面に足す。
メモは外から来るデータとして扱う: 決まった項目だけを読み、名前がモデルにあるものだけを使う。おかしな行は飛ばして理由を report に残す。"""
import json,os,zlib,datetime
# メモに書ける行動の名前 → 場面名の基本形
DO={"寝る":["sleep"],"風邪で寝込む":["sick"],"テレビ":["tv"],"お茶・食事":["tea"],"スマホ":["phone"],"窓辺":["window"],"部屋の隅でじっとする":["corner"],"こたつで突っ伏す":["curl"],"酒":["drink"],"書き物":["write"],"読む":["read"],
"ネクタイを締める":["suit"],"電話":["call"],"ごろ寝":["roll"],"天井を見る":["ceiling"],"荷ほどき":["boxopen"],"料理":["cook"],"洗い物":["sink"],"冷蔵庫":["fridge"],"台所でしゃがむ":["squat"],"買い物帰り":["bag"],"ゴミをまとめる":["trash"],
"手すり":["rail"],"ベランダで座る":["sit"],"洗濯物":["laundry"],"外出":["leave","go","walk","door","home"],"帰ってドアの前":["door"],"荷物の受け取り":["box"],"郵便を見る":["paper"],"玄関に立つ":["stand"],"入浴":["bath"],"湯上がり":["towel"]}
PLACE={"六畳":"c1","台所":"c2","ベランダ":"c3","玄関":"c4","外廊下":"c5","浴室":"c6"}
SEASON={"冬":(12,1,2),"春":(3,4,5),"夏":(6,7,8,9),"秋":(10,11)}
STORY={"ふつう":"plain","就活":"job","連絡待ち":"wait","督促状":"bill","風邪":"cold","夜勤":"night","勤め":"work","旅立ちの前":"last","無人":"gone"}
KEEP={"ネクタイ","ネクタイ_ゆるめ","反射ベスト","冷却シート","タオル"}   # 話の筋に関わる服は上書きしない
PRE={"wear":"WEAR_","hold":"HOLD_","pose":"POSE_","prop":"PROP_"}
def rnd(*k): return zlib.crc32("|".join(map(str,k)).encode())/4294967296
def days(iso): return datetime.date.fromisoformat(iso).toordinal()
def act_of(scene):
    """c2_x_c1_tea2_day → (c1, tea)、c5_walk-muf_day → (c5, walk)"""
    n=scene.split("_x_")[-1]; place,rest=n.split("_",1); a=rest.rsplit("_",1)[0].split("-")[0].rstrip("0123456789"); return place,a
def hm(s): h,m=str(s).split(":"); v=int(h)*60+int(m); assert 0<=v<=1440; return v
class Additions:
    def __init__(s,path,subs,actions,collections):
        s.rain=[]; s.rules=[]; s.bad=[]; s.used={}; s.props=sorted(c for c in collections if c.startswith("PROP_"))
        have={"wear":subs,"hold":subs,"pose":actions,"prop":collections}; mine=[]
        if not os.path.exists(path): s.bad.append(["Additions.json","ファイルがありません（なくても撮影は動きます）"])
        else:
            try:
                assert os.path.getsize(path)<200000; data=json.load(open(path,encoding="utf-8-sig")); data=data["additions"] if isinstance(data,dict) else data; assert isinstance(data,list); mine=data[:300]
            except Exception as e: s.bad.append(["Additions.json","読めません: "+type(e).__name__])
        import glob
        for f in sorted(glob.glob(os.path.join(os.path.dirname(path),"Props_*.json"))):   # 小物のファイルに添えたメモ
            try:
                assert os.path.getsize(f)<200000; d=json.load(open(f,encoding="utf-8-sig")); d=d["additions"] if isinstance(d,dict) else d; assert isinstance(d,list); mine=mine+d[:100]
            except Exception as e: s.bad.append([os.path.basename(f)[:60],"読めません: "+type(e).__name__])
        names={str(r.get("name")) for r in mine if isinstance(r,dict)}
        base=[r for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"additions_base.json"),encoding="utf-8"))["additions"] if r["name"] not in names]   # 元からある分。同じ名前がメモにあれば、メモを優先する
        for i,r in enumerate(mine+base):
            nm=str(r.get("name","") if isinstance(r,dict) else "")[:60] or f"{i+1}行目"
            try: s.rules.append(s.parse(r,have))
            except Exception as e: s.bad.append([nm,str(e)[:160] if isinstance(e,ValueError) else "書き方が違います: "+type(e).__name__])
    def parse(s,r,have):
        def need(ok,msg):
            if not ok: raise ValueError(msg)
        lst=lambda k: [str(x) for x in (r.get(k) or [])] if isinstance(r.get(k) or [],list) else [str(r[k])]
        t=r.get("type"); need(t in PRE,"type は wear / hold / pose / prop のどれか"); full=lambda n,k=t: n if n.startswith(PRE[k]) else PRE[k]+n
        o={"type":t,"chance":min(1,max(0,float(r.get("chance",1)))),"names":[full(x) for x in (lst("stages") if t=="prop" and r.get("stages") else [str(r["name"])])]}
        for n in o["names"]: need(n in have[t],"モデルに無い名前: "+n[:60])
        o["name"]=str(r.get("name") or o["names"][0])[:60]
        for k,table in(("do",DO),("place",PLACE),("season",SEASON),("story",STORY)):
            for x in lst(k): need(x in table,f"{k} に使えない言葉: {x[:30]}")
        o["do"]={a for x in lst("do") for a in DO[x]}; o["place"]={PLACE[x] for x in lst("place")}; o["month"]={m for x in lst("season") for m in SEASON[x]}|{int(x) for x in lst("month")}; o["story"]={STORY[x] for x in lst("story")}
        for x in lst("weather"): need(x in("晴れ","雨","雪"),"weather は 晴れ / 雨 / 雪")
        o["weather"]={"" if x=="晴れ" else x for x in lst("weather")}; o["weekday"]={"月火水木金土日".index(x) for x in lst("weekday")}
        o["dates"]=[str(x) for x in r["dates"]] if r.get("dates") else None; need(not o["dates"] or (len(o["dates"])==2 and all(len(x)==5 and x[2]=="-" for x in o["dates"])),'dates は ["12-20","12-25"] の形')
        o["time"]=[hm(x) for x in r["time"]] if r.get("time") else None; need(not o["time"] or len(o["time"])==2,'time は ["22:00","08:00"] の形'); pass
        need(t=="prop" or o["do"] or o["place"],"do か place が必要です")
        o["cycle"]=[max(1,int(x)) for x in r["cycle"]] if r.get("cycle") else None; o["stage_days"]=max(1,int(r.get("stage_days",7))); o["loop"]=bool(r.get("loop",True)); o["start"]=days(str(r.get("start","2026-12-22")))
        o["door"]=bool(r.get("door")) or any("しめ飾り" in n for n in o["names"]); o["washed"]=bool(r.get("washed")); need(not o["washed"] or o["cycle"],"washed には cycle が必要です"); o["instead"]=set(lst("instead")); o["hide"]=set(lst("hide")); o["shut"]=r.get("shut")
        o["hold"]=str(r["hold"]).removeprefix("HOLD_") if r.get("hold") else None; o["nohold"]="hold" in r and r["hold"] is None
        if t=="pose":                                                         # 元の場面を限る条件。書かなければ、今までどおり
            cut=lambda x,p: x[len(p):] if x.startswith(p) else x
            o["from"]={"spot":{x if x.startswith("SPOT_") else "SPOT_"+x for x in lst("spot")},"pose":{cut(x,"POSE_") for x in lst("from_pose")},"item":{None if x in("なし","") else cut(x,"HOLD_") for x in lst("from_hold")}}; o["not_wear"]={cut(x,"WEAR_") for x in lst("not_wear")}; o["with"]=lst("with")
        need(not o["hold"] or "HOLD_"+o["hold"] in have["hold"],"モデルに無い名前: HOLD_"+str(o["hold"])[:50]); return o
    def today(s,o,iso,day):
        d=datetime.date.fromisoformat(iso); md=iso[5:]
        if o["month"] and d.month not in o["month"]: return False
        if o["weather"] and (day.get("sky") or "").replace("台風","雨") not in o["weather"]: return False
        if o["story"] and day.get("story") not in o["story"]: return False
        if o["weekday"] and d.weekday() not in o["weekday"]: return False
        if o["dates"]:
            a,b=o["dates"]
            if not (a<=md<=b if a<=b else md>=a or md<=b): return False
        if o["cycle"] and (d.toordinal()-o["start"])%o["cycle"][0]>=o["cycle"][1]: return False
        return True
    def match(s,o,iso,day,scene,slot):
        place,act=act_of(scene)
        if (o["do"] and act not in o["do"]) or (o["place"] and place not in o["place"]): return False
        key=iso
        if o["time"]:
            if slot is None: return False
            m=slot*3; a,b=o["time"]
            if not (a<=m<b if a<=b else m>=a or m<b): return False
            if a>b and m<b: key=(datetime.date.fromisoformat(iso)-datetime.timedelta(days=1)).isoformat()   # 夜をまたぐ服は、前の晩から続けて着ている
        if not s.today(o,key if key!=iso else iso,day): return False
        if o["type"]=="pose": return slot is not None and rnd(o["name"],iso,slot)<o["chance"]
        return rnd(o["name"],key)<o["chance"]
    def order(s,t,iso): return sorted((o for o in s.rules if o["type"]==t),key=lambda o:rnd("順",o["name"],iso))   # 同じ日に候補が重なったら、日ごとに順番を変える
    def apply(s,sc,scene,slot,iso,day):
        """場面 sc を書き換え、使った足し物の名前を返す。同じ日時なら、どのカメラでも同じ結果になる"""
        used=[]; r=sc.get("res"); sc["props"]=[]
        for o in (x for x in s.rules if x["type"]=="prop"):
            if (o["place"] and scene[:2] not in o["place"]) or not s.today(o,iso,day): continue
            if o["do"] and act_of(scene)[1] not in o["do"]: continue
            if o["door"] and "玄関ドア・開" in sc.get("show",[]): continue   # 玄関の扉に付いた物は、扉が開いている間は消す
            if o["time"]:
                m=None if slot is None else slot*3; a,b=o["time"]
                if m is None or not (a<=m<b if a<=b else m>=a or m<b): continue
            if o["washed"] and any(days(iso)-(days(iso)-o["start"])%o["cycle"][0]<=days(w)<=days(iso) for w in s.rain): continue   # 描かれてから雨が降った
            n=days(iso)-o["start"]; block=n//o["cycle"][0] if o["cycle"] else n
            if rnd(o["name"],block)>=o["chance"]: continue
            i=max(0,n)//o["stage_days"]; i=i%len(o["names"]) if o["loop"] else min(i,len(o["names"])-1)
            sc["props"].append(o["names"][i]); sc["hide"]=list(sc["hide"])+list(o["hide"]); used.append(o["name"])
        if r and r["wear"] in ("マフラー","半纏") and day.get("month",12) not in SEASON["冬"]: r["wear"]=None   # 冬以外は着ていない
        if r and "_stare_" not in scene:
            was=dict(r); n0=len(used); on=set(sc["props"])|set(sc.get("show") or [])
            fits=lambda o: all(not v or was.get(k) in v for k,v in o["from"].items()) and all(any(w in x for x in on) for w in o["with"])
            def dress(skip):
                """姿勢、持ち物、服の順に選ぶ。選んだ姿勢の行を返す"""
                got=None
                for o in s.order("pose",iso):
                    if o["name"] not in skip and fits(o) and s.match(o,iso,day,scene,slot):
                        r["pose"]=o["names"][0][5:]; r["frame"]=1; used.append(o["name"]); got=o
                        if o["hold"] or o["nohold"]: r["item"]=o["hold"]
                        if isinstance(o["shut"],bool): r["shut"]=o["shut"]
                        break
                for o in s.order("hold",iso):
                    if (r["item"] in o["instead"] if r["item"] else not o["instead"]) and s.match(o,iso,day,scene,slot): r["item"]=o["names"][0][5:]; used.append(o["name"]); break
                for o in s.order("wear",iso):
                    if r["wear"] in KEEP or (r["wear"] and r["wear"] not in o["instead"]): continue
                    if s.match(o,iso,day,scene,slot): r["wear"]=o["names"][0][5:]; r["added"]=True; used.append(o["name"]); break
                return got
            skip=set()
            while (o:=dress(skip)) and r["wear"] in o["not_wear"]: skip.add(o["name"]); r.clear(); r.update(was); del used[n0:]      # 最後に着た物と合わない姿勢は、無かったことにして選び直す
        return used
