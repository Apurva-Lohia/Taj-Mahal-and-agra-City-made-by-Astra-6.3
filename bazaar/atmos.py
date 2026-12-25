# Optical depth for distant surfaces without a city-sized volume.
import random
src=(root/'gateway/light.py').read_text(encoding='utf8')
src=src[src.index('def mist():'):].replace('12,520,0,.143','28,2750,0,.61').replace('0,67,1,.26','0,185,1,.42').replace('-114,154','-830,770')
exec(src,globals())
fog_all()
for mat in bpy.data.materials:
    if mat.node_tree and any(n.type=='GROUP' and n.node_tree and 'Mist in the garden' in n.node_tree.name for n in mat.node_tree.nodes):
        mat.cycles.emission_sampling='NONE'
# Pigeons lifting over the roofs, each with actively flapping wings.
rng=random.Random(122)
mat=bpy.data.materials.new('Roof pigeons');mat.diffuse_color=(.08,.065,.057,1)
for j in range(24):
    body=bpy.data.objects.new('Flight',None);coll.objects.link(body)
    x,y,z=-408+rng.uniform(-22,18),-458+rng.uniform(-9,22),rng.uniform(40,57)
    for f in [1199,1324]:
        u=(f-1199)/125;body.location=(x+61*u,y+14*u,z+10*u);body.keyframe_insert('location',frame=f)
    for sign in (-1,1):
        m=bpy.data.meshes.new('Pinions')
        m.from_pydata([(-.16,0,0),(.17,0,0),(.055,sign*.18,.045),(-.06,sign*.36,-.03),(-.08,sign*.18,.018),(-.25,0,-.025)],[],[(0,1,2,3,4),(0,4,5)])
        m.materials.append(mat)
        ob=bpy.data.objects.new('Pinions',m);coll.objects.link(ob);ob.parent=body
        for f in range(1199,1325):
            ob.rotation_euler.x=sign*(.31+.61*sin(f*1.18+j)*(.6+.4*cos(f*.13+j)))
            ob.keyframe_insert('rotation_euler',frame=f)
