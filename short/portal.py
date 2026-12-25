"""South pishtaq close study, in metres. Reconstructed ornamental patterns.
Informed by Biswarup Ganguly, Southern Portal 3793, and Taj mahal door,
Wikimedia Commons. All relief, paving and screens generated here.
"""
import bpy, math, random
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector

def add_portal():
    c=bpy.data.collections.new('Pishtaq   /   Marble and hardstone')
    bpy.context.scene.collection.children.link(c)
    rr=random.Random(381)
    mats=[]
    def material(name,col,r=.33,metal=0,stone=False):
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        mat.diffuse_color=(*col,1)
        n=mat.node_tree.nodes
        link=mat.node_tree.links.new
        p=n.get('Principled BSDF')
        p.inputs['Base Color'].default_value=(*col,1)
        p.inputs['Roughness'].default_value=r
        p.inputs['Metallic'].default_value=metal
        if stone:
            def node(t,x,y):
                a=n.new('ShaderNode'+t);a.location=x,y;return a
            tc=node('TexCoord',-1280,100)
            sc=node('VectorMath',-1080,100);sc.operation='MULTIPLY'
            sc.inputs[1].default_value=(1.1,.86,2.3)
            link(tc.outputs['Object'],sc.inputs[0])
            for i,(freq,dist,detail) in enumerate([(1.17,1.36,7),(125,.27,3)]):
                no=node('TexNoise',-850,160-320*i)
                link(sc.outputs[0],no.inputs['Vector'])
                no.inputs['Scale'].default_value=freq
                no.inputs['Detail'].default_value=detail
                no.inputs['Distortion'].default_value=dist
                no.inputs['Roughness'].default_value=.6
                ramp=node('ValToRGB',-560,180-320*i)
                link(no.outputs[0],ramp.inputs[0])
                el=ramp.color_ramp.elements
                if i==0:
                    el[0].position=.14;el[0].color=(*(v*.74 for v in col),1)
                    el[1].position=.74;el[1].color=(*(v*1.08 for v in col),1)
                    for pos,m in [(.348,.87),(.357,.64),(.38,.885),(.47,1.045),(.531,.923),(.583,1.01),(.604,.924),(.607,.772),(.614,.99),(.653,1.02),(.661,.895),(.665,1.02)]:
                        q=el.new(pos);q.color=(*(v*m for v in col),1)
                    link(ramp.outputs[0],p.inputs['Base Color'])
                else:
                    el[0].position=.18;el[0].color=(r-.09,)*3+(1,)
                    el[1].position=.79;el[1].color=(r+.13,)*3+(1,)
                    link(ramp.outputs[0],p.inputs['Roughness'])
                    b=node('Bump',-245,-390)
                    b.inputs['Distance'].default_value=.0024
                    b.inputs['Strength'].default_value=.324
                    link(no.outputs[0],b.inputs['Height']);link(b.outputs[0],p.inputs['Normal'])
        mats.append(mat);return len(mats)-1
    M=material('Makrana   /   ivory',(.73,.684,.594),.315,0,True)
    L=material('Makrana   /   carved petals',(.819,.776,.70),.32,0,True)
    S=material('Makrana   /   dove',(.622,.587,.526),.365,0,True)
    B=material('Makrana   /   honey',(.734,.663,.546),.345,0,True)
    G=material('Pavement   /   honed shell',(.625,.583,.511),.245,0,True)
    K=material('Sang-i musa   /   black',(.014,.014,.016),.285)
    J=material('Green jasper',(.022,.083,.059),.265)
    R=material('Carnelian',(.342,.044,.018),.246)
    A=material('Amber agate',(.617,.27,.047),.24)
    U=material('Lapis',(.029,.058,.137),.27)
    O=material('Gilded hardware',(.74,.386,.117),.297,.95)
    T=material('Dark sandalwood',(.098,.044,.022),.38)
    W=material('Lime mortar',(.28,.241,.211),.67)
    F=material('Shadowed interior',(.112,.088,.058),.62)
    V=[];Fs=[];I=[]
    def face(pts,m):
        k=len(V)
        V.extend(pts);Fs.append(tuple(range(k,len(V))));I.append(m)
    def done(name,bev=0):
        if not Fs:return
        me=bpy.data.meshes.new(name)
        me.from_pydata(V,[],Fs)
        for m in mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',I)
        me.update()
        ob=bpy.data.objects.new(name,me)
        c.objects.link(ob)
        if bev:
            b=ob.modifiers.new('Eased marble arris','BEVEL')
            b.width=bev;b.segments=2;b.harden_normals=True;b.limit_method='ANGLE'
        V.clear();Fs.clear();I.clear()
        return ob
    def box(x,y,z,w,d,h,m):
        # y denotes visible face, z is bottom
        i=len(V)
        V.extend([(x+a*w*.5,y+b*d,z+t*h) for t in (0,1) for a,b in ((-1,0),(1,0),(1,1),(-1,1))])
        Fs.extend(tuple(i+j for j in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        I.extend([m]*6)
    def rect(x,y,z,w,h,t,m,d=.025,base=True):
        for a in (-1,1):box(x+a*(w-t)/2,y,z,t,d,h,m)
        box(x,y,z+h-t,w-t*2,d,t,m)
        if base:box(x,y,z,w-t*2,d,t,m)
    def path(radius,b,t):
        h=radius*1.095
        p=[(-radius,b)]
        for a in (-1,1):
            for i in range(48):
                u=(i if a==-1 else 48-i)/48
                if i==0 and a==1:continue
                p.append((a*radius*(1-1.36*u*u+.36*u**3),t-h*(1-u)*(1-.745*u+.22*u*u)))
            if a<0:p.append((0,t))
        p.extend([(radius,t-h),(radius,b)])
        return p
    def band(p,q,y,v,m):
        for i in range(len(p)-1):
            face([(p[i][0],y,p[i][1]),(p[i+1][0],y,p[i+1][1]),(q[i+1][0],v,q[i+1][1]),(q[i][0],v,q[i][1])],m)
    def opening(rad,b,t,y,depth,side,roof,inner=False):
        p=path(rad,b,t);q=[(x,roof) for x,z in p[1:-1]]
        band(p[1:-1],q,y,y,M)
        band(p,p,y+depth,y,S)
        for a in (-1,1):
            box(a*(side+rad)/2,y,b,side-rad,depth,roof-b,M)
        k=.83 if inner else 1
        prof=[(0,0,M),(0,.055,L),(.035,.085,L),(.062,.09,L),(.072,.079,S),(.102,.079,K),(.106,.083,M),(.16,.083,L),(.182,.036,M),(.191,.016,S),(.223,.016,K),(.258,.016,M),(.269,.016,K),(.425,.016,M),(.438,.016,K),(.48,.016,L),(.511,.016,K),(.535,0,M)]
        for (o,h,_),(u,j,m) in zip(prof,prof[1:]):
            band(path(rad+o*k,b,t+o*k),path(rad+u*k,b,t+u*k),y-h*k,y-j*k,m)
    opening(7.2,0,25.15,0,5,10.488,30)
    opening(2.80,.14,9.46,5,1.1,7.2,11.34,True)
    opening(2.65,11.34,18.76,5,1.1,7.2,25.18,True)
    box(0,5,0,14.4,1.1,.14,M)
    done('01   |   South portal and recessed arches')
    def inscription(r,out,height,b,y):
        for a in (-1,1):box(a*(r+out)/2,y,b,out-r,.061,height-b,M)
        box(0,y,height,out*2,.061,out-r,M)
        for u,sz,m,q in [(0,.041,K,.001),(.046,.031,L,.002),(.078,.013,K,.001),(.11,.077,M,.027),(.19,.034,S,.016),(.228,.042,L,.038)]:
            for v in (-1,1):
                half=(out+u+sz) if v==1 else (r-u)
                z=height+out-r+u+sz if v==1 else height-u
                rect(0,y-q,b,2*half,z-b,sz,m,.105,False)
    inscription(7.91,8.79,26.1,.58,-.055)
    inscription(3.4,3.96,10,.48,4.945)
    for a in (-1,1):
        for x,y,w,h in [(8.3,-.11,1.57,.58),(3.69,4.897,1.13,.48)]:
            box(a*x,y,0,w,.22,h,M)
            for z,t in [(.04,.047),(.139,.026),(h-.105,.039),(h-.054,.01)]:
                box(a*x,y-.006,z,w+.004,.01,t,K)
    done('02   |   Inscription beds and black marble rules',.003)
    def line(x,z,u,v,y,w,m):
        dx=u-x;dz=v-z;j=w*.5/max(.000001,sqrt(dx*dx+dz*dz))
        f=-dz*j;g=dx*j
        face([(x-f,y,z-g),(u-f,y,v-g),(u+f,y,v+g),(x+f,y,z+g)],m)
    def leaf(x,z,y,ang,l,w,m,h=0):
        dx=cos(ang);dz=sin(ang)
        p=[];q=[]
        for i in range(7):
            s=i/6
            k=sin(pi*s)**.77
            b=x+l*dx*s;c=z+l*dz*s
            p.append((b+w*dz*k,y,c-w*dx*k));q.append((b-w*dz*k,y,c+w*dx*k))
        if not h:face(p+q[-2:0:-1],m)
        else:
            mid=[((p[i][0]+q[i][0])/2,y-h*sin(pi*i/6),(p[i][2]+q[i][2])/2) for i in range(7)]
            for i in range(6):
                for f,g in [(p,mid),(mid,q)]:face([f[i],f[i+1],g[i+1],g[i]],m)
    def florets(x,z,y,r,m,n=8,h=0):
        for j in range(n):
            a=tau*j/n
            leaf(x,z,y,a,r,.91*pi*r/n,m,h)
        face([(x+r*.208*cos(tau*j/16),y-h-.0004,z+r*.208*sin(tau*j/16)) for j in range(16)],A if m!=L else M)
    def ivy(x,z,y,ang,length,w):
        k=round(length/(w*1.685))
        dx=cos(ang);dz=sin(ang)
        for j in range(k):
            s=length*(j+.5)/k
            u=x+s*dx;v=z+s*dz
            a=(-1)**j
            for i in range(-7,7):
                d=(i/14)*length/k
                e=(i+1)/14*length/k
                f=a*w*.29*cos(pi*i/14)
                g=a*w*.29*cos(pi*(i+1)/14)
                line(u+dx*d-dz*f,v+dz*d+dx*f,u+dx*e-dz*g,v+dz*e+dx*g,y,w*.057,J)
            for b in (-1,1):
                leaf(u+dx*w*b*.24,v+dz*w*b*.24,y-.00035,ang+(0 if b==1 else pi)-b*a*.66,w*.54,w*.101,J)
            florets(u,v,y-.00075,w*.338,R if j%4 else U)
            florets(u,v,y-.00133,w*.185,A if j%4 else J,8)
            for b in (-1,1):
                leaf(u+dx*w*b*.192,v+dz*w*b*.192,y-.00163,ang+(0 if b==1 else pi)+b*a*.53,w*.373,w*.056,J)
    for a in (-1,1):
        ivy(a*3.087,.51,4.984,pi/2,5.8,.096)
        ivy(a*7.55,.59,-.0175,pi/2,16.4,.126)
        for r,t,y,d in [(2.8,9.46,4.998,.62),(2.65,18.76,4.998,.6),(7.2,25.15,-.002,1.31)]:
            x=(r-.73*d)*a;z=t-.8*d
            for k in range(20):
                b=tau*k/20
                leaf(x,z,y,b,d,.088*d,K)
                leaf(x,z,y-.0006,b,d*.927,.068*d,L)
                leaf(x,z,y-.0012,b,d*.864,.045*d,J)
                florets(x+d*.797*cos(b),z+d*.797*sin(b),y-.002,d*.088,R,6)
            florets(x,z,y-.003,d*.615,K,12)
            florets(x,z,y-.004,d*.53,L,12)
            florets(x,z,y-.005,d*.42,R,12)
            florets(x,z,y-.006,d*.26,A)
    done('03   |   Parchin kari • jasper vines and carnelian flowers')
    # Geometric pierced screens, eight-point flowers with square and diagonal laths.
    # Place behind the archivolt so the stepped perimeter stays concealed.
    def lattice(rad,b,t,door=False,y=5.44,coarse=False):
        pathhalf=[(x,z) for x,z in path(rad,b,t)[1:-1] if x>=0]
        def top(x):
            x=abs(x)
            for (x1,z1),(x2,z2) in zip(pathhalf,pathhalf[1:]):
                if x1<=x<=x2:return z1+(z2-z1)*(x-x1)/(x2-x1)
            return t-rad*1.095
        def rod(x,z,u,v,w,m):
            dx=u-x;dz=v-z;j=w*.5/max(.000001,sqrt(dx*dx+dz*dz))
            f=-dz*j;g=dx*j
            p=[(x-f,y,z-g),(u-f,y,v-g),(u+f,y,v+g),(x+f,y,z+g)]
            q=[(xx,y+.081,zz) for xx,yy,zz in p]
            face(p,m);face(q[::-1],S)
            for a in [0,2]:
                face([p[a],q[a],q[a+1],p[a+1]],S)
        cell=rad/(9 if coarse else 14)
        for i in range(-round(rad/cell),round(rad/cell)):
            x=i*cell
            z=b
            while z<=top(min(abs(x),abs(x+cell)))+.015:
                if not(door and -1.26<x<1.257 and z<4.14):
                    w=cell*.126
                    m=rr.choice([M,M,M,L,S])
                    for a in (-1,1):
                        rod(x,z+(.5-.5*a)*cell,x+cell,z+(.5+.5*a)*cell,w,m)
                    if not coarse:
                        for j in range(4):
                            p=pi/2*j+pi*.25
                            rod(x+cell*.5,z+.5*cell+.4*cell*sin(p)/.7071,x+cell*.5+.4*cell*cos(p)/.7071,z+.5*cell,w*.85,M)
                    else:
                        rod(x,z,x+cell,z,w,M)
                z+=cell
        for i in range(-4,5):
            x=i*rad/4;z0=4.187 if door and abs(x)<1.29 else b
            box(x,y-.043,z0,.084,.17,top(x)-z0+.065,L)
        for i in range(0,9):
            z=b+(t-b)*i/9
            w=max(x for x,zz in pathhalf if zz>=z)+.084
            if door and z<4.145:
                for s in (-1,1):box(s*(w+1.256)/2,y-.048,z,w-1.256,.165,.076,L)
            else:box(0,y-.048,z,2*w,.165,.076,L)
        band(path(rad,b,t),path(rad-.112,b,t-.13),y-.087,y-.087,L)
        band(path(rad-.112,b,t-.13),path(rad-.112,b,t-.13),y-.087,y+.133,S)
    lattice(2.8,.14,9.46,True)
    lattice(2.65,11.34,18.76)
    done('04   |   Pierced octagonal jalis')
    # Open threshold and vestibule seen beyond, doors turned inward.
    box(0,4.55,0,5.86,2.06,.142,M)
    box(0,4.82,.135,5.77,.66,.042,L)
    box(0,5.116,.17,5.69,.417,.041,S)
    box(0,5.198,4.1,5.61,.383,.23,L)
    box(0,5.193,4.183,5.61,.012,.034,K)
    rect(0,5.146,.195,2.98,4.23,.212,M,.49,False)
    rect(0,5.126,.193,2.849,4.161,.035,K,.085,False)
    rect(0,5.106,.187,2.691,4.004,.066,L,.095,False)
    box(0,5.043,4.39,3.24,.691,.093,S)
    box(0,4.985,4.482,3.37,.655,.063,L)
    for s in (-1,1):
        box(s*1.305,5.421,.216,.135,1.393,3.88,T)
        for j in range(5):
            for k in range(2):
                box(s*1.225,5.475+k*.632,.269+j*.747,.042,.574,.68,T)
            box(s*1.214,5.432,.348+j*.744,.057,1.35,.048,O)
        for j in range(5):box(s*1.204,5.48+j*.293,.211,.022,.026,3.85,O)
        box(s*5.66,6.03,0,1.6,12,13,F)
        for j in range(5):
            box(s*3.38,7.7+1.76*j,0,1,.76,7.75,S)
            box(s*3.32,7.6+1.76*j,0,1.29,.9,.293,M)
            box(s*3.32,7.6+1.76*j,2.65,1.19,.9,.147,L)
    box(0,6.1,0,12,12,.185,S)
    box(0,6.1,10.2,12,13,1.1,F)
    box(0,16.85,0,14,.15,24,F)
    box(0,6.24,11.3,12,.1,11,F)
    done('05   |   Threshold and open doors',.009)
    # Twisted rope with true helical ridges set in a pale channel.
    def rope(x,y,z,h,r,t):
        n=max(36,round(h/t*16));k=27
        for i in range(n+1):
            u=len(V)
            for j in range(k):
                a=tau*j/k
                d=r*(.827+.174*cos(3*a-tau*i*h/(n*t))+.021*cos(6*a-tau*2*i*h/(n*t)))
                V.append((x+d*cos(a),y+d*sin(a),z+i*h/n))
            if i:
                for j in range(k):
                    l=(j+1)%k
                    Fs.append((u+j-k,u+l-k,u+l,u+j))
                    I.append(L)
    for a in (-1,1):
        for x in (7.77,8.93):
            rope(a*x,-.084,.58,5.9,.036,.084)
            rope(a*x,-.084,6.48,19.775,.036,.214)
        for x in (3.265,4.09):rope(a*x,4.913,.48,9.62,.031,.139)
    obj=done('06   |   Twisted marble cords')
    obj.data.polygons.foreach_set('use_smooth',[True]*len(obj.data.polygons))
    for a in (-1,1):
        for x in (7.457,9.023):
            box(a*x,-.023,.58,.016,.025,16.23,K)
        # Individual horizontal bed joints of the inscription blocks.
        h=.58
        while h<26:
            for x,w,y in ((8.35,.882,-.05545),(7.481,.556,-.0164),(9.409,.668,-.0005)):
                box(a*x,y,h,w,.004,.00268,W)
            h+=rr.uniform(.7,1.09)
    done('06   |   Coursing')
    # Carved floral panels along the low walls with internal leaf folds.
    def shrub(x,y,b,h):
        for k in (-1,0,1):
            u=x
            z=b
            for i in range(1,16):
                f=i/15
                v=x+k*h*.277*f**1.36+.028*h*sin(2*pi*f)
                q=b+h*f*(.883-.207*abs(k))
                line(u,z,v,q,y,h*.017,L)
                if i in (2,5,8,11):
                    a=1 if i in (2,8) else -1
                    leaf(u,z,y-.004,pi*.5-a*.86-k*.43,h*.216,h*.048,L,h*.036)
                    leaf(u,z,y-.006,pi*.5-a*1.17-k*.43,h*.143,h*.022,L,h*.021)
                u,z=v,q
            florets(u,z,y-.013,h*(.129 if k==0 else .111),L,9,h*.042)
        for a in (-1,1):
            for j in range(4):
                leaf(x,b,y-.004,pi/2+a*(.61+j*.267),h*(.361-.028*j),h*.047,L,h*.032)
    def panel(x,y,b,w,h,number):
        for ofs,d,t,m in [(0,.062,.136,M),(.033,.076,.013,K),(.11,.076,.019,K),(.14,.082,.046,L),(.186,.049,.021,S),(.208,.034,.014,L)]:
            rect(x,y-d,b+ofs,w-2*ofs,h-2*ofs,t,m,d+.005)
        for a in (-1,1):
            ivy(x+a*(w/2-.071),b+.09,y-.078,pi/2,h-.18,.085)
            ivy(x-w/2+.121,b+h*.5+a*(h/2-.071),y-.078,0,w-.242,.081)
        for i in range(number):
            shrub(x+(w-.426)*((i+.5)/number-.5),y-.006,b+.296,h-.612)
    for a in (-1,1):
        panel(a*5.683,5,.241,2.721,1.987,3)
        for z,w in [(.021,.13),(.169,.047),(2.254,.045),(2.352,.107)]:
            box(a*5.68,4.891,z,2.96,.113,w,M)
        # Return walls, the southern iwan
        k=len(V)
        for i in range(2):panel(1.25+2.5*i,0,.241,2.358,1.987,2)
        for z,w in [(.021,.13),(.169,.047),(2.254,.045),(2.352,.107)]:
            box(2.5,-.109,z,5,.113,w,M)
        for i in range(k,len(V)):
            x,y,z=V[i]
            V[i]=(a*(7.2+y),x,z)
        panel(a*9.552,-.019,.217,.887,2.032,1)
        for z in (2.3,3.347,4.339,5.453,6.326,7.383,8.507,9.56,10.448,11.489,12.478,13.59,14.57,15.611,16.703):
            box(a*5.691,4.999,z,2.86,.0016,.006,W)
            box(a*7.2-.001,0,z,.004,4.99,.006,W)
        for z,h in [(2.63,7.6),(10.8,8.632)]:
            for ofs,t,y,m in [(0,.077,4.962,S),(.089,.046,4.935,L),(.193,.022,4.991,K),(.244,.011,4.991,K)]:
                rect(a*5.675,y,z+ofs,2.524-2*ofs,h-2*ofs,t,m,.083)
            for b in range(3):
                florets(a*5.675,z+h*(b+1)/4,4.994,.407,L,12,.061)
                florets(a*5.675,z+h*(b+1)/4,4.931,.122,K,10)
        # Vine inlay immediately adjacent to the outer lettering.
        for x in (9.131,9.334):
            box(a*x,-.005,2.34,.019,.009,25.02,K)
        ivy(a*9.231,2.36,-.005,pi/2,24.9,.179)
    done('07   |   Bas-relief panels • iris, tulip and poppy')

    def shaft(x,y,z,r,h):
        sections=[(0,1.29),(.09,1.38),(.14,1.14),(.211,1.14),(.25,1.21),(.307,1.12),(.41,1),(.56,1.1),(.61,1),
                  (h-.78,1),(h-.74,1.13),(h-.65,1.04),(h-.53,1.36),(h-.419,1.28),(h-.35,1.19),(h-.267,1.33),(h,1.33)]
        for k,(v,w) in enumerate(sections):
            p=[(x+w*r*cos(tau*i/10),y+w*r*sin(tau*i/10),z+v) for i in range(10)]
            if k:
                for i in range(10):
                    m=L if i%2 else M
                    if k in (3,10,13):m=K
                    face([last[i-1],last[i],p[i],p[i-1]],m)
                    if k==9:
                        u,vv,base=last[i-1];s,t,_=last[i]
                        for j in range(2,int(h/.33)-4):
                            zz=z+j*.33
                            def sub(a,l):
                                return (x+((u+(s-u)*a)-x)*1.012,y+((vv+(t-vv)*a)-y)*1.012,zz+l)
                            face([sub(0,0),sub(1,.083*(-1)**i),sub(1,.068+.083*(-1)**i),sub(0,.068)],K)
            last=p
    for a in (-1,1):
        shaft(a*10.313,0,0,.284,30.15)
        shaft(a*10.313,0,30,.211,3.62)
        box(a*10.394,.109,0,.18,2,26,M)
    # Two-storey subsidiary arches wrap the canted corner bays.
    done('08   |   Fluted turrets with chevron inlay')
    def component(x,y,a,wide):
        cs=cos(a);sn=sin(a)
        half=wide/2
        k=len(V)
        b=len(Fs)
        for bottom in (.322,12.93):
            r=min(3.57,half-.77)
            apex=bottom+10.921
            opening(r,bottom,apex,0,2.48,half,bottom+12.608,True)
            for side in (-1,1):
                for dist,t,m in ((.48,.036,K),(.567,.024,K),(.652,.09,L)):
                    box(side*(r+dist),-.044,bottom,t,.073,11.452,m)
                for z in (2.364,11.708,12.469):
                    box(side*(r+half)/2,-.094,bottom+z,half-r,.1,.14,L)
                for z in (bottom+1.38,bottom+4.46,bottom+7.48):
                    florets(side*(r-.572),z,2.434,.277,L,10,.036)
                x0=side*(r-.417)
                z0=apex-.603
                for j in range(14):
                    u=tau*j/14
                    leaf(x0,z0,-.009,u,.562,.082,J)
                    leaf(x0,z0,-.011,u,.496,.063,L)
                florets(x0,z0,-.014,.265,R)
            for off,th,m in ((.526,.036,K),(.603,.024,K),(.671,.085,L)):
                box(0,-.042,apex+off,2*(r+.6),.08,th,m)
            radius=r*.513
            t=bottom+7.44
            p=path(radius,bottom,t)
            band(p[1:-1],[(xx,bottom+12.608) for xx,zz in p[1:-1]],2.475,2.475,M)
            band(p,p,2.776,2.475,S)
            for v in (-1,1):
                box(v*(r+radius)/2,2.475,bottom,r-radius,.31,12.608,L)
            band(p,path(radius+.08,bottom,t+.089),2.432,2.432,K)
            band(path(radius+.08,bottom,t+.089),path(radius+.171,bottom,t+.174),2.421,2.421,L)
            band(path(radius+.171,bottom,t+.174),path(radius+.211,bottom,t+.217),2.423,2.423,K)
            rect(0,2.416,bottom,2*radius+.767,8.131,.052,K,.106)
            lattice(radius,bottom,t,y=2.681,coarse=True)
            box(0,3.05,bottom,wide,.213,12.606,F)
            box(0,-.058,bottom-.32,wide,3.233,.32,S)
        for v in (-1,1):
            shaft(v*(half-.103),0,.005,.21,26.051)
        for z,d,h,m in [(25.5,-.088,.21,S),(25.695,-.143,.32,L),(26.014,-.166,.1,K),(26.113,-.27,.137,L),(26.246,-.07,.59,M)]:
            box(0,d,z,wide,.996,h,m)
        for j in range(round(wide/.45)):
            x1=-half+.226+j*.45
            box(x1,-.1,26.72,.293,.313,.319,L)
            florets(x1,26.538,-.076,.205,K)
            florets(x1,26.538,-.077,.158,M)
        for i in range(k,len(V)):
            u,v,zz=V[i]
            V[i]=(x+cs*u-sn*v,y+sn*u+cs*v,zz)
    for a in (-1,1):
        component(14.775*a,1.295,0,8.782)
        done('09   |   Lesser pishtaq')
        component(23.847*a,6.02,a*pi/4,13.376)
        done('10   |   Chamfered facade')
    for z,h,d,m,width in [(27.362,.119,-.075,S,20.286),(27.472,.173,-.166,L,20.346),
                           (27.641,.041,-.13,K,20.242),(27.69,.122,-.209,L,20.344),(29.288,.165,-.105,S,20.325),
                           (29.434,.152,-.176,M,20.5),(29.59,.05,-.153,K,20.423),(29.639,.175,-.24,L,20.535),(29.81,.182,-.16,M,20.46)]:
        box(0,d,z,width,.29,h,m)
    for i in range(-22,23):
        x=.441*i
        rect(x,-.041,27.948,.403,1.148,.023,S,.048)
        box(x,-.06,29.976,.33,.673,.278,L)
        florets(x,28.521,-.025,.162,L,10,.031)
    done('11   |   Upper parapet')
    # Paving with alternating honed stone courses and shallow black keylines.
    box(0,-42,-.161,86,50,.151,W)
    for i in range(-42,6):
        for j in range(-22,23):
            x=(j+.5*(i%2))*1.539
            y=i*1.021+.003
            m=rr.choice([G,G,G,S,G,G,G,G,S,G,G,G,G,G,G,G,G,G])
            box(x,y,-.115,1.534,1.016,.115+rr.uniform(-.0013,.0013),m)
    done('12   |   Makrana pavement',.003)
    for i in range(-34,35):
        if abs(i)>6:
            for y,w in ((-3.07,.036),(-3.169,.015),(-3.31,.067),(-3.471,.015),(-3.531,.036)):
                box(i,y,.0015,1,w,.0007,K)
    done('13   |   Pavement inlay')

    # Paired curving tendrils and small hardstone blossoms follow the
    # extrados. The ornament narrows towards the point of the arch.
    for a in (-1,1):
        for radius,b,t,y,off,col in [(7.2,0,25.15,-.004,.65,True),(2.8,.14,9.46,4.996,.475,False),(2.65,11.34,18.76,4.996,.475,False)]:
            half=[(x,z) for x,z in path(radius+off,b,t+off)[1:-1] if x>=0]
            def archz(u):
                for (x1,z1),(x2,z2) in zip(half,half[1:]):
                    if x1<=u<=x2:return z1+(z2-z1)*(u-x1)/(x2-x1)
                return t
            ztop=t+(.62 if col else .26)
            # Border line along curved sill with pairs of lanceolate leaves
            for i in range(1,len(half)-1):
                x,z=half[i];u,v=half[i+1]
                line(a*x,z,a*u,v,y,.032 if col else .018,J)
            for j in range(6 if col else 4):
                k=radius/(6 if col else 4)
                x=k*(j+.728)
                if j==5 and col or j==3 and not col:continue
                z0=archz(x)
                hi=min(ztop-z0,k*1.92)
                if hi<.265:continue
                old=(x,z0)
                for i in range(1,21):
                    d=i/20
                    u=x+.216*k*sin(d*tau)
                    z=z0+d*hi*.847
                    line(a*old[0],old[1],a*u,z,y,.028*k,J)
                    if i%3==0:
                        for ss in (-1,1):
                            angle=pi/2+a*ss*(.842+.47*sin(d*tau))
                            leaf(a*u,z,y-.0006,angle,k*.252,k*.063,J)
                            leaf(a*u,z,y-.0011,angle,k*.172,k*.029,A)
                    old=(u,z)
                florets(a*u,z,y-.0016,k*.151,R,7)
                florets(a*u,z,y-.0021,k*.079,A,7)
                if j>1 and col:
                    side=1 if j%2 else -1
                    for i in range(28):
                        d=i/27
                        xx=x+side*k*(.442+.382*d*cos(d*tau*1.16))
                        zz=ztop-k*(.519+.391*d*sin(d*tau*1.16))
                        if i:
                            line(a*old[0],old[1],a*xx,zz,y,.029,J)
                            if i%3==0:leaf(a*xx,zz,y-.0005,pi/2+tau*d,.222,.056,J)
                        else:florets(a*xx,zz,y-.0011,.161,R,7)
                        old=(xx,zz)
            # Running vine at the ornamental tangent of the arch
            if col:
                for i in range(14,46):
                    x,z=half[i]
                    angle=math.atan2(half[i+1][1]-z,a*(half[i+1][0]-x))
                    if i%3==0:florets(a*x,z,y-.00081,.136,R,7)
                    else:leaf(a*x,z,y-.00061,angle+a*.73,.186,.045,J)
    done('14   |   Spandrel arabesques')
    for s in (-1,1):
        for z in (.31,.57,1.18,1.84,2.51,3.13,3.68,3.89):
            box(s*1.321,5.045,z,.105,.112,.119,O)
        box(s*1.334,5.073,.285,.019,.118,3.756,O)
        box(s*1.243,5.243,.285,.072,.116,3.756,T)
        for z in (1.24,2.61,3.92):
            box(s*1.24,5.207,z,.121,.137,.097,O)
    box(0,5.046,4.102,2.723,.093,.034,O)
    # Brighter glimpse through the internal passage from the opposite side.
    box(0,16.73,.18,2.57,.11,5.4,S)
    for i in range(-4,5):
        box(i*.279,16.637,.181,.052,.097,5.399,M)
    for i in range(16):box(0,16.635,.205+i*.336,2.58,.099,.041,M)
    done('15   |   Bronze door furniture',.005)
    def ring(x,y,z,r,t,h,m,n=32):
        lo=[(x+r*cos(tau*j/n),y+r*sin(tau*j/n),z) for j in range(n)]
        hi=[(x+t*cos(tau*j/n),y+t*sin(tau*j/n),z+h) for j in range(n)]
        for i in range(n):
            face([lo[i-1],lo[i],hi[i],hi[i-1]],m)
        face(hi,m)
    for s in (-1,1):
        x=15.882*s;y=10.661
        for z,r,t,h,m in [(25.38,4.072,4.072,1.772,M),(27.152,4.21,4.21,.218,S),
                       (27.37,4.378,4.378,.153,M),(27.523,4.185,4.185,.817,L),
                       (28.34,4.281,4.281,.219,S),(28.559,4.381,4.381,.151,L),
                       (31.828,4.256,4.256,.445,M),(32.273,4.275,4.833,.313,L),
                       (32.586,4.833,4.833,.113,M),(32.699,4.743,3.53,.525,L)]:
            ring(x,y,z,r,t,h,m,8)
        for i in range(8):
            u=x+3.825*cos(tau*i/8)
            v=y+3.825*sin(tau*i/8)
            shaft(u,v,28.71,.281,3.285)
        for i in range(14):
            a=i*pi/28;b=(i+1)*pi/28
            ring(x,y,33.224+3.72*sin(a),3.537*cos(a),3.537*cos(b),3.72*(sin(b)-sin(a)),M)
        shaft(s*19.066,1.409,25.566,.32,4.181)
        ring(s*19.066,1.409,29.747,.383,.062,.861,L,10)
        ring(s*19.066,1.409,30.608,.065,.027,.556,O,10)
    done('16   |   Roof kiosks and finials')
    return c
