"""モデルの中の物の位置や材質を調べる: python render/inspect_model.py <モデル> 名前 名前 ...（コレクション名）"""
import bpy,sys
from mathutils import Vector
R=sys.argv[1].rstrip("/")+"/"
def show(c):
    print("INFO ##",c.name)
    for o in c.all_objects:
        p=[o.matrix_world@Vector(b) for b in o.bound_box]; lo=[round(min(q[i] for q in p),3) for i in range(3)]; hi=[round(max(q[i] for q in p),3) for i in range(3)]
        print("INFO",o.name,o.type,lo,hi,"rot",[round(x,2) for x in o.matrix_world.to_euler()],"v",len(o.data.vertices) if o.type=="MESH" else "",[m.name for m in o.data.materials if m] if o.type=="MESH" else "","mod",[m.type for m in o.modifiers])
        if o.type=="MESH":
            for m in o.data.materials:
                if m and m.name not in seen and m.node_tree:
                    seen.add(m.name); b=next((n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None)
                    print("INFO    材質",m.name,[(n.type,n.image.name if n.type=="TEX_IMAGE" and n.image else "") for n in m.node_tree.nodes][:24],b and [(k,[round(x,2) for x in b.inputs[k].default_value][:3] if k=="Base Color" else round(b.inputs[k].default_value,2),b.inputs[k].is_linked) for k in("Base Color","Roughness","Subsurface Weight","Specular IOR Level","Coat Weight","Normal") if k!="Normal"])
seen=set(); want=sys.argv[2:]
for f in("Apartment_201.blend","Resident.blend"):
    bpy.ops.wm.open_mainfile(filepath=R+f,load_ui=False,use_scripts=False)
    st=[bpy.context.view_layer.layer_collection]
    while st: x=st.pop(); x.exclude=False; x.hide_viewport=False; x.collection.hide_viewport=False; st+=list(x.children)
    bpy.context.view_layer.update()
    for n in want:
        if n[0]=="~":   # 名前の一部で物を探す
            for o in bpy.data.objects:
                if n[1:] in o.name: print("INFO 物",o.name,o.type,[c.name for c in o.users_collection],"親",o.parent and o.parent.name,"原点",[round(x,3) for x in o.matrix_world.translation],"大きさ",[round(x,3) for x in o.dimensions],"rot",[round(x,2) for x in o.matrix_world.to_euler()],"driver",bool(o.animation_data))
            print("INFO コレクション",n,[c.name for c in bpy.data.collections if n[1:] in c.name]); continue
        c=bpy.data.collections.get(n)
        if c and (f[0]=="A" or n=="RESIDENT"): show(c)
        elif f[0]=="R" and n=="BODY":
            for o in bpy.data.objects:
                if o.type=="MESH" and o.data.shape_keys: print("INFO 体",o.name,[k.name for k in o.data.shape_keys.key_blocks],[c.name for c in o.users_collection],[round(x,2) for x in o.dimensions],len(o.data.vertices),[m.name for m in o.data.materials]); 
                if o.type=="MESH" and o.data.shape_keys:
                    for m in o.data.materials:
                        for n2 in m.node_tree.nodes: print("INFO   node",n2.type,n2.name,n2.image.name if n2.type=="TEX_IMAGE" and n2.image else "",[(i.name,round(i.default_value,3)) for i in n2.inputs if i.type=="VALUE"][:8])
                        for l in m.node_tree.links: print("INFO   link",l.from_node.name,l.from_socket.name,"->",l.to_node.name,l.to_socket.name)
