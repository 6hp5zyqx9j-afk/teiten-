# iCloud の共有フォルダから、最新のモデルを受け取る。リンクは秘密の設定 TEITEN_ICLOUD から読む（ログには出さない）
import json,sys,os,re,time,base64,urllib.request,urllib.parse,urllib.error
RESOLVE="https://ckdatabasews.icloud.com/database/1/com.apple.cloudkit/production/public/records/resolve"
START=time.time(); NEAR=150; LAST={"records":0,"files":0,"end":""}      # 一覧は200件（ファイルおよそ100個）で切られる。NEAR を超えたら知らせる。LAST は最後に見た一覧の様子
def say(*a): print(f"{time.time()-START:5.0f}秒",*a,flush=True)   # 途中で止まっても、どこまで進んだかがログに残る
def why(e):
    """失敗の理由。URL や鍵が入りうるので、番号と決まった形の符号だけを出す"""
    if not isinstance(e,urllib.error.HTTPError): return type(e).__name__
    try: t=e.read(4000).decode("utf-8","replace")
    except Exception: t=""
    m=re.search(r'"serverErrorCode"\s*:\s*"([A-Z_]{3,40})"',t); return f"HTTP {e.code} {m[1] if m else ''}".strip()
def post(url,body):
    r=urllib.request.Request(url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","Origin":"https://www.icloud.com"})
    return json.load(urllib.request.urlopen(r,timeout=90))
def listing(sid,most=240,quiet=40):
    """共有フォルダの一覧。変わった記録をページごとにたどる。「まだ続きがある」と言われ続けて終わらないことがあるので、
    しおりが進まない、新しい記録が quiet ページ続けて無い、most 秒たった、のどれかで、そこまでの一覧を使う"""
    x=post(RESOLVE,{"shortGUIDs":[{"value":sid}]})["results"][0]
    if "anonymousPublicAccess" not in x: say("共有の入口が開けません",code(x)); raise ValueError("共有の入口")
    a=x["anonymousPublicAccess"]; q=urllib.parse.urlencode({"publicAccessAuthToken":a["token"]}); z=x["zoneID"]; tok=None; rec={}; t0=time.time(); n=still=0; end=""
    while not end:
        b={"zoneID":z}
        if tok: b["syncToken"]=tok
        d=post(f"{a['databasePartition']}/database/1/com.apple.clouddocs/production/shared/changes/zone?{q}",{"zones":[b]})["zones"][0]
        if "records" not in d: say("一覧が途中で断られました",n,"ページ目",code(d)); raise ValueError("一覧")
        n+=1; new=sum(rec.get(r["recordName"],{}).get("recordChangeTag",0)!=r.get("recordChangeTag") for r in d["records"]); still=0 if new else still+1
        for r in d["records"]: rec[r["recordName"]]=r
        end="最後まで" if not d.get("moreComing") else "しおりが進まない" if d["syncToken"]==tok else "新しい物が無い" if still>=quiet else "時間" if time.time()-t0>most else ""
        if n<=3 or n%50==0 or end: say("一覧",n,"ページ目、この回",len(d["records"]),"件（新しい",new,"）、全部で",len(rec),"件",end)
        tok=d["syncToken"]
    LAST.update(records=len(rec),files=sum(r.get("recordType")=="content" and not r.get("deleted") for r in rec.values()),end=end); return rec
def full():
    """共有フォルダがいっぱいに近い、または一覧が途中で切れているときの知らせ。だいじょうぶなら空"""
    if LAST["end"] not in("","最後まで"): return f"共有フォルダの一覧が途中で切れています（{LAST['records']}件、ファイル{LAST['files']}個まで見えました）。使わない物を、共有していないフォルダへ移してください"
    return f"共有フォルダがいっぱいに近づいています（{LAST['records']}件、ファイル{LAST['files']}個）。200件を超えると、撮影が止まります" if LAST["records"]>=NEAR else ""
def code(d): c=str(d.get("serverErrorCode","")); return c if re.fullmatch(r"[A-Z_]{3,40}",c) else "理由なし"
def name(r):
    f=r.get("fields",{}); v=f.get("encryptedBasename",{}).get("value","")
    try: v=base64.b64decode(v).decode()
    except Exception: pass
    e=f.get("extension",{}).get("value"); return v+("."+e if e else "")
if __name__=="__main__":
    sid=os.environ["TEITEN_ICLOUD"].strip().rstrip("/").split("/")[-1].split("#")[0]; out=sys.argv[1]; os.makedirs(out,exist_ok=True); want={"Apartment_201.blend","Resident.blend"}; nxt="Apartment_next.blend"; want|={nxt} if os.environ.get("CANDIDATE") else set(); memo="Additions.json"; got=set(); part=re.compile(r"^Props_[\w\-]{1,60}\.(blend|json)$")   # Props_○○.blend / .json は、あとから足した小物だけの小さいファイル（12MBまで、40個まで）
    for t in range(4):
        try:
            for r in listing(sid).values():
                n=name(r)
                if r.get("recordType")!="content" or r.get("deleted") or (n not in want|{memo} and not (part.match(n) and len(got)<43)) or n in got or r.get("fields",{}).get("fileContent",{}).get("value",{}).get("size",0)>(200000 if n.endswith(".json") else 4e8 if n in want else 12e6): continue
                c=r["fields"]["fileContent"]["value"]; p=os.path.join(out,n); urllib.request.urlretrieve(c["downloadURL"].replace("${f}","f.bin"),p)
                if os.path.getsize(p)==c["size"]: got.add(n); print("受け取り",n,c["size"])
        except Exception as e: say("やり直し",why(e))   # 例外の中身には URL が入りうるので出さない
        if got>=want:
            if nxt in got: os.replace(os.path.join(out,nxt),os.path.join(out,"Apartment_201.blend")); print("差し替えの候補で撮ります")      # 試し撮りだけ。毎日の写真は CANDIDATE を付けない
            if full(): print("::warning::"+full(),flush=True)
            sys.exit(0)
        time.sleep(30)
    print("::error::モデルを受け取れませんでした。"+(full() or "iCloud に届いていないか、つながりにくいようです")+"。無い物: "+"、".join(sorted(want-got)),flush=True); sys.exit(1)
