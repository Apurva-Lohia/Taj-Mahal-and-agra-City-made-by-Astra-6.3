district('23   |   Akbarabad  •  residential quarters')
def dwelling(x,y,a,w,d,h,rich=False):
    frame(x,y,a)
    m=choice(walls)
    box(0,0,-.38,w,d,h+.38,m)
    box(0,0,h,w+.27,d+.27,.22,choice([clay,rose,rust,walls[2]]))
    for side in [-1,1]:
        box(side*(w-.17)/2,0,h+.19,.23,d,.65,m)
        box(0,side*(d-.19)/2,h+.19,w,.23,.65,m)
    if random.random()<.76:
        box(w*.14,d*.168,h+.2,w*.488,d*.486,2.33,choice(walls))
        box(w*.14,d*.168,h+2.51,w*.513,d*.516,.176,rose)
        box(w*.12,-d*.078,h+.2,1.04,.122,1.96,ebony)
    for k in range(max(1,int(h//3))):
        z=3.11*k
        if k==0:
            archface(0,-d/2-.056,-.123,1.52,2.59,ebony,6)
            archband(0,-d/2-.063,-.123,1.52,2.59,.109,rose,6)
            box(0,-d/2-.37,-.32,2.41,.832,.46,clay)
        for side in [-1,1]:
            box(side*w*.31,-d/2-.051,z+1,.997,.104,1.23,wood)
            box(side*w*.31,-d/2-.226,z+2.23,1.47,.602,.11,rust)
            box(side*w*.504,0,z+1,.155,1.227,1.14,wood)
            box(side*w*.31,d/2+.04,z+1,1.12,.112,1.34,ebony)
    if rich:
        if h>5.5:
            box(0,-d/2-.64,3.18,w*.86,1.44,.241,wood)
            box(0,-d/2-1.21,4.21,w*.85,.131,.13,wood)
            for k in range(11):box((k-5)*.078*w,-d/2-1.21,3.39,.066,.111,.82,wood)
            for side in [-1,1]:cyl(w*.387*side,-d/2-1.18,3.39,.087,2.44,wood,8)
            box(0,-d/2-.67,5.81,w*.927,1.67,.19,rust)
            box(w*.13,-d/2-1.32,3.53,1.676,.078,.766,choice(pigments))
        for u in [-1,1]:
            vessel(u*w*.331,-d/2-.499,-.14,.337,.766,terracotta)
            box(u*.316*w,-d/2-.135,1.566,.644,.08,.061,reed)
            for l in [-1,1]:box(u*.314*w+l*.194,-d/2-.131,.989,.068,.1,1.27,reed)
        if random.random()<.46:plant_local(-w*.313,d*.121,0,2.29,h+2.31)
    frame()

def ward(rich,kind):
    start()
    count=0
    for j in range(3):
        for k in range(3):
            cx=(k-1)*24.2+R(-.99,.99);cy=(j-1)*24.9+R(-1,1)
            ori=choice([0,pi/2,pi,pi*1.5])
            if random.random()<.078:
                for p in range(4):
                    plant_local(cx+R(-7,7),cy+R(-7,7),-.24,R(2,4.3),R(5,9))
                continue
            for sign in [-1,1]:
                h=R(3.46,4.37)+choice([0,0,3.12,3.12,6.223] if kind%3 else [0,0,3.12])
                for t in [-1,1]:
                    u=sign*5.154;v=t*R(5.87,6.77)
                    if random.random()<.13:continue
                    dwelling(cx+u*cos(ori)-v*sin(ori),cy+u*sin(ori)+v*cos(ori),ori+(pi if t==1 else 0),R(8,9.95),R(6.03,8.34),h if t==-1 else R(3.36,4.12),rich)
                    count+=1
            plant_local(cx+R(-6,6),cy,-.26,R(1.94,3.26),R(4.35,8.92))
    obj=finish('Mohalla  |  courtyard dwellings')
    obj['Houses']=count
    return obj

def haveli():
    start()
    box(0,0,-.395,68,69,.523,rose)
    box(0,0,.13,51,44,.24,grass)
    for sign in (-1,1):
        box(sign*29,0,.08,10.4,66.23,7.27,walls[0])
        box(sign*29,0,7.35,11.14,67,.4,clay)
        box(0,sign*28,.1,49,10.12,6.31,walls[3])
        box(0,sign*28,6.41,50,10.87,.39,red)
        for i in range(-4,5):
            span_arc(i*4.87,sign*28-5.14,.32,3.58,5.34,iv,wood)
            box(i*4.87,sign*28-5.44,.24,4.67,.72,.34,rose)
        for t in (-1,1):
            kiosk(sign*29,t*29,7.73,3.46,3.7,clay)
            for k in [-1,0,1]:plant_local(sign*16.6,t*13.7+3*k,0,2.86,7.45)
    box(0,0,.39,11,19,.25,iv);box(0,0,.64,9.7,17.8,.1,water)
    return finish('Haveli  |  merchant garden house')

blocks=[ward(False,k) for k in range(11)]
nearblocks=[ward(True,k) for k in range(3)]
villa=haveli()
houses=0
fort_x=-2220
fort_y=river_y(fort_x)-489
fort_a=tangent(fort_x)
def near_fort(x,y):
    u=(x-fort_x)*cos(fort_a)+(y-fort_y)*sin(fort_a)
    v=-(x-fort_x)*sin(fort_a)+(y-fort_y)*cos(fort_a)
    return -592<u<392 and -390<v<415

def insert_block(x,y,w,d,angle,rich=False):
    global houses
    if near_fort(x,y):return
    if -231<x<231 and -784<y<125:return
    if abs(x)<336 and -416<y:return
    if -3120<x<-2840 and 170<y<438:return
    ob=choice(nearblocks if rich else blocks)
    if random.random()<.052:ob=villa
    if random.random()<.076:
        for i in range(5):
            r=R(.83,1.92)
            copy(choice(trees),x+R(-21,21),y+R(-21,21),-.18,angle,(r,r,r))
        return
    houses+=ob.get('Houses',1)
    copy(ob,x,y,0,angle,(w/74,d/74,R(.853,1.24)))

# Neighbourhoods follow the changing direction of the river and several older roads.
for j in range(19):
    y0=-1585+86*j
    u=-4075+R(0,94)+max(0,11-j)*R(32,91)
    right=580+max(-20,9-abs(j-12))*59
    while u<right:
        w=R(67,96)
        x=u+w/2
        y=y0+16*sin(x*.006+j*.09)+8*sin(x*.014)+R(-2,2)
        u+=w+R(4,12)
        if y>river_y(x)-235 or (y<-1100 and random.random()<.36):continue
        if -1750<x<-720 and y<-1040:continue
        ang=R(-.068,.068)+.048*sin(.008*x)
        insert_block(x,y,w*.926,R(69,78),ang,abs(x)<460 and abs(y)<990)
for j in range(29):
    y=81+j*85
    x=-4112+R(-48,48)
    while x<-477:
        w=R(64,95)
        x+=w+R(5,14)
        if y>river_y(x)-242*(1+abs(sin(tangent(x)))):continue
        if y>1650 and random.random()<.32:continue
        insert_block(x,y+R(-4.25,4.25),w*.91,R(68,76),R(-.073,.073))
for x in [-180,180]:
    for y in [-510,-592,-674,-751]:
        n=copy(choice(nearblocks),x,y,0,0,(1,1,1))
        houses+=n['Houses']
for x in [-264,264]:
    for y in [-158,-242,-326,-409]:
        n=copy(choice(nearblocks),x,y,0,0,(1,1,1))
        houses+=n['Houses']
for o in blocks+nearblocks: remove(o)
scene['Housing count']=houses
log('Dwellings '+str(houses))

district('24   |   Riverfront baghs, orchards and estates')
def bagh():
    start()
    box(0,0,-.47,139,156,.68,grass)
    for s in [-1,1]:
        box(s*69,0,.2,1.13,156,3.77,rust)
        box(0,s*77,.2,137,1.21,3.57,clay)
        box(s*31,0,.21,3.58,152,.08,sand)
        box(0,s*33,.21,136,3.65,.09,sand)
        for t in [-1,1]:kiosk(66*s,73*t,3.87,3,3.23,clay)
    box(0,0,.27,7.2,146,.13,path);box(0,0,.41,3.15,143,.047,water)
    box(0,0,.27,133,7.1,.133,path);box(0,0,.41,132,3.13,.05,water)
    for i in range(-5,6):
        for j in range(-6,6):
            x=i*11.41;y=j*10.38
            if j==0 or i==0 or (abs(x)<31 and y>32) or random.random()<.2:continue
            plant_local(x,y,.26,R(2.37,3.66),R(5.23,8.78))
    box(0,53,.25,56,26,2.07,clay)
    box(0,53,2.32,51,21,8.44,walls[0])
    for i in range(-4,5):
        span_arc(i*5.47,42.41,2.41,4.24,7.42,iv,wood)
        span_arc(i*5.47,63.61,2.41,4.24,7.42,iv,wood)
    box(0,53,10.73,54,23,.71,rose)
    for s in [-1,1]:kiosk(21*s,53,11.46,4.33,4.47,clay)
    kiosk(0,53,11.46,6.74,5.42,iv)
    return finish('River garden  |  raised summer pavilion')
estate=bagh()
for x in [-3870,-3740,-3610,-3480,-3250,-3120,-2960,-2810,-2660,-1820,-1670,-1520,-1360,-1195,-1030,-855,-696,-542,-325,337,484,640,797,970,1140]:
    a=tangent(x)
    u=x+102*sin(a);v=river_y(x)-102*cos(a)
    if near_fort(u,v):continue
    obj=choice([estate,estate,estate,villa])
    scale=1 if obj==estate else 1.88
    copy(obj,u,v,0,a,(scale,scale,1))
for x in [-3670,-3390,-3160,-2895,-2240,-2110,-1940,-1780,-1550,-1220,-1030,-740,-480,412,720]:
    a=tangent(x)
    u=x-178*sin(a);v=other_bank(x)+178*cos(a)
    if hypot(u+2470,v-2090)<240:continue
    copy(estate,u,v,0,a+pi)
for o in [estate,villa]+trees:remove(o)

district('25   |   Agra Fort  •  palace and ramparts')
def fort_frame(x,y,a=0):
    frame(fort_x+x*cos(fort_a)-y*sin(fort_a),fort_y+x*sin(fort_a)+y*cos(fort_a),fort_a+a)
def fortwall(p,q,inner):
    x,y=p;u,v=q
    width=hypot(u-x,v-y)
    fort_frame((x+u)/2,(y+v)/2,atan2(v-y,u-x))
    h=21 if inner else 12.4
    box(0,0,-.37,width,8,h,red if inner else clay)
    for z in [2,h*.71,h-1]:box(0,0,z,width,8.7,.53,rose)
    for j in range(int(width/3)):
        box(-width/2+j*3+1.5,0,h-.4,1.76,7.89,1.9,rust)
    for k in range(max(1,int(width/88))):
        tower(-width/2+k*width/max(1,int(width/88)),0,-.38,14 if inner else 11,h+1.2,clay)

ring=[(-307,276),(-342,132),(-331,-91),(-269,-229),(-122,-315),(75,-329),(226,-244),(320,-67),(319,161),(274,278)]
for inner,ratio in [(False,1.066),(True,1)]:
    ps=[(x*ratio,y*ratio) for x,y in ring]
    for i in range(len(ps)):fortwall(ps[i],ps[(i+1)%len(ps)],inner)
fort_frame(0,0)
prism(ring,-.45,4.72,rose)
for x,y in [(-322,28),(168,-293)]:
    fort_frame(x,y,pi/2 if x<0 else 0)
    box(0,0,-.05,85,53,28,red)
    for side in [-1,1]:
        tower(side*36,-23,0,18,32,clay)
        kiosk(side*36,-23,36.11,9,8,clay)
    span_arc(0,-26.6,0,23,24,iv,dark)
    border(0,-26.74,.04,32,27,.62,iv)
    for j in range(-4,5):kiosk(j*4.55,-21,28.1,2.13,2.73,iv)
finish('Double curtain walls  |  D-shaped Agra Fort')

def mosque_kit(scale=1):
    start()
    box(0,0,0,84,34,1.28,rust)
    box(0,0,1.25,78,27,14.1,clay)
    for k in range(-4,5):
        span_arc(8.48*k,-13.54,1.33,6.8,12.1,iv,red)
        archface(8.48*k,-13.6,1.33,5.23,9.61,dark)
    for k in [-1,0,1]:
        cyl(k*23,0,15.25,9.27,3.24,red,32)
        dome(k*23,0,18.51,10,13.78,iv,3.31,40)
    for sign in [-1,1]:
        for t in [-1,1]:
            tower(sign*38,t*12,.14,3.75,16,clay)
            kiosk(sign*38,t*12,18.1,3.4,4.2,clay)
    return finish('Three-domed mosque')

mosq=mosque_kit()
fort_frame(0,0)
pearl=place_local(mosq,-113,89,4.27,pi/2,1.11)
pearl.data=mosq.data.copy()
for i,m in enumerate(pearl.data.materials):
    if m in [red,clay,rose,rust]:pearl.data.materials[i]=iv
pearl.name='Moti Masjid  |  marble court'
start()
for x,y,w,d in [(-42,99,84,86),(102,91,112,96),(142,-129,128,102),(-126,-105,114,135),(35,-117,95,132),(-218,48,74,114),(-108,192,124,62)]:
    fort_frame(x,y)
    box(0,0,4.28,w,d,.58,grass if x>0 else path)
    for s in [-1,1]:
        box(s*(w/2-4),0,4.44,8,d,9.31,walls[0] if x>0 else clay)
        box(0,s*(d/2-4),4.44,w,8,9.31,red)
        for t in [-1,1]:kiosk((w/2-4)*s,(d/2-4)*t,13.71,3.95,4,iv)
    box(0,0,4.87,w*.32,d*.42,.2,iv)
    box(0,0,5.1,w*.285,d*.392,.16,water)
for i in range(-2,3):
    fort_frame(105*i,226)
    box(0,0,4.29,96,46,12.8,iv)
    for j in range(-5,6):
        span_arc(j*8.25,-23.08,4.32,6.45,11.57,ash,wood)
        span_arc(j*8.25,23.08,4.32,6.45,11.57,ash,wood)
    box(0,0,17.1,98,48,1.33,cream)
    for sign in [-1,1]:kiosk(39*sign,8,18.44,6.16,6.05,iv)
fort_frame(155,278)
cyl(0,0,0,20.1,25.41,iv,8)
kiosk(0,0,25.45,13.73,10.17,iv)
finish('Palace gardens  |  halls, pavilions and Musamman Burj')
group('26   |   Friday mosque and neighbourhood shrines')
copy(mosq,-3012,319,0,pi/2,(1.38,1.38,1.18),name='Jama Masjid  |  Jahanara Begum’s mosque')
start()
box(-2940,319,-.25,128,146,.67,rose)
for s in [-1,1]:
    box(-2940,319+70*s,.43,129,5,6.48,clay)
    for k in range(15):box(-3000+8*k,319+70*s,6.86,6.73,5.42,.73,cream)
cyl(-2933,319,.46,13,.71,iv,8);cyl(-2933,319,1.18,12,.14,water,8)
finish('Friday mosque  |  public courtyard')
for x,y in [(-143,-406),(145,-387),(-131,-815),(130,-809),(-553,-97),(-1813,-437),(-3175,392),(-3920,1009)]:
    copy(mosq,x,y,0,pi/2,(.5,.5,.52))
remove(mosq)

district('27   |   Itimad-ud-Daulah and the east bank')
frame(-2470,2090,tangent(-2470))
box(0,0,-.27,196,188,1.16,grass)
box(0,0,.89,58,58,2.73,red)
box(0,0,3.62,29,29,9.3,iv)
box(0,0,12.92,30.02,30.02,.39,cream)
for side in [-1,1]:
    box(side*97,0,.9,2,188,4.1,clay)
    box(0,side*93,.9,194,2,4.12,clay)
    box(side*60,0,.91,62,6,.22,path)
    box(0,side*60,.91,6,62,.23,path)
    for t in [-1,1]:
        cyl(14*side,14*t,3.61,3.06,12.04,iv,8)
        for z in [4,9,14.7,15.54]:cyl(14*side,14*t,z,3.3,.32,rose,8)
        kiosk(14*side,14*t,15.92,2.89,3.81,iv)
        for i in range(5):
            for l in range(5):plant_local(side*(33+i*12),t*(35+l*12),1,3.07,7.11)
    for k in range(-2,3):
        span_arc(k*4.47,side*14.65,3.73,3.44,6.46,rose,wood)
box(0,0,13.34,15,15,5.7,iv)
box(0,0,19.04,16.2,16.2,.56,cream)
finish('Tomb garden  |  four octagonal corner towers')
