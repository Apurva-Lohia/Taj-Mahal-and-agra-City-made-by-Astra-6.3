district('21   |   Taj Ganj  •  chahar su bazaar')
market_y=-598
box(0,market_y,-.166,264,261,.168,sand)
for j in range(2):
    frame(0,market_y,j*pi/2)
    box(0,0,.01,17.2,258,.047,path)
    for s in [-1,1]:
        box(s*6.4,0,.06,.16,258,.022,rose)
        box(s*6.76,0,.06,.044,258,.022,iv)
    for k in range(-58,59):box(0,k*2.17,.06,12.64,.033,.006,rust)
frame()
cyl(0,market_y,.069,7.62,.115,clay,8)
cyl(0,market_y,.185,6.77,.086,path,8)
cyl(0,market_y,.272,2.28,.54,iv,12)
cyl(0,market_y,.813,2.017,.056,water,12)
lathe(0,market_y,.86,[(.34,0),(.21,.39),(.28,.73),(.896,.93),(.89,1.02)],ash,24)
finish('Crossroads  |  four avenues and a public fountain')

def vessel(x,y,z,r,h,m,style=0):
    shape=[(.43,0),(.56,.07),(.97,.41),(1,.56),(.93,.68),(.51,.84),(.38,.91),(.56,.94),(.53,1),(.391,1),(.33,.9)] if style==0 else [(.51,0),(.86,.11),(1,.88),(1.08,.94),(1.04,1),(.93,1),(.89,.8)]
    lathe(x,y,z,[(a*r,b*h) for a,b in shape],m,16)
    cyl(x,y,z+h*.9,r*(.34 if not style else .89),.009,dark,16)
    for t in [.38,.58]:
        cyl(x,y,z+h*t,r*(.996 if not style else .977),.021,brass if m==copper else reed,16)

def awning(length,reach,z,m,n):
    for k in range(n):
        vs=[]
        for i in range(5):
            u=(k+i/4)/n-.5
            for j in range(10):
                v=j/9
                vs.append(pos(u*length,-reach*v,z-.6*v-.24*sin(pi*v)-.076*cos(u*pi)-.043*sin(pi*i/4)))
        add(vs,[(i,i+10,i+11,i+1) for i in range(40) if i%10<9],m if k%3 else flax,True)
        x=length*((k+.5)/n-.5);w=length/n
        top=z-.64-.082*cos(pi*x/length)
        panel([(x-w*.5,top+.072),(x-w*.5,top-.115),(x,top-.237),(x+w*.5,top-.115),(x+w*.5,top+.072)],-reach,m if k%3 else flax)
    for s in [-1,1]:
        cyl(s*(length*.5-.13),-reach+.06,0,.061,z-.47,wood,10)
        orb(s*(length*.5-.13),-reach+.06,z-.44,.092,.122,brass,10)
    box(0,-reach+.076,z-.743,length+.09,.107,.088,wood)

