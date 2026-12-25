import bpy,sys,math
from pathlib import Path
home=Path(__file__).resolve().parent
s=bpy.context.scene
cam=s.camera
cam.animation_data_clear()
cam.data.animation_data_clear()
s.frame_start=65
s.frame_end=256
s.timeline_markers.clear()
s.timeline_markers.new('Great Gate',frame=65)
s.timeline_markers.new('Charbagh',frame=209)
s.name='02  |  Dawning over the charbagh'
for i in range(63,260):
    u=(i-65)/191
    def ease(x):
        t=max(0,min(1,x))
        return t*t*t*(10+t*(-15+6*t))
    a=ease((u-.09)/.89)
    cam.location=(0,-352.45+14.65*u,2.888)
    cam.rotation_euler=(math.radians(94.25-2.74*a),0,0)
    cam.data.lens=30.5+10.0*a
    cam.data.dof.focus_distance=46+22*a
    for k in ['location','rotation_euler']:cam.keyframe_insert(data_path=k,frame=i)
    cam.data.keyframe_insert(data_path='lens',frame=i)
    cam.data.dof.keyframe_insert(data_path='focus_distance',frame=i)
    s.view_settings.exposure=-.21-.32*ease((u-.07)/.55)
    s.view_settings.keyframe_insert(data_path='exposure',frame=i)
# Use shared production setup, with native clock per shot.
source=(home.parent/'garden'/'render.py').read_text()
exec(compile(source.split("if args[0]=='still':")[0],str(home/'gate.py'),'exec'))
s.frame_set(65)
s.cycles.samples=32
s.render.filepath='//gate/film_'
dest=home/'gate'
dest.mkdir(exist_ok=True)
if 'save' in args:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(home/'Gate.blend'),compress=True,relative_remap=False)
if 'tests' in args: targets=[65,141,208,256]
else: targets=range(65,257)
for i in targets:
    capture(i,dest/f'film_{i:04d}.png')
