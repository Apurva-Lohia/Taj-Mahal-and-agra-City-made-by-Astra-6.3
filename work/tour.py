scene['Historical scope']='Interpretive city model, circa 1653. The charbagh, mausoleum, bazaar and river gardens follow historical descriptions. Street grids, houses, costumes, interiors, lighting and vegetation are reconstructions. Inlays use floral and geometric ornament in place of text.'
scene['Interior']='Single cenotaph of Mumtaz Mahal behind the 1643 marble jali. Shah Jahan was still alive. The separate chamber underneath is accessible by a stair off the vestibule.'
scene['Reference']='Tajmahal.gov.in, The Taj Interiors • UNESCO, Taj Mahal • E. Koch, The Taj Mahal: Architecture, Symbolism, and Urban Significance (Muqarnas 22) • 17th-century riverfront garden plans'
scene['Views']='1 Garden • 385 Enter the Taj • 1041 Lower vault • 1249 Taj Ganj • 1537 Courtyard • 1729 Rooftops • 1969 Yamuna • 2209 Agra Fort • 2377 City'
scene['Animation']='108 seconds at 24 fps. Nine camera sections. Two packed stereo tracks. Foliage, fountains, wind, birds and river boats use procedural motion.'
scene.frame_end=2592
scene.timeline_markers.clear()
def bookmark(f,cam,label):
    marker=scene.timeline_markers.new(label,frame=f)
    marker.camera=cam
