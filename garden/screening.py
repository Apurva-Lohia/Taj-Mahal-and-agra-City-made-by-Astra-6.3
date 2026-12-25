# Add a playback workspace without putting the film in the render path of the animated scene.
import bpy,sys
from pathlib import Path
D=Path(__file__).resolve().parent
live='--publish' in sys.argv
src=bpy.context.scene
p=D.parent/'outputs'/'Agra - The Garden of Paradise.mp4' if live else D/'tests'/'grade.mp4'
prefix='//'+p.name
name='Agra - The Garden of Paradise.blend' if live else 'review.blend'
dst=p.parent/name
# The river remains on its native clock. Bring it into the same project with its own camera.
with bpy.data.libraries.load(str(D/'prelude'/'river.blend'),link=False) as (available,wanted):
    wanted.scenes=[next(k for k in available.scenes if k.startswith('I   /'))]
river=wanted.scenes[0]
river.use_fake_user=True
river.frame_set(-119)
river.render.filepath='//River frames/River_'
river.render.use_sequencer=False
rs=river.sequence_editor_create()
st=rs.strips.new_sound('First Crossing',str(D/'Trilogy.wav'),channel=1,frame_start=-119)
st.sound=src.sequence_editor.strips[0].sound
river.name='I   /   On the Yamuna'
river['Film time']='Native -119 through 258 match film frames 1 to 378.'
src.name='II + III   /   Gate and charbagh'
src.frame_start=20
src.frame_end=527
src.use_fake_user=True
src.render.use_sequencer=False
src.frame_set(398)
# Reuse the packed sky given both scenes use the same photo.
sky=bpy.data.images.get('citrus8.hdr')
for texture in list(bpy.data.images):
    if texture!=sky and texture.name.startswith('citrus8.hdr.'):
        texture.user_remap(sky)
s=bpy.data.scenes.new('Screening  •  The Garden of Paradise')
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.view_settings.exposure=0
s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.fps=24
s.sync_mode='AUDIO_SYNC'
s.frame_start=1
s.frame_end=886 if live else 27
s.render.use_sequencer=True
s.render.image_settings.file_format='PNG'
s.render.filepath='//Screening/Film_'
s.render.engine='BLENDER_WORKBENCH'
s.world=src.world
s.use_fake_user=True
ed=s.sequence_editor_create()
m=ed.strips.new_movie('The Garden of Paradise   /   Finished film',str(p),2,1)
assert m.frame_final_duration==s.frame_end,(m.frame_final_duration,s.frame_end)
m.filepath=prefix
audio=ed.strips.new_sound('Ferry, footsteps and the garden',str(D/'Trilogy.wav'),1,1)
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
text.write("""THE GARDEN OF PARADISE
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
s.timeline_markers.new('The Great Gate',frame=360)
s.timeline_markers.new('Garden of Paradise',frame=599)
s.timeline_markers.new('Lotus fountain',frame=823)
s.frame_set(1)
assert bpy.context.scene==s
for name in ['Edit in 3D','Edit river']:
    with bpy.context.temp_override(window=bpy.context.window,screen=bpy.data.workspaces[name].screens[0]):
        print('PINNED',name,bpy.context.scene.name)
bpy.context.preferences.filepaths.save_version=0
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),relative_remap=False,compress=True)
print('REVIEW',s.frame_end,src.render.use_sequencer,w.sequencer_scene,[(a.type,a.width,a.height) for a in w.screens[0].areas])
