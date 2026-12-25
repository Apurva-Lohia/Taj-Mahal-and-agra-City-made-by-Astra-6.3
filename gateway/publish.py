scene.frame_set(1)
scene.camera=cam
scene.sync_mode='AUDIO_SYNC'
for key in list(scene.keys()):
    if key not in ('_RNA_UI',):del scene[key]
scene['Period']='A cinematic interpretation of Agra around 1653. See film notes in the Text Editor.'
scene['Picture']='24 fps • 1920 × 1080 • Cycles • AgX • GPU'
scene['Sound']='Stereo 48 kHz • water, ferry, footsteps, voices, birds, breeze and fountains'
scene['Orientation']='North is +Y. One Blender unit is one metre.'
scene['Shot']='The gate begins on film frame 20. F12 renders the editable camera. Watch film plays the graded movie.'
for f,txt in [(20,'Match the finial'),(61,'The great arch'),(158,'Into the light'),(221,'Garden')]:
    scene.timeline_markers.new(txt,frame=f)
credits=bpy.data.texts.new('Agra II   •   Film notes & sources')
credits.write("""THROUGH THE GREAT GATE
Agra, c. 1653

One ten-second film in two locations. The river begins on the exact last
source frame of First Crossing. Its camera, water, ferry, passengers and
flock continue for 18 more frames. The cut crosses to the south side,
aligning the finial before the lens opens up beneath the sandstone arch.

The film uses 24 frames per second. The original river clock runs from
240 to 258, corresponding to film frames 1 to 19. The gate is in film
time from 20 to 240. The film workspace reads the finished MP4 in the
same folder. Both 3D sets, their materials and the stereo mix are packed.
The editable sets use Cycles and AgX. The finished movie has a final
contrast, vignette and sharpening pass.

The geometry, light, dress, garden planting, figures and imagined route
are an artistic reconstruction. Ornament is floral and geometric in
place of inscriptions. This camera set covers the two exterior views.
The separate city and interior project remains unchanged.

The fountain uses gravity to time the drops. Surface normals describe
outward ripples and a breeze. Animated shape keys and wind motion move
plants and fabric. The steps follow the camera's walking pace. These
effects are procedural approximations.

ARCHITECTURE AND GARDENS
https://www.archnet.org/sites/1559
https://www.tajmahal.gov.in/taj-garden.aspx
https://www.rct.uk/collection/2701438/the-entrance-to-the-taj-mahal
https://www.tajmahal.gov.in/the-taj-exteriors.aspx

DRESS AND FIGURES
https://www.rct.uk/collection/publications/eastern-encounters/padshahnamah-padshahnamh-the-book-of-emperors

SKY AND MATERIALS
Citrus Orchard Road (Pure Sky), Poly Haven, CC0.
https://polyhaven.com/a/citrus_orchard_road_puresky
Red Sandstone Tiles, Poly Haven, CC0. Four maps used for the garden paths.
https://polyhaven.com/a/red_sandstone_tiles

"""+(D/'soundlab'/'MatchCredits.txt').read_text(encoding='utf-8'))
se=scene.sequence_editor_create()
audio=se.strips.new_sound('Agra II   •   stereo ambience',str(D/'GatewayMatch.wav'),channel=1,frame_start=1)
audio.volume=1
bpy.ops.file.pack_all()
for i in bpy.data.images:
    if i.packed_file:i.filepath='//resources/'+i.name
for snd in bpy.data.sounds:
    if snd.packed_file:snd.filepath='//resources/GatewayMatch.wav'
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
    if ws.name=='Guided tour': ws.name='Through the Gate'
    if ws.name=='Walk inside':ws.name='Modeling'
    if ws.name=='Explore bazaar':ws.name='Detail'
    if ws.name=='Agra overview':ws.name='Surface'
for o in bpy.data.objects:o.select_set(False)
cam.select_set(True)
bpy.context.view_layer.objects.active=cam
r.filepath='//Gate frames/Gate_'
r.use_overwrite=True
r.use_sequencer=True
r.image_settings.compression=22
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'original-shoot.blend'),compress=True,relative_remap=False)
print('Saved',len(scene.objects),'objects. Sound',audio.sound.packed_file.size,'bytes',flush=True)
