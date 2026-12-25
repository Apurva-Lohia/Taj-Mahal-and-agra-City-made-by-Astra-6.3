import math,sys,bpy,time,ctypes,random
from pathlib import Path
from math import sin,cos,pi,radians,atan2,hypot
from mathutils import Vector
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
if tag=='Street' and 'loaded' not in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    print('New street',flush=True)
scene=sc=bpy.context.scene
r=sc.render;c=sc.cycles
coll=sc.collection
root=H.parent
start,end,shift={'Return':(841,912,0),'Terrace':(913,984,848),'Street':(985,1200,0),'City':(1201,1320,0)}[tag]
def ease(t):
    u=max(0,min(1,t))
    return u*u*u*(10+u*(-15+6*u))
def camera(label,j):
    d=bpy.data.cameras.new(label);o=bpy.data.objects.new(label,d);coll.objects.link(o)
    d.clip_start=.025;d.clip_end=13500;d.dof.use_dof=True;d.dof.aperture_fstop=9
    sc.timeline_markers.new(label,frame=j-shift).camera=o
    return o
def pose(o,i,pos,aim,lens,focus=None,roll=0):
    v=Vector(aim)-Vector(pos)
    o.location=pos
    o.rotation_euler=(pi/2+atan2(v.z,hypot(v.x,v.y)),roll,-atan2(v.x,v.y))
    o.data.lens=lens;o.data.dof.focus_distance=focus or v.length
    for p in ['location','rotation_euler']:o.keyframe_insert(data_path=p,frame=i-shift)
    for p in ['lens','dof.focus_distance']:o.data.keyframe_insert(data_path=p,frame=i-shift)
def exposure(i,ev):
    sc.view_settings.exposure=ev
    sc.view_settings.keyframe_insert(data_path='exposure',frame=i-shift)
def ac():
    b=(ctypes.c_ubyte*12)()
    return not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(b)) or b[0]==1
def power():
    if not ac():
        print('Waiting for AC power',flush=True)
        while not ac():time.sleep(10)
def setup():
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX';p.get_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    assert any(d.use for d in p.devices)
    print('Optix',[(d.name,d.type) for d in p.devices if d.use],flush=True)
    c.device='GPU'
