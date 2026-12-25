scene.camera=cam
scene.frame_start=20;scene.frame_end=527
scene.frame_set(398)
scene.sync_mode='AUDIO_SYNC'
for k in list(scene.keys()):
    if k!='_RNA_UI':del scene[k]
scene['Camera']='The Gate uses frames 20 to 240. The garden starts on its final frame and runs from 240 to 527.'
scene['Scale']='One metre per unit. North is +Y.'
scene['Period']='Agra around 1653. An imagined visit after completion of the complex.'
for f,label in [(20,'The marble finial'),(66,'Under the arch'),(240,'Garden of Paradise'),(297,'Seven steps'),(394,'A pair takes flight'),(465,'The lotus jet'),(527,'Towards the marble tank')]:
    scene.timeline_markers.new(label,frame=f)
credits=bpy.data.texts.new('Agra   /   Film notes and credits')
credits.write("""THE GARDEN OF PARADISE
Agra, c. 1653

A 24 fps exterior study in three scenes. The longer river approach
begins 120 frames ahead of the original movement. The gate shot uses a
level camera and one graduated lens change. The descent rounds the
seven risers, turns into the left walk and passes the rose gatherer.
The left-hand pair of pigeons lifts off towards the reflecting pool.

Timing in the finished film
1–360          First Crossing
360–599        Through the Great Gate
599–886        The Garden of Paradise

The adjacent scenes share one picture and 2,000 sound samples.
The river model uses its original camera clock, frames -119 to 258.
The gate and garden use one continuous model, frames 20 to 527.
The full film uses the MP4 beside this project. The 3D sets, sound
and textures are packed. The movies have a final finishing grade.

Interpretive reconstruction. The planting, costumes, movement and
sound are artistic choices. The gateway has geometric and floral
motifs in place of inscriptions. Animated surface normals, procedural
wing beats, a ballistic droplet model and plant motion stand in for
full fluid and cloth simulations.

Sources and inspiration
https://www.archnet.org/sites/1559
https://www.tajmahal.gov.in/taj-garden.aspx
https://www.rct.uk/collection/2701438/the-entrance-to-the-taj-mahal
https://www.rct.uk/collection/publications/eastern-encounters/padshahnamah-padshahnamh-the-book-of-emperors
CC0 sky and paving from Poly Haven
https://polyhaven.com/a/citrus_orchard_road_puresky
https://polyhaven.com/a/red_sandstone_tiles

"""+(D/'Credits.txt').read_text(encoding='utf-8'))
se=scene.sequence_editor_create()
audio=se.strips.new_sound('Agra   /   Stereo master',str(D/'Trilogy.wav'),channel=1,frame_start=-358)
bpy.ops.file.pack_all()
for im in bpy.data.images:
    if im.packed_file:im.filepath='//resources/'+im.name
for snd in bpy.data.sounds:
    if snd.packed_file:snd.filepath='//resources/Trilogy.wav'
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
r.use_sequencer=False
r.image_settings.compression=22
scene.frame_set(398)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Garden master.blend'),compress=True,relative_remap=False)
print('Saved',len(scene.objects),'objects. Sound',audio.sound.packed_file.size,'bytes',flush=True)
