import bpy, os, sys, random, ast, math
import numpy as np
from math import *
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
root=D.parent
work=root/'work'
scene=bpy.context.scene
scene.name='Yamuna   /   The first crossing     •     Agra, c. 1653'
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
scene.world=bpy.data.worlds.new('Agra • December dawn')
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
def poscam(f):
    t=(f-1)/239
    if tag=='flank':return (115-38*t,282-51*t,-4.47+.27*t+.072*sin(t*7))
    return (15-21*t,282-51*t,-4.64+.47*t+.076*sin(t*7))
def posboat(f):
    t=(f-1)/24
    if tag=='flank':return (53.8+1.48*t-.063*sin(2.094*t),173+.35*t,-8.86+.018*sin(2.2*t)+.012*sin(4.7*t))
    return (-9.85+1.69*t-.063*sin(2.094*t),185-.47*t,-8.86+.018*sin(2.2*t)+.012*sin(4.7*t))
def boatrot(f):
    t=(f-1)/24
    return (.018*sin(2.1*t)+.01*cos(3.15*t),.006*sin(2.1*t-1)+.003*cos(4.74*t),(.226 if tag=='flank' else -.27)+.008*sin(t))
def moveboat(boat):
    for f in at(3):
        anim(boat,'location',posboat(f),f)
        anim(boat,'rotation_euler',boatrot(f),f)
group('06   |   First light     •     dolly, sun & atmosphere')
cam=camera('Dawn on the Yamuna     /     38 mm',poscam(1),(0,0,18),37.6)
for f in at(6):
    t=(f-1)/239
    eye=Vector(poscam(f))
    aim=Vector((1.7-3.1*t,0,17.45+2.16*t))
    anim(cam,'location',eye,f)
    dx,dy,dz=aim-eye
    anim(cam,'rotation_euler',(pi*.5+atan2(dz,hypot(dx,dy)),0,atan2(-dx,dy)%tau),f)
scene.camera=cam
from bpy_extras.object_utils import world_to_camera_view
last=None
for f in range(1,241):
    scene.frame_set(f);direction=cam.matrix_world.to_quaternion()
    assert (direction@Vector((0,1,0))).z>.96,f
    assert (direction@Vector((0,0,-1))).y<-.82,f
    if last:assert abs(direction.dot(last))>.99999,f
    last=direction.copy()
    for point in [(0,0,73.5),*[(posboat(f)[0]+i,posboat(f)[1],-9) for i in [-5,5]]]:
        loc=world_to_camera_view(scene,cam,Vector(point))
        assert .01<loc.x<.99 and .01<loc.y<.99 and loc.z>0,(f,loc)
print('Camera, finial, ferry positions verified across 240 frames',flush=True)
scene.frame_set(1)
cam.data.dof.use_dof=False
cam.data.passepartout_alpha=1
for m in bpy.data.materials:
    if m.node_tree is None:continue
    nodes=m.node_tree.nodes; ln=m.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    if not bs: continue
    ln(bs.outputs[0],nodes.get('Material Output').inputs[0])
    for n in list(nodes):
        if n.type in {'CAMERA','MAP_RANGE','MIX_SHADER','EMISSION'}:nodes.remove(n)
load('light')
load('quay')
load('waterline')
load('stains')
load('water')
if (D/'trees.py').exists():load('trees')
if (D/'wings.py').exists():load('wings')
if (D/'mausoleum.py').exists() and tag!='noarch':
    import mausoleum
    mausoleum.add_detail()
if (D/'boat.py').exists() and tag!='noboat':
    import boat
    launch=boat.build_boat()
    moveboat(launch)
fog_all()
scene.frame_set(1)
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.45
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=3
scene.cycles.transparent_max_bounces=6
scene.cycles.sample_clamp_indirect=4.0
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.022
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.denoising_use_gpu=True
scene.cycles.samples=int(samples)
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
if final:load('publish')
for idx in targets:
    scene.frame_set(int(idx))
    r.filepath=str(D/'tests'/(tag+'_'+idx+'.png'))
    bpy.ops.render.render(write_still=True)
