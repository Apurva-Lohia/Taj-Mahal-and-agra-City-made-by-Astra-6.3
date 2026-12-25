"""Interior of the upper burial chamber, metric reconstruction.
References: Uttar Pradesh Tourism, The Taj Interiors, Tomb Chamber;
Decoding Taj Mahal (IJSRP 2017), fig. on p. 12; plate dimensions
58 ft inside diameter, 80 ft from floor to apex. The decorative work
is an interpretation. No invented scripture is used as ornament.
"""
import bpy, math, random
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector

def add_hall():
    c=bpy.data.collections.new('Mumtaz Mahal   /   Hall of eight arches')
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
    G=material('Pavement   /   honed shell',(.704,.661,.572),.223,0,True)
    K=material('Sang-i musa   /   black',(.018,.019,.021),.215)
    J=material('Green jasper',(.022,.083,.059),.265)
    R=material('Carnelian',(.342,.044,.018),.246)
    A=material('Amber agate',(.617,.27,.047),.24)
    U=material('Lapis',(.029,.058,.137),.27)
    O=material('Gilded hardware',(.74,.386,.117),.297,.95)
    T=material('Dark sandalwood',(.098,.044,.022),.38)
    W=material('Lime mortar',(.33,.294,.239),.67)
    F=material('Shadowed interior',(.112,.088,.058),.62)
    H=material('Vault • carved grey thread',(.371,.348,.304),.336,0,True)
    N=material('Dado • moss agate',(.107,.158,.092),.268)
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

    # Room axes. Local +Y always points out through a niche.
    ap=8.84
    sx=math.tan(pi/8)*ap
    back=11.24
    def repeat(label,turns=range(8),bevel=0):
        first=done(label,bevel)
        for j,i in enumerate(turns):
            ob=first if not j else first.copy()
            if j:c.objects.link(ob)
            ob.rotation_euler[2]=i*pi/4
            ob.name=label+'  •  '+('N','NW','W','SW','S','SE','E','NE')[i]
        return first
    # A pattern of stars and pointed crosses clipped at an octagonal frame.
    # Keep all exposed inlays flush to within a millimetre.
    def clip(points,r):
        for i in range(8):
            a=i*pi/4
            dx=cos(a);dy=sin(a)
            out=[]
            if not points:break
            p=points[-1]
            d=r-p[0]*dx-p[1]*dy
            for q in points:
                e=r-q[0]*dx-q[1]*dy
                if (e>0)!=(d>0):
                    t=d/(d-e)
                    out.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
                if e>=0:out.append(q)
                p=q;d=e
            points=out
        return points
    def flat(pts,z,m,edge=0):
        if edge:pts=clip(pts,edge)
        if len(pts)>=3:face([(x,y,z) for x,y in pts],m)
    def outline(p,q,z,m,edge=0):
        for j in range(len(p)):
            flat([p[j-1],p[j],q[j],q[j-1]],z,m,edge)
    def octagon(r):
        return [(cos(pi/8+i*pi/4)*r/cos(pi/8),sin(pi/8+i*pi/4)*r/cos(pi/8)) for i in range(8)]
    # Extend niche pavers to meet the outer passage. Do not use one enormous
    # disc, which would leak through the facade beyond the southern opening.
    flat(octagon(ap+.004),-.002,W)
    step=1.236
    for i in range(-7,8):
        for j in range(-7,8):
            x=i*step;y=j*step
            pts=[(x+a*(step-.0024)/2,y+b*(step-.0024)/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            flat(pts,0,rr.choice([G,G,G,G,G,G,M,G,G,G,G]),ap+.002)
            if x*x+y*y>9.34**2:continue
            def star(r):
                return [(x+r*cos(pi*n/8)*(.765367 if n%2 else 1),y+r*sin(pi*n/8)*(.765367 if n%2 else 1)) for n in range(16)]
            outline(star(step*.5),star(step*.466),.00062,K,7.953)
            outline(star(step*.455),star(step*.449),.00057,K,7.953)
    for r,w,z,m in [(7.946,.034,.00071,K),(8.005,.013,.00065,K),(8.047,.046,.00065,K),(8.516,.012,.00065,K),(8.566,.044,.00067,K),(8.657,.013,.00065,K),(8.718,.054,.00067,K)]:
        outline(octagon(r),octagon(r+w),z,m)
    done('01   |   Sang-i musa • eight-pointed stars and crosses')
    def cartouche(x,y,length,width):
        def ring(d):
            # Cusped axial cartouche with a central bulb.
            p=[]
            for j in range(64):
                a=tau*j/64
                u=cos(a)
                v=sin(a)*(.821+.135*cos(8*a)+.05*cos(16*a))
                p.append((x+u*(length*.5-d),y+v*(width*.5-d)))
            return p
        outline(ring(0),ring(.032),.00072,K)
        outline(ring(.054),ring(.063),.00069,K)
    for i in range(-4,5):
        cartouche(i*.776,8.305,.919 if i%2 else .553,.393)
    for i in range(6):
        z=ap+i*.3998
        for k in range(-2,3):
            x=k*1.065
            flat([(x-.531,z),(x+.531,z),(x+.531,z+.398),(x-.531,z+.398)],0,G)
    flat([(-2.657,ap),(2.657,ap),(2.657,11.24),(-2.657,11.24)],-.002,W)
    for x in (-2.31,2.31):
        for dx,w in [(-.087,.011),(-.041,.035),(.018,.035),(.077,.011)]:
            box(x+dx,ap+.028,0,w,2.355,.00072,K)
    repeat('02   |   Cusped black cartouches and niche paving')
    # The exterior portal meets this floor at y=-13.30.
    for i in range(4):
        for j in range(-2,3):box(j*.916,-13.30+i*.515,-.1,.913,.512,.1,G)
    box(0,-13.3,-.151,4.58,2.07,.141,W)
    for x in (-1.82,1.82):
        box(x,-13.295,0,.037,2.055,.0007,K)
        box(x*.943,-13.295,0,.015,2.055,.0007,K)
    done('03   |   Approach from the south',.0015)
    # The two storeys of nashiman, separated by a carved projecting gallery.
    for b,t,h in [(0,7.42,8.119),(8.85,15.021,15.708)]:
        opening(2.632,b,t,ap,back-ap,sx+.005,h,True)
        for dx,d,th,m in [(0,.047,.066,S),(.071,.073,.034,L),(.136,.01,.024,K),(.278,.01,.026,K),(.326,.032,.055,L)]:
            rect(0,ap-d,b,7.144-dx*2,h-b-dx,th,m,d+.01,False)
        for side in (-1,1):
            ivy(side*3.366, b+.24,ap-.015,pi/2,h-b-.54,.135)
            ivy(side*2.92,b+.24,ap-.014,pi/2,t-b-3.209,.105)
            # Radiating hardstone rosettes and hand-laid foliage.
            x=side*2.22;z=t-.384
            for q in range(18):
                a=q*tau/18
                leaf(x,z,ap-.007,a,.636,.079,J)
                leaf(x,z,ap-.008,a,.552,.055,L)
                leaf(x,z,ap-.009,a,.483,.032,R)
            for rad,m,j in [(.404,K,1),(.353,A,2),(.321,J,3),(.281,L,4),(.248,R,5),(.154,L,6),(.124,U,7)]:
                florets(x,z,ap-.011-j*.001,rad,m,12 if j<6 else 8)
            for q in range(9):
                x=side*(.381+q*.268)
                z=t+.25-.0315*q*q
                if q>1:
                    for u in (-1,1):
                        leaf(x,z,ap-.002,pi*.5+side*u*.59,.194,.036,J)
                    florets(x,z,ap-.004,.071,R,7)
        # Distinct seams between blocks of the vault, with a double rim.
        for i in range(1,9):
            y=ap+(back-ap)*i/9
            p=path(2.63,b,t-.003)
            band(p,p,y+.004,y,W)
        for k in range(1,7):
            for off,th,m in ((0,.018,J),(.046,.009,K)):
                y=ap+.282+off+(k-1)*.343
                p=path(2.626,b+2.016,t-.008)
                band(p,p,y+th,y,m)
    for z,d,h,m in [(8.118,-.03,.096,S),(8.214,-.092,.044,K),(8.258,-.137,.068,L),(8.326,-.169,.129,M),
                     (8.455,-.22,.056,S),(8.511,-.269,.14,L),(8.651,-.214,.128,M),(8.779,-.245,.073,L)]:
        box(0,ap+d,z,2*(ap+d)*math.tan(pi/8)+.038,back-ap-d,h,m)
    for i in range(-11,12):
        x=i*.299
        box(x,ap-.194,8.271,.131,.165,.203,L)
        box(x,ap-.121,8.211,.078,.124,.061,S)
        florets(x,8.379,ap-.198,.047,R,6)
    repeat('04   |   Eight double arches and the gallery cornice')
    def shaft(x,y,z,r,h,m=M,n=16):
        sections=[(0,1.51),(.033,1.51),(.078,1.26),(.128,1.31),(.175,1.12),(.183,1.12),(.211,1.31),(.244,1.31),(.304,1),
                  (h-.358,1),(h-.277,1.26),(h-.223,1.14),(h-.19,1.4),(h-.074,1.48),(h,1.48)]
        for k,(v,w) in enumerate(sections):
            p=[(x+w*r*cos(tau*i/n),y+w*r*sin(tau*i/n),z+v) for i in range(n)]
            if k:
                for i in range(n):
                    mat=K if k in (3,12) else (m if i%2 or k!=9 else L)
                    face([last[i-1],last[i],p[i],p[i-1]],mat)
            last=p
        face(p,L)
    for z,h in [(0,8.164),(8.852,6.99)]:
        shaft(sx-.046,ap-.112,z,.119,h)
        for s in (-1,1):
            shaft(2.642*s,ap+.137,z,.076,h-3.033)
    repeat('05   |   Folded marble shafts and lotus necks')
    # Dado panels, each a carved triad of ewers, flowering mounds and tulips.
    def ewer(x,z,y,h,w,fig):
        # Volumes of the vessel emerge by millimetres from the carved field.
        z+=.02*h
        profile=[(0,.107),(.011,.107),(.028,.088),(.048,.061),(.063,.068),(.083,.082),(.123,.115),
                 (.165,.136),(.21,.14),(.24,.129),(.271,.096),(.294,.065),(.32,.054),(.35,.074),
                 (.366,.079),(.379,.066)]
        for j,(v,r) in enumerate(profile):
            p=[]
            for i in range(25):
                a=pi*i/24
                d=r*w*(1+.021*cos(12*a))
                p.append((x-d*cos(a),y-.046*sin(a)*r/.14,z+h*v))
            if j:
                for k in range(24):
                    face([last[k],last[k+1],p[k+1],p[k]],L if j not in (2,5,11) else M)
            last=p
        for a in (-1,1):
            u=x+a*w*.089;v=z+h*.169
            for i in range(16):
                b=i*pi*1.54/16
                xx=x+a*w*(.111+.068*cos(b-pi/2))
                zz=z+h*(.242+.064*sin(b-pi/2))
                line(u,v,xx,zz,y-.019,.018,L)
                u=xx;v=zz
            leaf(x+a*w*.091,z,y,.361 if a==1 else pi-.361,.19*w,.025*w,L,.018)
        for i in range(-2,3):
            target=h*(.492-abs(i)*.079)
            u=x;v=z+h*.372
            for j in range(1,12):
                f=j/11
                xx=x+w*(.136*i*f+.018*sin(f*tau))
                zz=z+h*.372+target*f
                line(u,v,xx,zz,y-.012,h*.0094,L)
                if j in (2,4,7,9):
                    a=(-1)**(j//2)
                    leaf(u,v,y-.014,pi/2-a*.807-.173*i,h*.127,w*.022,L,h*.019)
                u=xx;v=zz
            if not i or (abs(i)==1 and fig==1):
                for a in (-2,-1,0,1,2):
                    leaf(u,v,y-.023,pi/2+a*.383,h*(.103-.011*abs(a)),w*.026,L,h*.021)
                leaf(u,v,y-.039,pi/2,h*.071,w*.031,L,.016)
            else:
                florets(u,v,y-.017,w*.072,L,7,.026)
        for s in (-1,1):
            for i in range(3):leaf(x+s*.027,z+.366*h,y-.011,pi/2+s*(.787+i*.243),w*.276,w*.031,L,.032)
    def vase_panel(x,y,z,width,n=3,h=1.84):
        box(x,y-.015,z,width,.07,h,M)
        for f,t,m,d in [(0,.051,L,.069),(.051,.013,K,.057),(.064,.119,L,.055),(.184,.014,K,.058),(.199,.029,M,.071),(.227,.017,L,.053)]:
            rect(x,y-d,z+f,width-f*2,h-f*2,t,m,d)
        for a in (-1,1):
            ivy(x+a*(width*.5-.122),z+.082,y-.061,pi/2,h-.164,.102)
            ivy(x-width*.5+.185,z+h*.5+a*(h*.5-.124),y-.061,0,width-.37,.093)
        for i in range(n):
            w=(width-.493)/n
            ewer(x+w*(i-(n-1)*.5),z+.27,y-.018,h-.571,w,1 if i==n//2 else 0)
    for s in (-1,1):
        # Rotate the local panel around its jamb, into the deep reveal.
        start=len(V)
        vase_panel(0,0,.117,2.137)
        for z,t,depth,m in [(0,.089,.087,S),(.088,.023,.108,L),(1.968,.032,.087,K),(2,.052,.104,M),(2.052,.041,.08,L)]:
            box(0,-depth,z,2.366,depth,t,m)
        for z,h in [(2.171,2.854),(9.09,2.831)]:
            for d,w,u,m in [(0,.047,.043,L),(.07,.019,.022,K),(.153,.021,.024,K)]:
                rect(0,-u,z+d,1.963-d*2,h-d*2,w,m,u+.012)
            for i in (-1,1):
                ivy(i*.863,z+.177,-.019,pi/2,h-.35,.094)
            for j in range(3):
                florets(0,z+.55+j*.86,-.004,.277,L,12,.052)
                florets(0,z+.55+j*.86,-.056,.101,J,12)
                florets(0,z+.55+j*.86,-.057,.068,A,12)
        for i in range(start,len(V)):
            u,v,z=V[i]
            V[i]=(s*(2.632+v),10.079-s*u,z)
    repeat('06   |   Moulded tulips and ewers • dado relief')
    # Distinctive hexagonal tracery cut through each screen. Construct a
    # regular honeycomb with smaller six-spoke stars in the centre of each cell.
    def jali(r,b,t,y,coarse=False):
        p=path(r,b,t)
        q=path(r-.098,b,t-.13)
        band(p,q,y-.067,y-.067,L)
        band(q,q,y-.067,y+.086,S)
        right=[(x,z) for x,z in p[1:-1] if x>=0]
        def top(x):
            x=abs(x)
            for (u,v),(d,e) in zip(right,right[1:]):
                if u<=x<=d:return v+(e-v)*(x-u)/(d-u)
            return t-r*1.095
        def slat(x,z,u,v,width,m,d,depth):
            dx=u-x;dz=v-z
            j=width*.5/max(.0001,math.hypot(dx,dz))
            f=-dz*j;g=dx*j
            p=[(x-f,d,z-g),(u-f,d,v-g),(u+f,d,v+g),(x+f,d,z+g)]
            q=[(i,j+depth,k) for i,j,k in p]
            face(p,m);face(q[::-1],S)
            for a in (0,2):face([p[a],q[a],q[a+1],p[a+1]],M)
        scale=.132 if not coarse else .159
        h=scale*sqrt(3)
        for j in range(-12,13):
            x=1.5*scale*j
            if abs(x)>r+.12:continue
            for i in range(-1,32):
                z=b+h*(i+.5*(j%2))
                if z>top(x)+.056 or z<b-.068:continue
                for k in range(6):
                    a=k*pi/3
                    u=x+scale*cos(a);v=z+scale*sin(a)
                    d=x+scale*cos(a+pi/3);e=z+scale*sin(a+pi/3)
                    if k<3 or abs(x)>r-.191 or z<b+.191:
                        slat(u,v,d,e,.032,L,y,.085)
                    # A six-pointed star with open centre
                    f=x+scale*.485*cos(a+pi/3)
                    g=z+scale*.485*sin(a+pi/3)
                    slat((u+d)/2,(v+e)/2,f,g,.017,L,y+.007,.049)
                    slat((d+u)/2,(e+v)/2,x+scale*.485*cos(a),z+scale*.485*sin(a),.017,M,y+.007,.049)
        for i in range(-3,4):
            x=r*i/4
            box(x,y-.047,b,.053,.168,top(x)-b+.073,L)
            box(x,y-.048,b,.011,.012,top(x)-b-.076,S)
        for j in range(1,8):
            z=b+(t-b)*j/8
            end=max(x for x,zz in right if zz>=z)+.06
            box(0,y-.045,z,2*end,.138,.066,L)
            box(0,y-.051,z+.023,2*end,.018,.016,S)
        box(0,y-.038,b,2*r,.171,.099,L)
    for b,t,r,z,roof,turns in [(.32,6.34,1.93,0,8.13,(0,2,6)),(9.62,14.35,1.84,8.85,15.723,(0,2,4,6))]:
        opening(r,b,t,back,.355,2.633,roof,True)
        box(0,back,z,5.29,.355,b-z,M)
        box(0,back-.094,b-.097,5.259,.461,.097,L)
        for s in (-1,1):
            for u in (.459,.563):
                box(s*(r+u),back-.033,b,.021,.041,roof-b,K)
            ivy(s*(r+.512),b+.025,back-.035,pi/2,roof-b-.107,.085)
            x=s*(r-.375)
            for u,m,j in [(.466,K,0),(.418,M,1),(.36,J,2),(.287,L,3),(.196,R,4),(.118,A,5)]:
                florets(x,t-.288,back-.009-j*.001,u,m,12)
        for i in range(7):
            z1=(t+.482) if b<1 else t+.477
            box(0,back-.007,z1+i*.153,5.23,.021,.006,W)
        jali(r,b,t,11.4,b>1)
        repeat('07   |   Geometric jali  '+('upper' if b>1 else 'lower'),turns)
    # Inward-looking diagonal bays, with a shallow secondary sanctuary niche.
    for b,t in [(0,7.41),(8.85,15.022)]:
        box(0,back,b,5.282,.33,t-b+1.1,M)
        z0=b+2.192
        rect(0,back-.044,z0,4.786,4.896,.037,K,.052)
        rect(0,back-.071,z0+.08,4.626,4.736,.08,L,.077)
        for side in (-1,1):
            ivy(2.106*side,z0+.22,back-.029,pi/2,4.457,.109)
        for i,(d,h,m) in enumerate([(0,.034,L),(.086,.029,K),(.114,.026,L),(.252,.026,K),(.279,.062,L)]):
            p=path(1.598+d,z0+.239,b+6.398+d)
            q=path(1.598+d+h,z0+.239,b+6.398+d+h)
            band(p,q,back-.097,back-.097,m)
            band(p,p,back,back-.097,S)
        for x in (-1.393,1.393):
            for u,m,j in [(.457,J,0),(.366,L,1),(.319,R,2),(.262,L,3),(.113,A,4)]:
                florets(x,b+6.283,back-.021-j*.001,u,m,12)
        for ix in range(-3,4):
            for iz in range(7):
                x=ix*.405;z=b+2.712+iz*.465
                if z>b+6.12-.687*abs(x):continue
                for j in range(8):
                    a=j*pi/4
                    leaf(x,z,back-.006,a,.188,.054,L,.028)
                    leaf(x,z,back-.0345,a,.152 if j%2 else .109,.011,N)
                    if j%2:
                        leaf(x+.087*cos(a),z+.087*sin(a),back-.0352,a,.061,.007,A)
                    else:
                        leaf(x+.094*cos(a),z+.094*sin(a),back-.0352,a,.062,.016,N)
                florets(x,z,back-.036,.087,R if (ix+iz)%2==0 else J,8)
                florets(x,z,back-.0369,.044,L,8)
                if iz<6 and z+.466<=b+6.12-.687*abs(x):
                    for sign in (-1,1):
                        prev=(x,z+.133)
                        for k1 in range(1,13):
                            f=k1/12
                            new=(x+sign*.175*sin(pi*f),z+.133+.199*f)
                            line(*prev,*new,back-.012,.009,N)
                            prev=new
                    florets(x,z+.2325,back-.012,.042,A,6)
    for s in (-1,1):
        vase_panel(s*1.24,back,.117,2.386)
    for z,t,d,m in [(0,.09,.093,S),(.09,.026,.1,L),(1.966,.038,.086,K),(2.008,.068,.119,L)]:
        box(0,back-d,z,5.26,d+.012,t,m)
    repeat('08   |   Diagonal niches • floral recesses',(1,3,5,7))
    # A real passage to the garden. Down the axis the camera has a clear
    # aperture of 4.16 m by 5.5 m up to the pointed head.
    opening(2.08,0,7.38,back,2.075,2.632,8.193,True)
    for s in (-1,1):
        k=len(V)
        vase_panel(0,0,.123,1.732,2)
        for z,t,d,m in [(0,.089,.087,S),(.088,.023,.108,L),(1.968,.032,.087,K),(2,.052,.104,M),(2.052,.041,.08,L)]:
            box(0,-d,z,2.05,d,t,m)
        for i in range(k,len(V)):
            x,y,z=V[i];V[i]=(s*(2.08+y),12.274-s*x,z)
    repeat('09   |   Passage to the south iwan',(4,))
    # Pierced rail on each of the upper galleries.
    for z,t,d,m in [(8.843,.052,.122,S),(8.895,.093,.089,L),(9.496,.046,.086,S),(9.542,.074,.115,L)]:
        box(0,ap-d,z,5.443,.242,t,m)
    for j in range(-3,4):
        x=j*.856
        box(x,ap-.073,8.968,.101,.16,.581,M)
        for z in (8.961,9.435):box(x,ap-.09,z,.123,.195,.068,L)
    for j in range(6):
        x=(j-2.5)*.856
        for i in range(3):
            for k in range(2):
                u=x+(i-1)*.253
                v=9.117+k*.252
                for ix in range(8):
                    a=ix*pi*.25
                    line(u+.135*cos(a),v+.135*sin(a),u+.135*cos(a+pi/4),v+.135*sin(a+pi/4),ap-.009,.029,L)
                line(u-.126,v,u+.126,v,ap-.01,.027,M)
                line(u,v-.126,u,v+.126,ap-.011,.027,M)
    repeat('10   |   Upper gallery parapet')
    # Transition from octagon to spherical vault. Modelled pendentive cells
    # are stepped in depth so they cast small, changing shadows from the jalis.
    def polar(a,r,z):return r*cos(a),r*sin(a),z
    def profile(steps,n=192):
        for k,(r,z,m) in enumerate(steps):
            p=[polar(tau*i/n,r,z) for i in range(n)]
            if k:
                for i in range(n):face([prev[i-1],p[i-1],p[i],prev[i]],m)
            prev=p
    dr=8.427;dz=16.841;dh=24.4-dz
    for i in range(192):
        a=i*tau/192;b=(i+1)*tau/192
        def radius(a):return ap/cos((a+pi/8)%(pi/4)-pi/8)
        face([polar(a,radius(a),15.7),polar(a,8.49,16.521),polar(b,8.49,16.521),polar(b,radius(b),15.7)],M)
    for z,r0,r1,n in [(15.621,ap-.062,8.639,80),(15.956,8.612,8.421,96),(16.264,8.463,8.3,96)]:
        for i in range(n):
            a=i*tau/n
            w=pi/n
            radius=r0+(1.0 if n==80 else .293)*(1/cos((a+pi/8)%(pi/4)-pi/8)-1)*ap
            apex=polar(a,r1,z+.403)
            base=polar(a,radius+.068,z-.024)
            p=[polar(a+w*(k/5-1),r1+.047+.024*cos(k*pi/5),z+.07+.197*(1-abs(k/5-1))**.76) for k in range(11)]
            for j in range(10):
                face([p[j],apex,p[j+1]],L if j%2==0 else M)
                face([p[j],p[j+1],base],S if j%2 else M)
    profile([(8.51,16.495,M),(8.435,16.525,L),(8.409,16.583,S),(8.367,16.601,K),
             (8.36,16.648,L),(8.312,16.694,M),(8.331,16.733,L),(8.387,16.8,S),(dr,dz,M)])
    done('11   |   Muqarnas and octagonal pendentives')
    # The dome shell. (azimuth, latitude) coordinates also drive the
    # radial raised fillets so the ornament follows the vault exactly.
    def cap(a,b,d=0):return polar(a,(dr-d)*cos(b),dz+(dh-d)*sin(b))
    n=192
    for k in range(49):
        v=len(V)
        for i in range(n):V.append(cap(i*tau/n,k*pi/98))
        if k:
            for i in range(n):
                j=(i+1)%n
                Fs.append((v+i-n,v+i,v+j,v+j-n));I.append(M)
    V.append((0,0,24.4))
    for i in range(n):
        Fs.append((v+i,len(V)-1,v+(i+1)%n));I.append(M)
    vault=done('12   |   The inner dome')
    vault.data.polygons.foreach_set('use_smooth',[True]*len(vault.data.polygons))
    # Interlaced ghalib-kari ribs. Cross-sections have an inset grey thread,
    # pale rolled sides and an illuminated central ridge.
    def fillet(a,b,c1,d,width,depth,n=8,material=L):
        if abs(d-b)<.0001:return
        dist=math.hypot(c1-a,(d-b)/max(.001,cos((b+d)/2))) / abs(d-b)
        for i in range(n+1):
            t=i/n
            u=a*(1-t)+c1*t;v=b*(1-t)+d*t
            w=min(.114,width*dist*.5/dr)
            p=[cap(u+s*w,v,.004+depth*h) for s,h in [(-1,0),(-.88,.13),(-.68,.06),(-.38,.66),(0,1),(.38,.66),(.68,.06),(.88,.13),(1,0)]]
            if i:
                for j in range(8):
                    face([last[j],p[j],p[j+1],last[j+1]],H if j in (1,6) else S if j in (0,7) else material)
            last=p
    for j in range(24):
        a=j*tau/24;w=pi/24
        for s in (-1,1):
            for k in range(4):
                b=.034+k*.291
                fillet(a,b,a+s*w,b+.1455,.124,.109)
                fillet(a+s*w,b+.1455,a,b+.291,.124,.109)
                fillet(a,b+.061,a+s*w*.601,b+.1455,.043,.035,6)
                fillet(a+s*w*.601,b+.1455,a,b+.227,.043,.035,6)
            fillet(a,1.197,a+s*w,1.278,.087,.065)
            fillet(a+s*w,1.278,a,1.37,.071,.049)
            fillet(a,1.37,a+s*w,1.451,.048,.037)
        for k in range(4):
            b=.1795+k*.291
            for i in range(8):
                u=i*pi/4
                v=(i+1)*pi/4
                face([cap(a,b,.102),cap(a+.037*cos(u),b+.037*sin(u),.024),cap(a+.037*cos(v),b+.037*sin(v),.024)],L if i%2 else S)
        for s in (-1,1):
            a0=a+s*w
            for k in range(3):
                b=.325+k*.291
                fillet(a0,b-.084,a0+s*w*.526,b,.036,.025,6)
                fillet(a0+s*w*.526,b,a0,b+.084,.036,.025,6)
    done('13   |   Ghalib kari • layered marble ribs')
    # The shamsa sits on the inner surface. Rays and pendants are real relief.
    for b,w,m in [(.012,.012,K),(.03,.018,L),(1.17,.007,S),(1.196,.016,M),(1.38,.017,O),(1.421,.015,J),(1.465,.011,O)]:
        for j in range(192):
            a=j*tau/192;u=(j+1)*tau/192
            face([cap(a,b,.103),cap(a,b+w,.103),cap(u,b+w,.103),cap(u,b,.103)],m)
    for i in range(48):
        a=tau*i/48
        b=pi/48
        m=O if i%2==0 else A
        for r0,r1,h,mat in [(1.269 if i%2==0 else 1.225,1.415,.123,m),(1.305 if i%2==0 else 1.261,1.404,.135,J),
                             (1.407,1.536,.157,m),(1.437,1.523,.181,R)]:
            t=.5*(r0+r1)
            p=[cap(a,r0,h),cap(a-b*.72,t,h),cap(a,r1,h),cap(a+b*.72,t,h)]
            for j in range(4):face([p[j-1],p[j],cap(a,t,h+.019)],mat)
    profile([(.393,24.243,M),(.391,24.219,O),(.368,24.189,L),(.26,24.133,A),(.172,24.109,O),(.109,24.059,O),(.003,24.019,O)],48)
    done('14   |   Shamsa • gilded sun at the crown')
    return c
