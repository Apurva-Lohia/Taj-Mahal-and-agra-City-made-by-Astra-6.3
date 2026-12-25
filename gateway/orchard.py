group('10    /    Charbagh • citrus, mulberry & pomegranate')
random.seed(76)
wood=mat('Olive bark','55402a',.91,noise=(8,.5,.57,.012))
oranges=[mat('Mandarin  /  '+c,c,.45) for c in ['d17a18','e9a126','caa634','b44911']]
def leafmat(col):
    m=mat('Foliage   /   '+col,col,.65)
    g=Graph(m.node_tree);bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Specular IOR Level'].default_value=.22
    lt=g.N('BsdfTranslucent',srgb(col))
    g.wire(g.N('MixShader',.26,bs.outputs[0],lt),m.node_tree.nodes.get('Material Output').inputs[0])
    g.tidy()
    return m
leafm=[leafmat(c) for c in ['24392a','425237','61613a','606a32','7c783b','304829','48572b']]
def fruit_tree(k):
    start()
    rr=R(2.8,4.03)
    trunk=Vector((R(-.4,.4),R(-.3,.3),R(2,3)))
    twig((0,0,-.4),trunk,.36,wood)
    for j in range(12):
        a=j*2.399
        d=rr*sqrt((j+.35)/12)
        elbow=trunk+Vector((d*.42*cos(a),d*.42*sin(a),R(1.03,2.42)))
        tip=elbow+Vector((d*.64*cos(a),d*.64*sin(a),R(1.31,2.72)*sqrt(1-.071*j)))
        twig(trunk,elbow,.17,wood);twig(elbow,tip,.107,wood)
        for h in range(8):
            b=2.39*h+a;d1=R(.57,1.72)
            p=tip+Vector((d1*cos(b),d1*sin(b),R(.32,2.18)))
            twig(tip,p,.058,wood)
            clr=choice(leafm[:5]) if k%2==0 else choice(leafm[2:])
            for t0 in range(4):
                c=t0*2.40+b
                q=p+Vector((.66*cos(c),.66*sin(c),R(.02,.91)))
                twig(p,q,.026,wood)
                spray(*q,.49,.43,clr,51)
                spray(*q,.61,.51,choice(leafm),19)
                if k%2==1 and random.random()<.56:
                    origin=q+Vector((.44*cos(c),.44*sin(c),R(-.34,-.12)))
                    for l in range(choice([1,2,3,3,4])):
                        fruit=origin+Vector((R(-.13,.13),R(-.14,.14),R(-.14,.14)))
                        clump(*fruit,.060,.057,choice(oranges),6,3,.055)
    return finish('Mango & tamarind   /   '+str(k))

# Tip motion is baked to shared keys. Phase varies with height and position within the crown.
def breeze(o,height,flex):
    o.shape_key_add(name='Sheltered')
    XYZ=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',XYZ)
    x,y,z=XYZ.reshape((-1,3)).T
    phi=R(0,tau)
    for k in range(2):
        sk=o.shape_key_add(name=['Morning wind','Leaf movement'][k])
        sk.slider_min=-1
        pos=XYZ.reshape((-1,3)).copy()
        w=np.clip(z/height,0,1.2)**1.27
        q=(x*.87+y*.53+z*.57)*(1+8*k)+k*pi/2
        pos[:,0]+=w*(.76+.32*np.cos(q))*flex*(1-.66*k)
        pos[:,1]+=w*np.sin(q)*flex*.42
        pos[:,2]+=w*np.cos(q*.79)*flex*.27
        sk.data.foreach_set('co',pos.ravel())
        for f in range(-4,250,5):
            t=f/24
            anim(sk,'value',.62*sin(t*(2.42+k*3.9)+phi+k)+.21*cos(t*4.1+phi*3)+.14*sin(t*7.85+phi*1.3),f)
    o.cycles.use_deform_motion=False
    return o
trees=[fruit_tree(i) for i in range(4)]
# Static mesh instances on the wide canopy, independent wind keys on the nearest branches.
def bend(o,flex):
    a=o.rotation_euler.z
    phi=o.location.y*.54+o.location.x*.29
    for f in range(-4,249,6):
        t=f/24
        v=flex*(.7*sin(1.95*t+phi)+.26*cos(t*4.7+phi*.83)+.075*sin(t*7.37+phi*.31))
        anim(o,'rotation_euler',(v*(.26*cos(a)+sin(a)),v*(cos(a)-.26*sin(a)),a),f)
    return o
