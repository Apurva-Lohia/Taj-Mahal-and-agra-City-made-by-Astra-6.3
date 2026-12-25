"""Extend First Crossing seamlessly in its native timebase.

Use the river's stone.blend as input, then -P gateway/bridge.py -- 241 258 24
Append save-only to create the editable file and check continuity without rendering.
"""
import math
from pathlib import Path
import sys
import types
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HOME=Path(__file__).resolve().parent
SOURCE=HOME.parent/'yamuna'
DEST=HOME/'bridge'
DEST.mkdir(exist_ok=True)
sys.dont_write_bytecode=True
params=sys.argv[sys.argv.index('--')+1:]
if len(params) not in (3,4) or (len(params)==4 and params[-1]!='save-only'):
    raise ValueError('Expected start end samples [save-only]')
first,last,sample_cap=map(int,params[:3])
assert 241<=first<=last<=258 and 1<=sample_cap<=1024
save_only='save-only' in params
assert Path(bpy.data.filepath).resolve()==(SOURCE/'stone.blend').resolve()
source_end=240
extended_end=258

def extend_text(file,*changes):
    text=(SOURCE/file).read_text(encoding='utf-8')
    for before,after in changes:
        if text.count(before)!=1:
            raise RuntimeError('Unexpected '+file+' version at '+before)
        text=text.replace(before,after)
    return text

# Extend only sampling horizons. Keep all clocks, periods, rates, offsets,
# random seeds, camera normalisation and f-curve phases of the original shot.
# Buffer both sides of the cut for the original shutter and cubic interpolation.
crew=extend_text('boat.py',
    ('range(-1,244,2)','range(-1,278,2)'),
    ('(240,.164,.093)]','(240,.164,.093),(269,.124,.079)]'))
birds=extend_text('wings.py',('range(-4,247)','range(-4,279)'))
setup=extend_text('shoot.py',
    ('return range(-3,247,times)','return range(-3,279,times)'),
    ('scene.frame_end=240','scene.frame_end=258'),
    ("args=sys.argv[sys.argv.index('--')+1:]","args=['bridge','100',str(bridge_samples)]"),
    ("if (D/'wings.py').exists():load('wings')","exec(bridge_wings,globals())"),
    ("    import boat\n","    boat=bridge_boat\n"))
# Exclude every render/publish branch from the original. This script owns all
# output and never writes to the first shot's project or image directories.
setup=setup.split("prefs=bpy.context.preferences.addons['cycles'].preferences")[0]
boat_module=types.ModuleType('river_bridge_crew')
boat_module.__file__=str(SOURCE/'boat.py')
exec(compile(crew,boat_module.__file__,'exec'),boat_module.__dict__)
ctx={'__name__':'first_crossing_extension','__file__':str(SOURCE/'shoot.py'),
    'bridge_samples':sample_cap,'bridge_boat':boat_module,
    'bridge_wings':compile(birds,str(SOURCE/'wings.py'),'exec')}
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

def match_cut():
    # Rebuilding the last control points changes Blender's automatic end
    # tangents slightly. Measure the old and new f-curves at the real cut.
    # Keep the original sample at 240, then decay the residual over the bridge.
    original=SOURCE/'original-shoot.blend'
    if not original.is_file():
        raise FileNotFoundError('A local copy of First Crossing is needed to verify the cut')
    actions={a.name:a for a in bpy.data.actions}
    with bpy.data.libraries.load(str(original),link=False) as (src,dst):
        names=[a for a in src.actions if a in actions]
        dst.actions=names.copy()
    assert cam.animation_data.action.name in names and launch.animation_data.action.name in names,(
        cam.animation_data.action.name,launch.animation_data.action.name,names[:12])
    measurements=[]
    corrected=0
    for name,old in zip(names,list(dst.actions)):
        baseline=curves(old)
        revised=curves(actions[name])
        for k,src in baseline.items():
            if k not in revised:continue
            fc=revised[k]
            delta=src.evaluate(source_end)-fc.evaluate(source_end)
            measurements.append((abs(delta),name,k,delta))
            if abs(delta)<=.000001:continue
            vals=[]
            for f in range(237,264):
                if f<=240:
                    val=src.evaluate(f)
                else:
                    # C1 ease-in/ease-out gives a small optical correction,
                    # while the procedural scene continues at the same speed.
                    t=min(1.,(f-240)/18.)
                    val=fc.evaluate(f)+delta*(1.-t*t*(3.-2.*t))
                vals.append((f,val))
            for f,val in vals:fc.keyframe_points.insert(f,val,options={'FAST'})
            fc.update()
            corrected+=1
            assert abs(src.evaluate(240)-fc.evaluate(240))<.00005,(name,k,delta)
        bpy.data.actions.remove(old)
    print('Matched',len(names),'existing actions,',len(measurements),'curves, adjusted',corrected,
          'max residual before matching',sorted(measurements,reverse=True)[:4],flush=True)
