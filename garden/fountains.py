group('07    /    Nahr   •   the chain of lotus jets')
random.seed(1304)
def seconds(g):
    clock=g.make('Value');clock.label='Garden clock    /    seconds'
    for frame0 in [-60,0,240,300]:
        anim(clock.outputs[0],'default_value',(frame0-1)/24,frame0)
    return clock.outputs[0]
def pool_shader():
    m=mat('Canal   /   crest and trough','20565b')
    g=Graph(m.node_tree);M=g.M
    p=g.N('NewGeometry',out='Position')
    x=g.N('SeparateXYZ',p,out=0)
    y=g.N('SeparateXYZ',p,out=1)
    tm=seconds(g)
    def addf(x,y):return M('ADD',x,y)
    def mul(x,y):return M('MULTIPLY',x,y)
    def wave(scale,flow,width):
        q=g.V('ADD',p,g.V('MULTIPLY',flow,tm))
        return g.noise(g.V('MULTIPLY',q,(width,1.52,.47)),scale,3,.47,mul(tm,.25))
    breeze=wave(1.69,(.23,.18,.01),.84)
    ruffle=wave(5.5,(.29,-.065,0),.65)
    # Equidistant sources. Reflections break against the rings, with quiet water between jets.
    dy=M('SUBTRACT',M('FLOORED_MODULO',addf(y,331.4),8.2),4.1)
    rad=M('SQRT',addf(mul(x,x),mul(dy,dy)))
    jitter=addf(mul(.16,M('SUBTRACT',breeze,.5)),mul(.038,M('SUBTRACT',ruffle,.5)))
    dist=addf(rad,jitter)
    height=addf(mul(g.span(rad,.17,2.6,.019,.001),M('SINE',M('SUBTRACT',mul(25,dist),mul(16,tm)))),
          mul(g.span(rad,.21,1.76,.011,0),M('SINE',M('SUBTRACT',mul(43,dist),mul(17.2,tm)))))
    energy=g.span(rad,.13,1.09,1,.01)
    foam=mul(energy,g.span(ruffle,.43,.76,0,.52))
    def bump(h,d,n=None):
        b=g.make('Bump');b.inputs['Distance'].default_value=d
        g.wire(h,b.inputs['Height']);g.wire(n,b.inputs['Normal'])
        return b.outputs[0]
    tailwave=mul(g.span(rad,.72,3.2,.005,.0002),M('SINE',M('SUBTRACT',mul(33,addf(dist,mul(.21,breeze))),mul(12.7,tm))))
    norm=bump(addf(height,tailwave),.105,bump(ruffle,.0027,bump(breeze,.0063)))
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['IOR'].default_value=1.333
    g.wire(addf(.03,mul(energy,.18)),bs.inputs['Roughness'])
    wav=g.V('ADD',p,g.V('MULTIPLY',(.097,-.03,.02),tm))
    cell=g.make('TexVoronoi');cell.feature='DISTANCE_TO_EDGE'
    g.wire(g.V('ADD',wav,mul(.235,breeze)),cell.inputs['Vector'])
    cell.inputs['Scale'].default_value=3.2
    rays=g.span(cell.outputs[0],.005,.067,.62,0)
    edge=g.span(M('ABSOLUTE',x),2.19,3.21,0,1)
    poolcol=g.mix((.014,.078,.088,1),(.026,.146,.124,1),edge)
    c=g.V('MULTIPLY',poolcol,addf(.85,addf(rays,mul(.52,ruffle))))
    g.wire(g.mix(c,(.79,.89,.87,1),foam),bs.inputs[0])
    bs.inputs['Transmission Weight'].default_value=.36
    g.wire(g.V('MULTIPLY',(.41,.65,.71),foam),bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.45
    g.wire(norm,bs.inputs['Normal'])
    g.tidy();return m
pool=pool_shader()
start()
faceplate(0,-275,.042,6.44,110,pool)
faceplate(0,-124.5,.042,6.44,131,pool)
faceplate(0,-205,.857,24.4,24.4,pool)
for s in [-1,1]:faceplate(s*80,-205,.185,130,5.85,pool)
finish('Flowing water • intersecting capillary waves')
def spec(col,name,rough,tr,boost):
    m=mat('Spindrift   /   '+name,col,rough)
    n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['IOR'].default_value=1.335
    n.inputs['Transmission Weight'].default_value=tr
    n.inputs['Coat Weight'].default_value=.37
    n.inputs['Emission Color'].default_value=(.73,.89,1.,1)
    n.inputs['Emission Strength'].default_value=boost
    return m
clear=spec('9fcace','sunlit water',.096,.75,.035)
bubbly=spec('a1c4ca','aerated spray',.174,.18,.141)
glint=spec('edf5fa','droplets',.08,.33,.74)
aged=mat('Bronze   /   lotus calyx','86572e',.29,.69,noise=(12,.33,.2,.002))
start()
lathe(0,0,0,[(.256,-.21),(.251,.018),(.242,.045),(.21,.064),(.16,.082),(.16,.097),(.143,.113),(.099,.143),(.071,.184),(.061,.216),(.07,.265),(.113,.277),(.096,.295),(.043,.303)],aged,28)
for j in range(12):
    a=j*tau/12
    vs=[]
    for i in range(8):
        u=i/7
        for b in [-1,0,1]:
            l=a+.203*b*sin(pi*u)
            radial=.057+.068*u+.018*sin(pi*u)*(1-abs(b))
            vs.append((radial*cos(l),radial*sin(l),.196+.117*u))
    add(vs,[(i,i+1,i+4,i+3) for i in range(21) if i%3<2],gold,True)
base=finish('Lotus mouth • cast bronze')
def fountain(j):
    start()
    h=R(.63,.88);g=9.81
    vz=sqrt(2*g*h)
    # Coherent parabolic rivulets that break into a curtain of drops.
    lathe(0,0,.28,[(.033+R(-.006,.002)*(1-t)+t**6*.043,h*t) for t in [i/13 for i in range(14)]],clear,10)
    for k in range(23):
        a=2.4*k+j
        v=R(.12,.49);vel=R(.891,1.066)*vz
        tmax=(vel+sqrt(vel**2+2*g*.28))/g
        vs=[]
        for n in range(23):
            t=tmax*n/22
            d=v*t
            x=-.038*t**2+d*cos(a)+R(-.009,.009);y=sin(a)*d+R(-.007,.007)
            z=.285+vel*t-.5*g*t*t
            w=R(.004,.013) if n<13 else R(.001,.005)
            vs.extend([(x+w*cos(q*tau/5),y+w*sin(q*tau/5),z) for q in range(5)])
        add(vs,[(k*5+i,k*5+(i+1)%5,k*5+(i+1)%5+5,k*5+i+5) for k in range(22) for i in range(5) if k<12 or random.random()<.38],choice([clear,clear,bubbly]),True)
    for k in range(91):
        a=R(0,tau);d=R(.11,.45)
        x=d*cos(a);y=d*sin(a)
        t=R(0,1)
        rr=R(.005,.015)
        add([(x+rr*cos(a),y+rr*sin(a),.04+.062*t) for a in (0,2.1,4.2)]+[(x-.014,y,.125+.053*t)],[(0,1,3),(1,2,3),(0,2,3)],choice([clear,bubbly,glint]))
    o=finish('Cool spray   /   fountain '+str(j))
    o.shape_key_add(name='Head pressure')
    for phase in range(2):
        sk=o.shape_key_add(name=['Pulsation','Broken fringe'][phase]);sk.slider_min=-1
        for p in sk.data:
            x,y,z=p.co
            weight=max(0,min(1,(z-.19)/.36))
            p.co.x+=.019*weight*sin(z*15+y*63+phase*3)
            p.co.y+=.013*weight*cos(z*21+x*44+phase*4)
            p.co.z+=.064*weight*sin(x*13+phase+z*4+y*12)
        for f in at(2):
            anim(sk,'value',.48*sin(.66*f+j+phase)+.38*cos(phase*3+.27*f+2.1*j),f)
    return o
jets=[fountain(j) for j in range(4)]
for index,(x,y,z) in enumerate([(0,-327.3+j*8.2,0) for j in range(14)]+[(0,-187.3+j*8.2,0) for j in range(16)]+[(i,j,.804) for i,j in [(0,-205),(-10,-215),(-10,-195),(10,-215),(10,-195)]]):
    copy(base,x,y,z)
    ob=copy(jets[index%4],x,y,z,R(0,tau),(1,1,R(.82,1.19)))
for o in jets+[base]:remove(o)
# Droplets follow the ballistic path from each spout. A one-second loop keeps geometry compact.
for fno in range(4):
    start()
    drops=[]
    for j in range(378 if fno==0 else 175):
        a=R(-pi,pi);v=R(.135,.545);w=R(3.33,4.12)
        t=R(0,1)
        radius=R(.002,.009)
        vs=[(radius*cos(ang),radius*sin(ang),0) for ang in (0,1.57,3.14,4.71)]+[(0,0,-radius*2),(0,0,radius*2)]
        add(vs,[(i,(i+1)%4,5) for i in range(4)]+[((i+1)%4,i,4) for i in range(4)],choice([clear,glint,bubbly]),True)
        drops.append((a,v,w,t))
    drops=np.array(drops)
    sp=finish('Falling droplets   /   jet '+str(fno+1))
    sp.location=(0,-327.3+fno*8.2,0)
    sk0=sp.shape_key_add(name='Cast');keyset=sp.data.shape_keys
    keyset.use_relative=False
    for k in range(25):
        sk=sk0 if k==0 else sp.shape_key_add(name='Time %02d'%k)
        sk.interpolation='KEY_LINEAR'
        a,v,w,t0=drops.T
        t=(k/24+t0)%1
        z=.285+w*t-4.905*t*t
        loc=np.column_stack((np.cos(a)*v*t-.05*t*t,np.sin(a)*v*t,z))
        # Collapse particles after impact to avoid lines through the water on reset.
        size=np.repeat((z>.03)&(t>.045),6)
        co=np.repeat(loc,6,axis=0)+np.array(verts)*size[:,None]
        sk.data.foreach_set('co',co.astype('f').ravel())
    anim(keyset,'eval_time',0,1)
    anim(keyset,'eval_time',240,25)
    act=keyset.animation_data.action
    for fc in act.layers[0].strips[0].channelbags[0].fcurves:
        for point in fc.keyframe_points:point.interpolation='LINEAR'
        fc.modifiers.new('CYCLES')
    for j in range(2):
        copy(sp,0,-327.3+(fno+4*(j+1))*8.2,0,R(0,tau))
