"""rooms/ に置かれた改良（1つの .py に improve()）を、名前の順に部屋へかける。失敗したら、その1つだけ理由を残して先へ進む"""
import bpy,sys,os,glob,runpy
HERE=os.path.dirname(os.path.abspath(__file__))
def improve(PARTS):
    if HERE not in sys.path: sys.path.insert(0,HERE)
    for f in sorted(glob.glob(os.path.join(HERE,"..","rooms","*.py"))):
        n="rooms/"+os.path.basename(f)[:-3]; o0=set(bpy.data.objects)
        try: PARTS[n]=str(runpy.run_path(f,run_name="rooms")["improve"]() or "済")[:300]
        except BaseException as e:
            for o in [o for o in bpy.data.objects if o not in o0]: bpy.data.objects.remove(o,do_unlink=True)
            PARTS[n]="失敗: "+type(e).__name__+" "+str(e)[:200]
