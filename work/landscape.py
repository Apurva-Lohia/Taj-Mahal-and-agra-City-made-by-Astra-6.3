# Low-frequency ground variation is visible over the full river bend.
random.seed(1728)
district('29   |   Distant plains')
box(0,0,-31,50000,50000,14,earth)
finish('Distant alluvium  |  horizon')
for m in [sand]+fields:
    nd=m.node_tree.nodes;ln=m.node_tree.links.new
    base=nd.get('Principled BSDF')
    mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.78
    mix.location=(-159,311)
    scale=nd.new('ShaderNodeTexNoise');scale.location=(-714,498)
    scale.inputs['Scale'].default_value=.012
    scale.inputs['Detail'].default_value=6.7
    scale.inputs['Roughness'].default_value=.7
    ln(next(n for n in nd if n.type=='TEX_COORD').outputs['Object'],scale.inputs[0])
    ramp=nd.new('ShaderNodeValToRGB');ramp.location=(-429,493)
    ramp.color_ramp.elements[0].position=.285
    ramp.color_ramp.elements[0].color=(.246,.449,.222,1)
    ramp.color_ramp.elements[1].position=.689
    ramp.color_ramp.elements[1].color=(1,.994,.89,1)
    ln(scale.outputs[0],ramp.inputs[0])
    ln(base.inputs[0].links[0].from_socket,mix.inputs[1])
    ln(ramp.outputs[0],mix.inputs[2]);ln(mix.outputs[0],base.inputs[0])
for m in green+[wood,earth,grass,river]:
    for n in m.node_tree.nodes:
        if n.type=='MAP_RANGE':
            n.inputs['From Max'].default_value=2650
            n.inputs['To Max'].default_value=.148

district('28   |   Farms, shaded roads and city margins')
def orchard_patch():
    start()
    for j in range(24):
        x=R(-21,21);y=R(-18,18)
        r=R(1.92,4.13);h=R(4.7,9.5)
        cyl(x,y,-.36,.255,h*.74,wood,6)
        clump(x,y,h*.644,r,h*.431,choice(green[1:6]),8,5,.27)
        clump(x+1.6,y+.546,h*.59,r*.7,h*.32,choice(green[2:6]),6,4,.29)
    return finish('Grove  |  mango and tamarind')
groves=[orchard_patch() for i in range(4)]
def grove(x,y,sz=1):
    copy(choice(groves),x,y,0,R(0,TAU),(sz,sz,R(.84,1.48)))
for side in [-1,1]:
    for i in range(15):
        for k in range(3):
            x=side*(169+37*k+R(-6,6));y=-73-29*i+R(-7,7)
            if (k>1 and -457<y<-109) or (abs(y+406)<34 and k<1):continue
            grove(x,y,R(.69,.9))
    for k in range(10):
        grove(side*R(105,124),-359-k*11,.4)
    for j in range(5):
        for k in range(4):grove(side*(165+k*35),-9+j*14,.66)
for i in range(520):
    x=R(-4500,1380);y=river_y(x)-R(195,315)/max(cos(tangent(x)),.55)
    if abs(x)<385 or near_fort(x,y):continue
    grove(x,y,R(.54,1.07))
for i in range(1600):
    x=R(-5550,2400);y=R(-3020,2920)
    if y>river_y(x)-123 or (-4070<x<1050 and -1530<y):continue
    if random.random()<.75:grove(x,y,R(.91,2.18))
start()
for j in range(2550):
    x=R(-5620,2650);y=R(-3840,3170)
    if y>river_y(x)-112 or (-4070<x<998 and -1490<y):continue
    frame(x,y,R(-.25,.24))
    box(0,0,-.152,R(71,207),R(63,162),R(.048,.098),choice(fields))
finish('Outlying villages  |  tilled floodplain')
start()
for i in range(320):
    x=R(-1690,-805);y=R(-1514,-1115)
    frame(x,y,R(-.11,.11))
    box(0,0,-.153,R(31,105),R(42,98),R(.038,.11),choice(fields))
    if i%3==0:grove(x,y)
finish('Orchards south of the city')
for o in groves:remove(o)

start()
for j in range(4):
    a=j*pi/2
    fort_frame(0,0,a)
    for i in range(-5,6):
        for t in [250,263]:
            if j==0 or (j==1 and abs(i)<2):continue
            plant_local(i*33+R(-4,4),t,4.15,R(3,6),R(7.1,12.7))
fort_frame(0,0)
for x,y in [(-211,178),(220,111),(-191,-171),(68,-233),(-5,-217),(5,156)]:
    box(x,y,4.36,65,42,8.66,clay)
    box(x,y,12.89,66,44,.716,cream)
    for i in range(-3,4):
        span_arc(x+i*8.45,y-21.09,4.5,6.25,7,iv,wood)
        span_arc(x+i*8.45,y+21.09,4.5,6.25,7,iv,wood)
    for t in [-1,1]:kiosk(x+t*26,y,13.62,4.2,4.36,iv)
for i in range(-4,5):
    for j in range(-4,5):
        x=i*15;y=j*15
        if x<-20 or x>45 or y<-43:continue
        plant_local(x,y,4.16,4.35,10.33)
finish('Fort  |  orchard courts, audience halls and service buildings')

# Small shore-side buildings and orchard compounds fill the approaches to the fort.
start()
for i in range(172):
    x=R(-3420,-640)
    y=river_y(x)-R(147,226)/cos(tangent(x))
    if near_fort(x,y):continue
    dwelling(x,y,tangent(x),R(9,17),R(9,15),R(4,11))
finish('Garden district  |  roadside dwellings')
prototypes=[ob for ob in scene.objects if ob.name.startswith('Plant  |  Orchard')][:8]
for sx in [-1,1]:
    for sy in [-1,1]:
        for side in [-1,1]:
            for row in [-1,1]:
                for i in [-1,1]:
                    for j in [-1,1]:
                        sc=R(1.1,1.42)
                        copy(choice(prototypes),sx*70.78+side*18.5+i*8,market_y+sy*70.78+row*18.5+j*8,.29,R(0,TAU),(sc,sc,sc))
for m in [clay,red,rose,shadow]+walls+[sand]:
    for n in m.node_tree.nodes:
        if n.type=='MAP_RANGE':
            n.inputs['From Max'].default_value=2550
            n.inputs['To Max'].default_value=.13
