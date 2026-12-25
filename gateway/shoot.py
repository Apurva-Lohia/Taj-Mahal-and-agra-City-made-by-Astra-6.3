import bpy, os, sys, random, ast, math
import numpy as np
from math import *
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'yamuna'))
sys.path.insert(0,str(D))
root=D.parent
work=root/'work'
scene=bpy.context.scene
scene.name='II   /   Through the Great Gate     •     Agra, c. 1653'
scene.frame_start=1
scene.frame_end=240
scene.frame_set(1)
scene.timeline_markers.clear()
r=scene.render
r.fps=24
r.fps_base=1
r.engine='CYCLES'
r.use_persistent_data=True
r.use_sequencer=False
r.use_compositing=False
r.resolution_percentage=100
r.resolution_x=1920
r.resolution_y=1080
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.image_settings.compression=10
r.film_transparent=False
scene.world=bpy.data.worlds.new('Agra • First sunlight in the charbagh')
args=sys.argv[sys.argv.index('--')+1:]
tag,scale,samples,*targets=args
final=tag=='master'
random.seed(1653)
R=random.uniform
choice=random.choice
TAU=tau
groups={c.name:c for c in scene.collection.children}
cube_faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
for file in ['taj','life','city']:
    source=(work/(file+'.py')).read_text(encoding='utf-8')
    for item in ast.parse(source).body:
        if isinstance(item,ast.FunctionDef):
            exec(compile(ast.Module(body=[item],type_ignores=[]),file,'exec'))
        if isinstance(item,ast.Assign) and isinstance(item.value,ast.Call) and getattr(item.value.func,'id','')=='mat':
            globals()[item.targets[0].id]=bpy.data.materials.get(item.value.args[0].value)
cloth=[bpy.data.materials['Jama  |  '+str(i)] for i in range(6)]
def load(f):
    exec(compile((D/(f+'.py')).read_text(encoding='utf-8'),f,'exec'),globals())
def inst(ob,name=''):
    n=ob.copy()
    coll.objects.link(n)
    if name:n.name=name
    return n
def anim(v,prop,val,f):
    setattr(v,prop,val)
    v.keyframe_insert(prop,frame=f)
def at(times):
    return range(-3,247,times)

# The older model supplies the masonry for the far end of the garden only.
for oldgate in list(next(c for c in scene.collection.children if c.name.startswith('05 ')).objects):
    remove(oldgate)
bpy.data.collections.remove(next(c for c in scene.collection.children if c.name.startswith('05 ')))
group('05    /    Passage to the garden')
def smooth(a,b,t):
    u=min(1,max(0,(t-a)/(b-a)))
    return u*u*(3-2*u)
cam=camera('Threshold  •  walking camera',(0,-354.8,2.9),(0,0,29),26)
scene.camera=cam
cam.data.passepartout_alpha=1
cam.data.clip_start=.042
cam.data.clip_end=1600
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
def path(f):
    t=(f-1)/24;u=t*24/239
    phase=tau*(t-.18)/.536
    settle=smooth(8.25,10,t)
    amt=1-.81*settle
    y=-355.74+16.59*u-.75*smooth(8.2,11.62,t)*2.21+.006*sin(phase)
    x=-.35+.38*smooth(-.6,7.35,t)+.024*sin(phase*.5)*amt
    z=2.906-.019*cos(phase-.33)*amt+.008*sin(1.74*t)-.018*settle
    tilt=7.7-4.87*smooth(-.55,5.68,t)-1.41*smooth(5.68,10.4,t)+(.083*sin(t*2.01)-.038*cos(phase))*amt
    yaw=atan2(-x,-y)+radians(.075*cos(.7*t)+.037*sin(phase*.5))*amt
    roll=-.065*sin(phase*.5+.43)*amt+.08*sin(t*1.56+.52)
    raccord=1-smooth(20,61,f)
    tilt+=3.45*(1-smooth(2.45,5.38,t))
    tilt+=raccord*(2.82-tilt)
    yaw+=radians(.212)*raccord
    return (x,y,z),(pi/2+radians(tilt),radians(roll),-yaw)
for f in range(-4,246,2):
    eye,angles=path(f)
    t=(f-1)/24
    anim(cam,'location',eye,f);anim(cam,'rotation_euler',angles,f)
    match=1-smooth(20,61,f)
    gate_lens=20.33+18.57*smooth(2.55,10.1,t)
    anim(cam.data,'lens',gate_lens*(57.02/gate_lens)**match,f)
    anim(scene.view_settings,'exposure',.158-.638*match-.39*smooth(1.1,5.32,t)-.31*smooth(5.5,8.91,t),f)
from bpy_extras.object_utils import world_to_camera_view
prev=None
for f in range(1,241):
    scene.frame_set(f)
    rot=cam.matrix_world.to_quaternion()
    if prev:assert abs(rot.dot(prev))>.99999,f
    prev=rot.copy()
    assert (rot@Vector((0,0,-1))).y>.94
    for xyz in [(0,0,73.5),(-48,-48,48),(48,-48,48)]:
        loc=world_to_camera_view(scene,cam,Vector(xyz))
        assert .01<loc.x<.99 and .01<loc.y<.99 and loc.z>0,(f,loc)
    if f in (1,120,240):print('Camera',f,tuple(cam.location),cam.data.lens,scene.view_settings.exposure,flush=True)
scene.frame_set(1)
for m in bpy.data.materials:
    if m.node_tree is None:continue
    nodes=m.node_tree.nodes; ln=m.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    if not bs: continue
    ln(bs.outputs[0],nodes.get('Material Output').inputs[0])
    for n in list(nodes):
        if n.type in {'CAMERA','MAP_RANGE','MIX_SHADER','EMISSION'}:nodes.remove(n)
load('light')

import mausoleum
mausoleum.add_detail()
for stage in ['paving','fountains','orchard','life']:
    if (D/(stage+'.py')).is_file(): load(stage)
if (D/'gate.py').is_file() and tag!='open':
    import gate
    gate.add_gate()
if (D/'people.py').is_file():
    import people
    people.build_people()
if (D/'front.py').exists():
    import front
    front.add_front()
if (D/'air.py').exists():load('air')
if (D/'contact.py').exists():load('contact')
fog_all()
scene.frame_set(1)
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'

scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=3
scene.cycles.transparent_max_bounces=6
scene.cycles.sample_clamp_indirect=4.0
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.029
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.denoising_use_gpu=True
scene.cycles.samples=int(args[2])
r.resolution_percentage=int(args[1])
r.use_motion_blur=True
r.motion_blur_shutter=.43
scene.cycles.use_animated_seed=False
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
scene.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
print('Compute',scene.cycles.device,[(d.name,d.use) for d in prefs.devices],flush=True)
assert scene.cycles.device=='GPU'
if final:load('publish')
for idx in targets:
    scene.frame_set(int(idx))
    r.filepath=str(D/'tests'/(tag+'_'+idx+'.png'))
    bpy.ops.render.render(write_still=True)
