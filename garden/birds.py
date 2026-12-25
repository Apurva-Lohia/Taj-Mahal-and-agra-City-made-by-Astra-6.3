group('17   /   Blue rock pigeons • from the path')
def pair():
    slate=mat('Mantle   /   pigeon','5e6878',.52)
    silver=mat('Flight feathers','9096a2',.69)
    rim=mat('Flight feathers  /  ink tip','232735',.66)
    neck=mat('Neck   /   peacock','2c494b',.3,.31)
    eye=mat('Umber iris','cd7518',.27)
    foot=mat('Toes   /   carmine','a84642')
    white=mat('Bill   /   cere','ded8bf')
    for j,(x,y,launch) in enumerate([(-4.7,-328.57,6.4),(-3.93,-327.97,6.53)]):
        def ell(p,r,m):
            vs=[]
            for l in range(9):
                b=pi*(l/8-.5)
                for k in range(14):
                    a=tau*k/14
                    vs.append((p[0]+r[0]*cos(a)*cos(b),p[1]+r[1]*sin(a)*cos(b),p[2]+r[2]*sin(b)))
            add(vs,[(14*l+k,14*l+(k+1)%14,14*l+(k+1)%14+14,14*l+k+14) for l in range(8) for k in range(14)],m,True)
        start()
        ell((0,0,0),(.115,.065,.071),slate)
        ell((.071,0,.055),(.051,.046,.079),neck)
        ell((.093,0,.114),(.044,.037,.043),slate)
        twig((.119,0,.106),(.166,0,.092),.012,rim)
        ell((.131,0,.11),(.012,.009,.008),white)
        for s in [-1,1]:
            ell((.108,.034*s,.123),(.006,.003,.006),eye)
            ell((.109,.036*s,.123),(.003,.002,.003),rim)
        for i in range(-5,6):
            b=.014*i
            add([(-.058,b*.3,0),(-.196,b-.012,-.023),(-.209,b+.007,-.021),(-.063,b*.3+.009,.011)],[(0,1,2,3)],rim)
        ankles=len(verts)
        for s in [-1,1]:
            p=(-.006,s*.028,-.122)
            twig((-.022,s*.023,-.028),p,.007,foot)
            for i in range(3):twig(p,(.031,(i-1)*.017+s*.028,-.126),.003,foot)
        shoulder=len(verts)
        for s in [-1,1]:
            for k in range(19):
                t=k/18
                b=.042+.32*t
                q=.066-.14*t**3
                w=.187-.156*t**4
                vs=[]
                for i in range(6):
                    u=i/5
                    h=.046-.042*t*t+.016*sin(pi*u)
                    vs.extend([(q-w*u,s*(b+u*.026-.014),h-.005),(q-w*u,s*(b+u*.026+.012),h+.004)])
                add(vs,[(i,i+1,i+3,i+2) for i in range(0,10,2)],rim if k>12 or k in (6,9) else silver,True)
        bird=finish('Pareva   /   rising '+str(j+1))
        bird.shape_key_add(name='Spread')
        rest=bird.shape_key_add(name='Resting')
        lift=bird.shape_key_add(name='Wing beat');lift.slider_min=-1
        tuck=bird.shape_key_add(name='Legs trailing')
        for i,p in enumerate(bird.data.vertices):
            a,b,c=p.co;w=abs(b)
            if i>=shoulder:
                rest.data[i].co=(-w*.422+a*.62,math.copysign(.045+.026*sin(w*8.6),b),.07-w*.14+a*.165+.04*c)
                lift.data[i].co.z+=.89*(w-.028)
            elif i>=ankles:
                tuck.data[i].co.x-=.10
                tuck.data[i].co.z+=.081
        for f in range(-2,535):
            t=(f-240)/24
            q=t-launch;d=max(0,q)
            rising=ease(-.057,.11,q)
            beat=sin(41*q+1.12)*rising
            flight=d*(1-exp(-3.3*d))
            h=.279+1.55*flight+.095*rising+.038*beat
            turn=.74+.26*j+.25*sin(2*t)*exp(-d*6)
            if q<0:h+=.0035*sin(t*5+j)
            anim(bird,'location',(x+flight*(4.83+j*.65),y+flight*(4.1+1.5*j),h),f)
            anim(bird,'rotation_euler',(.13*sin(t*5)*rising,-.22*rising+.054*beat+.063*sin(4*t)*(1-rising),turn),f)
            anim(bird,'scale',(1,.797+.203*(1-beat**2),1),f)
            anim(rest,'value',1-rising,f);anim(lift,'value',beat,f);anim(tuck,'value',ease(0,.39,q),f)
pair()
