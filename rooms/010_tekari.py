"""つるっとした面のてかりに、拭き跡のようなむらを入れる。CG に見える一番の原因は、どこも同じようにてかること。部屋の改良の見本"""
import bpy
KEYS=("プラ","塗装","樹脂","ステンレス","アルミ","琺瑯","タイル","ニス","塗膜","エボナイト","象牙","陶","釉","焼付")
def improve():
    n=0
    for m in bpy.data.materials:
        if not m.use_nodes or not any(k in m.name for k in KEYS): continue
        t=m.node_tree; b=next((x for x in t.nodes if x.type=="BSDF_PRINCIPLED"),None)
        if not b or b.inputs["Roughness"].is_linked: continue
        r=b.inputs["Roughness"].default_value
        if not .05<r<.75: continue
        g=t.nodes.new("ShaderNodeNewGeometry"); q=t.nodes.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value=11; q.inputs["Detail"].default_value=5; q.inputs["Distortion"].default_value=1.2
        k=t.nodes.new("ShaderNodeMapRange"); k.inputs["From Min"].default_value=.32; k.inputs["From Max"].default_value=.68; k.inputs["To Min"].default_value=max(.03,r*.72); k.inputs["To Max"].default_value=min(.95,r*1.38)
        t.links.new(g.outputs["Position"],q.inputs["Vector"]); t.links.new(q.outputs[0],k.inputs[0]); t.links.new(k.outputs[0],b.inputs["Roughness"]); n+=1
    return f"{n} 種類の材質"
