"""街に置く形 Town_○○.blend を iCloud から受け取る: fetch_town.py <出力>。無くても、受け取れなくても、止めない（例外の中身には URL が入りうるので出さない）"""
import sys,os,re,urllib.request
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fetch_model as I
PART=re.compile(r"^Town_[\w\-]{1,60}\.blend$"); SIZE=12e6; COUNT=30
def main(out):
    os.makedirs(out,exist_ok=True); L={}
    try: rec=I.listing(os.environ["TEITEN_ICLOUD"].strip().rstrip("/").split("/")[-1].split("#")[0])
    except Exception as e: print("街の形: 受け取れません",type(e).__name__); return
    for r in sorted(rec.values(),key=lambda r: r.get("modified",{}).get("timestamp") or 0):   # 同じ名前は、いちばん新しいもの
        if r.get("recordType")=="content" and not r.get("deleted") and PART.match(I.name(r)): L[I.name(r)]=r["fields"].get("fileContent",{}).get("value") or {}
    for n,c in sorted(L.items())[:COUNT]:
        if not 0<c.get("size",0)<=SIZE: print("街の形: 大きすぎます",n); continue
        try:
            p=os.path.join(out,n); urllib.request.urlretrieve(c["downloadURL"].replace("${f}","f.bin"),p)
            if os.path.getsize(p)!=c["size"]: os.remove(p); print("街の形: 途中で切れました",n)
            else: print("街の形: 受け取り",n,c["size"])
        except Exception as e: os.path.exists(p) and os.remove(p); print("街の形: 受け取れません",n,type(e).__name__)
    print("街の形:",len(L),"個")
if __name__=="__main__": main(sys.argv[1])
