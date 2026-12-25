import bpy, sys, time, ctypes, os
from pathlib import Path
D=Path(__file__).parent.resolve()
args=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
r=s.render
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in prefs.devices)
s.cycles.device='GPU'
assert bpy.data.images['citrus8.hdr'].packed_file.size>60000000
river='--river' in args
if river:
    assert 'First Crossing' in s.name and -119<=int(args[0])<=int(args[1])<=258
else:
    assert s.sequence_editor.strips[0].sound.packed_file.size==7088044
print('Packed assets',len(s.objects),[(d.name,d.type) for d in prefs.devices if d.use],flush=True)
r.use_sequencer=False
r.use_persistent_data=True
r.use_overwrite=True
r.image_settings.compression=12
r.resolution_percentage=100
if '--fine' in args:
    # Mist is a view-dependent shader. Keep it visible to camera and glossy
    # rays, but don't build a per-triangle light tree just to sample it.
    changed=0
    for material in bpy.data.materials:
        if not material.node_tree:continue
        nodes=material.node_tree.nodes
        if not any(n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith(('The first light  /  Mist in the garden','The first light  /  River inversion')) for n in nodes):continue
        if any(n.type=='EMISSION' or (n.type=='BSDF_PRINCIPLED' and
            (n.inputs['Emission Strength'].is_linked or n.inputs['Emission Strength'].default_value>0)) for n in nodes):continue
        material.cycles.emission_sampling='NONE'
        changed+=1
    print('Mist-only materials excluded from direct sampling:',changed,flush=True)
    assert changed>0
    s.cycles.adaptive_threshold=min(s.cycles.adaptive_threshold,.029)
def power():
    data=(ctypes.c_ubyte*12)()
    if os.name=='nt' and ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(data)):
        return data[0],data[2]
    return (255,255)
def check():
    line,p=power()
    if '--ac' in args and line!=1:
        print('Waiting for AC power',flush=True)
        while power()[0]!=1: time.sleep(5)
        return
    if line==0 and p<16:
        print('Waiting for external power, battery',p,flush=True)
        while line==0 and p<16:
            time.sleep(15)
            line,p=power()
        print('Resuming',line,p,flush=True)
def capture(index,path):
    if path.exists() and path.stat().st_size>200000:
        with path.open('rb') as stream:
            stream.seek(-8,2)
            if stream.read(4)==b'IEND':return
    check()
    s.frame_set(index)
    r.filepath=str(path)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    assert path.stat().st_size>200000
if args[0]=='still':
    r.resolution_percentage=200;s.cycles.samples=44
    r.use_motion_blur=False
    capture(int(args[1]),D/('still_fine.png' if '--fine' in args else 'still.png'))
else:
    folder=Path(args[args.index('--destination')+1]).resolve() if '--destination' in args else D/('fine' if '--fine' in args else 'frames')
    if river and '--destination' not in args:folder=D/('river_detail' if '--fine' in args else 'river_baseline')
    folder.mkdir(exist_ok=True,parents=True)
    for i in range(int(args[0]),int(args[1])+1):
        s.cycles.samples=20 if river or i<240 else 24
        if '--fine' in args:s.cycles.samples=24 if river else (32 if i<240 else 40)
        capture(i,folder/('film_%04d.png'%(i+120 if river else i)))
