"""Render from the saved 3D scenes, or encode the resulting PNG sequence."""
from pathlib import Path
import sys, subprocess, argparse, os, shutil, wave

root = Path(__file__).resolve().parent
if not (root / 'outputs').exists() and (root.parent / 'outputs').exists():
    root = root.parent
master = root / 'outputs/Living City/Agra 1653 - The Living City.blend'
audio = root / 'bazaar/Full.wav'
frames = root / 'new_render'
# Final timeline order. Source frames are local to each saved scene.
shots = [
    ('First crossing',60,179), ('Dawning over the charbagh',65,256),
    ('The south portal',313,480), ('Turning from the inscription',481,516),
    ('In the octagon',517,840), ('Return',841,912), ('Terrace',65,136),
    ('Street',985,1200), ('City',1201,1320)
]

def in_blender(args):
    import bpy
    scenes = {s.name.split('|')[-1].strip():s for s in bpy.data.scenes}
    timeline = []
    for title, start, end in shots:
        scene = scenes[title]
        assert scene.camera and (scene.frame_start,scene.frame_end)==(start,end), title
        assert scene.render.resolution_x==1920 and scene.render.resolution_y==1080, title
        print(title, len(timeline)+1, len(timeline)+end-start+1, flush=True)
        timeline.extend((scene,i) for i in range(start,end+1))
    assert len(timeline)==1320
    assert master.with_suffix('.mp4').is_file()
    with wave.open(str(audio),'rb') as w:
        assert w.getnframes()==55*w.getframerate()
    for im in bpy.data.images:
        if im.source=='FILE' and not im.packed_file and im.users and not Path(bpy.path.abspath(im.filepath)).is_file():
            print('Check external texture',im.name,im.filepath)
    if args.mode=='check':
        return
    if not args.cpu:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX'
        prefs.refresh_devices()
        for dev in prefs.devices:
            dev.use = dev.type=='OPTIX'
        if not any(dev.use for dev in prefs.devices):
            raise RuntimeError('No OptiX device. Try --cpu.')
    frames.mkdir(exist_ok=True)
    current = None
    for n in range(args.first,args.last+1):
        scene,local = timeline[n-1]
        target = frames / f'film_{n:04d}.png'
        if target.exists():
            with target.open('rb') as f:
                if target.stat().st_size>12:
                    f.seek(-8,2)
                    if f.read(4)==b'IEND':
                        continue
        if current!=scene:
            bpy.context.window.scene=scene
            current=scene
            scene.render.use_sequencer=False
            scene.render.use_persistent_data=True
            scene.render.image_settings.file_format='PNG'
            scene.render.resolution_percentage=100
            scene.cycles.device='CPU' if args.cpu else 'GPU'
        scene.frame_set(local)
        scene.render.filepath=str(target)
        bpy.ops.render.render(write_still=True,scene=scene.name)

def encode():
    sys.path.insert(0,str(root/'garden'))
    from encode import finish
    for n in range(1,1321):
        p=frames/f'film_{n:04d}.png'
        if not p.is_file():
            raise FileNotFoundError(p)
    subprocess.run(['ffmpeg','-n','-framerate','24','-start_number','1','-i',
        str(frames/'film_%04d.png'),'-i',str(audio),'-filter_threads','4','-vf',finish,
        '-c:v','libx264','-crf','12','-preset','veryfast','-threads','6','-g','24',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
        '-c:a','aac','-b:a','256k','-movflags','+faststart',str(frames/'Agra.mp4')],check=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['check','render','encode'])
    parser.add_argument('--first',type=int,default=1)
    parser.add_argument('--last',type=int,default=1320)
    parser.add_argument('--cpu',action='store_true')
    inside='bpy' in sys.modules and '--' in sys.argv
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if inside else sys.argv[1:])
    if not 1<=args.first<=args.last<=1320:
        parser.error('Use a range within 1 to 1320')
    if inside:
        in_blender(args)
    elif args.mode=='encode':
        encode()
    else:
        blender=os.getenv('BLENDER') or shutil.which('blender') or r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
        subprocess.run([blender,'-b','--factory-startup','-noaudio',str(master),
            '--python-exit-code','1','-P',str(Path(__file__).resolve()),'--',*sys.argv[1:]],check=True)
