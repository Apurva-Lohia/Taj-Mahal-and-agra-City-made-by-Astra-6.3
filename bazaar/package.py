import bpy
from pathlib import Path
D=Path(__file__).resolve().parent
O=D.parent/'outputs'/'Living City'
title='Agra 1653 - The Living City'
s=bpy.context.scene
w=bpy.context.workspace
assert w.name=='Watch film' and s.frame_end==840
s.name='Watch  |  The Living City'
s.frame_end=1320
s.use_preview_range=False
s.sequence_editor_clear()
s.sync_mode='AUDIO_SYNC'
ed=s.sequence_editor_create()
mp4=O/(title+'.mp4')
m=ed.strips.new_movie(title,str(mp4),2,1)
assert m.frame_final_duration==1320
a=ed.strips.new_sound('Morning across the threshold',str(D/'Full.wav'),1,1)
assert a.frame_final_duration==1320
for strip in ed.strips:strip.select=False
for f,l in [(841,'Departure'),(877,'Daylight'),(913,'Terrace'),(985,'Taj Ganj'),(1201,'Akbarabad')]:
    s.timeline_markers.new(l,frame=f)
for source,wsname,editname in [('Return','UV Editing','Edit departure'),('Terrace','Geometry Nodes','Edit terrace'),('Street','Scripting','Edit bazaar'),('City','Compositing','Edit city')]:
    with bpy.data.libraries.load(str(D/(source+'.blend')),link=False) as (av,want):
        want.scenes=[av.scenes[0]]
    model=want.scenes[0]
    model.use_fake_user=True
    model.render.use_sequencer=False
    model.frame_set(dict(Return=841,Terrace=65,Street=1149,City=1280)[source])
    model.render.filepath='//Frames/'+source+'_'
    wk=bpy.data.workspaces[wsname]
    wk.name=editname
    wk.use_pin_scene=True
    with bpy.context.temp_override(window=bpy.context.window,screen=wk.screens[0]):
        bpy.context.window.scene=model
        if not any(ar.type=='VIEW_3D' for ar in wk.screens[0].areas):max(wk.screens[0].areas,key=lambda ar:ar.width*ar.height).type='VIEW_3D'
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
note=bpy.data.texts.get('Inside the Taj Mahal') or bpy.data.texts.new('Film')
note.clear()
note.name='The Living City'
note.write("""AGRA  /  1653

THE LIVING CITY
55 seconds at 24 fps

Space to play or pause
Ctrl Space to enlarge

Edit river     60–179
Edit gate      65–256
Edit arch      313–480
Edit turn      481–516
Edit chamber   517–840
Edit departure 841–912
Edit terrace   65–136
Edit bazaar    985–1200
Edit city      1201–1320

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
assert a.sound.packed_file.size>=10560000
assert len(bpy.data.scenes)==10 and bpy.context.scene==s
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(O/(title+'.blend')),relative_remap=False,compress=True)
print('Complete',len(bpy.data.objects),s.frame_end)
