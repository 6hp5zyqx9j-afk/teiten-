# 試し撮りの機械に無い部品を使っていないか（bpy opencv pillow numpy だけで動くか）
import os; TOWN=os.environ.get("TOWN_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","town")
import sys,importlib.abc
class No(importlib.abc.MetaPathFinder):
    def find_spec(s,n,p,t=None):
        if n.split(".")[0] in("shapely","numba","scipy","networkx","pandas","matplotlib"): raise ModuleNotFoundError("無い部品 "+n)
sys.meta_path.insert(0,No()); sys.path.insert(0,TOWN); import glob,os,importlib
import kit
for f in sorted(glob.glob(TOWN+"/*.py")):
    n=os.path.basename(f)[:-3]
    if n in("look","changed","check"): continue
    importlib.import_module(n)
import re
B=[(f,m) for f in glob.glob(TOWN+"/**/*.py",recursive=True) if "/keikaku/" not in f and "/sekai/" not in f and "/kanji/" not in f and "/machi/" not in f for m in re.findall(r"(?:from|import)\s+(shapely|numba|scipy|networkx|pandas|matplotlib)",open(f).read())]      # 関数の中の import も見る
print("無い部品",B) if B else print("部品よし")
