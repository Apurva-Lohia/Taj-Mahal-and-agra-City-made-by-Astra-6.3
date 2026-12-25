# Add a playback workspace without putting the film in the render path of the animated scene.
import bpy,sys
from pathlib import Path
D=Path(__file__).resolve().parent
live='--publish' in sys.argv
src=bpy.context.scene
p=D.parent/'outputs'/'Yamuna - First Crossing.mp4' if live else D/'tests'/'grade.mp4'
prefix='//'+p.name
name='Yamuna - First Crossing.blend' if live else 'review.blend'
dst=p.parent/name
s=bpy.data.scenes.new('Screening  •  Dawn on the Yamuna')
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.view_settings.exposure=0
s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.fps=24
s.sync_mode='AUDIO_SYNC'
s.frame_start=1
s.frame_end=240 if live else 14
s.render.use_sequencer=True
s.render.image_settings.file_format='PNG'
s.render.filepath='//Screening/Film_'
s.render.engine='BLENDER_WORKBENCH'
s.world=src.world
s.use_fake_user=True
ed=s.sequence_editor_create()
m=ed.strips.new_movie('First Crossing  /  Cycles render',str(p),2,1)
assert m.frame_final_duration==s.frame_end,(m.frame_final_duration,s.frame_end)
m.filepath=prefix
audio=ed.strips.new_sound('Water, oars & early birds',str(D/'Yamuna.wav'),1,1)
audio.sound=src.sequence_editor.strips[0].sound
audio.frame_final_end=s.frame_end+1
src.render.use_sequencer=False
for st in ed.strips:st.select=False
s.frame_set(1)
src.frame_set(1)
w=bpy.data.workspaces['Modeling']
w.name='Watch film'
w.sequencer_scene=s
w.use_scene_time_sync=False
bpy.context.workspace.use_pin_scene=True
bpy.context.window.scene=src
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
            a.type='DOPESHEET_EDITOR'
            a.ui_type='TIMELINE'
bpy.context.window.scene=src
bpy.context.workspace.name='Edit in 3D'
text=bpy.data.texts.new('How to play')
text.write("Watch film  •  The preview workspace uses the MP4 alongside this file.\nEdit in 3D  •  Camera animation, materials and sound. F12 renders the 3D set.\nThe original scene and its lighting and sound are self-contained.\n")
bpy.context.preferences.filepaths.save_version=0
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),relative_remap=False,compress=True)
print('REVIEW',s.frame_end,src.render.use_sequencer,w.sequencer_scene,[(a.type,a.width,a.height) for a in w.screens[0].areas])
