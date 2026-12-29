"""入れる建物1軒と、まわりの街を、Blender のファイルにして渡す: python town/watasu.py 出力先 西,南 [半径]
   出力: machi.blend（まとまり「街」= その家の無い街、「家」= 扉と窓の穴を空けた外の形、「扉」、「硝子」）と、ie.json（間取りを作るための数）
   たくさんの建物を使うときは ireru.py を直接呼ぶ"""
import sys,os,math,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
import city,kit,build as B,doboku,ireru
def main(out,x,y,rad):
    C=sorted((l for l in city.chizu()["敷地"] if l["use"] in("家","店") and "r" in l and math.dist(l["r"][:2],(x,y))<60),key=lambda l:math.dist(l["r"][:2],(x,y))); l,h=next((l,h) for l in C for h in(ireru.shell(l),) if h); X,Y=l["r"][:2]; key=city.key(X,Y)
    col=lambda n:(lambda c:(bpy.context.scene.collection.children.link(c),c)[1])(bpy.data.collections.new(n)); T=col("街"); T.name="TOWN"; M=B.tile(*key,3,omit={l["s"]}); doboku.pad(M,l,3); T.objects.link(bpy.data.objects.new("地面と街",B.solid(M,"地面と街")))
    for name in("家","扉","硝子"): Q=ireru.into(kit.Mesh(),h[name]); Q.L=3; col(name).objects.link(bpy.data.objects.new(name,B.solid(Q,name)))
    for o in list(T.objects):                                                # 半径の外の細かい物は渡さない
        if o.name!="地面と街" and math.dist(o.location[:2],(X,Y))>rad: bpy.data.objects.remove(o)
    J=dict(h["J"],apaato=dict(zip(("x","y"),city.place("梨くんのアパート"))),tile=list(key)); os.makedirs(out,exist_ok=True); json.dump(J,open(out+"/ie.json","w"),ensure_ascii=False,indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out)+"/machi.blend",compress=True); print(json.dumps({k:J[k] for k in("id","kind","W","D","floors","open")},ensure_ascii=False)); return J
if __name__=="__main__": bpy.ops.wm.read_factory_settings(use_empty=True); main(sys.argv[1],*map(float,sys.argv[2].split(",")),float(sys.argv[3]) if len(sys.argv)>3 else 70)
