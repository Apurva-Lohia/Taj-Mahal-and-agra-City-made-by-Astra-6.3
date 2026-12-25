import bpy
import sys
from pathlib import Path
from mathutils import Vector
out=Path(__file__).parent
sys.path.insert(0,str(out.parent))
import boat
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
base=boat.build_boat()
print('Triangles:',sum(len(o.data.loop_triangles) for o in s.objects if o.type=='MESH'))
bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,0))
w=bpy.data.materials.new('Temporary')
w.diffuse_color=(.094,.154,.173,1)
bpy.context.object.data.materials.append(w)
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object;sun.data.energy=4;sun.rotation_euler=(-.5,.93,0)
s.world=bpy.data.worlds.new('Test')
s.world.color=(.54,.55,.63)
bpy.ops.object.camera_add(location=(4.1,13,1.9))
cam=s.camera=bpy.context.object;cam.data.lens=42
cam.rotation_euler=(Vector((0,0,1))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES'
s.cycles.samples=5;s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.render.resolution_x=1000
s.render.resolution_y=400
for frame in [22,7,43]:
    s.frame_set(frame)
    if frame!=22:
        cam.location=(-1.05,5.1,1.2)
        cam.data.lens=43
        cam.rotation_euler=(Vector((-2.33,0,.91))-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(out/('frame%d.png'%frame))
    bpy.ops.render.render(write_still=True)
