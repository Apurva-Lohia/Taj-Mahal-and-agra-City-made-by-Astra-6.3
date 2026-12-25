group('11   |   Alluvium    •    silt, tide lines and scree')
random.seed(55)
damp=[mat('Water worn sandstone '+str(j),col,.41,noise=(2.21,.6,.34,.07)) for j,col in enumerate(['492c25','593629','453631','613827','634336','724530','4a3933'])]
start()
for j in range(-148,149):
    for i in range(4):
        x=j+i*.25
        elev=.042*sin(3.09*x)+.045*cos(.49*x)+.125*sin(.12*x)+R(.04,.16)
        y=56.98
        box(x,y,-9.42,.26,R(.14,.21),.86+elev,choice(damp))
        arc=.54*sin(.145*x-.015*x)+.16*sin(.865*x)+.39*cos(.42*x)
        if arc<-.15:continue
        for k in range(random.randrange(2,7)):
            h=R(.06,.48)
            clump(x+R(-.51,.51),y+R(.0,1.58+arc),-9.03+arc*.33,h*R(.8,1.6),h*.83,choice(damp),7,4,.3)
    if j%7==0:
        x=j+.33
        for h in [-8.84,-8.63]:
            box(x,56.91,h,.77,.82,.21,red)
finish('At the water’s edge   /   sand, damp stone and tide marks')
