random.seed(1632)
choice=random.choice
rust=mat('Burnt brick','93482f',.79,noise=(1.6,.29,.16,.044))
sand=mat('Dust and compacted earth','be9364',.88,noise=(1.7,.33,.21,.044))
flax=mat('Unbleached sailcloth','ead5ae',.95,noise=(3,.16,.21,.012))
ebony=mat('Shisham  |  dark polished wood','552d1e',.45,noise=(2,.34,.1,.027))
terracotta=mat('Terracotta','bb5e38',.55,noise=(3,.22,.13,.023))
reed=mat('Split cane','b57e45',.58,noise=(3.5,.26,.3,.031))
copper=mat('Copper pots','bf7341',.31,.65)
pigments=[mat('Dyed cloth  |  '+str(i),h,.86,noise=(5,.24,.08,.01)) for i,h in enumerate(['953a2e','d69330','386372','963d51','477567','b7563a','493f68','d2a850'])]
walls=[mat('Limewash  |  '+str(i),h,.85,noise=(.54,.32,.17,.05)) for i,h in enumerate(['edcda4','bd805b','e2ae78','d1b092','c28868','dfb78d','dcd0b4','b29276','df9265','dcc7a7'])]
fields=[mat('Floodplain fields  |  '+str(i),h,.95,noise=(.32,.46,.45,.09)) for i,h in enumerate(['7f863a','9e954c','a7a056','697638','937544','9c8846','748750'])]
def river_y(x):
    u=max(0,-x-410)
    return 55+.000263*min(2900,u)**2+max(0,u-2900)*1.525+.000077*max(0,x-500)**2

def other_bank(x):
    return river_y(x)+342+min(370,max(0,-x-450)*.147)+23*sin(.004*x)

def tangent(x):
    return atan2(river_y(x+2)-river_y(x-2),4)

def district(name):
    group(name)
    start()

def span_arc(x,y,z,width,height,m,shade):
    archface(x,y,z,width,height,shade,8)
    archband(x,y-.028,z,width,height,.087,m,8)

def plant_local(x,y,z,r,h):
    cyl(x,y,z,.14*r,h*.58,wood,6)
    x,y,z=pos(x,y,z+h*.67)
    clump(x,y,z,r,h*.331,choice(green[1:5]),7,4,.25)
    for i in range(3):
        a=i*TAU/3
        clump(x+.55*r*cos(a),y+.55*r*sin(a),z+.23*r,r*.72,r*.77,choice(green[2:6]),6,4,.23)

def tower(x,y,z,r,h,m):
    cyl(x,y,z,r,h,m,12)
    for t in [.05,.7,.94]:cyl(x,y,z+t*h,r*1.047,.038*h,rose,12)
    cyl(x,y,z+h,r*1.08,.04*h,m,12)
    for k in range(18):
        a=k*TAU/18
        cyl(x+r*.942*cos(a),y+r*.942*sin(a),z+h*1.036,r*.121,h*.08,clay,6)

def place_local(o,x,y,z=0,a=0,s=1):
    u,v,t=pos(x,y,z)
    return copy(o,u,v,t,a+atan2(si,co),(s,s,s))

# Replace the limited backdrop from the first file with a continuous river and banks.
trees=[]
for o in list(groups[next(k for k in groups if k.startswith('08 '))].objects):
    if o.name.startswith('Far bank') and len(trees)<3:
        trees.append(o);continue
    remove(o)
for o in list(groups[next(k for k in groups if k.startswith('13 '))].objects):
    if o.name.startswith('Yamuna') or (o.name.startswith('Far bank') and (abs(o.location.x)>92 or o.location.y< -460)):
        remove(o)
district('18   |   Yamuna  •  banks, orchards and sandbars')
last=None
for j in range(-305,241):
    x=j*20
    south=river_y(x)
    north=other_bank(x)
    edge=0 if abs(x)<152 else 1
    ground=-.33 if abs(x)<=160 else -.14
    pts=[(x,-6200,ground),(x,south-3,ground),(x,south+edge*R(1,5),-3.84),(x,south+edge*R(7,14),-8.86),(x,north,-8.86),(x,north+R(4,20),-6.46),(x,north+R(29,45),-.18),(x,8200,-.18)]
    if last:
        for k,m in enumerate([sand,earth,earth,river,earth,sand,fields[2]]):
            add([last[k],pts[k],pts[k+1],last[k+1]],[(0,1,2),(2,3,0)],m)
    last=pts
finish('Yamuna  |  eleven kilometres of river and floodplain')
start()
for j in range(480):
    x=R(-4400,2600); y=other_bank(x)+R(64,1980)
    if abs(x)<224 and y<832:continue
    if abs(x+2470)<190 and abs(y-2090)<198:continue
    frame(x,y,tangent(x)*.8+R(-.25,.25))
    w=R(55,146);d=R(42,140)
    box(0,0,-.17,w,d,R(.02,.114),choice(fields))
    for k in [-1,1]:box(k*w*.49,0,-.04,.97,d,.27,earth)
finish('Cultivation  |  rectangular fields and bunds')
start()
for j in range(3600):
    x=R(-4550,1750); y=other_bank(x)+R(66,1190)
    if abs(x)<202 and y<831:continue
    if abs(x+2470)<184 and abs(y-2090)<195:continue
    r=R(2.5,6.5)
    clump(x,y,r*.46,r,r,choice(green[1:6]),6,4,.24)
finish('Far shore  |  orchard belt')
for j in range(420):
    x=R(-3630,1530);y=other_bank(x)+R(58,124)
    if abs(x)<190 or abs(x+2470)<175:continue
    plant(trees,x,y,-.22,R(1.17,2.54))

