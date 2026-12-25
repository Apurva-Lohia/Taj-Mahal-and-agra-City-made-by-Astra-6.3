import bpy
from pathlib import Path
D=Path(__file__).parent.resolve()
w=bpy.data.workspaces['Watch film']
src=bpy.context.scene
print('Main',bpy.context.workspace.name,src.name,src.camera,src.render.use_sequencer)
print('Screens',[(a.type,a.width,a.height) for a in w.screens[0].areas])
s=w.sequencer_scene
assert src!=s and src.camera
print('Playback:',s.name,s.frame_end)
for a in s.sequence_editor.strips:
    if a.type=='MOVIE':print('Film',bpy.path.abspath(a.filepath),a.frame_final_duration);assert Path(bpy.path.abspath(a.filepath)).is_file()
    if a.type=='SOUND':print('Packed audio',a.sound.packed_file.size)
print('main audio',src.sequence_editor.strips[0].sound.packed_file.size)
print('HDR',bpy.data.images['citrus8.hdr'].packed_file.size)
with bpy.context.temp_override(window=bpy.context.window,screen=w.screens[0]):
    print('current workspace',bpy.context.workspace.name,'scene',bpy.context.scene.name)
    print([(a.type,a.spaces.active.view_type,a.spaces.active.use_zoom_to_fit) for a in bpy.context.screen.areas if a.type=='SEQUENCE_EDITOR'])
for i in [1,s.frame_end]:
    src.frame_set(i)
    s.frame_set(i)
    s.render.filepath=str(D/'tests'/('watch_%04d.png'%i))
    bpy.ops.render.render(write_still=True,scene=s.name)