def path_cam(name,poses,lens):
    cam=camera(name,poses[0][1],poses[0][2],lens)
    cam.data.clip_start=.053
    cam.data.clip_end=15000
    prev=None
    for f,xyz,target in poses:
        rotation=(Vector(target)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        if prev is not None:rotation.make_compatible(prev)
        key(cam,'location',xyz,f)
        key(cam,'rotation_euler',rotation,f)
        prev=rotation.copy()
    return cam
bookmark(1,first('06  |  Walk'),'Garden')
entrance=path_cam('Tour  |  Through the south doors',[
    (385,(0,-32.52,8.38),(0,-7,11.59)),
    (425,(0,-30.31,8.47),(0,-6,11.13)),
    (462,(0,-28.49,8.996),(0,-5,10.1)),
    (549,(0,-23.43,9.004),(0,-2,10.39)),
    (622,(.08,-18.2,9.006),(-.94,0,11.17)),
    (718,(.31,-12.51,9.015),(0,0,11.24)),
    (777,(.4,-9.3,9.017),(.54,0,13.237)),
    (817,(.241,-7.33,9.017),(0,0,11.04)),
    (878,(0,-5.14,9.015),(0,0,8.56)),
    (920,(0,-3.47,9.022),(0,0,8.21)),
    (969,(1.032,-3.056,9.085),(0,0,8.18)),
    (1040,(2.577,-2.315,9.18),(0,0,8.19))],21.9)
bookmark(385,entrance,'Enter the Taj')
vaultcam=path_cam('Tour  |  At the foot of the stairs',[
    (1041,(-3.64,-10.64,2.419),(-3.599,-5,2.33)),
    (1139,(-3.64,-6.49,2.425),(-2.81,-3.1,2.18)),
    (1201,(-3.46,-4.34,2.453),(-.3,0,1.88)),
    (1248,(-2.8,-3.11,2.399),(0,0,1.799))],24)
bookmark(1041,vaultcam,'Lower vault')
bazwalk=path_cam('Tour  |  Traders and spices',[
    (1249,(-.15,-571,1.75),(-4,-545,3.1)),
    (1360,(-.42,-565.1,1.731),(-5.69,-555,2.16)),
    (1452,(-.57,-560.1,1.737),(-5.81,-552.2,2.09)),
    (1536,(-.51,-555,1.758),(-.91,-520,5.71))],25)
bookmark(1249,bazwalk,'Taj Ganj')
seraiwalk=path_cam('Tour  |  The caravanserai',[
    (1537,(70.6,-708,1.8),(73,-657,5.8)),
    (1633,(70.76,-701,1.8),(68,-642,5.4)),
    (1728,(70.67,-696,1.8),(59,-648,4.1))],26)
bookmark(1537,seraiwalk,'Caravanserai')
roofroute=path_cam('Tour  |  Rooftops to the great gate',[
    (1729,(113,-838,33),(-62,-374,17)),
    (1852,(89,-807,52),(-73,-310,17)),
    (1968,(65,-779,97),(-45,-285,13))],39)
bookmark(1729,roofroute,'Rooftops')
riverroute=path_cam('Tour  |  On the Yamuna',[
    (1969,(207,284,5.07),(0,15,15)),
    (2104,(168,274,4.61),(0,15,16)),
    (2208,(137,269,4.47),(0,15,16))],34)
bookmark(1969,riverroute,'Yamuna')
forttrip=path_cam('Tour  |  The imperial citadel',[
    (2209,(-1350,730,464),(fort_x,fort_y,21)),
    (2376,(-1500,909,406),(fort_x,fort_y,21))],33)
bookmark(2209,forttrip,'Agra Fort')
pan=path_cam('Tour  |  The river capital',[
    (2377,(1340,-2270,2130),(-1440,-40,4)),
    (2592,(1200,-2080,1970),(-1210,-131,1))],39)
bookmark(2377,pan,'Akbarabad')

def curves_of(action):
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                yield from bag.fcurves
for data in list(bpy.data.shape_keys)+[water.node_tree,river.node_tree]:
    if not data.animation_data or not data.animation_data.action:continue
    for curve_data in curves_of(data.animation_data.action):
        mod=curve_data.modifiers.new('CYCLES')
        if data in [water.node_tree,river.node_tree]:mod.mode_after='REPEAT_OFFSET'
for obj in groups[next(n for n in groups if n.startswith('12 '))].objects:
    if obj.animation_data and obj.animation_data.action:
        for c in curves_of(obj.animation_data.action):
            if c.data_path=='location' and c.array_index==0:c.extrapolation='LINEAR'
ambient=scene.sequence_editor.strips.new_sound('Agra  |  echoes, market, river and wind',str(work/'Agra ambience.wav'),1,385)
ambient.volume=.76
bpy.ops.file.pack_all()
scene.frame_set(385)
scene.camera=entrance
scene.render.filepath='//Agra frames/Agra_'
scene.render.use_sequencer=True
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
scene.cycles.samples=40
for old,new,position,target in [('Layout','Guided tour',None,None),('Modeling','Walk inside',(0,-24.91,9.01),(0,-2,10.23)),('Sculpting','Explore bazaar',(0,-569.92,1.75),(-3.3,-536,3.05)),('Texture Paint','Agra overview',(1073,-2035,1720),(-1177,23,0))]:
    ws=bpy.data.workspaces.get(old)
    if not ws:continue
    ws.name=new;ws.object_mode='OBJECT'
    for area in ws.screens[0].areas:
        if area.type!='VIEW_3D':continue
        v=area.spaces.active
        v.overlay.show_overlays=False
        v.show_region_ui=False
        v.shading.type='SOLID';v.shading.color_type='MATERIAL'
        v.shading.show_cavity=False;v.shading.show_shadows=False
        v.shading.background_type='VIEWPORT';v.shading.background_color=(.33,.54,.79)
        v.clip_start=.038 if new!='Agra overview' else 1.5
        v.clip_end=14500
        r=v.region_3d
        if not position:
            v.camera=entrance
            r.view_perspective='CAMERA';r.view_camera_zoom=24;r.view_camera_offset=(0,0)
        else:
            r.view_perspective='PERSP'
            r.view_rotation=(Vector(target)-Vector(position)).to_track_quat('-Z','Y')
            r.view_location=target
            r.view_distance=(Vector(target)-Vector(position)).length
            v.lens=35 if new!='Agra overview' else 46
