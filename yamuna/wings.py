group('12   |   Egrets over the shallows & river pigeons')
pale=mat('Sun through pale primaries','e7e2cc',.53)
blue=mat('Rock pigeon   /   mantle','515762')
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
    if big:
        speed=9.73
        xx,yy,zz=[(65,137,-7.39),(73,129,-6.74),(77,135,-7.01)][j]
        base=3.16+.16*j
        size=.93-.051*j
    else:
        speed=R(8.71,9.88);xx=-120+j*2.64+R(-3,3)
        yy=R(48,80);zz=R(27,37)+.56*j
        base=R(4.72,5.32);size=R(.46,.56)
    startangle=pi-.087 if big else -.106
    for f in range(-4,247):
        t=(f-1)/24
        motion=t*base*tau+phase
        glide=max(0,min(1,2*sin(t*1.88+.61*phase)+1.13))
        if big:glide=.16+.84*glide
        sinw=sin(motion)*glide
        sw=sin(motion-.83)*glide
        anim(a,'value',.1+.73*sinw,f)
        anim(b,'value',.039+.789*sw,f)
        if f%2==0:
            anim(obj,'location',(xx+cos(startangle)*speed*t,yy+sin(startangle)*speed*t,zz+(.51 if big else 1.18)*sin(t*.93+phase)+.058*sinw+.104*t),f)
            anim(obj,'rotation_euler',(.169*sin(t*1.9+phase),-.05+.071*sinw,startangle+.11*sin(.74*t+phase)),f)
            anim(obj,'scale',(size,size*(1-.306*sinw*sinw),size),f)
for j in range(3):fowl(j,True)
for j in range(13):fowl(j,False)
