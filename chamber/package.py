import bpy
from pathlib import Path
D=Path(__file__).resolve().parent
O=D.parent/'outputs'/'Inside Agra'
title='Agra 1653 - Inside the Taj Mahal'
s=bpy.context.scene
w=bpy.context.workspace
assert w.name=='Watch film' and s.frame_end==480
s.name='Watch  |  Inside the Taj Mahal'
s.frame_end=840
s.use_preview_range=False
s.sequence_editor_clear()
s.sync_mode='AUDIO_SYNC'
ed=s.sequence_editor_create()
mp4=O/(title+'.mp4')
m=ed.strips.new_movie(title,str(mp4),2,1)
assert m.frame_final_duration==840
a=ed.strips.new_sound('Morning across the threshold',str(D/'Full.wav'),1,1)
assert a.frame_final_duration==840
for strip in ed.strips:strip.select=False
for f,l in [(481,'Turning from the inlay'),(517,'The open door'),(625,'The inner dome'),(721,'Mumtaz Mahal'),(793,'Parchin kari')]:
    s.timeline_markers.new(l,frame=f)
for source,wsname,editname in [('Inlay','Surface','Edit turn'),('Hall','Shading','Edit chamber')]:
    with bpy.data.libraries.load(str(D/(source+'.blend')),link=False) as (av,want):
        want.scenes=[av.scenes[0]]
    model=want.scenes[0]
    model.use_fake_user=True
    model.render.use_sequencer=False
    model.frame_set(635 if source=='Hall' else 481)
    model.render.filepath='//Frames/'+source+'_'
    wk=bpy.data.workspaces[wsname]
    wk.name=editname
    wk.use_pin_scene=True
    with bpy.context.temp_override(window=bpy.context.window,screen=wk.screens[0]):
        bpy.context.window.scene=model
        for ar in wk.screens[0].areas:
            if ar.type=='VIEW_3D':
                v=ar.spaces.active
                v.shading.type='SOLID'
                v.shading.color_type='MATERIAL'
                v.camera=model.camera
                v.region_3d.view_perspective='CAMERA'
                v.overlay.show_overlays=False
for im in list(bpy.data.images):
    if im.name.startswith('citrus8.hdr.') and bpy.data.images.get('citrus8.hdr'):
        im.user_remap(bpy.data.images['citrus8.hdr'])
bpy.context.window.scene=s
w.sequencer_scene=s
s.frame_set(1)
note=bpy.data.texts.get('The Threshold') or bpy.data.texts.new('Film')
note.clear()
note.name='Inside the Taj Mahal'
note.write("""AGRA  /  1653

INSIDE THE TAJ MAHAL
35 seconds at 24 fps

Space to play or pause
Ctrl Space to enlarge

Edit river     60–179
Edit gate      65–256
Edit arch      313–480
Edit turn      481–516
Edit chamber   517–840

Keep the MP4 alongside this file.
The sound and textures are packed.
See Reconstruction notes for sources.
""")
note.cursor_set(0,character=0)
bpy.data.texts.new('Reconstruction notes').write((O/'Reconstruction notes.txt').read_text(encoding='utf-8'))
for ar in w.screens[0].areas:
    if ar.type=='TEXT_EDITOR':ar.spaces.active.text=note
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
m.filepath='//'+mp4.name
assert a.sound.packed_file.size>=6720000
assert len(bpy.data.scenes)==6 and bpy.context.scene==s
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(O/(title+'.blend')),relative_remap=False,compress=True)
print('Complete',len(bpy.data.objects),s.frame_end)