def shop(k):
    start()
    stone=walls[(k+2)%len(walls)];clothmat=pigments[k%8]
    box(0,2.55,0,5.07,5.17,.31,clay)
    box(0,4.77,.29,5.1,.44,6.99,stone)
    for s in [-1,1]:
        box(s*2.41,2.47,.27,.28,5.16,7.92,stone)
        box(s*2.28,-.147,.25,.37,.42,3.43,rose)
        box(s*2.26,-.15,.26,.58,.63,.3,clay)
        for j in range(4):
            box(1.59*s,3.58,1+j*.52,1.24,.64,.085,wood)
            for i in range(3):vessel(s*(1.15+.394*i),3.48,1.05+j*.52,.154,.35,terracotta if (i+j)%2 else copper)
    rectangle_arch(0,-.05,.31,4.31,3.85,5.08,4.26,.43,stone)
    archband(0,-.083,.31,4.31,3.85,.13,cream,12)
    box(0,2.3,4.4,5.1,5.29,.35,wood)
    box(0,2.41,4.74,5.08,5.02,3.34,stone)
    for i in range(-1,2):
        x=i*1.35
        span_arc(x,-.139,5.06,1.02,2.24,rose,dark)
        for s in [-1,1]:
            box(x+s*.271,-.19,5.07,.426,.092,1.28,ebony)
            for j in range(6):box(x+s*.271,-.249,5.24+j*.174,.367,.052,.053,reed)
    box(0,-.42,4.68,4.95,1.24,.245,red)
    box(0,-.94,5.55,4.87,.13,.13,wood)
    for j in range(-9,10):box(j*.244,-.94,4.88,.064,.082,.74,wood)
    box(0,-.21,7.74,5.12,1.49,.21,clay)
    box(0,2.43,8.08,5.21,5.36,.214,rose)
    for j in range(-4,5):box(.565*j,-.084,8.24,.36,.28,.48,stone)
    if k%3==0:
        box(-.63,2,8.26,3.21,3.31,2.54,walls[k%5])
        span_arc(-.63,.31,8.26,1.23,2.04,iv,wood)
        box(-.63,2,10.74,3.44,3.54,.158,rust)
    awning(4.94,3.12,4.01,clothmat,9)
    box(0,-1.38,.1,4.05,1.52,.557,wood)
    box(0,-1.38,.656,4.21,1.67,.084,reed)
    box(0,-2.198,.25,4.07,.046,.521,clothmat)
    for s in [-1,1]:
        for h in [.315,.634]:box(0,-2.226,h,4.08,.012,.032,flax)
        vessel(s*1.68,-2.63,.073,.29,.57,terracotta)
    for i in range(-6,7):rosette(i*.296,-2.243,.489,.101,ochre,cream)
    if k%4 in [0,2]:
        for i in range(5):
            for j in range(2):
                x=-1.6+i*.789;y=-1.81+j*.771
                vessel(x,y,.745,.34,.231,reed,1)
                m=choice([flower[0],flower[1],flower[5],fields[2],lapis,red,ochre,cream])
                if k%4==0:
                    lathe(x,y,.952,[(.311,0),(.281,.046),(.091,.273),(.024,.297)],m,16)
                else:
                    for q in range(24):
                        a=q*2.4;r=.059*sqrt(q)
                        orb(x+r*cos(a),y+r*sin(a),1.14-r*.64,.082,.081,m,7)
    elif k%4==1:
        for i in range(6):
            for j in range(4+i%3):
                box(i*.668-1.68,-1.48,.756+j*.125,.606,1.32,.116,pigments[(i+j+k)%8])
                box(i*.668-1.68,-2.146,.785+j*.125,.526,.017,.018,flax)
        for i in range(-2,3):
            box(.762*i,.291,1.461,.714,.026,1.78,pigments[(i+3+k)%8])
            for h in [1.57,1.68,3.06]:box(.762*i,.265,h,.71,.024,.026,ochre)
            rosette(.762*i,.24,2.31,.275,flax,ochre)
    else:
        for i in range(7):
            for j in range(2):
                vessel(-1.72+i*.575,-1.81+.75*j,.738,.207+.036*j,R(.37,.88),choice([terracotta,copper,lapis,jade]))
    return finish(['Spice merchant','Silks and cottons','Fruit stalls','Coppersmith and potter'][k%4])

