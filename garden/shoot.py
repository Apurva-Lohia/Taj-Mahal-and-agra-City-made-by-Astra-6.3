import bpy, os, sys, random, ast, math
import numpy as np
from math import *
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'yamuna'))
G=D.parent/'gateway'
sys.path.insert(0,str(G))
sys.path.insert(0,str(D))
root=D.parent
work=root/'work'
scene=bpy.context.scene
scene.name='II + III   /   Garden of Paradise     •     Agra, c. 1653'
scene.frame_start=1
scene.frame_end=527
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
    p=D/(f+'.py')
    if not p.exists():p=G/(f+'.py')
    code=p.read_text(encoding='utf-8').replace("D/'assets'","G/'assets'")
    for a,b in [('range(-4,250,','range(-4,540,'),('range(-4,249,','range(-4,540,'),('range(-3,246,','range(-3,540,'),('range(-4,252,','range(-4,540,'),('range(-4,247)','range(-4,540)'),('[-60,0,240,300]','[-60,0,240,300,540,600]')]:
        code=code.replace(a,b)
    exec(compile(code,f,'exec'),globals())
def inst(ob,name=''):
    n=ob.copy()
    coll.objects.link(n)
    if name:n.name=name
    return n
def anim(v,prop,val,f):
    setattr(v,prop,val)
    v.keyframe_insert(prop,frame=f)
def at(times):
    return range(-3,540,times)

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
load('tracking')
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
    load(stage)
if (G/'gate.py').is_file() and tag!='open':
    import gate
    gate.add_gate()
if (G/'people.py').is_file():
    import people
    people.build_people()
if (G/'front.py').exists():
    import front
    front.add_front()
if (G/'air.py').exists():load('air')
if (G/'contact.py').exists():load('contact')
bpy.context.view_layer.update()
for module in ['border','sparks','birds']:
    if (D/(module+'.py')).exists():load(module)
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
scene.cycles.adaptive_threshold=.036
scene.cycles.adaptive_min_samples=4
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.denoising_use_gpu=True
scene.cycles.samples=int(args[2])
r.resolution_percentage=int(args[1])
r.use_motion_blur=True
r.motion_blur_shutter=.36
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
