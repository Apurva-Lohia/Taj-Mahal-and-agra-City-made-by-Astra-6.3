import bpy,sys,math
from mathutils import Vector
from pathlib import Path
p=Path(__file__).resolve().parent
sc=bpy.context.scene
for c in bpy.data.collections:
    if c.name.startswith(('01 ','02 ')):
        for o in c.objects: print('item',o.name,o.type,tuple(round(x,2) for x in o.location),len(o.data.polygons) if o.type=='MESH' else '',flush=True)
    elif not c.name.startswith(('03 ','04 ','09 ')): c.hide_render=True
sc.timeline_markers.clear()
sc.frame_set(1)
sys.path.insert(0,str(p.parent))
if 'new' in sys.argv:
    import mausoleum
    mausoleum.add_detail()
cam=next(o for o in sc.objects if o.name.startswith('01 ') and o.type=='CAMERA')
sc.camera=cam
cam.location=(125,260,1)
cam.rotation_euler=(Vector((0,0,36))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=64
sc.render.resolution_percentage=100
sc.render.resolution_x=1540;sc.render.resolution_y=905
sc.render.use_sequencer=False
sc.render.image_settings.file_format='PNG'
sc.render.filepath=str(p/('new.png' if 'new' in sys.argv else 'orig.png'))
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
sc.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
sc.cycles.samples=8
sc.cycles.max_bounces=3
sc.cycles.diffuse_bounces=1
sc.cycles.denoiser='OPTIX'
bpy.ops.render.render(write_still=True)
