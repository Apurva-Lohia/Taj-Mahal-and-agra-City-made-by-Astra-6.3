# Add a playback workspace without putting the film in the render path of the animated scene.
import bpy,sys
from pathlib import Path
D=Path(__file__).resolve().parent
live='--publish' in sys.argv
src=bpy.context.scene
p=D.parent/'outputs'/'Agra 02 - Through the Great Gate.mp4' if live else D/'tests'/'grade.mp4'
prefix='//'+p.name
name='Agra 02 - Through the Great Gate.blend' if live else 'review.blend'
dst=p.parent/name
# The river remains on its native clock. Bring it into the same project with its own camera.
with bpy.data.libraries.load(str(D/'bridge'/'river.blend'),link=False) as (available,wanted):
    wanted.scenes=[next(k for k in available.scenes if k.startswith('IIa'))]
river=wanted.scenes[0]
river.use_fake_user=True
river.frame_start=240;river.frame_end=258;river.frame_set(240)
river.render.filepath='//River frames/River_'
river.render.use_sequencer=False
river.name='IIa   /   On the Yamuna'
river['Film time']='Native 240 through 258 are movie frames 1 through 19.'
src.name='IIb   /   Through the Great Gate'
src.frame_start=20
src.frame_end=240
src.use_fake_user=True
src.render.use_sequencer=False
src.frame_set(61)
# Reuse the packed sky given both scenes use the same photo.
sky=bpy.data.images.get('citrus8.hdr')
for texture in list(bpy.data.images):
    if texture!=sky and texture.name.startswith('citrus8.hdr.'):
        texture.user_remap(sky)
s=bpy.data.scenes.new('Screening  •  Through the Great Gate')
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.view_settings.exposure=0
s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.fps=24
s.sync_mode='AUDIO_SYNC'
s.frame_start=1
s.frame_end=240 if live else 27
s.render.use_sequencer=True
s.render.image_settings.file_format='PNG'
s.render.filepath='//Screening/Film_'
s.render.engine='BLENDER_WORKBENCH'
s.world=src.world
s.use_fake_user=True
ed=s.sequence_editor_create()
m=ed.strips.new_movie('Through the Great Gate   /   Finished film',str(p),2,1)
assert m.frame_final_duration==s.frame_end,(m.frame_final_duration,s.frame_end)
m.filepath=prefix
audio=ed.strips.new_sound('Ferry, footsteps and the garden',str(D/'GatewayMatch.wav'),1,1)
audio.sound=src.sequence_editor.strips[0].sound
audio.frame_final_end=s.frame_end+1
src.render.use_sequencer=False
for st in ed.strips:st.select=False
s.frame_set(1)
# Pin the two model workspaces to the correct camera and time range.
for ws,title,model in [('Modeling','Edit in 3D',src),('Detail','Edit river',river)]:
    wk=bpy.data.workspaces[ws]
    wk.name=title
    wk.use_pin_scene=True
    with bpy.context.temp_override(window=bpy.context.window,screen=wk.screens[0]):
        bpy.context.window.scene=model
        for a in wk.screens[0].areas:
            if a.type=='VIEW_3D':
                a.spaces.active.camera=model.camera
                a.spaces.active.region_3d.view_perspective='CAMERA'
            elif a.type=='PROPERTIES':
                a.type='OUTLINER'
            elif a.type=='OUTLINER':
                a.type='DOPESHEET_EDITOR'
                a.ui_type='TIMELINE'
w=bpy.context.workspace
w.name='Watch film'
w.sequencer_scene=s
w.use_scene_time_sync=False
bpy.context.window.scene=s
w.use_pin_scene=True
with bpy.context.temp_override(window=bpy.context.window,screen=w.screens[0]):
    bpy.context.window.scene=s
    for a in w.screens[0].areas:
        if a.type=='VIEW_3D':
            a.type='SEQUENCE_EDITOR'
            v=a.spaces.active
            print('active',bpy.context.workspace.name, v.type)
            v.view_type='PREVIEW'
            v.use_zoom_to_fit=True
            v.show_region_ui=False
            v.show_region_toolbar=False
            v.show_overlays=False
            v.show_gizmo=False
        elif a.type=='PROPERTIES':
            a.type='SEQUENCE_EDITOR'
            a.spaces.active.view_type='SEQUENCER'
            a.spaces.active.show_region_ui=False
            a.spaces.active.show_region_toolbar=False
        elif a.type=='OUTLINER':
            a.type='TEXT_EDITOR'
            a.spaces.active.show_line_numbers=False
            a.spaces.active.show_word_wrap=True
            a.spaces.active.show_region_ui=False
bpy.context.window.scene=s
text=bpy.data.texts.new('How to play')
text.write("""THROUGH THE GREAT GATE
Agra, c. 1653

Space   Play / Pause
Ctrl Space   Maximize preview

Watch film reads the MP4 beside this file.

Edit in 3D   Garden and gate
Edit river   Ferry and Yamuna

F12 renders the selected camera in either set.
See Film notes for credits and timing.
""")
text.cursor_set(0,character=0)
for a in w.screens[0].areas:
    if a.type=='TEXT_EDITOR':a.spaces.active.text=text
s.timeline_markers.new('First Crossing',frame=1)
s.timeline_markers.new('Great Gate',frame=20)
if live:s.timeline_markers.new('The arch',frame=61)
s.frame_set(1)
assert bpy.context.scene==s
for name in ['Edit in 3D','Edit river']:
    with bpy.context.temp_override(window=bpy.context.window,screen=bpy.data.workspaces[name].screens[0]):
        print('PINNED',name,bpy.context.scene.name)
bpy.context.preferences.filepaths.save_version=0
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),relative_remap=False,compress=True)
print('REVIEW',s.frame_end,src.render.use_sequencer,w.sequencer_scene,[(a.type,a.width,a.height) for a in w.screens[0].areas])
