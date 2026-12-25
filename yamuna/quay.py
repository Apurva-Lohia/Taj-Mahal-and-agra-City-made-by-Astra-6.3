group('07   |   Kūrsi     •     the open tahkhana')
start()
frame(0,56.63,pi)
bayw=5.28
silt=mat('Waterline  |  soaked sandstone','543830',.58,noise=(2.2,.6,.39,.042))
sandstones=[mat('Kursi  |  quarry '+str(i),h,.67,noise=(1.9,.46,.22,.04)) for i,h in enumerate(['a96448','905440','895244','844733','ad6e55','98533b','935542'])]
beg=-7.28
recess=[mat('Vault on the river '+str(i),c,.85) for i,c in enumerate(['1a1311','2c1b16','36231d','150f0d','211616'])]
for j in range(-27,28):
    x=j*bayw
    main=(j%9==0)
    W=3.72 if main else 3.12
    m=choice(sandstones)
    rectangle_arch(x,0,beg,W,5.38 if not main else 5.72,bayw,6.41,1.19,m,red,14)
    archface(x,1.2,beg-.01,W+.11,5.94,choice(recess),14)
    if j%3!=1:
        archface(x,1.167,beg+.02,W*.67,4.33,dark,14)
        archband(x,1.156,beg+.02,W*.67,4.33,.18,choice([red,m]),14)
    for s in [-1,1]:
        box(x+s*(W/2-.08),.81,beg,.18,.54,2.65,m)
        box(x+s*(W/2-.16),.81,beg+2.65,.33,.61,.16,rose)
    archband(x,-.04,beg,W+.063,5.41 if not main else 5.75,.12,rose,14)
    border(x,-.067,beg+.04,4.99,6.18,.077,rose)
    border(x,-.073,beg+.14,4.71,5.92,.043,ash)
    for sign in (-1,1):
        rosette(x+sign*1.75,-.102,-1.89,.32,ash,red)
        box(x+sign*2.56,-.067,beg,.116,.26,6.35,choice(sandstones))
        box(x+sign*2.56,-.115,-1.55,.16,.31,.54,rose)
    if main:
        for d in (-2.42,2.42):
            box(x+d,-.23,-8.57,.24,.52,8,rose)
    for h in range(4):
        for i in range(3):
            box(x+(i-1)*1.76,-.013,-9.44+h*.53,1.75,.54,.52,choice(sandstones) if h>1 else silt)
    for i in range(6):
        box(x+(i-2.5)*.88,-.14,-.877,.19,.39,.34,m)
    box(x,-.084,-.58,5.26,.56,.51,m)
    for i in range(7):
        u=x+(i-3)*.75
        box(u,-.03,.076,.748,.38,.78,m)
        archband(u,-.268,.179,.53,.568,.032,ash,6)
        archface(u,-.224,.16,.5,.54,red,7)
        if i in (0,6):box(u,-.21,.064,.09,.133,.82,rose)
for h,w,d,m in [(-9.66,.88,1.02,silt),(-8.65,.41,.11,clay),(-7.34,.42,.1,rose),(-7.26,.27,.059,ash),(-1.08,.33,.1,ash),(-.953,.19,.084,red),(-.61,.74,.12,rose),(-.461,.72,.064,ash),(-.157,.74,.167,rose),(.02,.76,.084,cream),(.865,.32,.082,rose)]:
    box(0,-.24,h,290.43,w,d,m)
frame()
for sign in (-1,1):
    xx=sign*147.3
    cyl(xx,51,-10.3,6.54,1.85,silt,8)
    for h in [-8.4,-7.9,-7.38,-4.26,-2.78,-1,.04,.95,4.36,7.1,8.85]:
        cyl(xx,51,h,6.226,.15,rose,8)
    for a in range(8):
        phi=(a+.5)*tau/8
        frame(xx+5.59*sin(phi),51-5.59*cos(phi),phi)
        for z,hh in [(-7.2,6.03),(1.25,5.75)]:
            archface(0,-.025,z,3,hh,red)
            archband(0,-.055,z,3,hh,.135,rose)
            border(0,-.047,z-.11,4.21,hh+.28,.059,ash)
            archface(0,-.072,z,1.82,hh-.76,dark)
    frame()
finish('Sandstone, glazed red lime, marble fillets and recessed openings')
group('08   |   A morning on the terrace')
for j,(x,y,z) in enumerate([(-50,50,.119),(34,45,6.71),(35.5,45.1,6.71),(-42,40,6.71),(10,39,6.71),(9,40,6.71),(-30,48,6.71),(-18,36,6.71),(-19,36.4,6.71),(56,54,.12),(57,53,.12),(-63,54,.12),(-65,54.3,.12),(77,52,.12),(28,54,.12),(-61,53,.12),(92,54,.12),(-7,54,.12),(-7.5,53,.12)]):
    if j==0:x,y=-55,52
    if z>6:z=6.61
    person(x,y,z,R(0,tau),j)
    o=coll.objects[-1];o.name='On the river terrace  •  '+str(j+1)
    a=o.rotation_euler.z
    for f in at(8):
        anim(o,'rotation_euler',(0,.03*cos(.049*f+2*j),a+.21*sin(.024*f+4.3*j)),f)
