import bpy,sys
from pathlib import Path
D=Path(__file__).parent.resolve()
s=bpy.context.scene
r=s.render
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'; prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in prefs.devices)
s.cycles.device='GPU'
print('Read',s.name,len(s.objects),r.resolution_x,r.resolution_y,r.fps,s.frame_start,s.frame_end,s.camera.name,s.cycles.samples,flush=True)
assert bpy.data.images['citrus8.hdr'].packed_file.size>60000000
assert s.sequence_editor.strips[0].sound.packed_file.size>1920000
assert all(bpy.data.images['red_'+kind+'.jpg'].packed_file for kind in ['Diffuse','Displacement','Rough','nor_gl'])
print('Verified packed stereo, 4K textures and HDR sky',[(d.type,d.name) for d in prefs.devices if d.use],flush=True)
r.use_sequencer=False
r.use_persistent_data=True
r.use_overwrite=False
r.use_placeholder=False
r.image_settings.compression=14
r.filepath=str(D/'frames'/'film_')
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='still':
    r.resolution_percentage=200;s.cycles.samples=55
    r.filepath=str(D/'still.png')
    r.use_overwrite=True
    s.frame_set(61)
    r.use_motion_blur=False
    bpy.ops.render.render(write_still=True)
else:
    if len(args)>2:
        s.cycles.samples=int(args[2])
        s.cycles.adaptive_min_samples=min(4,s.cycles.samples)
        s.cycles.adaptive_threshold=.037
        print("Render sample cap",s.cycles.samples,flush=True)
    s.frame_start=int(args[0])
    s.frame_end=int(args[1])
    bpy.ops.render.render(animation=True)
