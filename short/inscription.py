"""South pishtaq. Reconstructed lettering from verified passages, not a facsimile.

Reading order and corner verses after Michael D. Calabria, The Language of the
Taj Mahal (Bloomsbury), pp. 77–79, 105–106. Word divisions at turns approximate.
https://www.bloomsbury.com/uk/language-of-the-taj-mahal-9780755637850/
Arabic source https://api.quran.com/api/v4/quran/verses/uthmani?chapter_number=36
and chapter_number=81. Amiri Quran by the Amiri Project, SIL OFL 1.1.
https://github.com/google/fonts/tree/main/ofl/amiriquran
"""
from pathlib import Path
import bpy
import numpy as np

def add_inscription(*, heavier=True):
    c=bpy.data.collections.new("South portal | Quranic inlay")
    bpy.context.scene.collection.children.link(c)
    mat=bpy.data.materials.new("Polished dark stone | inscription")
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    bs=nodes.get("Principled BSDF")
    bs.inputs['Roughness'].default_value=.34
    tc=nodes.new("ShaderNodeTexCoord")
    noise=nodes.new("ShaderNodeTexNoise")
    noise.inputs['Scale'].default_value=39
    noise.inputs['Detail'].default_value=4
    ramp=nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=(.004,.003,.003,1)
    ramp.color_ramp.elements[1].color=(.034,.029,.025,1)
    link(tc.outputs['Object'],noise.inputs['Vector'])
    link(noise.outputs['Fac'],ramp.inputs['Fac'])
    link(ramp.outputs['Color'],bs.inputs['Base Color'])
    tc.location=(-900,300)
    noise.location=(-690,300)
    ramp.location=(-450,300)
    archive='stone.npz' if heavier else 'panels.npz'
    with np.load(Path(__file__).parent/'inscription_data'/archive) as data:
        for i in range(6):
            if i<3: label,y,a,b,lo,hi,base='Ya Sin 36.1–21',-.057,7.95,8.75,.62,26.06,26.14
            else: label,y,a,b,lo,hi,base='Al-Takwir 81',4.943,3.44,3.92,.52,9.96,10.04
            u,v=data[f'v{i}'].T
            if i%3==0: x,z,side=a+(b-a)*v,hi-(hi-lo)*u,'rising'
            elif i%3==1: x,z,side=b*(2*u-1),base+(b-a)*v,'lintel'
            else: x,z,side=-b+(b-a)*(1-v),lo+(hi-lo)*u,'descending'
            mesh=bpy.data.meshes.new(label+' | '+side)
            mesh.from_pydata(np.column_stack((x,np.full_like(x,y),z)).tolist(),[],data[f'f{i}'].tolist())
            mesh.materials.append(mat)
            mesh.update()
            ob=bpy.data.objects.new(mesh.name,mesh)
            c.objects.link(ob)
    return c
