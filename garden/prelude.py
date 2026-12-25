"""Add five seconds before First Crossing on the original timeline.

blender -b --factory-startup -noaudio yamuna/stone.blend --python-exit-code 1
    -P garden/prelude.py -- save-only
Use -- render to render the new section only. Source -119..0 maps to PNG 1..120.
"""
import bpy
import sys
import types
import math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HOME=Path(__file__).resolve().parent
SOURCE=HOME.parent/'yamuna'
PRIOR=HOME.parent/'gateway'/'bridge'/'river.blend'
DEST=HOME/'prelude'
DEST.mkdir(exist_ok=True)
sys.dont_write_bytecode=True
mode,=sys.argv[sys.argv.index('--')+1:]
assert mode in ('save-only','render')
assert Path(bpy.data.filepath).resolve()==(SOURCE/'stone.blend').resolve()

def extend(file,*changes):
    text=(SOURCE/file).read_text(encoding='utf-8')
    for before,after in changes:
        if text.count(before)!=1:
            raise RuntimeError('Unexpected '+file+' version at '+before)
        text=text.replace(before,after)
    return text

# Preserve knot phases by starting a multiple of 24 frames earlier. The river
# needs extra rows at the near edge, beyond the old camera's starting position.
# Retain every original grid coordinate, wave seed, material and light.
water=extend('water.py',
    ('[-100,1,241,341]','[-371,-235,1,241,341]'),
    ('nx=633; ny=677','nx=633; ny=797'),
    ('np.linspace(0,1,ny)','np.r_[np.linspace(0,1,677),np.arange(677,ny)/676.]'))
crew=extend('boat.py',
    ('range(-1,244,2)','range(-145,278,2)'),
    ('[(1,-.165,.13)', '[(-148,.075,.074),(-98,-.044,.128),(-58,-.41,.059),(-34,-.276,.096),(1,-.165,.13)'),
    ('(240,.164,.093)]','(240,.164,.093),(269,.124,.079)]'))
wings=extend('wings.py',('range(-4,247)','range(-148,279)'))
setup=extend('shoot.py',
    ('return range(-3,247,times)','return range(-147,279,times)'),
    ('scene.frame_end=240','scene.frame_end=258'),
    ("args=sys.argv[sys.argv.index('--')+1:]","args=['prelude','100','20']"),
    ("if (D/'wings.py').exists():load('wings')","exec(pre_wings,globals())"),
    ("load('water')","exec(pre_water,globals())"),
    ("    import boat\n","    boat=pre_boat\n"))
setup=setup.split("prefs=bpy.context.preferences.addons['cycles'].preferences")[0]
boat_module=types.ModuleType('prelude_crew')
boat_module.__file__=str(SOURCE/'boat.py')
exec(compile(crew,boat_module.__file__,'exec'),boat_module.__dict__)
ctx={'__name__':'river_prelude','__file__':str(SOURCE/'shoot.py'),
     'pre_boat':boat_module,'pre_wings':compile(wings,str(SOURCE/'wings.py'),'exec'),
     'pre_water':compile(water,str(SOURCE/'water.py'),'exec')}
exec(compile(setup,ctx['__file__'],'exec'),ctx)
scene=ctx['scene']
cam=ctx['cam']
launch=ctx['launch']
wave_surface=ctx['surface']
followers=[o for o in scene.objects if o.name.startswith(('A turn over the garden','Snow-white river egret'))]
assert len(followers)==16
wake=next(o for o in scene.objects if o.name.startswith('Displacement source'))
assert not scene.sequence_editor

def curves(action):
    return {(fc.data_path,fc.array_index):fc for layer in action.layers for strip in layer.strips
            for bag in strip.channelbags for fc in bag.fcurves}

def old_actions(file,names):
    with bpy.data.libraries.load(str(file),link=False) as (src,dst):
        keys=[name for name in names if name in src.actions]
        dst.actions=keys.copy()
    return dict(zip(keys,list(dst.actions)))