def prep():
    sc.timeline_markers.clear()
    sc.frame_end=end-shift;sc.frame_start=start-shift;sc.use_preview_range=False
    sc.name='05  |  '+tag
    r.engine='CYCLES';r.use_persistent_data=True;r.use_sequencer=False;r.use_compositing=False
    r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100;r.fps=24;r.fps_base=1
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=10
    r.use_motion_blur=True;r.motion_blur_shutter=.35
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    c.samples={'Return':48,'Terrace':32,'Street':36,'City':26}[tag]
    c.use_adaptive_sampling=True;c.adaptive_min_samples=5;c.adaptive_threshold=.031
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True
    c.max_bounces=6;c.diffuse_bounces=3;c.glossy_bounces=3;c.sample_clamp_indirect=5
    if tag in ('Return','Terrace'):
        if tag=='Terrace':
            for g in sc.collection.children:
                if g.name.startswith('Darwaza'):g.hide_render=True
        with bpy.data.libraries.load(str(root/'work/expanded.blend'),link=False) as (available,want):
            want.collections=[k for k in available.collections if k.startswith('05 ') or (tag=='Return' and k.startswith('07 '))]
        for g in want.collections:
            sc.collection.children.link(g)
            if tag=='Return':
                for ob in g.objects:
                    ob.location.y+=12
                    ob.location.z-=7.28
        if tag=='Terrace':
            for node in sc.world.node_tree.nodes:
                if node.type=='MAPPING':node.inputs[2].default_value.z+=pi
    if tag=='Return':
        a=camera('Withdrawal',841);a.data.dof.aperture_fstop=4
        b=camera('South to daylight',877)
        for i in range(838,880):
            u=(i-840)/36;t=ease(u*.84)
            pose(a,i,(-.82*t,-3.79-1.19*t,1.24+.29*t),(-1.44*t,-2.99+1.04*t,1.103+.41*t),55-21*t,3.375-1.28*t)
        for i in range(874,916):
            u=(i-877)/35
            pose(b,i,(-.34+.33*u,-10.12-3.11*u,1.61),(0,-17.6,1.52),24.2-2*u,5.7)
            exposure(i,.72-.96*ease(u))
    elif tag=='Terrace':
        a=camera('Over the water garden',913)
        for i in range(910,988):
            u=(i-913)/71
            pose(a,i,(-2.55+3.28*u,-47.62-3.31*u,8.82),(.09,-211,1.43),27+6.6*ease(u),90)
            exposure(i,-.53)
    else:
        if tag!='Street':
            for o in list(sc.objects):
                if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
        sc.world=bpy.data.worlds.new('Yamuna light')
        exec((root/'gateway/light.py').read_text(encoding='utf8').split('def stonework')[0],globals())
        sun=next(o for o in sc.objects if o.type=='LIGHT' and o.data.type=='SUN')
        if tag=='Street':
            sun.location=(52,122,63)
            sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
            sun.data.energy=9.65;sun.data.angle=radians(1.25);sun.data.color=(1,.779,.535)
            import street,stalls,crowd
            print('Building stalls',flush=True)
            street.add_street();stalls.add()
            print('Building people',flush=True)
            crowd.add_crowd()
            for side in (-1,1):
                light=bpy.data.lights.new('Daylight returned from the lane','AREA')
                light.shape='RECTANGLE';light.size=2.65;light.size_y=1.93
                light.color=(1,.79,.61);light.energy=315 if side>0 else 110
                ob=bpy.data.objects.new(light.name,light);coll.objects.link(ob)
                ob.location=(side*.13,9.34,2.47)
                ob.rotation_euler=Vector((side*3.6,.67,-1.08)).to_track_quat('-Z','Y').to_euler()
            a=camera('Under the canopies',985)
            for i in range(982,1204):
                u=(i-985)/215
                y=10*u
                left=ease((u-.285)/.205)-ease((u-.49)/.225)
                right=ease((u-.51)/.243)-ease((u-.753)/.29)
                x=.48-.51*left+.04*right
                yaw=-.53*left+.91*right-.055*ease(u/.22)+.055*ease((u-.49)/.21)
                pose(a,i,(x,y,1.56),(x+sin(yaw)*5,y+cos(yaw)*5,1.58-.6*right+.84*ease((u-.85)/.155)),23+5*left+7*right,6.7-2.5*left-3.24*right)
                exposure(i,-.2)
        else:
            a=camera('Gardens to river',1201)
            for i in range(1198,1324):
                u=(i-1201)/119
                pose(a,i,(-303-42*u,-624+51*u,39+33*u),(-54,-102+97*u,19+8*u),38+4*u,650)
                exposure(i,-.56)
            exec((H/'atmos.py').read_text(),globals())
    sc.camera=a
    sc.frame_set(start-shift)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.camera=a;v.overlay.show_overlays=False;v.region_3d.view_perspective='CAMERA';v.shading.type='SOLID';v.shading.color_type='MATERIAL'
    r.filepath='//Frames/'+tag
if 'loaded' not in args:prep()
setup()
if 'save' in args:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(H/(tag+'.blend')),compress=True,relative_remap=False)
draft='draft' in args
if draft:c.samples=6;r.resolution_percentage=40
full='full' in args
targets=range(start,end+1) if full else [int(i) for i in args if i.isdigit()]
dest=H/('draft' if draft else 'frames')
dest.mkdir(exist_ok=True)
for i in targets:
    path=dest/f'film_{i:04d}.png'
    if full and path.exists() and path.read_bytes()[-8:-4]==b'IEND':continue
    if not draft:power()
    sc.frame_set(i-shift);r.filepath=str(path)
    print(i,sc.camera.name,flush=True)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
if 'stills' in args:
    folder=root/'outputs'/'Living City'/'4K'
    folder.mkdir(exist_ok=True,parents=True)
    r.resolution_percentage=200;r.use_motion_blur=False;c.samples=54
    for i,label in {'Return':[(858,'Departure')],'Terrace':[(971,'Water garden')],'Street':[(990,'The cart'),(1148,'Spice vendor')],'City':[(1318,'Imperial city')]}[tag]:
        power()
        sc.frame_set(i-shift)
        r.filepath=str(folder/(label+'.png'))
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