def flutter(o,h,flex):
    o.data=o.data.copy()
    return breeze(o,h,flex)
def place_tree(x,y,s,near=False):
    a=copy(choice(trees if not near else trees[1::2]),x,y,-.25,R(0,tau),(s,s*R(.96,1.12),s*R(.79,1.085)))
    if near: bend(a,.013)
    return a
for sign in (-1,1):
    for i in range(29):
        y=-325.2+8.87*i
        if abs(y+205)<14 or abs(y+271)<4 or abs(y+138)<4:continue
        if sign<0 or i%5 in (0,3):
            place_tree(sign*R(18.6,22.6),y+R(-1.15,1.15),R(.63,1.13)*(.68 if i>14 else .91),y<-259)
        if sign<0 or i%4!=1:place_tree(sign*R(27.8,31.8),y+R(-3,3),R(.86,1.27))
        if i%2:place_tree(sign*R(35,37),y+R(-2,2),R(.95,1.61))
    for j in range(96):
        x=choice([R(47,70),R(82,107),R(119,144)])
        y=choice([R(-317,-221),R(-186,-80)])
        place_tree(x*sign,y,R(.74,1.94))
    for j in range(20):
        place_tree(sign*R(52,145),R(-68,-54),R(.87,1.51))
    for j in range(24):
        place_tree(sign*R(143,168),R(-225,0),R(1.12,2.1))
for o in trees:remove(o)
group('11    /    Sarv • cypress avenues')
conifer=[leafmat(c) for c in ('233928','344d31','455b31','53652a','647330','71803a','405537')]
def leaf_fan(x,y,z,r,h,m,count,conifer=False):
    vs=[];fs=[]
    for i in range(count):
        a=R(0,tau);b=R(-1.45,1.55)
        X=x+r*cos(a)*cos(b)*R(.7,1.1)
        Y=y+r*sin(a)*cos(b)*R(.7,1.1)
        Z=z+h*sin(b)*R(.78,1.096)
        l=R(.057,.145);u=R(0,tau)
        dx=l*cos(u);dy=l*sin(u);dz=l*R(.15,1.48) if conifer else l*R(-.46,1.27)
        # Slightly creased blade, tapered at tip and stem.
        w=R(.169,.316) if not conifer else R(.115,.223)
        k=len(vs)
        vs.extend([(X,Y,Z),(X+dx*.37-dy*w,Y+dy*.37+dx*w,Z+dz*.52),(X+dx*.715-dy*w*.63,Y+dy*.715+dx*w*.63,Z+dz*.808),
                   (X+dx,Y+dy,Z+dz),(X+dx*.73+dy*w*.76,Y+dy*.73-dx*w*.76,Z+dz*.692),(X+dx*.37+dy*w,Y+dy*.37-dx*w,Z+dz*.381)])
        fs.extend([(k,k+1,k+2,k+3),(k,k+3,k+4,k+5)])
    add(vs,fs,m,True)
needles=mat('Deep branch beneath new cypress growth','243623',.94,noise=(18,.84,.66,.015))
def sarv2(variant):
    start()
    curve=R(-.15,.15)
    twig((0,0,-.2),(curve*.55,0,5.77),.124,wood)
    for i in range(26):
        t=i/26
        r=.862*(1-t**1.33)**.60*(.71+.29*min(1,t*6))*(1+.057*sin(t*19+variant))
        z=.97+5.86*t
        center=curve*t*t
        clump(center,0,z,r*.62,.37,conifer[0],9,5,.16)
        for j in range(7):
            a=(j+R(-.37,.37))*tau/7+i*2.4
            q=r*R(.45,.88)
            x=cos(a)*q+center;y=sin(a)*q
            u=r*R(.23,.48);h=R(.37,.7)*(1-.42*t)
            m=choice(conifer[variant:variant+3])
            clump(x,y,z,u*.575,h*.54,needles,6,4,.25)
            leaf_fan(x,y,z,u*1.15,h,m,133,True)
            leaf_fan(x,y,z+.073,u*1.18,h*1.22,choice(conifer[variant+1:]),43,True)
    return finish('Sarv   /   Persian cypress')