shops=[shop(i) for i in range(12)]
start()
rectangle_arch(0,-.15,.074,4.58,6.43,5.11,9.04,5.57,clay)
border(0,-.18,.084,4.93,8.74,.126,iv)
archband(0,-.196,.074,4.58,6.43,.132,cream)
box(0,2.67,9.08,5.18,5.91,.22,rose)
archshop=finish('Passage to the caravanserai')
def merchant(k):
    start()
    shirt=choice(cloth+pigments)
    wrap=choice(pigments+[flax,iv])
    dhoti=k%3==1
    posture=k%4
    pitch=R(-.08,.08)
    flesh=choice([skin,walls[1],walls[4]])
    for s in [-1,1]:
        y=s*(.143 if dhoti else .067)
        twig((s*.111,y,.065),(s*.082,0,.59),.078,flax)
        twig((s*.082,0,.54),(s*.086,0,.924),.102,flax)
        orb(s*.111,y-.031,.047,.083,.056,ebony,12)
        orb(s*.111,y-.092,.041,.072,.043,ebony,12)
    length=.8 if dhoti else R(.32,.62)
    lathe(0,0,0,[(.249,length),(.229,length+.094),(.159,1),(.195,1.311),(.212,1.399),(.118,1.463)],shirt,18)
    cyl(0,0,length+.037,.247,.015,ochre,18)
    cyl(0,0,1.012,.169,.104,wrap,18)
    box(.117,-.162,.703,.086,.033,.36,wrap)
    for s in [-1,1]:
        p=(.165*s,0,1.36)
        q=(s*.255,-.084,1.139)
        e=[(s*.213,-.127,.891),(s*.091,-.281,1.083),(s*.136,-.33,1.271),(s*.291,-.302,1.052)][(posture+(1 if s==1 else 0))%4]
        twig(p,q,.083,shirt);orb(*q,.064,.069,shirt,10)
        twig(q,e,.068,shirt);orb(*e,.043,.055,flesh,10)
    cyl(0,0,1.363,.073,.193,flesh,10)
    orb(0,0,1.601,.108,.139,flesh,16)
    orb(0,-.102,1.586,.021,.028,flesh,10)
    for s in [-1,1]:
        orb(s*.102,0,1.595,.017,.031,flesh,8)
        orb(s*.041,-.098,1.619,.012,.006,ink,8)
        box(s*.039,-.102,1.642,.047,.009,.005,ebony)
    orb(0,-.098,1.551,.033,.005,red,8)
    if k%4!=0:
        orb(0,-.037,1.514,.094,.064+.022*(k%3),ebony if k%5 else shadow,12)
        for s in [-1,1]:orb(s*.022,-.098,1.567,.025,.008,ebony,8)
    orb(0,.013,1.711,.146,.103,wrap,16)
    for i in range(4):
        for j in range(22):
            a=TAU*j/22;b=TAU*(j+1)/22
            twig((.141*cos(a),.143*sin(a),1.681+i*.021+.031*cos(a+i*.42)),(.141*cos(b),.143*sin(b),1.681+i*.021+.031*cos(b+i*.42)),.019,wrap)
    if k%3==0:
        box(.104,.087,1.295,.079,.043,.413,wrap)
    if k%4==2:
        box(-.04,-.292,1.19,.421,.362,.08,pigments[(k+1)%8])
    return finish('Taj Ganj  |  merchant')
visitors=[merchant(i) for i in range(16)]
def resident(x,y,z,a,sz=1):
    n=place_local(choice(visitors),x,y,z,a,sz)
    n.name='Passer-by  |  Taj Ganj'
    return n
for j in range(4):
    a=pi*j/2
    frame(0,market_y,a)
    for sign in [-1,1]:
        for k in range(23):
            u=sign*(12.2+k*5.08)
            if k==11:
                place_local(archshop,u,8.33,.063)
                continue
            place_local(choice(shops),u,8.33,.063)
            resident(u+R(-1.52,1.44),7.92,.31,0,R(.93,1.08))
            for l in range(random.randint(1,2)):
                resident(u+R(-2.2,2.2),R(2.73,4.97),.083,R(-pi,pi),R(.86,1.098))
    for i in range(24):
        u=choice([-1,1])*R(14,122)
        resident(u,R(1.96,2.59),.08,choice([-1.57,1.57]),R(.93,1.05))
frame()
for o in shops+[archshop]:remove(o)
start()
for j in range(4):
    a=j*pi/2
    frame(-9.2*sin(a)+9.2*cos(a),market_y+9.2*sin(a)+9.2*cos(a),a)
    cyl(0,0,0,2.08,9.13,clay,8)
    for z in [1.3,4.68,8.52,9.03]:cyl(0,0,z,2.23,.198,cream,8)
    kiosk(0,0,9.21,1.92,2.41,clay)
    frame(-124*sin(a),market_y+124*cos(a),a)
    rectangle_arch(0,0,.1,11.46,11.97,17.7,14.17,3.03,clay)
    archband(0,-.1,.1,11.46,11.97,.232,iv)
    border(0,-.13,.23,17.11,13.65,.27,iv)
    for side in [-1,1]:
        rosette(side*4.81,-.18,11.11,1.01,iv,red)
        kiosk(side*7.81,1.8,14.31,1.62,2.53,clay)
    box(0,1.52,14.25,18.29,3.98,.362,rose)
