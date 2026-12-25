import bpy
from pathlib import Path
s=bpy.context.scene
d=Path(__file__).resolve().parent/'checks'
d.mkdir(exist_ok=True)
assert len(bpy.data.scenes)==4
assert s.frame_end==480 and s.render.fps==24
assert bpy.context.workspace.name=='Watch film'
a=s.sequence_editor.strips
assert next(q for q in a if q.type=='SOUND').sound.packed_file.size>=3840000
m=next(q for q in a if q.type=='MOVIE')
assert m.frame_final_duration==480 and Path(bpy.path.abspath(m.filepath)).is_file()
for sc in bpy.data.scenes:
    print(sc.name,len(sc.objects),sc.frame_start,sc.frame_end)
    if sc!=s:assert sc.camera
for i in (1,120,121,264,265,312,313,408,409,480):
    s.frame_set(i)
    s.render.filepath=str(d/f'check_{i:04d}.png')
    bpy.ops.render.render(write_still=True)
print('Playback project verified')
