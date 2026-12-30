# ますを、写さずに全部組み立ててみる（こわれる所さがし）
import os; TOWN=os.environ.get("TOWN_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","town")
import sys,os,time,traceback; sys.path.insert(0,TOWN); os.environ.setdefault("TOWN_PARTS","model")
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import city,build as B,share,types; share.put=lambda *a,**k: types.SimpleNamespace(scale=[1,1,1],location=[0,0,0],rotation_euler=[0,0,0]); import kusa,parts; kusa.put=lambda *a,**k:None; kusa.tuft=lambda *a,**k:None; parts.on=parts.put=lambda *a,**k:None;  k,n=int(sys.argv[1]),int(sys.argv[2]); T=[(a,b) for a in range(-8,8) for b in range(-8,8)]; T.sort(key=lambda t:(t[0]-2)**2+(t[1]+1)**2); T=T[:int(sys.argv[3])][k::n]; t=time.time(); bad=0
for a,b in T:
    try: M=B.tile(a,b,3); q=[m for m in M.v if m not in B.C]; q and print(a,b,"材質が無い",q)
    except Exception as e: bad+=1; print(a,b,repr(e),traceback.format_exc().splitlines()[-4:-1])
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
print("終わり",len(T),"だめ",bad,round(time.time()-t))
