    # Lower chamber, a chamfered octagon with lateral recesses.
    center=-353.6
    def star_screen(x,y,z,C,R,U,mat):
        # Openwork each side with perforated eight-pointed ties and stone links.
        for i in range(C):
            xx=x+(i-(C-1)/2)*U
            for j in range(R):
                zz=z+(j+.5)*U
                p=[(xx+(.487 if k%2==0 else .303)*U*cos(k*pi/8),zz+(.487 if k%2==0 else .303)*U*sin(k*pi/8)) for k in range(17)]
                q=[(xx+(u-xx)*.746,zz+(v-zz)*.746) for u,v in p]
                strip(p,q,y,y,mat)
                strip(q,p,y+.044,y+.044,mat)
                strip(p,p,y+.044,y,mat)
                strip(q,q,y,y+.044,mat)
                for s in [1,-1]:
                    box(xx+.435*U*s,y+.022,zz-.051*U,.163*U,.045,.102*U,mat)
                    box(xx,y+.022,zz+s*.43*U-.077*U,.105*U,.045,.158*U,mat)
    for s in [-1,1]:
        for j in [0,1]:
            cy=(-346.7 if j==0 else -360.5)
            frame(s*5.99,cy,(-s*pi/4 if j==0 else -s*3*pi/4))
            L=3.6*sqrt(2)
            # Double-storey minor iwans on the chamfered corners.
            arch_wall(1.325,1.592,3.22,L+.027,13.249,1.052,S[2])
            e=arch(1.325,1.592,3.22,n=52)
            cap=bevel_path(e[1:-1],.163)
            strip(cap,[(xx,5.232) for xx,zz in cap],-.033,-.033,iv)
            for k in [-1,1]:
                x=k*1.963
                for i in range(18):
                    slab(x,-.014,2.212+i*.531,1.192,.528,.059,pick(),.003)
                dado(x,1.157,-.016)
                roundel(k*1.211,4.884,-.037,.188)
                border(k*2.013,-.033,2.269,.838,2.95,.033,iv)
                border(k*2.013,-.034,2.354,.66,2.793,.017,pearl)
                for h in range(4):
                    blossom(k*2.013,2.798+.586*h,-.036,.147,pi/8,8,(iv,rose,iv))
                slab(k*2.461,-.123,-.006,.152,5.428,.231,S[3])
                tube([(k*2.46,.135),(k*2.46,5.416)],-.127,.073,rose)
                for z in [.071,.213,.672,1.935,2.113,5.133,5.309]:
                    box(k*2.461,-.113,z,.21,.242,.057,red)
                box(k*1.003,.798,-.027,.727,.664,5.713,S[2])
                border(k*.999,.442,.317,.577,3.514,.026,pearl)
            for w,r,mat in [(.043,.027,rose),(.098,.021,iv),(.157,.033,red)]:
                tube(bevel_path(e,w),-.031,r,mat)
            border(0,-.035,-.033,3.109,5.309,.041,pearl)
            box(0,.846,-.023,2.672,.543,.692,red)
            box(0,.859,3.66,2.695,.546,1.888,S[0])
            box(0,.545,.617,2.66,.263,.073,rose)
            border(0,.51,.685,1.445,3.006,.035,iv)
            star_screen(0,.853,.655,7,15,.202,red)
            for i in range(4):
                box(0,.802,.62+i*1.009,1.574,.142,.067,rose)
            # Second-storey blind arch of the smaller facet.
            for z,h,d,m in [(5.308,.077,.18,rose),(5.385,.04,.21,pearl),(5.425,.17,.245,red),(5.595,.07,.09,iv)]:
                slab(0,-d,z,L+.038,h,d+.081,m)
            e=arch(1.381,1.852,8.467,5.721,28)
            tile(e[::-1],-.017,red)
            border(0,-.033,5.718,3.439,5.183,.063,iv)
            ribbon(e,-.027,.072,pearl)
            tube(bevel_path(e,.101),-.045,.066,rose)
            keyband(-1.534,10.603,-.039,3.067,.145,15,pearl,iv,False)
        frame(s*7.79,center,-s*pi/2)
        arch_wall(3.458,3.77,4.09,10.264,13.292,1.9,S[4])
        e=arch(3.458,3.77,4.09)
        ribbon(e,-.009,.098,iv)
        tube(bevel_path(e,.109),-.027,.062,rose)
        tube(bevel_path(e,.229),-.031,.049,pearl)
        border(0,-.008,-.004,7.797,8.822,.07,iv)
        for k in [-1,1]:
            dado(k*4.346,1.449)
            roundel(k*2.988,7.464,-.029,.416)
            box(k*3.714,2.133,-.007,.936,.66,8.301,S[2])
            # Side gallery partitions throw narrow bands of morning light across the hall.
        for k in [-2,-1,1,2]:
            box(k*1.545,1.689,-.014,.215,.628,7.845,red)
            box(k*1.545,1.685,.817,.275,.716,.152,pearl)
            box(k*1.545,1.685,5.767,.34,.716,.315,rose)
        box(0,1.73,-.03,6.993,.622,.991,S[3])
        box(0,1.73,.925,6.993,.788,.084,rose)
        box(0,1.729,5.761,6.993,.62,2.845,red)
        for zz in [1.132,1.987,4.871]:box(0,1.68,zz,6.512,.088,.075,red)
        star_screen(0,1.653,1.083,23,3,.283,red)
    frame(0,center-8.70,pi)
    arch_wall(R,3.15,Z,width,13.3,2.04,S[0])
    tube(bevel_path(p,.102),-.032,.057,rose)
    ribbon(bevel_path(p,.223),-.033,.085,iv)
    border(0,-.021,0,6.916,7.043,.072,iv)
    for s in [-1,1]:
        dado(s*3.473,1.286)
        roundel(s*2.566,6.084,-.029,.467)
    finish('04   |   Baghdadi octagon • double-height bays and pierced screens')
    # Red plaster vault with rings of 8-pointed stars joined by raised ribs.
    frame(0,center)
    def vpt(t,a):
        return (10*cos(a)*cos(t*pi/2),10.12*sin(a)*cos(t*pi/2),12.873+5.884*sin(t*pi/2))
    def rib(p,q,t,wd,ma):
        g.mesh([(x,y,z-t) for x,y,z in p+q],[(i,i+1,i+len(p)+1,i+len(p)) for i in range(len(p)-1)],ma,True)
    for j in range(16):
        a=j/16;b=(j+1)/16
        lo=[vpt(a,tau*i/144) for i in range(145)]
        hi=[vpt(b,tau*i/144) for i in range(145)]
        rib(lo,hi,0,0,red)
        if not j%3:
            rib([vpt(a-.002,tau*i/144) for i in range(145)],[vpt(a+.002,tau*i/144) for i in range(145)],.027,0,chalk)
    for j in range(24):
        for k in [-1,1]:
            def thread(w):
                return [vpt(i/48,tau*j/24+k*(i/48)*.742+w) for i in range(49)]
            rib(thread(-.005),thread(.005),.038,0,chalk)
        for u in [0,1,2,3]:
            alpha=j*tau/24;tt=.174+u*.172
            z=vpt(tt,alpha)
            def star(f):
                return [vpt(tt+.081*(1 if i%2==0 else .51)*f*cos(i*pi/8),alpha+.104*(1 if i%2==0 else .51)*f*sin(i*pi/8)) for i in range(17)]
            rib(star(1),star(.822),.077,0,iv)
    box(0,0,16.64,20.746,21.833,3.461,red)
    finish('05   |   Qalib kari • interlaced plaster star-vault')
    return c
