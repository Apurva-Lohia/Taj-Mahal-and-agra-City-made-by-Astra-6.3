import numpy as np
scene.frame_start=1
scene.frame_end=384
scene.render.fps=24
scene.sync_mode='AUDIO_SYNC'
scene['Animation']='16 seconds at 24 fps. The promenade camera follows the west walk. Motion uses procedural wind, surface waves, fountain spray and wingbeats. Stereo garden soundscape synthesized for the scene.'
scene['Modelled date']='c. 1653 | Mughal Agra, Shah Jahan'
scene['Reference']='UNESCO World Heritage Centre, Taj Mahal (252)  •  tajmahal.gov.in, The Taj Exteriors  •  Ebba Koch, The Complete Taj Mahal'
group('10   |   Court visitors and gardeners')
skin=mat('Figures  |  sunlit skin','925637')
sash=mat('Figures  |  woven silk sash','c38738')
cloth=[mat('Jama  |  '+str(i),c) for i,c in enumerate(['e4d3ae','b05235','43706d','ece1c7','643247','36495e'])]
def person(x,y,z,a,k):
    start()
    robe=cloth[k%6];headcloth=cloth[(k+3)%6]
    for s in [-1,1]:
        v=s*.082
        twig((v,.07*s,.06),(v,0,.77),.069,cream)
        orb(v,s*.07-.049,.054,.091,.054,wood,10)
    lathe(0,0,0,[(.254,.51),(.25,.59),(.18,.91),(.142,1.04),(.188,1.3),(.2,1.39),(.095,1.48)],robe,18)
    cyl(0,0,1.013,.158,.099,sash,20)
    box(.109,-.136,.65,.078,.029,.411,sash)
    for s in [-1,1]:
        p=(.162*s,0,1.372);q=(.237*s,-.045,1.102)
        end=(s*.124,-.198,1.044) if k%2==0 else (s*.245,-.109,.88)
        twig(p,q,.085,robe);twig(q,end,.065,robe)
        orb(*end,.044,.061,skin,10)
    cyl(0,0,1.443,.076,.139,skin,12)
    orb(0,-.017,1.601,.111,.143,skin,14)
    orb(0,-.12,1.59,.021,.034,skin,8)
    orb(0,-.065,1.524,.081,.074,wood,10)
    orb(0,0,1.711,.149,.094,headcloth,16)
    for i in range(3):cyl(0,0,1.655+i*.028,.154-i*.004,.021,headcloth,20)
    o=finish('Garden visitor  |  jama and turban')
    o.location=(x,y,z);o.rotation_euler.z=a
    size=R(.934,1.054);o.scale=(size,)*3
for i,(x,y,z,a) in enumerate([(-5.39,-108,.16,2.5),(-4.48,-107.9,.16,-1.9),(4.61,-126,.16,-.3),(5.33,-127.5,.16,-.09),(6.01,-126.3,.16,-1.2),(-20,-52,.1,-1.6),(-21,-51.65,.1,1.3),(11,-33,6.72,1.3),(13,-32,6.72,-1.12),(-4,-32,6.72,-.73),(-3.1,-31.7,6.72,.14),(1,-33,6.72,2.9),(19,-41,6.72,1.4),(31,-42,6.72,-.6),(-71,-24,.15,1.7),(-72,-24,.15,-1.1)]):
    person(x,y,z,a,i)

group('11   |   Water, flowers and inlaid paving')
start()
for s in [-1,1]:
    for t in [-1,1]:
        for i in range(67):
            y=C+t*(17+i*2);x=s*5.17
            for k in [-1,1]:
                u=x+1.155*k
                box(u,y,.17,.125,1.986,.008,red)
                for j in [-1,1]:
                    v=y+j*.5
                    prism([(u-.111,v),(u,v-.18),(u+.111,v),(u,v+.18)],.179,.008,cream)
                    prism([(u-.064,v),(u,v-.084),(u+.064,v),(u,v+.084)],.187,.004,red)
            for j in [-1,1]:box(x+j*.51,y,.157,.012,1.99,.005,red)
            box(x,y,.157,2.17,.012,.005,red)
