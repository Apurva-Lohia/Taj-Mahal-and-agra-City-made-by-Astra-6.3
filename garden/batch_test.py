from pathlib import Path
import bpy, time, ctypes
D=Path(__file__).resolve().parent
exec((D/'render.py').read_text().split("if args[0]")[0])
def plugged(*unused):
    if power()[0]!=1:
        print("Paused until AC returns",flush=True)
        while power()[0]!=1: time.sleep(5)
bpy.app.handlers.render_pre.append(plugged)
s.cycles.samples=24
s.use_preview_range=False
s.frame_start=391
s.frame_end=394
r.use_placeholder=False
def report(scene,*unused):
    global tick
    now=time.perf_counter()
    print(mode,scene.frame_current,round(now-tick,3),flush=True)
    tick=now
bpy.app.handlers.render_write.append(report)
for mode in ('single','batch'):
    folder=D/'speedcheck'/mode
    folder.mkdir(parents=True,exist_ok=True)
    tick=time.perf_counter()
    if mode=='single':
        for i in range(391,395):
            s.frame_set(i)
            r.filepath=str(folder/f'film_{i:04d}.png')
            bpy.ops.render.render(write_still=True)
    else:
        r.filepath=str(folder/'film_####')
        r.image_settings.compression=0
        bpy.ops.render.render(animation=True)