district('19   |   Mahtab Bagh  •  moonlight garden')
box(0,588,-8.95,300,301,9.12,earth)
box(0,588,.17,299,300,.11,grass)
for sign in [-1,1]:
    box(149*sign,588,.17,1.73,301,3.1,clay)
    box(0,588+sign*149,-8.87,300,1.9,10.18,clay)
    for y in [439,737]:
        tower(147*sign,y,-8.84,5.61,14,clay)
        kiosk(147*sign,y,6.91,3.9,4.8,clay)
    for k in [-2,-1,0,1,2]:
        box(52*k,588,.29,3.31,296,.12,path)
        box(0,588+52*k,.295,296,3.31,.146,path)
box(0,588,.46,2.2,294,.04,water)
box(0,588,.465,293,2.2,.04,water)
for y,r in [(475,18.84),(588,9.46)]:
    for z,dr,m in [(.51,1.7,iv),(.66,1,rose),(.78,0,water)]:
        cyl(0,y,z,r+dr,.17,m,8)
    for k in range(8):
        u=TAU*k/8
        cyl(.81*r*cos(u),y+.81*r*sin(u),.94,.22,.32,iv,12)
for i in range(-11,12):
    for j in range(-11,12):
        if not i or not j or i%4==0 or j%4==0:continue
        x=13*i;y=588+13*j
        if hypot(x,y-475)<25:continue
        plant_local(x,y,.26,R(2,4.4),R(4.3,9.46))
finish('The moonlight garden  |  octagonal tank on the tomb axis')

district('20   |   Ghats, ferries and cargo boats')
def boat(sail,kind):
    start()
    for side in [-1,1]:
        vs=[]
        for k in range(21):
            u=k/10-1; x=7*u
            w=1.46*(1-abs(u)**2.4)+.052
            for width,z in [(.52,-.43),(.87,.06),(1,.71),(1.01,.85),(.72,.88)]:
                vs.append((x,w*width*side,z+1.14*u**6))
        for k in range(4):
            add(vs,[(i+k,i+k+5,i+k+6,i+k+1) for i in range(0,100,5)],(ebony,wood,ochre,ebony)[k],True)
    for k in range(19):
        x=(k-9)*.676
        w=1.43*(1-abs(x/7)**2.4)
        box(x,0,.468+1.11*(x/7)**6,.672,w*1.82,.086,reed)
    if sail:
        cyl(.91,0,.56,.103,9.65,wood,12)
        twig((-4.7,0,5.86),(2.55,0,10.26),.089,wood)
        for x in [-6,6]:twig((.91,0,9.64),(x,0,1.05),.025,reed)
        for l in range(10):
            vs=[]
            for i in range(2):
                u=(l+i)/10
                for k in range(9):
                    v=k/8
                    vs.append((-4.62+u*7.1+v*(.81-1.32*u),.775*sin(v*pi)*sin(u*pi),5.81+u*4.28-v*(3.9+u*3.8)))
            add(vs,[(i,i+1,10+i,9+i) for i in range(8)],flax if l not in [0,9] else pigments[kind],True)
        for i in range(8):
            orb(-3.56+(i%4)*.8,-.45+(i//4)*.91,.82,.415,.352,reed,9)
    else:
        for x in [-3.3,-1.2,.9]:
            for s in [-1,1]:cyl(x,s*.91,.52,.055,1.75,wood,8)
        for j in range(12):
            a=j*pi/12;b=(j+1)*pi/12
            add([(x,1.18*cos(u),2.19+.74*sin(u)) for x,u in [(-3.58,a),(1.21,a),(1.21,b),(-3.58,b)]],[(0,1,2,3)],reed if j%3 else flax)
        for j in range(4):
            box(2.04+j*.78,0,.77,.28,2.16,.118,wood)
    return finish('Lateen sail  |  river trader' if sail else 'Bengal boat  |  reed canopy')

boats=[boat(True,0),boat(True,2),boat(False,3)]
for i in range(99):
    x=R(-3900,1440); y=R(river_y(x)+33,other_bank(x)-24)
    if abs(x)<230:continue
    plantboat=choice(boats)
    sz=R(.82,1.72)
    b=copy(plantboat,x,y,-8.8,tangent(x)+R(-.44,.44)+choice([0,pi]),(sz,)*3)
for i,(x,y) in enumerate([(-176,159),(-80,214),(81,128),(152,152),(188,106),(-126,316),(51,270),(-11,174),(201,81),(-206,91)]):
    b=copy(boats[i%3],x,y,-8.84,R(-.45,.32),(1.29,)*3)
    for f in range(1,2805,48):
        key(b,'location',(x+(f-1)*.0087,y+.62*sin(f*.007+i),-8.84+.074*cos(f*.05+i)),f)
        key(b,'rotation_euler',(.036*sin(f*.04+i),.018*cos(f*.04),.26*sin(i)+.028*cos(f*.004+i)),f)
for o in boats:remove(o)
start()
for x0 in [-3360,-3010,-2210,-1780,-1250,-880,-412,-198,194,720]:
    a=tangent(x0); frame(x0,river_y(x0)-6,a)
    for k in range(42):
        box(0,1.11+k*.654,-9.38,77-k*.5,.68,9.38-.212*k,rose if k%7 else clay)
    for side in [-1,1]:
        cyl(32*side,0,-9.3,5.4,10.1,red,8)
        kiosk(32*side,0,.81,3.71,4.53,clay)
    for k in range(5):box((k-2)*5.93,31,-9.24,1.74,10,.79,wood)
finish('Stone ghats  |  water steps and landing stages')
run('bazaar.py')
run('districts.py')
run('landscape.py')
