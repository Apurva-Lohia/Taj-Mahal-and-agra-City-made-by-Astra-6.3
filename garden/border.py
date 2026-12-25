# Garden of Paradise, ground-level section. Procedural herbaceous borders and pollinators.
# Botanical palette after the Agra plant descriptions of Abu Talib Kalim and
# E. Koch, The Complete Taj Mahal, figs 192-195. Exact planting beds are conjectural.
def _garden_border():
    rng=random.Random(165301)
    ran=rng.uniform;pick=rng.choice;chance=rng.random
    V=Vector;Z=V((0.,0.,1.))
    # Replace only the rough background rosettes closest to the tracking head.
    for ob in list(scene.objects):
        if ob.name.startswith('Gulistan   /') and ob.location.x<0 and -331.5<ob.location.y<-310.5:
            ob.hide_render=True
            ob.hide_set(True)
    group('16    /    Flowering border  •  gulab, lala and nargis')
    def silk(label,col,through=.246,shine=.53):
        m=mat('Charbagh   /   '+label,col,shine)
        nt=m.node_tree;g=Graph(nt)
        bs=nt.nodes.get('Principled BSDF')
        bs.inputs['Specular IOR Level'].default_value=.31
        p=g.N('TexCoord',out='Object')
        grain=g.noise(p,107.,3.3,.661)
        c=g.V('MULTIPLY',srgb(col)[:3],g.span(grain,.291,.774,.662,1.148))
        g.wire(c,bs.inputs[0])
        g.wire(g.span(grain,.24,.72,shine-.088,shine+.094),bs.inputs['Roughness'])
        bump=g.make('Bump');bump.inputs['Strength'].default_value=.256;bump.inputs['Distance'].default_value=.00047
        g.wire(grain,bump.inputs['Height']);g.wire(bump.outputs[0],bs.inputs['Normal'])
        thin=g.N('BsdfTranslucent',c)
        g.wire(g.N('MixShader',through,bs.outputs[0],thin),nt.nodes.get('Material Output').inputs[0])
        g.tidy()
        return m
    leaves=[silk('Waxy leaf '+str(i+1),c,.305,.457) for i,c in enumerate(['294322','405626','637a2e','78903b','506624','5b762f','8e9c3f','43552c','6f7331','384823'])]
    stems=[silk('Green cane '+str(i+1),c,.147) for i,c in enumerate(['45542a','849547','65703b','6b5b36','875938'])]
    palette={
       'crimson':['ab1320','d91b29','e02931','a81025','cd1b39','f53f36'],
       'rose':['ef5266','c8364f','f37579','fb8a88','e25c72','da4158'],
       'poppy':['ec371c','f24630','d43120','bd1b18','f14926','f0562e'],
       'marigold':['ffa814','ed8712','fed625','e4680d','f7ae1d','fab51e'],
       'ivory':['f5eac6','f7f3dc','f1debc','f7f2da']}
    pigment={name:[silk(name+'  '+str(i),hexcode,.291,.514) for i,hexcode in enumerate(clr)] for name,clr in palette.items()}
    dust=mat('Pollen  /  saffron','fdb535',.58)
    seed=mat('Seedpod  /  wine black','391f29',.56)
    vein=mat('Central leaf vein','a2aa5d',.51)
    bruise=mat('Poppy  /  violet throat','48192a',.525)
    dew=mat('Morning dew   /   water','e7f1f5',.031)
    ds=dew.node_tree.nodes.get('Principled BSDF')
    ds.inputs['Transmission Weight'].default_value=.937
    ds.inputs['IOR'].default_value=1.333
    ds.inputs['Coat Weight'].default_value=.63
    ds.inputs['Coat Roughness'].default_value=.018
    def dot(p,r,m,h=None,n=8):
        # The original orb helper generates a smooth lathed surface.
        orb(*p,r,r if h is None else h,m,n)
    def surface(vs,stride,m,soft=True):
        add(vs,[(i,i+1,i+1+stride,i+stride) for i in range(len(vs)-stride) if i%stride<stride-1],m,soft)
    def tube(path,r0,r1,m,n=5):
        vs=[];fs=[]
        for j,p in enumerate(path):
            a=path[min(j+1,len(path)-1)]-path[max(j-1,0)]
            a.normalize()
            if j==0:u=a.orthogonal().normalized()
            w=a.cross(u).normalized();u=w.cross(a).normalized()
            r=r0+(r1-r0)*j/(len(path)-1)
            for l in range(n):
                vs.append(p+(cos(tau*l/n)*u+sin(tau*l/n)*w)*r)
                if j:
                    k=n*(j-1)+l;kk=n*(j-1)+(l+1)%n
                    fs.append((k,kk,kk+n,k+n))
        add(vs,fs,m,True)
    def leaf(p,a,length,width,lift,shade,hero=False,blade=False):
        head=V((cos(a),sin(a),0));side=V((-sin(a),cos(a),0))
        pitch=ran(.11,.49) if not blade else ran(-.159,.41)
        curve=ran(-.22,.22)
        roll=ran(-.64,.64)
        stem=[];vs=[];n=10 if hero else 5
        for j in range(n+1):
            t=j/n
            bend=t*lift+sin(pi*t)*pitch*length
            center=p+head*(length*t)+side*(t*t*curve*length)+Z*bend
            stem.append(center+Z*.00064)
            wd=width*(.012+sin(pi*t)**(.66 if not blade else .411))*(.91+.09*(-1)**j)
            for f in [-1,0,1]:
                vs.append(center+side*(wd*f)+Z*(wd*(.255*abs(f)+f*(roll+.19*sin(t*pi)))))
        surface(vs,3,shade)
        if hero:
            tube(stem[1:-1],.00079,.00023,vein,3)
            if chance()<.41:
                k=rng.randint(3,7);r=ran(.00152,.00325)
                dot(stem[k]+Z*(r*.54),r,dew,r*.72,8)
    def rosette_leaf(p,a,size,lift):
        head=V((cos(a),sin(a),0));side=V((-sin(a),cos(a),0))
        q=p+size*(.137*head+lift*Z)
        twig(p,q,.00234*size,pick(stems[:3]))
        base=pick(leaves)
        for j in range(2):
            for s in [-1,1]:
                k=.33+.44*j
                leaf(p.lerp(q,k),a+s*(1.27-.344*j),size*ran(.056,.1),size*ran(.023,.043),size*ran(-.042,.032),base,chance()<.117)
        leaf(q,a,.093*size,.041*size,ran(-.061,.056)*size,pick(leaves),chance()<.221)

    def flower(base,axis,r,kind,openf):
        axis=axis.normalized()
        tangent=axis.orthogonal().normalized();binormal=axis.cross(tangent)
        phase=ran(0,tau);pal=pigment[kind]
        rose=kind in ('crimson','rose')
        if rose:
            rings=[(8,.983,.62,.57),(7,.762,.66,.744),(6,.578,.74,.879),(5,.377,.84,.994),(4,.226,.888,1.045)]
        elif kind=='poppy':
            rings=[(4,1,.868,.53),(4,.804,.795,.636)]
        elif kind=='marigold':
            rings=[(16,.973,.254,.376),(13,.811,.302,.647),(11,.636,.406,.795),(9,.461,.462,.918),(7,.295,.651,1.017)]
        else:rings=[(3,1,.53,.231),(3,.873,.49,.311)]
        dot(base-axis*(r*.077),r*.208,pick(stems[:3]),r*.184,8)
        for layer,(n,reach,width,h) in enumerate(rings):
            s=phase+layer*2.399
            for j in range(n):
                a=s+j*tau/n+ran(-.057,.057)
                head=cos(a)*tangent+sin(a)*binormal
                side=axis.cross(head)
                sz=r*reach*ran(.88,1.12)
                hh=r*h*ran(.823,1.176);m=pick(pal)
                vs=[];rows=5 if kind!='marigold' else 4
                cols=7 if rose or kind=='poppy' else 5
                for row in range(rows+1):
                    t=row/rows
                    # Spiral a petal around its receptacle; the lip falls back with maturity.
                    wd=width*sz*(.046+sin(pi*(.693*t+.061))**.938)
                    radial=sz*(.058+.999*t**1.188)*openf
                    if rose:radial+=sz*.113*sin(pi*t)
                    height=hh*(sin(t*1.878)-.284*t**6*openf)+r*(.326*t*(1-openf))
                    for col in range(cols):
                        q=2*col/(cols-1)-1
                        roll=wd*(.239*q*q+(.179 if rose else .035)*q)
                        ripple=r*(.043*sin(q*7.4+j)+.021*sin(q*11.72+j*2))*t**2
                        depth=radial*(1-.219*q*q*t)+(width*.251*sz*q*(t-.28) if rose else 0)
                        if kind=='ivory':depth-=.32*sz*abs(q)**1.56*t**3
                        vs.append(base+head*depth+side*(q*wd)+axis*(height+roll+ripple))
                surface(vs,cols,m)
                if kind=='poppy':
                    small=[v+axis*.00052 for v in vs[:2*cols]]
                    surface(small,cols,bruise)
                if layer==0 and j==2 and chance()<.57:
                    drop=ran(.00155,.0033)
                    dot(vs[(rows-1)*cols+cols//2]+axis*(.61*drop),drop,dew,.79*drop,8)
        if kind=='ivory':
            vs=[]
            for hh,rr in [(.04,.129),(.36,.182),(.544,.27),(.55,.284)]:
                for j in range(19):
                    a=tau*j/18
                    vs.append(base+r*(axis*(hh+.029*cos(6*a))+(cos(a)*tangent+sin(a)*binormal)*rr))
            surface(vs,19,pick(pigment['marigold']))
        if not rose:
            h={'poppy':.405,'ivory':.411,'marigold':.717}[kind]
            dot(base+r*h*axis,r*.196,seed if kind=='poppy' else dust,r*.159,8)
            for j in range(8 if kind!='poppy' else 17):
                a=tau*j/17
                q=base+r*((h+ran(.075,.139))*axis+(cos(a)*tangent+sin(a)*binormal)*ran(.129,.245))
                dot(q,r*.034,dust,r*.052,5)
    def blossom_stem(x,y,h,a,kind,sz=1):
        base=V((x,y,-.019))
        tilt=ran(.085,.293)*sz
        lean=V((tilt*cos(a),tilt*sin(a),h));side=V((-sin(a),cos(a),0))
        bias=ran(-.086,.086)
        path=[base+lean*t+side*(bias*sin(pi*t)) for t in np.linspace(0,1,8)]
        is_rose=kind in ('rose','crimson')
        tube(path,.0078 if is_rose else .0052,.00347 if is_rose else .00192,pick(stems),6)
        for j in range(1,7):
            t=a+2.399*j
            if is_rose:
                rosette_leaf(path[j],t,ran(.659,1)*sz,ran(-.011,.094))
            else:
                leaf(path[j],t,ran(.071,.207)*sz,ran(.018,.041)*sz,ran(-.027,.085),pick(leaves),chance()<.256)
        n=2 if is_rose else 1
        for k in range(n):
            t=a+k*2.918+ran(-.372,.482)
            if k:
                pt=path[5]+.102*V((cos(t),sin(t),1))
                twig(path[5],pt,.005,stems[2])
            else:pt=path[-1]
            tilt=ran(.213,1.1) if kind!='ivory' else ran(.729,1.321)
            axis=V((sin(tilt)*cos(t),sin(tilt)*sin(t),cos(tilt)))
            r=ran(.044,.076)*sz
            if kind=='ivory':r*=.695
            if k and chance()<.417:
                dot(pt,.021,pick(pigment[kind]),.034)
                for i in range(4):leaf(pt-.024*Z,t+i*pi/2,.019,.008,.044,stems[0])
            else:flower(pt,axis,r,kind,ran(.641,1.06) if is_rose else ran(.789,1.031))

    def grass_tuft(x,y,n,h):
        for j in range(n):
            a=ran(0,tau)
            head=V((cos(a),sin(a),0));side=V((-sin(a),cos(a),0))
            p=V((x+ran(-.068,.068),y+ran(-.068,.068),-.031))
            length=ran(.08,.318);height=ran(.47,1.269)*h;w=ran(.003,.014)
            pts=[]
            for k in range(6):
                t=k*.2
                u=p+head*(length*t*t)+side*(.021*sin(pi*t))+Z*(height*(t+.68*t*(1-t)))
                pts.extend([u+side*(w*(1-t)),u-side*(w*(1-t))])
            surface(pts,2,pick(leaves[1:]))
    species=['crimson','rose','poppy','marigold','ivory']
    stems_by_kind={};tall=[]
    for k,kind in enumerate(species):
        stems_by_kind[kind]=[]
        for variant in range(2):
            start()
            size=ran(.808,1.064)
            n=5 if k<2 else 9
            for j in range(n):
                a=2.399*j+variant*.242
                w=.289*sqrt(j/n)
                h=ran(.501,.882)-w*.511
                if kind=='ivory':h*=.753
                blossom_stem(w*cos(a),w*sin(a),h,a,kind,size)
            for j in range(9):
                a=2.399*j
                grass_tuft(.246*cos(a),.246*sin(a),13,ran(.244,.432))
            # Dense small foliage below the blooms breaks up regular triangular silhouettes.
            for j in range(18):
                a=j*2.399;d=ran(.069,.29)
                p=V((d*cos(a),d*sin(a),ran(.131,.321)))
                twig((p.x*.787,p.y*.76,-.012),p,.004,pick(stems))
                for i in range(7):
                    leaf(p,2.399*i+a,ran(.062,.139),ran(.018,.043),ran(-.086,.086),pick(leaves))
            batch=finish('Garden bed   /   '+kind+'  '+str(variant))
            breeze(batch,.78,.035+variant*.012)
            stems_by_kind[kind].append(batch)
    # Staggered lower drifts conceal the soil. Larger roses are scattered in the lit upper layer.
    y0=-329.915;y1=-310.285
    def orchard_mix(y):
        if y< -326.2:return ['crimson','poppy','crimson','crimson','rose','poppy','ivory']
        if y< -324.:return ['marigold','marigold','poppy','crimson','marigold','rose']
        if y< -318.7:return ['marigold','marigold','ivory','poppy','marigold','rose']
        if y< -314.:return ['rose','crimson','rose','ivory','poppy','rose']
        return ['ivory','ivory','rose']
    for j in range(35):
        for k in range(5):
            y=y0+(y1-y0)*(j+.336+.317*(k%2))/35+ran(-.086,.086)
            x=-7.486-.558*k+ran(-.083,.087)
            kind=pick(orchard_mix(y))
            h=ran(.895,1.179)*(1-.218*(k==0))*(1-.19*sin(.936*y+.867*k))
            if k==0 and -325.1<y<-324.24:
                kind='crimson';h=.941
            if k<2 and y< -327.5:h*=1.11
            scale=ran(.885,1.133)
            o=copy(pick(stems_by_kind[kind]),x,y,-.054,ran(-pi,pi),(scale,scale,h))
    # A second layer of crisply rendered, open blooms nearest the camera.
    start()
    for j in range(18):
        y=-329.815+j*.317
        x=-7.446+ran(-.022,.103)
        kind=pick(['crimson','crimson','rose','poppy']) if y<-326.4 else pick(['marigold','marigold','ivory','poppy'])
        blossom_stem(x,y,ran(.662,.964),ran(-1.488,.136),kind,ran(1.104,1.326))
    for j in range(120):
        y=ran(-329.845,-323.86)
        x=ran(-7.861,-7.316)
        grass_tuft(x,y,8,ran(.316,.496))
    for j in range(4):
        blossom_stem(-7.39+.048*cos(j*pi/2),-324.597+.134*sin(j*pi/2),.819+.078*sin(j*2.27),-.742,'crimson',1.1)
    heroes=finish('Mali   /   blossoms beside the flower gatherer')
    breeze(heroes,.981,.033)
    for arr in stems_by_kind.values():
        for ob in arr:remove(ob)
    # A few softly cupped petals and scattered pointed leaves lying just above the path.
    start()
    for i in range(85):
        y=ran(-329.94,-317.461)
        x=-6.921+chance()**3*1.549
        z=.157+ran(.0009,.0032)
        if x<-6.69:z=.162
        t=ran(0,tau)
        q=V((x,y,z));head=V((cos(t),sin(t),0));side=V((-sin(t),cos(t),0))
        kind=pick(orchard_mix(y));rr=ran(.017,.038)
        if chance()<.284:
            leaf(q,t,rr*1.623,.419*rr,ran(.002,.016),pick(leaves))
        else:
            pts=[]
            for k in range(7):
                u=k/6
                for a in [-1,-.5,0,.5,1]:
                    wd=rr*.758*(.181+.819*sin(2.168*u))
                    pts.append(q+head*(u*rr*(1.303-.22*a*a))+side*(wd*a)+Z*(rr*(.092*sin(u*pi)+.184*a*a+.034*u)))
            surface(pts,5,pick(pigment[kind]))
    finish('Fallen petals   /   the red stone verge')

    # Two butterflies. Real, patterned, double-lobed wings pivot about the thorax.
    group('17    /    Pollinators above the flowers')
    dark=mat('Butterfly   /   charcoal','221d1a',.605)
    straw=silk('Wing   /   sulphur','f4d445',.328)
    white=silk('Wing   /   warm ivory','f5e8b8',.416)
    copper=silk('Wing   /   saffron','dc681a',.333)
    amber=silk('Wing   /   amber','fb9b21',.33)
    def empty(name):
        ob=bpy.data.objects.new(name,None);coll.objects.link(ob)
        ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.029
        return ob
    def rootpath(i,t):
        # Wide undulating transits with slower, drifting pauses above flowers.
        if i==0:
            x=-7.403+.317*sin(t*2.63)+1.255*exp(-((t-6.63)/.871)**2)
            y=-330.01+.668*t+.318*cos(2.931*t+.327)
            z=1.227+.241*sin(t*4.153)+.092*sin(11.4*t)+.165*exp(-((t-6.561)/.51)**2)
        else:
            x=-7.28+.423*sin(t*2.087+i)+.195*cos(3*t)
            y=-320.89-.447*t+.416*sin(t*1.844)
            z=1.097+.186*cos(4.06*t)+.056*cos(12.28*t)
        return V((x,y,z))
    for i in range(2):
        root=empty('Flight   /   plain tiger' if not i else 'Flight   /   common grass yellow')
        root.scale=(1.073,)*3 if not i else (.723,)*3
        start()
        tube([V((0,-.018,0)),V((0,-.004,.001)),V((0,.011,0))],.00116,.0022,dark,8)
        dot((0,.011,.001),.00324,dark,None,9)
        for s in [-1,1]:
            twig((s*.00083,.011,.001),(s*.007,.024,.005),.00051,dark)
            dot((s*.007,.024,.005),.00075,dark)
        body=finish('Pollinator   /   thorax and feelers');body.parent=root
        wings=[]
        for sign in [-1,1]:
            start()
            for k,outline in enumerate([[(.002,.004),(.012,.018),(.037,.031),(.046,.029),(.049,.022),(.046,.011),(.041,.004),(.03,-.004),(.007,-.005)],
                                        [(.003,.002),(.028,.002),(.038,-.008),(.038,-.018),(.029,-.027),(.016,-.029),(.009,-.024),(.004,-.014)]]):
                def xy(x,y,h=0):return (sign*x,y,h-.0016*k+.0019*sin(72*x))
                def color_ring(pts,h,m):
                    add([xy(x,y,h) for x,y in pts],[tuple(range(len(pts)))],m)
                color_ring(outline,0,dark)
                cx=sum(x for x,y in outline)/len(outline);cy=sum(y for x,y in outline)/len(outline)
                inner=[(cx+.818*(x-cx),cy+.782*(y-cy)) for x,y in outline]
                core=(.004,-.006*k)
                for l,p in enumerate(inner):
                    q=inner[(l+1)%len(inner)]
                    x,y=core
                    pts=[(x+.041*(p[0]-x),y+.041*(p[1]-y)),(.97*p[0]+.03*q[0],.97*p[1]+.03*q[1]),(.97*q[0]+.03*p[0],.97*q[1]+.03*p[1])]
                    for h in [-.00012,.00012]:
                        color_ring(pts,h,(copper if l%3 else amber) if i==0 else straw)
                for l in [2,3,4,5]:
                    p,q=outline[l],outline[(l+1)%len(outline)]
                    x=(p[0]+q[0])*.452+cx*.096;y=(p[1]+q[1])*.452+cy*.096
                    dot(xy(x,y,.00027),.00106,white,.00054,6)
            wing=finish('Pollinator   /   articulated wing')
            wing.parent=root;wings.append((wing,sign))
        previous=None
        for f in range(-2,532,2):
            t=(f-240)/24
            pt=rootpath(i,t);d=rootpath(i,t+.032)-rootpath(i,t-.032)
            a=atan2(-d.x,d.y)
            if previous is not None:a+=round((previous-a)/tau)*tau
            previous=a
            anim(root,'location',pt,f)
            anim(root,'rotation_euler',(.198*sin(t*8.73+i),.281*sin(t*6.11+1),a),f)
        for f in range(-2,531):
            t=(f-240)/24;v=.336+.924*cos(tau*(6.25+.71*i)*t+.322*cos(t*3.99))
            for wing,s in wings:anim(wing,'rotation_euler',(0,-v*s,-s*.12*cos(t*29.33)),f)

    # Bees hover and land. Wing geometry is translucent at insect wingbeat speeds.
    wax=mat('Honeybee   /   ochre pile','bb7221',.685)
    membrane=mat('Honeybee   /   wing gleam','c8d4cb',.313)
    bs=membrane.node_tree.nodes.get('Principled BSDF');bs.inputs['Alpha'].default_value=.382
    for i in range(5):
        start()
        for j in range(5):
            dot((0,-.006+j*.002,0),.002813+.00045*sin(j*pi/4),dark if j%2==0 else wax,.00324,6)
        dot((0,.004,.001),.003145,dark,None,7)
        for s in [-1,1]:
            add([(0,.002,.001),(.009*s,.005,.003),(.012*s,.003,.003),(.011*s,-.0019,.004),(.004*s,-.0004,.002)],[(0,1,2,3,4)],membrane)
        bee=finish('Bee   /   hover over the border')
        anchor=V((-7.217-.07*i,-328.981+i*1.399,.878+.061*(i%2)))
        for f in range(-2,531,3):
            t=(f-240)/24;u=3.751*t+i*1.54;q=(.5+.45*sin(t*2.923+i))**1.33
            pt=anchor+q*V((.276*sin(u)+.121*cos(u*2.14),.476*cos(.821*u+i),.272+.156*sin(1.433*u)))
            anim(bee,'location',pt,f)
            anim(bee,'rotation_euler',(.291*cos(u),.175*sin(u*2),u),f)
    print('Finished near-bank roses and pollinators',flush=True)
_garden_border()

