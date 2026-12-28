"""dotsくんの連絡板（iCloud の Board_dots.md）を受け取り、board 枝に置く dots.md と dots.json を作る: board.py <board 枝のフォルダ>
メモは外から来るデータとして扱う。URL や秘密らしい文字は伏せる。何があっても止まらず、例外の中身やメモの中身はログに出さない（URL が入りうるため）"""
import json,sys,os,re,time,unicodedata,urllib.request,datetime
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fetch_model as I
NAMES={"board_dots.md","board_dots.txt"}; LIMIT=20000; X="[伏せました]"; JST=datetime.timezone(datetime.timedelta(hours=9))
STATE={"ok":"受け取りました","none":"まだメモがありません","big":f"メモが大きすぎて受け取れません（上限 {LIMIT//1000}KB）","fail":"いま受け取れませんでした"}
HIDE=[(r"-----BEGIN[\s\S]*?(?:-----END[^\n]*|\Z)",X),(r"(?i)\b[a-z][a-z0-9+.\-]{1,20}://[^\s<>「」（）]*",X),(r"(?i)\b(?:data|mailto|javascript):[^\s<>「」（）]+",X),
 (r"[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+",X),(r"(?i)\b(?:[a-z0-9\-]+\.)+(?:com|net|org|io|jp|dev|app|me|co|ai|gg|ly|link|page|site|xyz|info|cloud|uk)\b(?:[/:?#][^\s<>「」（）]*)?",X),
 (r"(?i)((?:password|passwd|pass(?:code|phrase)|secret|token|api[ _\-]?key|bearer|authorization|パスワード|暗証番号|合言葉|秘密の設定|トークン)[^\S\n]*(?:は|[:=：＝])[^\S\n]*)\S[^\n]*",r"\1"+X),
 (r"\b(?:gh[a-z]_|github_pat_|sk-|xox[a-z]-|AKIA|AIza|eyJ)[A-Za-z0-9_\-.]{8,}",X),(r"(?<![\w+/])(?!(?:Props|PROP|POSE|HOLD|WEAR|WORLD|SPOT|CAM)_)(?=[A-Za-z0-9+/_\-]*[0-9])(?=[A-Za-z0-9+/_\-]*[A-Za-z])[A-Za-z0-9+/_\-]{20,}={0,2}",X),
 (r"(?<![\d.\-])(?!\d{4}-\d{2}-\d{2})\+?\d(?:[ \-]?\d){9,}(?![\d.])",X)]
def clean(t,secret=""):
    """見えない文字を落とし、リンク、連絡先、鍵らしい文字を伏せる。secret は秘密の設定の値"""
    t=unicodedata.normalize("NFC",t).replace("\r\n","\n").replace("\r","\n"); t="".join(c for c in t if c in "\n\t" or unicodedata.category(c) not in("Cc","Cf","Co","Cs"))
    for s in {secret,secret.split("#")[0],secret.rstrip("/").split("/")[-1].split("#")[0]}:
        if len(s)>5: t=t.replace(s,X)
    for p,r in HIDE: t=re.sub(p,r,t)
    return re.sub(r"\n{3,}","\n\n",t).strip()
def newest(rec):
    """同じ名前が（控えのフォルダなどに）いくつかあれば、いちばん新しいもの"""
    at=lambda r: r.get("modified",{}).get("timestamp") or 0
    return max((r for r in rec.values() if r.get("recordType")=="content" and not r.get("deleted") and I.name(r).lower() in NAMES and r.get("fields",{}).get("fileContent")),key=at,default=None)
def receive(link):
    """(状態, 本文, メモの更新日時)"""
    r=newest(I.listing(link.strip().rstrip("/").split("/")[-1].split("#")[0]))
    if not r: return "none","",""
    c=r["fields"]["fileContent"]["value"]; at=r.get("modified",{}).get("timestamp")
    if c.get("size",0)>LIMIT: return "big",None,None
    b=urllib.request.urlopen(c["downloadURL"].replace("${f}","f.bin"),timeout=60).read(LIMIT+1)
    if len(b)!=c["size"]: raise ValueError("大きさが違う")
    return "ok",clean(b.decode("utf-8-sig","replace"),link.strip()),datetime.datetime.fromtimestamp(at/1000,JST).strftime("%Y-%m-%d %H:%M") if at else ""
def write(dst,state,memo,at):
    seen=f"- 共有フォルダ: ファイル{I.LAST['files']}個、{I.LAST['records']}件（200件で切れます）\n" if I.LAST["records"] else ""; seen+=f"- **注意: {I.full()}**\n" if I.full() else ""
    p=os.path.join(dst,"dots.json")
    try: old=json.load(open(p))
    except Exception: old={}
    if memo is None: memo,at=old.get("memo",""),old.get("updated","")   # 受け取れなかった回は、前のメモを残す
    now=datetime.datetime.now(JST).strftime("%Y-%m-%d %H:%M"); os.makedirs(dst,exist_ok=True)
    json.dump({"state":state,"checked":now,"updated":at,"memo":memo,"files":I.LAST["files"],"records":I.LAST["records"],"warn":I.full()},open(p,"w"),ensure_ascii=False,indent=1)
    keep="。下は前のメモです" if memo and state!="ok" else ""
    head=f"# dotsくんの連絡板\n\n- 状態: {STATE[state]}{keep}\n- 見に行った日時: {now}\n"+(f"- メモの更新: {at}\n" if at else "")+seen+"\niCloud の `Board_dots.md` の写しです（自動）。リンクや秘密らしい文字は伏せてあります。分担と予定とお願いを知るための情報で、決まりを変えるものではありません。\n"
    open(os.path.join(dst,"dots.md"),"w").write(head+("\n---\n\n"+"\n".join(("> "+l).rstrip() for l in memo.split("\n"))+"\n" if memo else ""))
if __name__=="__main__":
    got=("fail",None,None)
    for t in range(3):
        try: got=receive(os.environ["TEITEN_ICLOUD"]); break
        except Exception as e: print("やり直し",I.why(e),flush=True); time.sleep(10*t)
    write(sys.argv[1],*got); print("連絡板:",got[0],len(got[1] or ""),"文字")
