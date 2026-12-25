import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
scene=bpy.context.scene
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
scene.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
args=sys.argv[sys.argv.index('--')+1:]
if 'outputs' in bpy.data.filepath:
    print('Verify',scene.name,len(scene.objects),scene.camera.name,scene.frame_end,scene.render.fps,'packed audio',bpy.data.sounds[0].packed_file.size,flush=True)
    scene.render.resolution_x=2000
    scene.render.resolution_y=1350
scene.render.resolution_percentage=int(args[0])
scene.cycles.samples=int(args[1])
if 'Akbarabad' in scene.name:
    scene.timeline_markers.clear()
    scene.frame_set(1)
    scene.render.use_persistent_data=True
for shot in args[2:]:
    if shot.startswith('walk'):
        scene.camera=next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith('06'))
        scene.render.use_persistent_data=True
        scene.render.resolution_x=1920;scene.render.resolution_y=1080
        scene.cycles.max_bounces=3
        scene.cycles.diffuse_bounces=1
        scene.cycles.denoiser='OPTIX'
        scene.render.filepath=str(root/'work'/'film'/'walk_')
        _,first,last,step=shot.split('-')
        scene.frame_start=int(first);scene.frame_end=int(last);scene.frame_step=int(step)
        scene.render.use_overwrite=False
        bpy.ops.render.render(animation=True)
        continue
    scene.camera=next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith(shot))
    scene.render.filepath=str(root/'work'/(shot+'.png'))
    bpy.ops.render.render(write_still=True)
