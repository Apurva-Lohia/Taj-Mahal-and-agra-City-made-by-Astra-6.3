import bpy
from pathlib import Path
D=Path(__file__).resolve().parent
w=bpy.context.workspace
s=bpy.context.scene
print('Saved',w.name,s.name)
assert w.name=='Watch film'
assert w.sequencer_scene==s
assert s.render.use_sequencer and s.render.fps==24 and s.frame_start==1
for name,prefix,first,last in [('Edit in 3D','IIb',20,240),('Edit river','IIa',240,258)]:
    with bpy.context.temp_override(window=bpy.context.window,screen=bpy.data.workspaces[name].screens[0]):
        q=bpy.context.scene
        print('Set',q.name,len(q.objects),q.camera,q.frame_start,q.frame_end)
        assert q.name.startswith(prefix) and q.camera and len(q.objects)>270
        assert q.render.engine=='CYCLES' and not q.render.use_sequencer
        assert q.frame_start==first and q.frame_end==last
        assert all(ob.library is None for ob in q.objects)
for a in s.sequence_editor.strips:
    if a.type=='MOVIE':
        actual=Path(bpy.path.abspath(a.filepath))
        print('Screening',actual,a.frame_final_duration)
        assert actual.is_file() and a.frame_final_duration==s.frame_end
    if a.type=='SOUND':
        print('Stereo',a.sound.packed_file.size)
        assert a.sound.packed_file.size==1920044
for im in bpy.data.images:
    if im.source=='FILE':
        print('Sky/material',im.name,im.packed_file.size if im.packed_file else None)
        assert im.packed_file is not None
print('Shadow and foliage animation',len(bpy.data.actions),'actions')
for i in [1,19,20,61,146,s.frame_end]:
    if i>s.frame_end:continue
    s.frame_set(i)
    s.render.filepath=str(D/'tests'/('watch_%04d.png'%i))
    bpy.ops.render.render(write_still=True,scene=s.name)
print('Screening workspace checks complete')