for i in range(-18,19):
    for j in [-1,1]:
        box(i*2.42,j*38,6.703,.016,18,.007,ash)
        box(j*38,i*2.42,6.703,18,.016,.007,ash)
        box(i*2.42,j*51,.099,.036,5.8,.006,rose)
finish('Walkway  |  marble lozenges and stone coursing')

# Animate coordinated bending in the woody stems and smaller branch motion.
def key(obj,prop,value,f):
    setattr(obj,prop,value)
    obj.keyframe_insert(data_path=prop,frame=f)

seen=set()
for ob in groups['07   |   Cypress avenues, orchard groves and flowers'].objects:
    if ob.data in seen:continue
    seen.add(ob.data)
    base=ob.shape_key_add(name='Still air')
    points=np.empty(3*len(base.data),dtype=np.float32)
    base.data.foreach_get('co',points)
    points=points.reshape((-1,3))
    x,y,z=points.T
    cypress=ob.name.startswith('Sarv')
    flowerbed=ob.name.startswith('Parterre')
    h=max(z)
    bend=(np.maximum(z,0)/h)**2
    phase=R(0,TAU)
    for k in range(2):
        sk=ob.shape_key_add(name=['Breeze  |  crown sway','Gust  |  branch flutter'][k])
        sk.slider_min=-1
        p=points.copy()
        if k==0:
            p[:,0]+=bend*(.06 if flowerbed else .144)
            p[:,1]+=bend*.038
        else:
            p[:,0]+=bend*.037*np.sin(x*3+y*2+z*3)
            p[:,1]+=bend*.055*np.sin(y*3+z*4)
            p[:,2]+=bend*.032*np.cos(x*4+y*6)
        sk.data.foreach_set('co',p.flatten())
        for frame_no in range(1,391,5):
            t=(frame_no-1)/24
            v=.56*sin(t*1.73+phase)+.29*sin(3.51*t+.5*phase)+.13*sin(5.4*t) if k==0 else .64*sin(5.8*t+phase)+.31*cos(9*t+phase*.6)
            key(sk,'value',v,frame_no)

garden=groups['07   |   Cypress avenues, orchard groves and flowers']
templates={}
for ob in list(garden.objects):
    if ob.data not in templates:
        template=bpy.data.collections.new('Botanical study  |  '+ob.data.name)
        source=bpy.data.objects.new(ob.data.name,ob.data)
        template.objects.link(source)
        templates[ob.data]=template
    ref=bpy.data.objects.new('Plant  |  '+ob.name,None)
    ref.instance_type='COLLECTION'
    ref.instance_collection=templates[ob.data]
    ref.empty_display_size=.18
    ref.location=ob.location
    ref.rotation_euler=ob.rotation_euler
    ref.scale=ob.scale
    garden.objects.link(ref)
    bpy.data.objects.remove(ob,do_unlink=True)

for material,speed in [(water,.29),(river,.13)]:
    tex=next(n for n in material.node_tree.nodes if n.type=='TEX_NOISE')
    tex.noise_dimensions='4D'
    for f in range(1,390,12):
        key(tex.inputs['W'],'default_value',speed*(f-1)/24,f)
    bump=next(n for n in material.node_tree.nodes if n.type=='BUMP')
    bump.inputs['Strength'].default_value=.078 if material==water else .18

spray_obj=next(o for o in scene.objects if o.name.startswith('Fountains  |'))
orig=spray_obj.shape_key_add(name='Water pressure')
buf=np.empty(len(orig.data)*3,dtype=np.float32)
orig.data.foreach_get('co',buf)
buf=buf.reshape((-1,3))
for k in range(2):
    sk=spray_obj.shape_key_add(name=['Crosswind','Falling droplets'][k]);sk.slider_min=-1
    dest=buf.copy()
    x,y,z=buf.T
    dest[:,k]+=.084*np.maximum(z-.12,0)**2
    dest[:,2]+=.061*np.maximum(z-.07,0)*np.sin(x*2+y*3+z*7+k)
    sk.data.foreach_set('co',dest.flatten())
    for f in range(1,390,3):
        key(sk,'value',.59*sin(f*.27+k*4)+.38*sin(f*.86+k),f)

