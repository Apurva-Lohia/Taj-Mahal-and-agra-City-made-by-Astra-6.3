import bpy
from mathutils import Vector
import sys, time
from pathlib import Path
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from people import build_people
bpy.ops.wm.read_factory_settings(use_empty=True)
t=time.time()
s=bpy.context.scene
c=build_people()
print('Duration:',time.time()-t,'ob',len(c.objects),'tris',sum(len(o.data.loop_triangles) for o in c.objects if o.type=='MESH'),flush=True)
print('Keys',[(k.name,k.frame) for k in bpy.data.shape_keys[0].key_blocks],flush=True)
bpy.ops.mesh.primitive_plane_add(size=1000,location=(0,0,.15))
w=bpy.data.materials.new('Temporary')
w.diffuse_color=(.26,.198,.128,1)
bpy.context.object.data.materials.append(w)
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object;sun.data.energy=4.1;sun.rotation_euler=(-.31,1,0);sun.data.color=(1,.795,.56)
s.world=bpy.data.worlds.new('Test')
s.world.color=(.39,.49,.64)
bpy.ops.object.camera_add(location=(4.1,13,1.9))
cam=s.camera=bpy.context.object
s.render.engine='CYCLES'
s.cycles.samples=3;s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.render.resolution_x=790
s.render.resolution_y=542
for frame,where in [(1,'pair'),(64,'pair'),(87,'side'),(97,'garden')]:
    s.frame_set(frame)
    if where=='pair':
        center=Vector((-5.07,-314.76+(frame-1)*.0346,1.15))
        cam.location=center+Vector((.27,-5.7,.49))
    if where=='side':
        center=Vector((-5.07,-314.76+(frame-1)*.0346,1.15))
        cam.location=center+Vector((4.78,3.21,.51))
    if where=='garden':
        center=Vector((6.56,-310.69,.88))
        cam.location=center+Vector((-4.81,-2.91,.55))
    cam.data.lens=56
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(out/(where+str(frame)+'.png'))
    bpy.ops.render.render(write_still=True)
