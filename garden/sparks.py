group('16   /   Fallen rose petals and silver spray')
random.seed(82991)
def wake():
    # Individual petal-shaped cups, glancing in the sun on the undulating free surface.
    ms=[mat('Rose   /   '+c,c,.49) for c in ('cc2424','bc273b','df7253','edab2f','e6cf99','f2b69e')]
    for i in range(37):
        start()
        w=R(.015,.029);k=R(.9,1.55)
        a0=R(0,tau)
        pts=[(0,0,0)]
        for j in range(10):
            a=tau*j/10
            pts.append((w*cos(a)*(.84+.32*sin(a)),w*k*sin(a),.005+.0032*cos(a*3+a0)))
        add(pts,[(0,j+1,(j+1)%10+1) for j in range(10)],choice(ms),True)
        obj=finish('Petal on the water')
        x0=R(-2.8,2.86);y0=R(-329.41,-315.03)
        for f in range(-4,540,6):
            t=(f-240)/24
            y=y0+.053*t+.048*sin(1.68*t+a0)
            x=x0-.018*t+.039*cos(t*1.38+a0)
            r=hypot(x,(y+331.4)%8.2-4.1)
            wave=25*r-t*16
            anim(obj,'location',(x,y,.045+.002*sin(wave)),f)
            anim(obj,'rotation_euler',(.082*sin(wave),.13*cos(2*t+a0),a0+.29*t+.19*sin(t)),f)
    # Short ballistic arcs rebound from the ring of impacts.
    start()
    droplets=[]
    for j in range(275):
        a=R(0,tau);x0=R(.13,.47)
        v=R(.27,.68);T=R(.17,.4)
        w=R(.0015,.005)
        clump(0,0,0,w,w*R(1,1.84),choice([glint,clear,bubbly]),4,2,.11)
        droplets.append((a,x0,v,T,R(0,1)))
    obj=finish('Splash crowns   /   secondary droplets')
    obj.location=(0,-327.30,0)
    basis=obj.shape_key_add(name='Impact')
    ks=obj.data.shape_keys;ks.use_relative=False
    a,d,v,T,phase=np.asarray(droplets).T
    rep=len(verts)//len(droplets)
    for j in range(13):
        key=basis if j==0 else obj.shape_key_add(name='Flight %02d'%j)
        t=(phase+j/12)%.999999999*T
        xy=d+v*t;z=.04+4.905*t*(T-t)
        delta=np.stack((xy*np.cos(a),xy*np.sin(a),z),1)
        key.data.foreach_set('co',(np.repeat(delta,rep,axis=0)+np.array(verts)).astype('f').ravel())
    anim(ks,'eval_time',0,1);anim(ks,'eval_time',120,13)
    for fc in ks.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        fc.modifiers.new('CYCLES')
    obj.cycles.use_deform_motion=False
wake()
# Damp porous stone at the waterline.
m=mat('Lime wash   /   capillary band','9b7964',.22,noise=(22,.45,.17,.002))
start()
for side in (-1,1):
    for j in range(100):
        box(side*3.198,-329.55+j*1.1,-.12,.021,1.099,.215+R(-.008,.006),m)
finish('Wet lip   /   canal')