# Perspective haze softens the far shore without filling the scene with a dense volume.
for m in green+[earth,river,wood,clay,rose,red,grass,iv,cream,ash,shadow,ink]:
    nodes=m.node_tree.nodes;ln=m.node_tree.links.new
    output=nodes.get('Material Output');bs=nodes.get('Principled BSDF')
    cam=nodes.new('ShaderNodeCameraData');cam.location=(-425,-465)
    mapping=nodes.new('ShaderNodeMapRange');mapping.location=(-209,-483)
    mapping.inputs['From Min'].default_value=100
    mapping.inputs['From Max'].default_value=840
    mapping.inputs['To Max'].default_value=.64 if m in green+[earth,river,wood,grass] else .18
    ln(cam.outputs['View Distance'],mapping.inputs[0])
    mix=nodes.new('ShaderNodeMixShader');mix.location=(415,100)
    emission=nodes.new('ShaderNodeEmission');emission.location=(120,-370)
    emission.inputs[0].default_value=(.62,.688,.755,1)
    ln(mapping.outputs[0],mix.inputs[0]);ln(bs.outputs[0],mix.inputs[1]);ln(emission.outputs[0],mix.inputs[2]);ln(mix.outputs[0],output.inputs[0])
    output.location=(665,100)

group('12   |   Birds above the river')
plumage=mat('Birds  |  charcoal plumage','44454b')
for j in range(17):
    start()
    orb(0,0,0,.093,.071,plumage,10)
    orb(.089,0,.033,.056,.047,plumage,9)
    for s in [-1,1]:
        vs=[(-.063,0,.013),(.07,0,.019),(.035,.226*s,.096),(-.157,.215*s,.091),(-.21,.482*s,.129),(-.101,.402*s,.124)]
        add(vs,[(0,1,2,3),(3,2,5,4)],plumage)
    add([(-.058,-.04,0),(-.058,.04,0),(-.269,.097,.01),(-.269,-.097,.01)],[(0,1,2,3)],plumage)
    bird=finish('Pigeon  |  riverside flock')
    bird.shape_key_add(name='Glide')
    flap=bird.shape_key_add(name='Wingbeat')
    for p in flap.data:
        if abs(p.co.y)>.16:p.co.z-=abs(p.co.y)*.92
    phase=R(0,TAU)
    speed=R(7.5,9.3)
    orig_x=R(-82,-48); orig_y=R(-75,-32);orig_z=R(37,45)
    for f in range(1,389,12):
        t=(f-1)/24
        key(bird,'location',(orig_x+speed*t,orig_y+.84*t,orig_z+1.88*sin(.64*t+phase)+t*.62),f)
    for f in range(1,388,2):
        t=(f-1)/24
        key(flap,'value',(.46+.46*cos(24*t+phase))*(.25+.75*min(1,max(0,2*sin(2.2*t+phase)+1))),f)

group('09   |   Morning light and cameras')
walk=camera('06  |  Walk beside the fountains',(-5,-185,1.8),(0,0,20),29.5)
for f in list(range(1,385,3))+[384]:
    t=(f-1)/24
    a=TAU*t/.605
    eye=Vector((-5.11+.15*sin(t*.465)+.024*sin(.5*a),-185.6+t*1.175,1.809+.016*sin(a)+.005*sin(.5*a)))
    pitch=radians(6.12+2.05*math.tanh((t-3.2)*.75)+.49*sin(.63*t))
    yaw=radians(2.04+5.1*math.exp(-.15*(t-1.68)**2)+.93*sin(.48*t))
    look=Vector((sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch)))
    key(walk,'location',eye,f)
    key(walk,'rotation_euler',look.to_track_quat('-Z','Y').to_euler(),f)
ed=scene.sequence_editor_create()
snd=ed.strips.new_sound('Garden at dawn  |  water, birds, breeze and footsteps',str(work/'Garden.wav'),1,1)
snd.volume=.78
bpy.ops.file.pack_all()
scene.frame_set(1)
scene.camera=hero
scene.render.use_sequencer=False
