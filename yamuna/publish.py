# Publish the editable exterior shot, ready for F12 or a full PNG sequence.
scene.frame_set(1)
scene.camera=cam
scene.sync_mode='AUDIO_SYNC'
scene['Period']='An interpretation of Agra in 1653 shortly after completion. Open gallery, geometric inlay, planting, costume, movement and light are reconstructions.'
scene['Picture']='24 fps • 10 seconds • 37.6 mm • 1920 × 1080 • Cycles • AgX'
scene['Sound']='Stereo 48 kHz. Water against a boat, wooden oars, Indian dawn birds and breeze. See the credits in the Text Editor.'
scene['Orientation']='North is +Y. Scale is metres. The river sits 8.86 m below the terrace.'
scene['Shot']='Camera and river ferry animate from frame 1 to 240. Press F12 for a full-quality frame. The MP4 includes a subtle finishing grade.'
credits=bpy.data.texts.new('Yamuna   •   Film notes & sources')
credits.write("""FIRST CROSSING
Agra, on the Yamuna, c. 1653

This file contains the exterior set for one ten-second camera movement.
The full Agra walk-through and its interior are preserved in the earlier file.
Use the camera view for the shot and F12 for a Cycles frame. Allow time
for the GPU to build the scene. Original world light and audio are packed.
The movie receives a light finishing grade when encoded.

The reconstruction uses a historic open river gallery, white marble plinth,
golden finial, and the paired flanking buildings. The arcade count, surface
patterns, vessel, planting and activity are interpretive. The inlays use
ornamental geometry in place of calligraphy. The water uses animated wave
components, wind ripples, and a wake shader timed to the ferry. The sky
comes from a modern photograph relit for this scene.

ARCHITECTURE
https://www.archnet.org/sites/1559
https://www.tajmahal.gov.in/the-taj-exteriors.aspx
https://whc.unesco.org/en/list/252/

SKY
Citrus Orchard Road (Pure Sky), Poly Haven. CC0.
https://polyhaven.com/a/citrus_orchard_road_puresky

"""+(D/'soundlab'/'Credits.txt').read_text(encoding='utf-8'))
se=scene.sequence_editor_create()
audio=se.strips.new_sound('First crossing   •   stereo ambience',str(D/'Yamuna.wav'),channel=1,frame_start=1)
audio.volume=1
bpy.ops.file.pack_all()
for i in bpy.data.images:
    if i.name=='citrus8.hdr':i.filepath='//resources/Citrus Orchard Road.hdr'
for snd in bpy.data.sounds:
    if snd.packed_file:snd.filepath='//resources/Yamuna.wav'
for sp in bpy.data.screens:
    for area in sp.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.overlay.show_overlays=False
            v.clip_start=.06;v.clip_end=3800
            v.shading.type='SOLID';v.shading.color_type='MATERIAL'
            v.shading.background_type='VIEWPORT'
            v.shading.background_color=(.32,.39,.465)
            v.camera=cam
            v.region_3d.view_perspective='CAMERA'
            v.region_3d.view_camera_zoom=17
            v.region_3d.view_camera_offset=(0,0)
            v.show_region_ui=False
        if area.type=='TEXT_EDITOR':
            area.spaces.active.text=credits
for k,ws in enumerate(bpy.data.workspaces):
    if ws.name=='Guided tour': ws.name='First crossing'
    if ws.name=='Walk inside':ws.name='Modeling'
    if ws.name=='Explore bazaar':ws.name='Detail'
    if ws.name=='Agra overview':ws.name='Surface'
for o in bpy.data.objects:o.select_set(False)
cam.select_set(True)
bpy.context.view_layer.objects.active=cam
r.filepath='//Yamuna frames/Yamuna_'
r.use_overwrite=True
r.use_sequencer=True
r.image_settings.compression=22
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'outputs'/'Yamuna - First Crossing.blend'),compress=True,relative_remap=False)
print('Saved',len(scene.objects),'objects. Sound',audio.sound.packed_file.size,'bytes',flush=True)