def lock_pictures():
    # Keep the previous film frame samples verbatim. Rebuilding earlier keys
    # changes Blender's automatic end tangents. Match the original frame 1
    # values and ease the tiny residual into the final second of the prelude.
    current={a.name:a for a in bpy.data.actions}
    src=old_actions(SOURCE/'original-shoot.blend',current)
    bridge=old_actions(PRIOR,current)
    assert set(current)==set(src)==set(bridge),(
        set(current)-set(src),set(current)-set(bridge))
    count=adjusted=0
    maximum=0.
    rejoined=[]
    for name,action in current.items():
        original=curves(src[name]);ending=curves(bridge[name])
        for k,fc in curves(action).items():
            a=original[k];b=ending[k]
            count+=1
            dv=a.evaluate(1)-fc.evaluate(1)
            assert abs(dv)<.5,(name,k,dv)
            if abs(dv)>1.e-6:rejoined.append((abs(dv),name,k))
            expected=[a.evaluate(f) if f<=240 else b.evaluate(f) for f in range(1,259)]
            # Leave unaltered curves sparse. Bake only channels affected by
            # the extra control points or revised end tangents.
            if any(fc.evaluate(f)!=p for f,p in enumerate(expected,1)):
                adjusted+=1
                def sample(f):
                    if f>0:return expected[f-1] if f<=258 else b.evaluate(f)
                    u=max(0.,min(1.,(f+23)/24.))
                    return fc.evaluate(f)+dv*u*u*(3.-2.*u)
                pairs=[(f,sample(f)) for f in range(-128,267)]
                keys=fc.keyframe_points
                keys.clear()
                keys.add(len(pairs))
                keys.foreach_set('co',[v for pair in pairs for v in pair])
                for p in keys:
                    p.interpolation='BEZIER'
                    p.handle_left_type='AUTO_CLAMPED'
                    p.handle_right_type='AUTO_CLAMPED'
                fc.update()
            maximum=max(maximum,max(abs(fc.evaluate(f)-v) for f,v in enumerate(expected,1)))
    assert maximum<1.e-6,maximum
    print('Checked',count,'curves × 258 source frames. Max frame-value difference',maximum,
          'adjusted channels',adjusted,'initial tangent offsets',sorted(rejoined,reverse=True)[:4],flush=True)
    for prior in list(src.values())+list(bridge.values()):bpy.data.actions.remove(prior)
lock_pictures()

scene.name='I   /   First Crossing     •     extended'
cam.name='I   /   River dolly     •     37.6 mm'
scene.camera=cam
# Blender's normal render-start field is nonnegative. Its preview/playback
# range and frame_set() both support native negative times.
scene.frame_start=0
scene.frame_end=258
scene.frame_step=1
scene.use_preview_range=True
scene.frame_preview_start=-119
scene.frame_preview_end=258
assert scene.frame_preview_start==-119
scene.render.use_sequencer=False
scene.render.use_compositing=False
scene.render.use_persistent_data=True
scene.render.use_overwrite=False
scene.render.use_placeholder=False
scene.render.filepath='//river_'
scene.render.image_settings.compression=14
scene.cycles.device='GPU'
scene.cycles.samples=20
assert (scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)==(1920,1080,100)
scene['Timing']='Preview -119 through 258, 24 fps. The new opening occupies -119 through 0. First Crossing begins at native 1 and concludes with the river bridge at 258.'
scene['Source']='Original lens, ferry, atmosphere, birds, procedural river and camera clocks. Forest and architecture are historical interpretations.'
scene['Sky']='Poly Haven, Citrus Orchard Road (Pure Sky), CC0. https://polyhaven.com/a/citrus_orchard_road_puresky'
for f,label in [(-119,'Approach'),(1,'First Crossing'),(241,'Continuation'),(258,'Cut to the Great Gate')]:
    scene.timeline_markers.new(label,frame=f)

