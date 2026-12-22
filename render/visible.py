"""隣の部屋のカメラに住人が映るかを、今のモデルで実際に撮って調べる: python render/visible.py <出力> <モデル> <i/n>
住人がいる絵といない絵を小さく撮り、差のある画素の割合を書く。結果を見て scenes.json の <カメラ>_x_<場所>_<行動>_<明かり> を決める。"""
import sys,os,json,time
OUT,MODEL,PART=sys.argv[1:4]; i,n=map(int,PART.split("/")); sys.argv=["x",OUT,"-",MODEL]; os.environ["PCT"]="50"
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import shoot,bpy,numpy as np
NEXT={"c1":["c2","c3"],"c2":["c1","c4"],"c3":["c1","c2"],"c4":["c2","c5"],"c5":["c4"]}
A=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"scenes.json"))); T=[]
for s,j in A.items():
    p=s[:2]
    if "_x_" in s or not j["res"] or p not in NEXT or "_stare_" in s: continue
    T+=[(f"{c}_x_{s}",{**j,"cam":"CAM0"+c[1]}) for c in NEXT[p]]
shoot.S.cycles.samples=12; R={}
def shot(name):
    shoot.S.render.filepath=f"{OUT}/{name}.png"; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(f"{OUT}/{name}.png"); a=np.array(im.pixels[:],dtype=np.float32).reshape(im.size[1],im.size[0],-1)[...,:3]; bpy.data.images.remove(im); return a
for name,j in sorted(T)[i::n]:
    if shoot.D.objects.get(j["cam"]) is None: continue
    shoot.setup(j); a=shot(name); shoot.vis("RESIDENT",False); b=shot("_off"); d=np.abs(a-b).max(2); g=b.max(2)+.04
    R[name]=[round(float((d>.1).mean()*100),2),round(float((d/g>.35).mean()*100),2),name in A]; print("done",name,*R[name],flush=True)
os.path.exists(f"{OUT}/_off.png") and os.remove(f"{OUT}/_off.png"); json.dump(R,open(f"{OUT}/visible-{i}.json","w"))
