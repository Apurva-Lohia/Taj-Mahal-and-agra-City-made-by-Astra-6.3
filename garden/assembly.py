# Add a playback workspace without putting the film in the render path of the animated scene.
import bpy,sys
from pathlib import Path
D=Path(__file__).resolve().parent
live='--publish' in sys.argv
src=bpy.context.scene
original=set(bpy.data.actions)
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
st.frame_start=1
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

# Move native pre-roll into positive frame space for the scene editor.
for action in set(bpy.data.actions)-original:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:
                        kp.co.x+=120
                        kp.handle_left.x+=120
                        kp.handle_right.x+=120
                    fc.update()
river.use_preview_range=False
river.frame_end=378
river.frame_start=1
river.frame_set(1)
river['Film time']='River frames 1 to 378 correspond directly to frames 1–378 in this assembly.'
river['Timing']='The original camera starts at 121. New approach frames 1–120. The gate cut is at 379.'
river.timeline_markers.clear()
river.timeline_markers.new('Extended approach',frame=1)
river.timeline_markers.new('Original start',frame=121)
s=bpy.data.scenes.new('Assembly   /   Agra • 24 fps')
s.render.engine='CYCLES'
s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.resolution_percentage=100;s.render.fps=24
s.render.use_sequencer=True
s.frame_start=1;s.frame_end=886
s.sync_mode='AUDIO_SYNC'
s.use_fake_user=True
s.render.filepath='//Assembly frames/Agra_'
ed=s.sequence_editor_create()
for title,offset,cam_scene in [('Yamuna • the extended approach',1,river),('Through the gate and down to the fountain',379,src)]:
    clip=ed.strips.new_scene(title,cam_scene,2,offset)
    clip.scene_input='CAMERA'
    print('Clip',clip.frame_final_start,clip.frame_final_end)
    assert clip.frame_final_end==(379 if offset==1 else 887)
sound=ed.strips.new_sound('Stereo master',str(D/'Trilogy.wav'),1,1)
sound.sound=st.sound
assert sound.frame_final_duration==886
for i,l in [(1,'First Crossing'),(360,'The Great Gate'),(379,'Match cut'),(599,'Garden of Paradise'),(823,'Lotus fountain')]:s.timeline_markers.new(l,frame=i)
s.frame_set(756)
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
w.name='Camera cuts'
w.sequencer_scene=s
w.use_pin_scene=True
bpy.context.window.scene=s
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.type='SEQUENCE_EDITOR'
        area.spaces.active.view_type='SEQUENCER'
        area.spaces.active.show_region_ui=False
    elif area.type=='PROPERTIES':
        area.type='TEXT_EDITOR'
        guide=bpy.data.texts.new('Timeline guide')
        guide.write("""AGRA  •  1653

CAMERA CUTS
This is the native 3D edit. F12 renders the active cut.

EDIT IN 3D
The gate begins at frame 20.
The garden runs from frame 240 through 527.

EDIT RIVER
The extended river runs from frame 1 through 378.

This version has the complete mix and 3D sets packed. A full-resolution render takes time in Cycles.

The planting, dress and staging are interpretations.
""")
        guide.cursor_set(0,character=0)
        area.spaces.active.text=guide
        area.spaces.active.show_word_wrap=True
        area.spaces.active.show_line_numbers=False
bpy.context.preferences.filepaths.save_version=0
bpy.data.orphans_purge(do_recursive=True)
for txt in bpy.data.texts:
    if txt.name.startswith('Agra   /'):
        v=txt.as_string().replace('The river model uses its original camera clock, frames -119 to 258.','The river starts at 1 and ends at 378 in this 3D assembly.').replace('The full film uses the MP4 beside this project.','This is an editable scene-strip assembly.')
        txt.clear();txt.write(v)
bpy.ops.wm.save_as_mainfile(filepath=str(D.parent/'outputs'/'Agra - Three scenes editable.blend'),relative_remap=False,compress=True)
print('Editable cut saved',len(s.sequence_editor.strips),s.frame_end,flush=True)