def verify():
    prev_eye=prev_boat=prev_pixel=prev_rot=prev_birds=None
    min_edge=1.;durations=[];flight=[];clearance=1e8
    for f in range(-119,259):
        scene.frame_set(f)
        eye=cam.matrix_world.translation.copy()
        heading=cam.matrix_world.to_quaternion()
        boat=launch.matrix_world.translation.copy()
        assert (wake.matrix_world.translation-boat).length<1e-4
        birds=[o.matrix_world.translation.copy() for o in followers]
        pixel=world_to_camera_view(scene,cam,boat).x*1920
        if prev_eye is not None:
            assert abs(heading.dot(prev_rot))>.99999,(f,heading)
            assert .04<(boat-prev_boat).length<.102,(f,boat-prev_boat)
            assert .09<(eye-prev_eye).length<.405,(f,eye-prev_eye)
            durations.append(prev_pixel-pixel)
            flight.extend((old-new).length for old,new in zip(prev_birds,birds))
        prev_eye,prev_boat,prev_pixel,prev_rot,prev_birds=eye,boat,pixel,heading,birds
        for xyz in [Vector((0,0,73.5)),*[launch.matrix_world@Vector((x,0,0)) for x in (-4.86,4.86)]]:
            q=world_to_camera_view(scene,cam,xyz)
            assert q.z>0
            min_edge=min(min_edge,q.x,q.y,1.-q.x,1.-q.y)
        # Project both lower image corners onto the mean river plane.
        for corner in cam.data.view_frame(scene=scene):
            ray=heading@corner
            if ray.z>=0:continue
            p=eye+ray*((-8.86-eye.z)/ray.z)
            limits=(153-85*((p.y-54)/227)-abs(p.x),54+796*227/676-p.y,p.y-54)
            clearance=min(clearance,*limits)
        if f in [-119,-60,-1,0,1,2,240,258]:
            print('Source',f,'dolly',tuple(round(t,3) for t in eye),'boat centre px',round(pixel,2),flush=True)
    assert min_edge>.01,min_edge
    assert clearance>8,clearance
    assert min(durations)>0,min(durations)
    assert min(flight)>.2 and max(flight)<.8,(min(flight),max(flight))
    print('Verified 378 frames. Framing margin',round(min_edge,4),'river mesh clearance m',round(clearance,3),
          'boat px/frame at the cut',[round(d,3) for d in durations[116:124]],flush=True)
verify()

scene.frame_set(-119)
bpy.ops.file.pack_all()
hdr=bpy.data.images['citrus8.hdr']
assert hdr.packed_file and hdr.packed_file.size>60000000
hdr.filepath='//resources/Citrus Orchard Road.hdr'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        view=area.spaces.active
        view.camera=cam
        view.shading.type='SOLID';view.shading.color_type='MATERIAL'
        view.overlay.show_overlays=False
        view.clip_start=.06;view.clip_end=3800
        view.region_3d.view_perspective='CAMERA'
        view.region_3d.view_camera_zoom=17
        view.region_3d.view_camera_offset=(0,0)
    for area in screen.areas:
        if area.type=='DOPESHEET_EDITOR':
            area.spaces.active.show_region_ui=False
bpy.context.preferences.filepaths.save_version=0
print('Saving',scene.name,len(scene.objects),'objects. Packed HDRI',hdr.packed_file.size,flush=True)
saved=bpy.ops.wm.save_as_mainfile(filepath=str(DEST/'river.blend'),compress=True,relative_remap=False)
assert 'FINISHED' in saved

if mode=='render':
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX'
    prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    assert any(d.use for d in prefs.devices)
    print('Rendering only -119..0 at 20 samples, numbered sequentially 1..120',flush=True)
    for n,f in enumerate(range(-119,1),start=1):
        target=DEST/('film_%04d.png'%n)
        if target.is_file() and target.stat().st_size>200000 and target.read_bytes()[-8:-4]==b'IEND':continue
        import ctypes,time
        battery=(ctypes.c_ubyte*12)()
        while ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(battery)) and battery[0]==0 and battery[2]<16:
            time.sleep(15)
        scene.frame_set(f)
        scene.render.filepath=str(target)
        result=bpy.ops.render.render(write_still=True)
        assert 'FINISHED' in result and target.stat().st_size>200000,n
