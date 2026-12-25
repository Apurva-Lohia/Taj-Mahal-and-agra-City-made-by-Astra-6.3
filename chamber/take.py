import bpy,sys,ctypes,time,math
from pathlib import Path
H=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
sc=bpy.context.scene
r=sc.render
c=sc.cycles
def ease(u):
    u=max(0,min(1,u))
    return u*u*u*(10+u*(-15+6*u))
def key(cam,f,pos,yaw,tilt,lens,focus):
    cam.location=pos
    cam.rotation_euler=(math.pi/2+tilt,0,-yaw)
    cam.data.lens=lens
    cam.data.dof.focus_distance=focus
    for k in ('location','rotation_euler'):cam.keyframe_insert(data_path=k,frame=f)
    for k in ('lens','dof.focus_distance'):cam.data.keyframe_insert(data_path=k,frame=f)
def setup():
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'
    p.get_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    assert any(d.use for d in p.devices)
    c.device='GPU'
    r.use_sequencer=False
    r.use_persistent_data=True
    r.use_overwrite=True
    print([(d.name,d.type) for d in p.devices if d.use],flush=True)
def shoot():
    setup()
    prod='full' in args
    folder=H/('frames' if prod else 'draft' if 'draft' in args else 'proof')
    folder.mkdir(exist_ok=True)
    sc.frame_set(sc.frame_start)
    if 'save' in args:
        bpy.context.preferences.filepaths.save_version=0
        r.filepath='//Frames/Film_'
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(H/('Inlay.blend' if sc.frame_start==481 else 'Hall.blend')),relative_remap=False,compress=True)
    if 'draft' in args:
        r.resolution_percentage=45
        c.samples=8
    targets=range(sc.frame_start,sc.frame_end+1) if prod else [int(a) for a in args if a.isnumeric()]
    for i in targets:
        path=folder/f'film_{i:04d}.png'
        if prod and path.exists() and path.read_bytes()[-8:-4]==b'IEND':continue
        battery=(ctypes.c_ubyte*12)()
        while ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(battery)) and battery[0]==0:time.sleep(10)
        sc.frame_set(i)
        r.filepath=str(path)
        print('Frame',i,sc.camera.name,round(sc.view_settings.exposure,2),flush=True)
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
if 'inlay' in args:
    sc.name='04a  |  Turning from the inscription'
    sc.frame_start=481
    sc.frame_end=516
    sc.frame_set(480)
    cam=sc.camera
    print(cam.name,cam.location[:],cam.data.lens,flush=True)
    assert abs(cam.data.lens-49)<.01
    for i in range(481,520):
        u=(i-480)/36
        v=1+u*36/71
        x=6.62+.86*v-1.65*ease(u/1.16)
        y=-2.88+.26*v-.58*ease(u/1.16)
        dz=.29+1.35*(v+.09*math.sin(math.pi*v))
        dx=8.38-(6.62+.86*v)
        dist=math.hypot(dx,-.055-(-2.88+.26*v))
        k=ease(u/1.16)
        key(cam,i,(x,y,1.65),math.atan2(dx,-.055-(-2.88+.26*v))-.85*k,math.atan2(dz,dist)-.56*k,43+6*v-23*k,math.hypot(dist,dz)+5.6*k)
    shoot()
