import bpy
from pathlib import Path
D=Path(__file__).resolve().parent
out=D.parent/'outputs'/'Agra 1653'
title='Agra 1653 - The Threshold'
src=bpy.context.scene
src.use_fake_user=True
src.sequence_editor_clear()
src.frame_set(65)
src.render.filepath='//Frames/Gate_'
def load(file):
    with bpy.data.libraries.load(str(file),link=False) as (available,wanted):
        wanted.scenes=[available.scenes[0]]
    ob=wanted.scenes[0]
    ob.use_fake_user=True
    ob.render.use_sequencer=False
    return ob
river=load(D.parent/'garden'/'prelude'/'river.blend')
river.frame_start=60
river.frame_end=179
river.use_preview_range=False
river.frame_set(60)
river.name='01  |  First crossing'
river.render.filepath='//Frames/River_'
river.cycles.samples=24
river.cycles.adaptive_threshold=min(.029,river.cycles.adaptive_threshold)
for m in bpy.data.materials:
    if not m.node_tree:continue
    nodes=m.node_tree.nodes
    if any(n.type=='GROUP' and n.node_tree and 'River inversion' in n.node_tree.name for n in nodes) and not any(n.type=='EMISSION' or (n.type=='BSDF_PRINCIPLED' and (n.inputs['Emission Strength'].is_linked or n.inputs['Emission Strength'].default_value>0)) for n in nodes):
        m.cycles.emission_sampling='NONE'
arch=load(D/'Threshold.blend')
arch.render.filepath='//Frames/Portal_'
sky=bpy.data.images.get('citrus8.hdr')
for tex in list(bpy.data.images):
    if sky and tex!=sky and tex.name.startswith('citrus8.hdr.'):tex.user_remap(sky)
s=bpy.data.scenes.new('Watch  |  The Threshold')
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.fps=24
s.render.engine='BLENDER_WORKBENCH'
s.sync_mode='AUDIO_SYNC'
s.frame_start=1
s.frame_end=480
s.render.use_sequencer=True
s.render.filepath='//Frames/Preview_'
s.use_fake_user=True
ed=s.sequence_editor_create()
p=out/(title+'.mp4')
movie=ed.strips.new_movie(title,str(p),2,1)
assert movie.frame_final_duration==480
audio=ed.strips.new_sound('Morning in Agra',str(D/'Agra.wav'),1,1)
assert audio.frame_final_duration==480
bpy.ops.file.pack_all()
assert audio.sound.packed_file and audio.sound.packed_file.size>=3840000
movie.filepath='//'+p.name
for st in ed.strips:st.select=False
for ws,name,model in [('Modeling','Edit gate',src),('Detail','Edit river',river),('Sculpting','Edit arch',arch)]:
    wk=bpy.data.workspaces.get(ws) or next(w for w in bpy.data.workspaces if w!=bpy.context.workspace and not w.name.startswith('Edit') and any(a.type=='VIEW_3D' for a in w.screens[0].areas))
    wk.name=name
    wk.use_pin_scene=True
    with bpy.context.temp_override(window=bpy.context.window,screen=wk.screens[0]):
        bpy.context.window.scene=model
        for a in wk.screens[0].areas:
            if a.type=='VIEW_3D':
                a.spaces.active.camera=model.camera
                a.spaces.active.region_3d.view_perspective='CAMERA'
                a.spaces.active.overlay.show_overlays=False
ui=(D.parent/'garden'/'screening.py').read_text(encoding='utf-8')
exec(ui[ui.index('w=bpy.context.workspace'):ui.index('text=bpy.data.texts.new')])
text=bpy.data.texts.new('The Threshold')
text.write("""AGRA   /   1653
The Threshold
20 seconds    24 fps

Space to play or pause
Ctrl Space to enlarge

Edit river   60 to 179
Edit gate    65 to 256
Edit arch    313 to 480

Keep the MP4 beside the project.
The sound and scene textures are packed.
The calligraphy is a modern typesetting of the passage.
""")
text.cursor_set(0,character=0)
for a in w.screens[0].areas:
    if a.type=='TEXT_EDITOR':a.spaces.active.text=text
for i,label in [(1,'The Yamuna'),(121,'Great Gate'),(265,'Garden'),(313,'South portal'),(409,'Inlay')]:s.timeline_markers.new(label,frame=i)
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.data.orphans_purge(do_recursive=True)
assert bpy.context.scene==s
bpy.ops.wm.save_as_mainfile(filepath=str(out/(title+'.blend')),relative_remap=False,compress=True)
print('Published',len(bpy.data.objects),len(bpy.data.scenes),flush=True)