sarvs=[sarv2(i) for i in [0,1,1,2]]
for side in (-1,1):
    for k,y in enumerate(list(range(-326,-220,8))+list(range(-187,-60,8))):
        size=(1-.335*min(1,k/9))*(1+.101*cos(k*1.83))*R(.92,1.09)
        radius=R(.85,1.145)*(1-.186*min(1,k/8))
        radius*=.85
        size*=.858
        o=copy(choice(sarvs),side*8.84,y,-.062,R(0,tau),(radius,radius,size))
        if k in [1,2]:flutter(o,6.7,.112)
        elif k<12:bend(o,.014)
    for y in range(-325,-65,13):
        if abs(y+205)<16:continue
        w=R(.91,1.57)
        if side<0 or y%3==0:copy(choice(sarvs),side*15.94,y,-.252,R(0,tau),(w,w,w*R(.77,1.11)))
for o in sarvs:remove(o)
group('12    /    The raised borders • roses, jasmine & marigolds')
herb=[leafmat(c) for c in ('274020','3d5124','54692d','698338','88973c','697040','475e29','364522')]
colours=[[leafmat(c) for c in cols] for cols in [('ad161b','df2624','f45944','c92631'),('f1ad1d','eb5c0c','f47a10','fac849'),('af3246','f97082','e8566c','ffe5b9'),('e9c47c','fcf5dd','feeaba','f7efe1')]]
def bouquet(j):
    start()
    for n in range(108):
        x=R(-1.32,1.32);y=R(-1.91,1.91)
        h=R(.36,.62)+.24*(1-abs(x)*.74)+.08*sin(y*3.7+1.7*x)
        zm=h*.66
        twig((x,y,0),(x+.03,y,h),.018,herb[1])
        for p in range(3):
            theta=p*2.39+n
            cx=x+.137*cos(theta);cy=y+.137*sin(theta)
            leaf_fan(cx,cy,zm,.145,h*.29,choice(herb[:5]),59)
            leaf_fan(cx,cy,.235,.169,.14,choice(herb[1:]),28)
            if random.random()<.18:continue
            z=h+R(-.087,.078)
            twig((x,y,zm),(cx,cy,z),.007,herb[2])
            rad=R(.034,.077)
            colour=choice(colours[j]) if random.random()>.07 else choice(choice(colours))
            clump(cx,cy,z,rad,rad*.76,colour,6,3,.25)
            for petals in range(5):
                a=theta+petals*tau/5
                wx=cos(a)*rad;wy=sin(a)*rad
                q=z+rad*R(.35,.97)
                add([(cx,cy,z-.25*rad),(cx+.81*wx-.54*wy,cy+.81*wy+.54*wx,q),(cx+1.25*wx,cy+1.25*wy,q+.25*rad),(cx+.81*wx+.54*wy,cy+.81*wy-.54*wx,q)],[(0,1,2,3)],colour,True)
    for i in range(460):
        x=R(-1.36,1.36);y=R(-1.96,1.96)
        for j in range(4):
            l=R(.15,.52);a=R(-pi,pi)
            dx=cos(a)*.18;dy=sin(a)*.18
            add([(x-.018,y,0),(x+.018,y,0),(x+dx*.32+.022,y+dy*.4,l*.66),(x+dx,y+dy,l),(x+dx*.32-.022,y+dy*.4,l*.66)],[(0,1,2,4),(4,2,3)],choice(herb))
    return finish('Gulistan   /   beds in bloom')
flowers=[bouquet(i) for i in range(4)]
for side in (-1,1):
    for ya,yb in [(-330,-220),(-190,-59.12)]:
        n=round((yb-ya)/4)
        for j in range(n):
            y=ya+(yb-ya)*(j+.5)/n
            kind=[0,1,1,2,3,0,0,2,1,3,1,0][j%12]
            o=copy(flowers[kind],side*8.711,y,-.058,choice([0,pi]),(1.043,1.018,R(.87,1.27)))
            if y<-307 and j%2==0:flutter(o,.68,.058)
            elif y<-250:bend(o,.052)
for o in flowers:remove(o)
start()
for side in (-1,1):
    for j in range(580):
        t=R(0,1)**2
        x=side*(6.89-R(0,1.65)*t);y=R(-330,-278)
        z=.163+R(0,.003);sz=R(.012,.036);a=R(0,tau)
        vs=[(x+sz*sin(a+i*1.257),y+.87*sz*cos(a+i*1.257),z+sz*R(0,.33)) for i in range(5)]
        add(vs,[(0,1,2,3,4)],choice(herb+colours[0]+colours[1]))
finish('A few petals and fallen leaves')
