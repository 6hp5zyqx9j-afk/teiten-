# iCloud の共有フォルダから、最新のモデルを受け取る。リンクは秘密の設定 TEITEN_ICLOUD から読む（ログには出さない）
import json,sys,os,re,base64,urllib.request,urllib.parse
def post(url,body):
    r=urllib.request.Request(url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","Origin":"https://www.icloud.com"})
    return json.load(urllib.request.urlopen(r,timeout=90))
def listing(sid):
    x=post("https://ckdatabasews.icloud.com/database/1/com.apple.cloudkit/production/public/records/resolve",{"shortGUIDs":[{"value":sid}]})["results"][0]
    a=x["anonymousPublicAccess"]; q=urllib.parse.urlencode({"publicAccessAuthToken":a["token"]}); z=x["zoneID"]; tok=None; rec={}
    while True:
        b={"zoneID":z}; 
        if tok: b["syncToken"]=tok
        d=post(f"{a['databasePartition']}/database/1/com.apple.clouddocs/production/shared/changes/zone?{q}",{"zones":[b]})["zones"][0]
        for r in d["records"]: rec[r["recordName"]]=r
        tok=d["syncToken"]
        if not d.get("moreComing"): break
    return rec
def name(r):
    f=r.get("fields",{}); v=f.get("encryptedBasename",{}).get("value","")
    try: v=base64.b64decode(v).decode()
    except Exception: pass
    e=f.get("extension",{}).get("value"); return v+("."+e if e else "")
if __name__=="__main__":
    sid=os.environ["TEITEN_ICLOUD"].strip().rstrip("/").split("/")[-1].split("#")[0]; out=sys.argv[1]; os.makedirs(out,exist_ok=True); want={"Apartment_201.blend","Resident.blend"}; memo="Additions.json"; got=set(); part=re.compile(r"^Props_[\w\-]{1,60}\.(blend|json)$")   # Props_○○.blend / .json は、あとから足した小物だけの小さいファイル（12MBまで、40個まで）
    for t in range(4):
        try:
            for r in listing(sid).values():
                n=name(r)
                if r.get("recordType")!="content" or r.get("deleted") or (n not in want|{memo} and not (part.match(n) and len(got)<43)) or n in got or r.get("fields",{}).get("fileContent",{}).get("value",{}).get("size",0)>(200000 if n.endswith(".json") else 4e8 if n in want else 12e6): continue
                c=r["fields"]["fileContent"]["value"]; p=os.path.join(out,n); urllib.request.urlretrieve(c["downloadURL"].replace("${f}","f.bin"),p)
                if os.path.getsize(p)==c["size"]: got.add(n); print("受け取り",n,c["size"])
        except Exception as e: print("やり直し",type(e).__name__)   # 例外の中身には URL が入りうるので出さない
        if got>=want: sys.exit(0)
        import time; time.sleep(30)
    sys.exit("モデルを受け取れませんでした")
