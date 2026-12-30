# 試し撮りの機械と同じ部品だけで、1ます建てる
import os; TOWN=os.environ.get("TOWN_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","town")
import sys,importlib.abc
class No(importlib.abc.MetaPathFinder):
    def find_spec(s,n,p,t=None):
        if n.split(".")[0] in("shapely","numba","scipy","networkx","pandas","matplotlib"): raise ModuleNotFoundError("無い部品 "+n)
sys.meta_path.insert(0,No()); sys.path.insert(0,TOWN)
import kit,build as B
for t in [tuple(map(int,a.split(","))) for a in sys.argv[1:]]: print(t,sum(len(f) for f in B.tile(*t,3).f.values()))
