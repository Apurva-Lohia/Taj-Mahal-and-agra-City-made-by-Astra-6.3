# A level, damped travelling head. The lens and look direction ease independently.
def ease(a,b,x):
    v=max(0,min(1,(x-a)/(b-a)))
    return v**3*(10-15*v+6*v*v)
def ride(t,knots):
    for (a,b,m),(c,d,n) in zip(knots,knots[1:]):
        if t<=c:
            u=(t-a)/(c-a)
            return b+(d-b)*u*u*(3-2*u)+(c-a)*u*(1-u)*(m*(1-u)-n*u)
    return knots[-1][1]
def camera_pose(f):
    t=(f-240)/24
    if t<=0:
        u=(f-1)/239
        x=-.35+.38*ease(0,.87,u)
        y=-355.74+16.59*u-.858*ease(.73,1.15,u)
        y-=.444*ease(.7,1,u)
        tilt=2.82+5.1*ease(20,67,f)-6.43*ease(68,236,f)
        yaw=degrees(atan2(-x,-y))+.212*(1-ease(20,73,f))
        lens=23.1*(57.02/23.1)**(1-ease(17,72,f))+15.78*ease(72,239,f)
        ev=-.48+.54*ease(20,70,f)-.602*ease(76,216,f)
        depth=55
    else:
        y0=camera_pose(240)[0][1]
        y=ride(t,[(0,y0,1.32),(2.37,-337.23,.98),(4.83,-334.99,1.05),(7.6,-330.85,1.54),(10,-327.71,1.25),(12,-325.18,1.25)])
        x=ride(t,[(0,.03,0),(2.37,-1.31,-.86),(4.83,-3.66,-.92),(7.27,-4.96,0),(9.82,-4.18,.16),(12,-4.06,0)])
        pan=ease(6.18,9.34,t)-ease(9.31,12.26,t)
        gaze=ease(3.2,6.64,t)-ease(6.64,9.21,t)
        yaw=-.005-8.25*ease(.05,2.75,t)+8.25*ease(3,5,t)-10.5*gaze+61*pan+10.3*ease(9.29,12.22,t)
        tilt=1.49-8.2*(ease(.2,2.5,t)-ease(2.94,5.69,t))-7.4*gaze-12.65*pan+1.07*ease(9.8,12,t)
        lens=38.88-13.5*ease(0,3.2,t)+6.4*ease(6.7,9.52,t)-1.6*ease(9.54,12,t)
        ev=-.542+.158*gaze+.075*pan
        depth=55-49*ease(2.5,6.4,t)-1.5*ease(6.5,9.2,t)+30*ease(9.65,12,t)
    z=2.888-1.10915*max(0,min(1,(t-2.03)/2.91))
    if 1.8<t<5.22:
        # Smooth the two changes of grade while retaining the seven risers.
        def ramp(q):
            return (q+.25)**2/.999999 if abs(q)<.25 else max(0,q)
        z=2.888-1.10915*(ramp(t-2.03)-ramp(t-4.94))/2.91
        z+=.003*cos(tau*(t-2.37)/.41)*sin(pi*(t-1.8)/3.42)**2
    return (x,y,z),(pi/2+radians(tilt),0,-radians(yaw)),lens,ev,depth
cam.data.dof.use_dof=True
cam.data.dof.aperture_fstop=8.5
for f in range(0,532):
    xyz,angles,lens,ev,focus=camera_pose(f)
    anim(cam,'location',xyz,f);anim(cam,'rotation_euler',angles,f)
    anim(cam.data,'lens',lens,f)
    anim(cam.data.dof,'focus_distance',focus,f)
    anim(scene.view_settings,'exposure',ev,f)
    if f in [20,65,240,310,400,468,527]:print('Pose',f,xyz,angles,lens,flush=True)
scene.frame_set(1)