match_cut()

scene.name='IIa   /   Yamuna approach     •     continuation'
cam.name='IIa   /   Dawn on the Yamuna     •     37.6 mm'
scene.frame_start=240
scene.frame_end=258
scene.frame_step=1
scene.camera=cam
scene.render.use_sequencer=False
scene.render.use_compositing=False
scene.render.use_persistent_data=True
scene.render.use_overwrite=False
scene.render.use_placeholder=False
scene.render.filepath='//film_'
scene.render.image_settings.compression=14
scene.cycles.device='GPU'
scene['Timing']='Source frame 240 matches the preceding film. The continuation runs from 241 to 258, inclusive, at 24 fps.'
scene['Source']='First Crossing, based on the Yamuna shot with original camera, ferry, waves and bird clocks preserved.'
scene['Sky']='Poly Haven, Citrus Orchard Road (Pure Sky), CC0. https://polyhaven.com/a/citrus_orchard_road_puresky'
scene.timeline_markers.new('Previous film ends',frame=240)
scene.timeline_markers.new('New motion',frame=241)
scene.timeline_markers.new('Cut to the Great Gate',frame=258)

def verify():
    prev_eye=prev_boat=prev_pixel=prev_rot=None
    min_edge=1.
    durations=[]
    flight=[]
    prev_birds=None
    for f in range(239,259):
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
    assert min_edge>.008,min_edge
    assert min(durations)>0
    assert min(flight)>.20 and max(flight)<.8,(min(flight),max(flight))
    assert all(fc.range()[1]>=260 for fc in curves(wave_surface.data.shape_keys.animation_data.action).values())
    assert all(fc.range()[1]>=260 for o in followers for fc in curves(o.data.shape_keys.animation_data.action).values())
    print('Verified 239–258, minimum framing margin',min_edge,
          'ferry pixels per frame', [round(d,2) for d in durations],
          'birds m/frame',round(min(flight),3),round(max(flight),3),flush=True)
verify()

scene.frame_set(240)
bpy.ops.file.pack_all()
hdr=bpy.data.images['citrus8.hdr']
assert hdr.packed_file and hdr.packed_file.size>60000000
hdr.filepath='//resources/Citrus Orchard Road.hdr'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        v=area.spaces.active
        v.camera=cam
        v.shading.type='SOLID';v.shading.color_type='MATERIAL'
        v.overlay.show_overlays=False
        v.clip_start=.06;v.clip_end=3800
        v.region_3d.view_perspective='CAMERA'
        v.region_3d.view_camera_zoom=17
        v.region_3d.view_camera_offset=(0,0)
bpy.context.preferences.filepaths.save_version=0
print('Saving',scene.name,len(scene.objects),'objects. Packed HDRI',hdr.packed_file.size,flush=True)
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(DEST/'river.blend'),compress=True,relative_remap=False)

if not save_only:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX'
    prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    assert any(d.use for d in prefs.devices)
    scene.frame_start=first
    scene.frame_end=last
    scene.render.filepath=str(DEST/'film_')
    print('Rendering new Yamuna frames',first,last,'at',sample_cap,'samples',flush=True)
    bpy.ops.render.render(animation=True)
    for i in range(first,last+1):
        assert (DEST/('film_%04d.png'%i)).stat().st_size>200000,i
