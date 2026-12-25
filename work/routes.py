world_group('30   |   Explore Agra  •  walkthrough cameras')
inside=camera('07  |  Octagonal chamber',(0,-11.21,9.04),(0,.4,10.657),18.4)
entry=camera('08  |  Southern threshold',(0,-31.2,8.94),(0,0,10.88),22)
crypt=camera('09  |  Lower chamber',(-3.88,-5.89,2.38),(0,0,1.93),24)
cen=camera('10  |  The cenotaph',(1.97,-3.11,9.03),(0,.07,8.27),23)
scene.camera=inside
scene.frame_set(1)
if '--inside' not in sys.argv:
    market=camera('11  |  Spice street',(1.35,-642,1.74),(-.09,-597,5.21),23.8)
    overview=camera('12  |  Taj Ganj and the river',(191,-940,337),(-20,-330,24),27)
    citycam=camera('13  |  River capital',(1450,-2310,2110),(-1300,-84,0),38)
    fortcam=camera('14  |  Agra Fort',(-1390,820,459),(fort_x,fort_y,17),33)
    ghatcam=camera('15  |  On the Yamuna',(182,268,5),(-13,16,14),34)
    bazcam=camera('16  |  Merchants of Taj Ganj',(-.98,-564,1.65),(-5.9,-554,2.42),24.3)
    courtcam=camera('17  |  A caravanserai',(70,-706,2.1),(70,-655,4.21),27)
    roofcam=camera('18  |  The city rooftops',(108,-826,29),(-67,-407,15),41)
    for o in scene.objects:
        if o.type=='CAMERA':o.data.clip_end=14500
    run('tour.py')
