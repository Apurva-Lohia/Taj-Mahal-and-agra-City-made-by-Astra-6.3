group('09   |   Yamuna     •     wind, current and wake')
def waves():
    mm=mat('Yamuna   /   Iridescent silt and broken light','132d2f')
    wake=bpy.data.objects.new('Displacement source  •  ferry',None);coll.objects.link(wake)
    wake.empty_display_size=.44
    moveboat(wake)
    g=Graph(mm.node_tree)
    bs=mm.node_tree.nodes.get('Principled BSDF')
    bs.inputs['IOR'].default_value=1.333
    bs.inputs['Roughness'].default_value=.026
    bs.inputs[0].default_value=(.016,.034,.031,1)
    p=g.N('NewGeometry',out='Position')
    tm=g.make('Value');tm.label='Flow • seconds'
    for fr in [-100,1,241,341]:
        tm.outputs[0].default_value=(fr-1)/24;tm.outputs[0].keyframe_insert('default_value',frame=fr)
    sec=tm.outputs[0]
    def ripple(dir,flow,scale,speed):
        adv=g.V('ADD',p,g.V('MULTIPLY',flow,sec))
        stretch=g.V('MULTIPLY',adv,dir)
        return g.noise(stretch,scale,2.15,.55,g.M('MULTIPLY',sec,speed))
    rough=ripple((.65,1.34,1),(-.27,.19,0),3.2,.42)
    fine=ripple((.27,1.87,1),(-.195,-.14,0),6.9,.61)
    broad=ripple((.67,1.12,1),(-.67,.19,0),.86,.36)
    wind=g.span(g.noise(p,.113,3,.65),.28,.73,.15,1)
    M=g.M
    def addf(a,b):return M('ADD',a,b)
    def mul(a,b):return M('MULTIPLY',a,b)
    def sub(a,b):return M('SUBTRACT',a,b)
    def sq(a):return mul(a,a)
    def expdecay(v):return M('EXPONENT',mul(-1,v))
    def bump(h,d,normal=None):
        n=g.make('Bump')
        n.inputs['Strength'].default_value=1
        n.inputs['Distance'].default_value=d
        g.wire(h,n.inputs['Height']); g.wire(normal,n.inputs['Normal'])
        return n.outputs[0]
    h=mul(wind,addf(mul(.17,fine),addf(.0,rough)))
    norm=bump(broad,.023)
    norm=bump(h,.0098,norm)
    t=g.make('TexCoord');t.object=wake
    x=g.N('SeparateXYZ',t.outputs['Object'],out=0)
    y=M('ABSOLUTE',g.N('SeparateXYZ',t.outputs['Object'],out=1))
    behind=sub(4.4,x)
    trans=g.span(behind,-.6,2.2)
    line=sub(y,addf(.21,mul(.346,behind)))
    peak=mul(expdecay(mul(.149,sq(line))),expdecay(mul(.046,M('ABSOLUTE',behind))))
    dist=addf(mul(sub(rough,.5),.61),mul(sub(broad,.5),4.9))
    wav=mul(mul(peak,trans),M('SINE',addf(mul(9.65,line),dist)))
    trail=mul(mul(g.span(x,-4.6,-7.),expdecay(mul(.118,addf(sq(y),M('ABSOLUTE',x))))),M('SINE',addf(mul(6.2,x),mul(4,rough))))
    norm=bump(addf(wav,trail),.012,norm)
    # Rings expand from the dip of each scull and advect downstream.
    dt=M('FLOORED_MODULO',sub(sec,.3333),3.)
    splash=0
    for delay in [0,.32,.72,1.04]:
        elapsed=M('FLOORED_MODULO',sub(dt,delay),3.)
        px=-2.34+.968*cos((delay+.106)*tau/3)
        py=.838+2.103*sqrt(1-((px+2.34)/2.103)**2-.125)
        dx=addf(sub(x,px),mul(elapsed,1.58))
        rad=M('SQRT',addf(sq(dx),sq(sub(y,py))))
        diff=sub(rad,addf(.087,mul(elapsed,.84)))
        envelope=mul(expdecay(mul(sq(diff),9.6)),mul(g.span(elapsed,0,.086),g.span(elapsed,.09,2.65,1,0)))
        splash=addf(splash,mul(envelope,M('SINE',addf(mul(diff,31.),mul(dist,.49)))))
    norm=bump(splash,.014,norm)
    stirred=mul(mul(g.span(x,-3.55,-6.94),g.span(x,-20,-6)),expdecay(mul(.59,sq(y))))
    churn=mul(M('ABSOLUTE',wav),addf(.29,mul(.82,rough)))
    bub=mul(g.span(fine,.478,.79),addf(mul(.5,stirred),mul(.63,churn)))
    sparkle=addf(g.span(splash,.28,.93,0,.43),bub)
    g.wire(g.mix((.012,.028,.027,1),(.78,.84,.93,1),sparkle),bs.inputs[0])
    g.wire(addf(.021,mul(.27,sparkle)),bs.inputs['Roughness'])
    g.wire(g.V('MULTIPLY',(.73,.78,.89),sparkle),bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.376
    g.wire(norm,bs.inputs['Normal'])
    g.tidy()
    # Perspective-density grid, with travelling harmonic pairs. Deep-water dispersion omega^2=g*k.
    nx=633; ny=677
    u,v=np.meshgrid(np.linspace(-1,1,nx),np.linspace(0,1,ny))
    y=54+v*227
    x=(12+.27*(y-54) if tag=='flank' else 0)+u*(153-85*v)
    coord=np.column_stack((x.ravel(),y.ravel(),np.full(x.size,-8.86))).astype(np.float32)
    idx=np.arange(nx*ny,dtype=np.int32).reshape(ny,nx)
    a=idx[:-1,:-1].ravel()
    faces=np.column_stack((a,a+1,a+1+nx,a+nx))
    mesh=bpy.data.meshes.new('Reach • wind wave spectrum')
    mesh.vertices.add(x.size);mesh.vertices.foreach_set('co',coord.ravel())
    mesh.loops.add(4*len(faces));mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(len(faces));mesh.polygons.foreach_set('loop_start',np.arange(len(faces),dtype=np.int32)*4)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    mesh.update()
    ocean=bpy.data.objects.new('Yamuna  |  dispersive wind waves',mesh)
    coll.objects.link(ocean);mesh.materials.append(mm)
    ocean.shape_key_add(name='Still reach')
    gen=np.random.default_rng(1976)
    for j,(L,amplitude) in enumerate([(9.3,.028),(4.63,.019),(3.23,.016),(2.33,.012),(1.55,.0076)]):
        k=tau/L;omega=sqrt(9.81*k)
        cs=[np.zeros_like(x) for q in [0,1]]
        for i in range(6):
            ang=gen.normal(1.19,.56)
            phase=k*(x*cos(ang)+y*sin(ang))+gen.uniform(0,tau)
            cs[0]+=np.cos(phase)*amplitude/sqrt(6)
            cs[1]+=np.sin(phase)*amplitude/sqrt(6)
        for idx,phases in enumerate(cs):
            sk=ocean.shape_key_add(name='Wave %.2f m • %s'%(L,'phase' if idx==0 else 'quadrature'))
            sk.slider_min=-1
            co=coord.copy();co[:,2]+=phases.ravel()
            sk.data.foreach_set('co',co.ravel())
            for f in at(2):
                anim(sk,'value',cos(omega*(f-1)/24-idx*pi/2),f)
    return ocean
surface=waves()
