import bpy, math, sys, time, ctypes
from math import radians, sin, cos, atan2, sqrt
from pathlib import Path
home=Path(__file__).resolve().parent
root=home.parent
sys.path.insert(0,str(home))
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='03  |  The south portal'
coll=scene.collection
r=scene.render
r.resolution_x=1920
r.resolution_y=1080
r.resolution_percentage=100
r.fps=24
r.engine='CYCLES'
r.use_persistent_data=True
r.use_motion_blur=True
r.motion_blur_shutter=.35
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.compression=12
scene.frame_start=313
scene.frame_end=480
scene.world=bpy.data.worlds.new('Morning  /  Agra')
exec((root/'gateway'/'light.py').read_text(encoding='utf-8').split('def stonework')[0])
sun=next(o for o in scene.objects if o.type=='LIGHT')
sun.data.energy=8.9
sun.data.angle=radians(1.1)
sun.data.color=(1,.747,.506)
sun.location=(270,-104,112)
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
import portal
portal.add_portal()
if 'bare' not in args:
    import inscription
    inscription.add_inscription()
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.43
def camera(name,start):
    data=bpy.data.cameras.new(name)
    data.clip_start=.035
    data.clip_end=1200
    data.dof.use_dof=True
    data.dof.aperture_fstop=9
    data.dof.aperture_blades=9
    obj=bpy.data.objects.new(name,data)
    coll.objects.link(obj)
    scene.timeline_markers.new(name,frame=start).camera=obj
    return obj
wide=camera('South facade  /  processional approach',313)
detail=camera('Inlay  /  black stone and marble',409)
def key(obj,f,location,yaw,tilt,lens,depth):
    obj.location=location
    obj.rotation_euler=(math.pi/2+tilt,0,-yaw)
    obj.data.lens=lens
    obj.data.dof.focus_distance=depth
    for prop in ('location','rotation_euler'):obj.keyframe_insert(data_path=prop,frame=f)
    for prop in ('lens','dof.focus_distance'):obj.data.keyframe_insert(data_path=prop,frame=f)
for i in range(310,413):
    u=(i-313)/95
    t=u*u*(3-2*u)
    x=-.42+.87*u
    y=-26.5+6.75*u
    key(wide,i,(x,y,1.65),atan2(-x,1-y),radians(19.6+9.5*t),21.7+1.4*t,28-6*u)
for i in range(405,484):
    u=(i-409)/71
    x=6.62+.86*u
    y=-2.88+.26*u
    dz=.29+1.35*(u+.09*sin(math.pi*u))
    dx=8.38-x
    distance=math.hypot(dx,-.055-y)
    key(detail,i,(x,y,1.65),atan2(dx,-.055-y),atan2(dz,distance),43+6*u,math.hypot(distance,dz))
scene.camera=wide
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in prefs.devices)
print('GPU',[(d.name,d.type) for d in prefs.devices if d.use],flush=True)
c=scene.cycles
c.device='GPU'
c.samples=48
c.use_adaptive_sampling=True
c.adaptive_min_samples=5
c.adaptive_threshold=.026
c.max_bounces=6
c.diffuse_bounces=3
c.glossy_bounces=3
c.use_denoising=True
c.denoiser='OPENIMAGEDENOISE'
c.denoising_use_gpu=True
c.sample_clamp_indirect=5.0
scene.frame_set(313)
r.filepath='//portal/film_'
if 'save' in args:
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active
            v.overlay.show_overlays=False
            v.region_3d.view_perspective='CAMERA'
            v.camera=wide
            v.shading.color_type='MATERIAL'
    bpy.ops.wm.save_as_mainfile(filepath=str(home/'Threshold.blend'),compress=True,relative_remap=False)
dest=home/('portal_frames' if 'run' in args else 'tests')
dest.mkdir(exist_ok=True)
if 'draft' in args:
    c.samples=8
    r.resolution_percentage=55
targets=range(313,481) if 'run' in args else [int(a) for a in args if a.isdigit()]
for i in targets:
    path=dest/f'film_{i:04d}.png'
    if 'run' in args and path.is_file() and path.read_bytes()[-8:-4]==b'IEND':continue
    battery=(ctypes.c_ubyte*12)()
    while ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(battery)) and battery[0]==0:time.sleep(4)
    scene.frame_set(i)
    scene.camera=wide if i<409 else detail
    print('Frame',i,scene.camera.name,flush=True)
    r.filepath=str(path)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