finish('Masonry portals and corner chhatris')

district('22   |   Four katras  •  caravanserais')
def sarai_wall(length,count):
    start()
    bay=length/count
    for j in range(count):
        x=(j-(count-1)/2)*bay
        opening=(j==count//2 and count%2==1)
        rectangle_arch(x,0,.072,bay*.778,4.35,bay,5.48,1.02,walls[1],clay,10)
        archband(x,-.048,.072,bay*.778,4.35,.127,cream,9)
        if not opening:
            box(x,6.3,.07,bay,.412,5.29,walls[2])
            box(x-bay/2,3.6,.07,.22,5.94,5.33,rust)
            span_arc(x,6.033,.09,1.33,2.44,cream,wood)
            box(x,2.56,.07,bay,7.27,.24,rose)
        box(x,3.2,5.22,bay,6.69,.38,clay)
        box(x,-.054,5.61,bay,.32,.64,rose)
        for t in [-1,0,1]:box(x+t*bay/3,-.044,6.23,.78,.38,.41,clay)
    return finish('Travellers’ lodging  |  vaulted arcade')
serai=sarai_wall(54,11)
diagonal=sarai_wall(27.58,6)
for s in [-1,1]:
    for t in [-1,1]:
        x=s*70.78;y=market_y+t*70.78
        for j in range(8):
            a=pi*j/4
            d=46.5 if not j%2 else 73.5/sqrt(2)
            copy(diagonal if j%2 else serai,x-d*sin(a),y+d*cos(a),0,a)
        start()
        frame(x,y)
        cyl(0,0,.021,6.1,.27,iv,8)
        cyl(0,0,.296,5.58,.05,water,8)
        for k in [-1,1]:
            for p in [-1,1]:
                box(k*18.5,p*18.5,.04,25,25,.23,grass)
            for p in [-1,1]:kiosk(k*25,p*25,.252,2.4,3.4,clay)
        for i in range(40):
            u=R(-24,24);v=choice([-1,1])*R(32,42)
            vessel(u,v,.063,.307,.85,choice([terracotta,copper,reed]),1)
            if i%3==0:resident(u+1,v,.063,R(0,TAU))
        finish('Katra  |  courtyard well, resting pavilions and shade')
for o in [serai,diagonal]:remove(o)
for o in visitors:remove(o)
start()
def cart():
    box(0,0,.673,1.55,2.84,.16,wood)
    for sign in [-1,1]:
        for i in range(4):box(sign*.726,0,.84+i*.125,.073,2.81,.073,reed)
        for j in [-1,1]:box(sign*.722,j*1.32,.76,.082,.089,.571,wood)
        box(sign*.51,-2.27,.667,.101,2.65,.097,wood)
        for k in range(24):
            a=k*TAU/24;b=(k+1)*TAU/24
            u=(sign*.921,.67*cos(a),.73+.67*sin(a))
            v=(sign*.921,.67*cos(b),.73+.67*sin(b))
            twig(u,v,.067,wood)
            if k%2==0:twig((sign*.921,0,.73),u,.033,reed)
    for k in range(6):orb(.33*(-1)**k,.78*(k//2-1),1.212,.448,.41,flax,10)
cart()
wagon=finish('Cart  |  bales of cotton')
for i,(x,y,a) in enumerate([(-2.62,-540,.05),(3.22,-578,.11),(-31,-598,1.57),(68,-599,-1.54),(3,-679,-.08),(-3,-698,.072),(1,-513,.14)]):
    copy(wagon,x,y,0,a)
remove(wagon)
