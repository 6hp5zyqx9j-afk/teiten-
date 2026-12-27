"""goods/ に置かれた小物の作り方（1つの .py に RULES と build()）を読んで、PROP_○○ を作る。
   どれかが壊れていても撮影は止めない。その1つだけを取り消して、理由を report.json に残す"""
import bpy,sys,os,glob,json,runpy
HERE=os.path.dirname(os.path.abspath(__file__)); DIR=os.path.join(HERE,"..","goods"); LIMIT=150000
def read(f): return runpy.run_path(f,run_name="goods")
def build(R,PARTS):
    D=bpy.data
    if HERE not in sys.path: sys.path.insert(0,HERE)
    for f in glob.glob(R+"Props_goods-*.json"): os.remove(f)
    for f in sorted(glob.glob(os.path.join(DIR,"*.py"))):
        n=os.path.basename(f)[:-3]; c0=set(D.collections); o0=set(D.objects)
        try:
            M=read(f); rules=M["RULES"]; want={x if x.startswith("PROP_") else "PROP_"+x for r in rules for x in(r.get("stages") or [r["name"]])}; clash=want&{c.name for c in c0}
            if clash: raise ValueError("同じ名前がもうあります: "+"、".join(sorted(clash)))
            M["build"](); new=[c for c in D.collections if c not in c0]; made=[o for o in D.objects if o not in o0]
            if {c.name for c in new}!=want: raise ValueError(f"RULES の名前と、作られたコレクションが違います: {sorted(want)} / {sorted(c.name for c in new)}")
            for o in made:
                if o.type not in("MESH","CURVE","EMPTY"): raise ValueError("使えない種類の物: "+o.type)
                if not any(c in new for c in o.users_collection): raise ValueError("PROP_ の外に置かれた物: "+o.name)
            dg=bpy.context.evaluated_depsgraph_get(); dg.update(); tri=0
            for o in made:
                if o.type=="EMPTY": continue
                e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); tri+=len(m.loop_triangles); e.to_mesh_clear()
            if tri>LIMIT: raise ValueError(f"三角形が多すぎます: {tri}")
            json.dump({"additions":rules},open(R+f"Props_goods-{n}.json","w"),ensure_ascii=False); PARTS["goods/"+n]=sorted(want)
        except BaseException as e:
            for o in [o for o in D.objects if o not in o0]: D.objects.remove(o,do_unlink=True)
            for c in [c for c in D.collections if c not in c0]: D.collections.remove(c)
            PARTS["goods/"+n]="作れません: "+type(e).__name__+" "+str(e)[:200]
