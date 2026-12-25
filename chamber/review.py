import bpy
from pathlib import Path
s=bpy.context.scene
h=Path(__file__).resolve().parent
folder=h/'preview'
folder.mkdir(exist_ok=True)
assert bpy.context.workspace.name=='Watch film'
assert s.frame_end==840 and s.render.fps==24 and len(bpy.data.scenes)==6
ss=s.sequence_editor.strips
assert next(t for t in ss if t.type=='SOUND').sound.packed_file.size>=6720000
m=next(t for t in ss if t.type=='MOVIE')
assert Path(bpy.path.abspath(m.filepath)).is_file() and m.frame_final_duration==840
for sc in bpy.data.scenes:
    print(sc.name,len(sc.objects),sc.frame_start,sc.frame_end,flush=True)
    if sc!=s:assert sc.camera
for i in [1,479,480,481,516,517,624,698,721,793,840]:
    s.frame_set(i)
    s.render.filepath=str(folder/f'{i:04d}.png')
    bpy.ops.render.render(write_still=True)
print('Review completed')
