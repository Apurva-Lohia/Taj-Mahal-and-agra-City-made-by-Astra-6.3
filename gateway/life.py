group('13    /    Rock pigeons over the garden')
pale=mat('Sun through pale primaries','e7e2cc',.53)
blue=mat('Rock pigeon   /   mantle','54596b')
feet=mat('Dusky legs','38302b')
saffron=mat('Bill   /   ochre','cb8436')
random.seed(624)
def fowl(j,big):
    start()
    M=pale if big else blue
    orb(.0,0,.0,.102,.11,M,14)
    orb(-.088,0,.006,.084,.081,M,12)
    orb(.078,0,.024,.084,.09,M,12)
    if big:
        for side in [-1,1]:
            twig((-.09,side*.024,.0),(-.46,side*.036,-.062),.016,feet)
        path=[(.06,0,.027),(.21,0,.001),(.221,0,.048),(.145,0,.139),(.16,0,.193),(.246,0,.213)]
        for a,b in zip(path,path[1:]):twig(a,b,.049,pale)
        orb(.239,0,.209,.048,.042,M,11)
        twig((.25,0,.207),(.401,0,.188),.021,saffron)
    else:
        orb(.124,0,.088,.058,.069,blue,10)
        twig((.132,0,.104),(.214,0,.092),.019,feet)
    add([(-.092,-.05,.025),(-.092,.05,.025),(-.302,.105,.026),(-.316,-.104,.026)],[(0,1,2,3)],M)
    uid=len(verts)
    for sign in [-1,1]:
        vs=[]
        for y,x,w,h in [(.055,.0,.185,.055),(.197,.01,.285,.091),(.344,.039,.257,.097),(.488,.047,.21,.073),(.59,.024,.161,.054),(.686,-.037,.091,.033),(.722,-.076,.017,.027)]:
            for t in [-.66,-.3,.03,.34]:
                vs.append((x+t*w,sign*y,h-.17*w*(t+.045)**2))
        add(vs,[(i,i+1,i+5,i+4) for i in range(len(vs)-4) if i%4<3],M,True)
        for b in range(9):
            y=.385+.038*b
            x=.015-.08*(b/9)**2
            add([(x,sign*(y-.042),.055),(x+.04,sign*(y+.02),.045),(-.151+.004*b,sign*(y+.058),.032),(-.177+.004*b,sign*(y+.027),.025)],[(0,1,2,3)],M)
    obj=finish('Snow-white river egret' if big else 'A turn over the garden')
    obj.shape_key_add(name='Soaring')
    a=obj.shape_key_add(name='Shoulder')
    b=obj.shape_key_add(name='Wrist')
    a.slider_min=-1;b.slider_min=-1
    for i,v in enumerate(obj.data.vertices):
        if i<uid:continue
        x,y,z=v.co
        d=abs(y)
        a.data[i].co.z+=min(.28,max(0,d-.076))
        b.data[i].co.z+=max(0,d-.326)

    phase=R(0,tau)
    rest=obj.shape_key_add(name='Fold against body')
    for i,v in enumerate(obj.data.vertices):
        if i<uid:continue
        x,y,z=v.co
        d=abs(y)
        rest.data[i].co=(-.49*d+x*.57,math.copysign(.054+.022*sin(pi*d/.72),y),.089-.115*d+.02*z)
    size=R(.465,.566)
    base=R(4.43,5.47)
    speed=R(7.88,10.6)
    xx=-42+j*2.47+R(-4,4)
    yy=R(-242,-181);zz=R(16,28)+.41*j
    landing=j>=12
    if landing:
        xx=3.442;yy=-302.56+1.27*(j-12)
        base=5.67;size=.54
    for f in range(-4,247):
        t=(f-1)/24
        motion=t*base*tau+phase
        glide=max(0,min(1,2*sin(t*2.06+.61*phase)+1.17))
        fold=0
        if landing:
            time_to=8.14+.49*(j-12)-t
            approaching=max(0,time_to)
            fold=min(1,max(0,-time_to*6.8))
            glide=.88 if time_to<.56 else .28*glide
            dist=approaching*(1.2+4.91*min(1,approaching/1.33))
            x=xx-dist*.428
            y=yy-.9*dist
            z=.382+approaching*(.83+.25*sin(.86*t))+.14*min(1,approaching)
            banking=.213*sin(1.2*t)*min(1,approaching)
            pitch=-.45*exp(-abs(time_to-.12)*5.7)+.047
            yaw=1.122+.59*fold
        else:
            x=xx+speed*t;y=yy+4*sin(.29*t+phase)
            z=zz+.98*sin(1.33*t+phase)+.11*t
            banking=.35*sin(1.68*t+phase)
            pitch=-.074
            yaw=.15*sin(.74*t+phase)
        sinw=sin(motion)*glide*(1-fold)
        sw=sin(motion-.83)*glide*(1-fold)
        anim(a,'value',.098*(1-fold)+.732*sinw,f)
        anim(b,'value',.043*(1-fold)+.787*sw,f)
        if landing:anim(rest,'value',fold,f)
        if f%2==0:
            anim(obj,'location',(x,y,z+.04*sinw),f)
            anim(obj,'rotation_euler',(banking,pitch+.065*sinw,yaw),f)
            anim(obj,'scale',(size,size*(1-.305*sinw*sinw),size),f)
for j in range(14):fowl(j,False)
