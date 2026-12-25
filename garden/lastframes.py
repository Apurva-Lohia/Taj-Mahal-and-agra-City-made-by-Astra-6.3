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
assert s.sequence_editor.strips[0].sound.packed_file.size==7088044
print('Packed assets',len(s.objects),[(d.name,d.type) for d in prefs.devices if d.use],flush=True)
r.use_sequencer=False
r.use_persistent_data=True
r.use_overwrite=True
r.image_settings.compression=12
r.resolution_percentage=100
def power():
    data=(ctypes.c_ubyte*12)()
    if os.name=='nt' and ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(data)):
        return data[0],data[2]
    return (255,255)
def check():
    line,p=power()
    if line==0 and p<10:
        print('Waiting for external power, battery',p,flush=True)
        while line==0 and p<10:
            time.sleep(15)
            line,p=power()
        print('Resuming',line,p,flush=True)
def capture(index,path):
    if path.exists() and path.stat().st_size>200000 and path.read_bytes()[-8:-4]==b'IEND':return
    check()
    s.frame_set(index)
    r.filepath=str(path)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    assert path.stat().st_size>200000
if args[0]=='still':
    r.resolution_percentage=200;s.cycles.samples=44
    r.use_motion_blur=False
    capture(int(args[1]),D/'still.png')
else:
    for i in range(int(args[0]),int(args[1])+1):
        s.cycles.samples=20 if i<240 else 24
        capture(i,D/'frames'/('film_%04d.png'%i))
