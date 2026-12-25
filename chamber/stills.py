import bpy,sys,ctypes,time,math
from pathlib import Path
H=Path(__file__).resolve().parent
exec((H/'take.py').read_text())
setup()
r.resolution_percentage=200
r.use_motion_blur=False
c.samples=64
c.adaptive_threshold=.024
out=H.parent/'outputs'/'Inside Agra'/'4K'
out.mkdir(exist_ok=True)
for i,n in [(634,'The octagonal chamber'),(710,'The inner dome'),(775,'The marble enclosure'),(799,'Inlaid flowers'),(840,'Mumtaz Mahal')]:
    battery=(ctypes.c_ubyte*12)()
    while ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(battery)) and battery[0]==0:time.sleep(10)
    sc.frame_set(i)
    r.filepath=str(out/(n+'.png'))
    print(i,sc.camera.name,flush=True)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
