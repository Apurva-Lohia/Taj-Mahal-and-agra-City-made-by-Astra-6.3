"""Stonework for the Yamuna exterior in an Agra 1653 copy.
Dims follow ASI published survey and the Uttar Pradesh Tourism exterior description.
Relief and inlaid patterns are interpretive geometric motifs, no invented text.
"""
import bpy
import math
from math import sin,cos,pi,atan2,sqrt
from random import Random
T=2*pi
class Stonework:
    def __init__(self,col):
        self.col=col
        self.start()
    def start(self):
        self.v=[];self.f=[];self.mats={};self.idx=[];self.s=[]
        self.frame()
    def frame(self,x=0,y=0,a=0):
        self.x=x;self.y=y;self.C=cos(a);self.S=sin(a)
    def face(self,r,a):
        self.frame(r*sin(a),-r*cos(a),a)
    def mesh(self,vs,fs,m,smooth=False):
        i=len(self.v)
        x0,y0,c,s=self.x,self.y,self.C,self.S
        self.v.extend((x0+x*c-y*s,y0+x*s+y*c,z) for x,y,z in vs)
        self.f.extend(tuple(i+j for j in f) for f in fs)
        self.idx.extend([self.mats.setdefault(m,len(self.mats))]*len(fs))
        self.s.extend([smooth]*len(fs))
    def finish(self,name):
        data=bpy.data.meshes.new(name)
        data.from_pydata(self.v,[],self.f)
        for m in self.mats:data.materials.append(m)
        data.polygons.foreach_set('material_index',self.idx)
        data.polygons.foreach_set('use_smooth',self.s)
        data.update()
        obj=bpy.data.objects.new(name,data)
        self.col.objects.link(obj)
        self.start()
        return obj
    def repeat(self,obj,transforms):
        for i,(x,y,z,a) in enumerate(transforms):
            o=obj
            if i:
                o=obj.copy()
                self.col.objects.link(o)
            o.location=(x,y,z);o.rotation_euler[2]=a
    def box(self,x,y,z,w,d,h,m):
        self.mesh([(x+sx*w/2,y+sy*d/2,t) for t in (z,z+h) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def round(self,z,prof,m,n=72,fluted=False,phase=0,x=0,y=0):
        pts=[(cos(phase+i*T/n),sin(phase+i*T/n)) for i in range(n)]
        vs=[(x+r*dx,y+r*dy,z+h) for r,h in prof for dx,dy in pts]
        fs=[(k+i,k+(i+1)%n,k+(i+1)%n+n,k+i+n) for k in range(0,len(vs)-n,n) for i in range(n)]
        self.mesh(vs,fs,m,n>16 and not fluted)
        if prof[0][0]>.005:self.mesh(vs[:n],[tuple(reversed(range(n)))],m)
        if prof[-1][0]>.005:self.mesh(vs[-n:],[tuple(range(n))],m)
    def disc(self,r,z,h,m,n=72,phase=0):
        self.round(z,[(r,0),(r,h)],m,n,phase=phase)
    def line(self,points,y,m):
        self.mesh([(x,y,z) for x,z in points],[tuple(range(len(points)))],m)
    def band(self,p,q,y,yy,m,smooth=False):
        n=len(p)
        self.mesh([(x,y,z) for x,z in p]+[(x,yy,z) for x,z in q],[(i,i+1,i+n+1,i+n) for i in range(n-1)],m,smooth)
    def border(self,x,y,z,w,h,t,m,d=0):
        if d:
            for s in [-1,1]:self.box(x+s*(w-t)/2,y,z,t,d,h,m)
            for a in [z,z+h-t]:self.box(x,y,a,w,d,t,m)
            return
        def rect(t):
            a=w/2-t
            return [(x-a,z+t),(x+a,z+t),(x+a,z+h-t),(x-a,z+h-t),(x-a,z+t)]
        self.band(rect(0),rect(t),y,y,m)
    def flower(self,x,y,z,r,m):
        self.line([(x+r*k*cos(a*pi/8),z+r*k*sin(a*pi/8)) for a,k in enumerate([1,.57]*8)],y,m)
    def zig(self,x1,x2,y,z,t,n,m):
        p=[(x1+(x2-x1)*i/(2*n),z+1.25*t*(i%2)) for i in range(n*2+1)]
        self.band(p,[(x,z+t) for x,z in p],y,y,m)
    def fanned(self,x,y,z,w,h,m,shadow):
        # Open radial arches of a chhatri tucked below the upper cornice.
        a=arch(x,z,w,h,10)[1:-1]
        b=arch(x,z,w+.18,h+.09,10)[1:-1]
        cap=[(p,z+h+.15) for p,q in a]
        self.band(a,cap,y,y,m)
        self.band(cap,a,y+.21,y+.21,m)
        self.band(a,a,y+.21,y,shadow,True)
        self.band(a,b,y-.02,y-.02,shadow)

def arch(x,z,w,h,n=16,trefoil=False):
    rise=min(.48*h,.76*w)
    if not trefoil:
        half=[(w*.5*(1-1.41*t*t+.41*t**3),rise*(1.89*t-1.56*t*t+.67*t**3)) for t in (i/n for i in range(n+1))]
    else:
        half=[(w*.5*u,rise*v) for u,v in [(1,0),(.99,.13),(.94,.20),(.84,.28),(.68,.34),(.59,.38),(.66,.48),(.67,.56),(.62,.69),(.45,.82),(.21,.89),(0,1)]]
    return [(x-w*.5,z)]+[(x-u,z+h-rise+v) for u,v in half]+[(x+u,z+h-rise+v) for u,v in half[-2::-1]]+[(x+w*.5,z)]

def add_detail():
    col=bpy.data.collections.new('Yamuna   |   Makrana stonework and minars')
    bpy.context.scene.collection.children.link(col)
    m=bpy.data.materials
    white=m['Makrana  |  warm white marble']
    cream=m['Carved marble highlights']
    pearl=m['Marble  |  pale grey veining']
    shadow=m['Shadowed stone  |  soffits']
    ink=m['Inlay  |  black stone']
    dark=m['Deep opening']
    metal=m['Gilt copper  |  finials']
    gold=m['Inlay  |  carnelian']
    stone=Stonework(col)
    b,rounds,disc,face,line,band,border,flower,zig,finish,repeat=stone.box,stone.round,stone.disc,stone.face,stone.line,stone.band,stone.border,stone.flower,stone.zig,stone.finish,stone.repeat
    def radial(r,step=pi/2,start=0):
        return [(r*sin(start+j*step),-r*cos(start+j*step),0,start+j*step) for j in range(round(T/step))]
    def decorative_band(r,z,h,n,mat):
        vs=[]
        for i in range(2*n+1):
            a=i*pi/n; x=r*sin(a);y=-r*cos(a)
            q=z+h*1.13*(i%2)
            vs.extend([(x,y,q),(x,y,q+h)])
        stone.mesh(vs,[(i,i+2,i+3,i+1) for i in range(0,4*n,2)],mat)
    def crown(r,z,h):
        # Stepped, carved open octagonal lantern with robust columns and vaulted heads.
        rounds(z,[(r*.92,0),(r,.09*h),(r,.12*h),(r*.93,.14*h)],pearl,8,phase=pi/8)
        for j in range(8):
            a=j*pi/4+pi/8
            x,y=r*.845*sin(a),-r*.845*cos(a)
            rounds(z,[(r*k,h*t) for k,t in [(.138,.07),(.138,.18),(.109,.20),(.119,.24),(.10,.26),(.085,.72),(.116,.73),(.128,.78),(.155,.81),(.155,.89)]],white,12,x=x,y=y)
            rounds(z,[(r*.13,h*.22),(r*.13,h*.232)],shadow,12,x=x,y=y)
            rounds(z,[(r*.115,h*.708),(r*.115,h*.731)],pearl,12,x=x,y=y)
        for j in range(8):
            face(r*.847,j*pi/4)
            stone.fanned(0,0,z+.2*h,r*.519,h*.651,white,pearl)
            for s in [-1,1]:
                b(r*.30*s,.13,z+.807*h,.12*r,.48*r,.118*h,white)
                b(r*.30*s,-.10*r,z+.848*h,.09*r,.266*r,.07*h,pearl)
        stone.frame()
        pp=pi/8
        rounds(z,[(r*.921,h*.84),(r*.97,h*.90),(r*1.24,h*.93),(r*1.24,h*.96),(r*1.15,h*.98),(r*.94,1.038*h),(r*.91,h*1.10)],cream,8,phase=pp)
        disc(r*.949,z+1.06*h,h*.018,shadow,8,pp)
        disc(r*.88,z+1.08*h,h*.129,white,48)
        disc(r*.886,z+1.15*h,h*.025,pearl,48)
        decorative_band(r*.886,z+1.081*h,h*.026,38,shadow)
        domez=z+1.182*h
        profile=[(.84,0),(.872,.036),(.87,.07),(.84,.09),(.903,.21),(.948,.36),(.949,.479),(.905,.615),(.842,.715),(.732,.835),(.624,.917),(.457,1.01),(.33,1.062),(.18,1.115),(.072,1.18)]
        rounds(domez,[(r*u,r*v) for u,v in profile],white,64)
        rounds(domez,[(r*u,r*v) for u,v in [(.185,1.125),(.161,1.16),(.113,1.20),(.077,1.22)]],pearl,32)
        finheight=r*.75
        rounds(domez+r*1.165,[(finheight*u,finheight*v) for u,v in [(.104,0),(.104,.065),(.038,.105),(.026,.15),(.089,.22),(.101,.30),(.058,.387),(.029,.41),(.028,.482),(.061,.518),(.057,.572),(.019,.63),(.037,.73),(.012,.76),(.001,1)]],metal,24)

    for o in list(bpy.context.scene.objects):
        if o.name.startswith(('Minar  |  three balconies','Chabutra  |  twin flights','Roof chhatri  |  southwest')):
            o.hide_render=True
            o.hide_set(True)
    # Projecting octagon platforms on the actual corners, including lower trefoil relief.
    def blind(u,w,base=1.04,h=4.98,opening=False):
        border(u,-.009,base,w,h,.088,pearl,.032)
        border(u,-.023,base+.135,w-.28,h-.27,.052,shadow)
        low=base+.31
        p=arch(u,low,w*.684,h-.647,trefoil=True)
        q=arch(u,low,w*.684+.221,h-.538,trefoil=True)
        band(p,q,-.062,-.062,shadow)
        band(p,p,-.031,-.062,pearl)
        if opening:
            line(p[::-1],-.037,ink)
            for s in [-1,1]:
                for i in range(1,10):
                    x=u-w*.342+i*w*.0684;l=w*.0342
                    for k in range(9):
                        z=low+k*.37
                        if z+.37>low+h-1.02-abs(u-x):continue
                        band([(x,z),(x+2*l*s,z+.185),(x,z+.37)],[(x+.038,z),(x+2*l*s+.038,z+.185),(x+.038,z+.37)],-.069,-.069,pearl)
        else:
            line(p[::-1],-.033,pearl)
            r=arch(u,low+.1,w*.64,h-.829,trefoil=True)
            line(r[::-1],-.04,white)
            for s in [-1,1]:
                flower(u+s*w*.29,-.043,base+h-.725,.129,pearl)
    b(0,0,.10,96.21,96.21,.398,pearl)
    b(0,0,.49,95.91,95.91,.34,white)
    b(0,0,.82,95.64,95.64,5.43,white)
    for d,z,h,mat in [(95.9,.825,.095,pearl),(95.8,6.2,.172,pearl),(96.22,6.37,.20,white),(96.37,6.57,.13,cream)]:
        b(0,0,z,d,d,h,mat)
    for j in range(4):
        face(47.82,j*pi/2)
        for i in range(-14,15):
            x=i*3.028
            blind(x,2.903,opening=abs(i)<=1 and j!=0)
        if j==0:
            for s in [-1,1]:
                for i in range(37):
                    b(s*(1.56+i*.319),-1.73,.09,.32,3.63,(i+1)*.1785,white)
                    b(s*(1.56+i*.319),-3.57,.09,.32,.16,(i+1)*.1785+.43,pearl)
                b(s*13.33,-1.68,.08,2.18,3.72,6.615,white)
        else:
            b(0,-.078,2.23,.38,.084,.6,dark)
    finish('Takhtgah   |   trefoil relief and screened resting chambers')
    transforms=[(47.52*s,47.52*t,0,0) for s in [-1,1] for t in [-1,1]]
    for z,d,r,mat in [(.105,.41,4.69,pearl),(.508,.37,4.56,white),(.86,5.40,4.46,white),(6.25,.16,4.54,pearl),(6.406,.2,4.63,white),(6.60,.10,4.72,cream)]:
        disc(r,z,d,mat,8,pi/8)
    for j in range(8):
        face(4.46*cos(pi/8),j*pi/4)
        blind(0,3.14)
    repeat(finish('Minar   |   octagonal projection of the platform'),transforms)

    # Mix subtle slab-specific tints into the upstream marble shader, preserving its normals.
    slabs=[]
    for tint,factor in enumerate([(.88,.897,.909),(.932,.914,.892),(.96,.945,.951),(1.,1.,1.),(1.018,1.01,.999),(.977,.981,.981)]):
        mm=white.copy();mm.name='Makrana ashlar   |   vein %02d'%tint
        nt=mm.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        mix=nt.nodes.new('ShaderNodeMixRGB')
        mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
        mix.inputs[2].default_value=(*factor,1)
        mix.location=(bs.location.x-225,bs.location.y+265)
        if bs.inputs[0].is_linked:
            nt.links.new(bs.inputs[0].links[0].from_socket,mix.inputs[1])
        else:mix.inputs[1].default_value=bs.inputs[0].default_value
        nt.links.new(mix.outputs[0],bs.inputs[0])
        slabs.append(mm)
    rng=Random(1660)
    for j in range(4):
        face(47.82,j*pi/2)
        for i in range(-14,15):
            x=i*3.028
            for k in range(5):
                y=-.004
                a=.932+k*1.045
                line([(x-1.485,a),(x+1.485,a),(x+1.485,a+1.041),(x-1.485,a+1.041)],y,rng.choice(slabs))
            for k in range(6):
                z=.936+k*1.045
                line([(x-1.5,z),(x+1.5,z),(x+1.5,z+.012),(x-1.5,z+.012)],-.006,shadow)
    finish('Takhtgah   |   coursed marble cladding')
    # Tapered shaft with dressed panel joints and small grilled light slits.
    rounds(6.7,[(3.73,0),(3.73,.23),(3.58,.265),(3.55,.47),(3.35,.512),(3.25,.73),(3.08,.81),(3.02,1.04)],white,16,phase=pi/16)
    disc(3.168,7.47,.06,shadow)
    for level,(start,end,rad,rt,n) in enumerate([(7.69,18.78,2.962,2.602,16),(18.78,29.43,2.608,2.224,14),(29.43,39.77,2.244,1.905,12)]):
        H=end-start
        # Shaft backing, followed by light joints in the stone face.
        rounds(start,[(rad-.014,0),(rt-.014,H)],shadow,96)
        for k in range(9):
            z1=start+k*H/9;z2=z1+H/9-.024
            r1=rad+(rt-rad)*(z1-start)/H
            r2=rad+(rt-rad)*(z2-start)/H
            for j in range(n):
                i0=j*T/n+.004;i1=(j+1)*T/n-.004
                pts=[i0+(i1-i0)*u/6 for u in range(7)]
                vs=[(r*sin(a),-r*cos(a),z) for r,z in [(r1,z1),(r2,z2)] for a in pts]
                stone.mesh(vs,[(i,i+1,i+8,i+7) for i in range(6)],rng.choice(slabs),True)
        for j in range(4):
            z=start+H*(.465+(j%2)*.16)
            r=rad+(rt-rad)*(z-start)/H
            face(r,j*pi/2+.36*level)
            b(0,-.032,z,.312,.073,.889,ink)
            b(0,-.07,z+.046,.26,.045,.80,dark)
            for dx in [-.072,0,.072]:
                b(dx,-.10,z+.04,.019,.023,.805,pearl)
            for h in [.19,.38,.57,.76]:b(0,-.11,z+h,.272,.023,.018,pearl)
            border(0,-.064,z-.081,.46,1.05,.055,pearl,.061)
            b(0,-.089,z-.117,.517,.126,.083,white)
        stone.frame()
        # An undercut balcony with bracketed stone consoles, striped string course and scalloped parapet.
        z=end
        disc(rt+.089,z-1.64,.096,shadow)
        rounds(z,[(rt+.074,-1.58),(rt+.16,-1.54),(rt+.18,-1.449),(rt+.12,-1.4),(rt+.116,-.985)],pearl)
        decorative_band(rt+.125,z-1.365,.123,42,ink)
        disc(rt+.183,z-1.09,.081,pearl)
        rounds(z,[(rt+.153,-1.018),(rt+.255,-.951),(rt+.286,-.79),(rt+.606,-.427),(rt+.881,-.273)],shadow,72,True)
        segments=[42,38,36][level]
        for j in range(segments):
            face(rt,T*j/segments)
            # Corbels in the radial plane, capped by paired stone rolls.
            p=[(-.13,-1.03),(-.315,-1.03),(-.322,-.924),(-.4,-.882),(-.459,-.825),(-.50,-.724),(-.577,-.64),(-.751,-.60),(-.809,-.456),(-.989,-.406),(-.996,-.258),(-.18,-.258)]
            q=len(p)
            stone.mesh([(x,y,t+z) for x in [-.102,.102] for y,t in p],[tuple(range(q)),tuple(reversed(range(q,2*q)))]+[(l,l+q,(l+1)%q+q,(l+1)%q) for l in range(q)],white)
            b(0,-.835,z-.459,.247,.332,.153,cream)
            b(0,-.435,z-.904,.242,.24,.128,pearl)
        stone.frame()
        rounds(z,[(rt+.79,-.321),(rt+1.04,-.289),(rt+1.05,-.167),(rt+1.123,-.103),(rt+1.123,.035)],white,72,True)
        disc(rt+1.141,z+.033,.042,pearl)
        disc(rt+1.053,z+.073,.086,white)
        # Annular hexagonal fretwork parapet, with genuine holes between carved crossed rays.
        for j in range(segments):
            face(rt+.926,j*T/segments)
            L=2*(rt+.925)*math.tan(pi/segments)
            b(0,0,z+.135,.094,.153,.565,white)
            for s in [-1,1]:
                band([(0,z+.145),(s*.396*L,z+.384),(0,z+.661)],[(s*.124*L,z+.145),(s*.512*L,z+.384),(s*.124*L,z+.661)],-.016,-.016,pearl)
                b(.49*L*s,-.018,z+.318,.051,.118,.167,white)
        stone.frame()
        disc(rt+1.013,z+.659,.10,white)
        disc(rt+1.049,z+.758,.103,cream)
        disc(rt+1.003,z+.857,.043,pearl)
        if level<2:
            face(rt+.022,2.54+level*pi)
            b(0,-.013,z+.06,.73,.082,1.858,ink)
            border(0,-.079,z+.023,.84,2.03,.066,pearl,.1)
            b(0,-.091,z+2.056,1.08,.31,.089,white)
            stone.frame()
    crown(2.39,40.637,3.35)
    repeat(finish('Minar   |   ashlar shaft, corbel brackets and pierced parapet'), transforms)
    crown(4.62,32.45,7.64)
    repeat(finish('Chhatri   |   open octagonal galleries'),[(s*14.68,t*14.68,0,0) for s in [-1,1] for t in [-1,1]])

    # Refine original curved octagon and enrich the drum and finial, reusing the shape of the lotus ribs.
    dome=next(o for o in bpy.context.scene.objects if o.name.startswith('Great dome  |'))
    md=dome.data
    slots=len(md.materials)
    for mat in slabs:md.materials.append(mat)
    for p in md.polygons:
        c=p.center
        if 40.3<c.z<62.1 and md.materials[p.material_index]==white:
            ring=int((atan2(c.x,c.y)/T+.5)*72)
            course=int((c.z-40.2)*1.07)
            i=(ring*55727+course*3467+(ring^course)*32957)%31
            p.material_index=slots+[3,3,3,4,5,4,3,2,5,3,3,5,3,2,3,5,4,3,5,5,3,4,3,1,3,5,5,3,5,3,3][i]
    for v in md.vertices:
        z=v.co.z
        if z>40.22:
            if z<64.57:
                t=(z-40.22)/(64.57-40.22)
                k=1+.0173*sin(pi*t)**2
                v.co.x*=k;v.co.y*=k
                v.co.z=40.22+(z-40.22)*.953
            else:
                v.co.z=63.426+(z-64.57)*1.132
    md.update()
    decorative_band(13.887,38.93,.199,144,ink)
    disc(13.857,38.885,.066,pearl,144)
    disc(13.799,39.339,.104,white,144)
    for z,r,w,mat in [(33.61,13.54,.123,pearl),(33.79,13.518,.065,shadow),(37.93,13.51,.072,shadow),(38.07,13.58,.086,pearl)]:
        disc(r,z,w,mat,144)
    for j in range(96):
        face(13.46,j*T/96)
        b(0,-.023,34.04,.028,.055,2.31,pearl)
        flower(0,-.049,36.18,.127,shadow)
    finish('Drum   |   interlocked rope moulding and raised border')
    # Dense geometric stone inlay stands in for individual inscriptions in this long shot.
    def frieze(x,y,z,length,height,count,horizontal=False):
        K=length/count
        for i in range(count):
            u=i*K
            H=height
            shape=[(0,.45),(.26,.28),(.50,.32),(.66,.49),(.5,.62),(.42,.34),(.60,.17),(.96,.25),(1,.45)]
            p=[(u+a*K,b*H) for a,b in shape];q=[(u+a*K,(b+.139)*H) for a,b in shape]
            def pts(l):return [(x+a,z+b) if horizontal else (x+b,z+a) for a,b in l]
            band(pts(p),pts(q),y,y,ink)
            for j in [0,1]:
                t=(j*.355+.094)*K
                l=rng.uniform(.5,.948)*H
                line(pts([(u+t,.361*H),(u+t+.108*K,.326*H),(u+t+.138*K,l),(u+t+.038*K,l-.041)]),y-.002,ink)
            line(pts([(u+.703*K,.63*H),(u+.84*K,.73*H),(u+.93*K,.6*H),(u+.78*K,.54*H)]),y-.004,ink)
    for s in [-1,1]:
        # Framing shafts with cut stone banding and fluted turrets.
        x=s*9.022
        rounds(7.305,[(.445,0),(.445,1.034),(.393,1.113),(.39,27.859),(.491,27.98),(.491,28.174)],white,12,x=x,y=-1.548)
        for t in range(25):
            rounds(8.402+t*1.067,[(.4,0),(.4,.049)],shadow,12,x=x,y=-1.548)
        for z in [7.789,18.72,31.021,35.147]:
            rounds(z,[(.43,0),(.47,.064),(.47,.15),(.442,.244)],pearl,12,x=x,y=-1.548)
        for h in [35.762,36.11,39.86,40.2]:
            rounds(h,[(.505,0),(.505,.096)],shadow,12,x=x,y=-1.493)
        frieze(8.002 if s==1 else -8.638,-1.727,7.749,26.654,.634,48)
        # Honeycomb pattern on the lower jali and upper glazed opening.
        for i in range(1,14):
            x=-2.636+i*.377
            for j in range(17):
                z=7.417+j*.399
                if z>16-abs(x)*1.06:continue
                band([(x,z),(x+.19*s,z+.201),(x,z+.402)],[(x+.052,z),(x+.19*s+.052,z+.201),(x+.052,z+.402)],1.739,1.739,pearl)
        for i in range(4):
            z=7.71+i*2.63
            border(s*5.482,1.718,z,1.91,2.39,.044,shadow)
        for u in [7.87,8.691]:
            b(u*s,-1.699,7.36,.061,.09,27.938,ink)
        for u in [8.764,7.777]:
            b(u*s,-1.681,7.34,.096,.11,28.05,pearl)
    frieze(-8.148,-1.749,34.284,16.296,.733,33,True)
    b(0,-1.706,34.157,15.847,.08,.072,ink)
    b(0,-1.706,35.082,17.55,.08,.069,ink)
    # Raised archivolt mouldings run through the full depth of the great iwan.
    for d,w,h,material in [(-1.72,13.816,24.408,white),(-1.834,14.15,24.574,pearl),(-1.78,14.55,24.79,white),(-1.751,15.007,25.04,shadow)]:
        p=arch(0,7.241,w,h,32)
        q=arch(0,7.241,w+.173,h+.118,32)
        band(p,q,d,d,material)
        band(p,p,-1.55,d,pearl)
        band(q,q,d,-1.56,material)
    for k in range(15):
        x=(k-7)*1.05
        flower(x,-1.721,33.795,.107,ink)
    # Hexagonal mesh up to each arch tip.
    for z,w,h,y in [(7.313,5.39,8.97,1.733),(18.899,4.865,6.229,1.72)]:
        p=arch(0,z,w,h,18)
        q=arch(0,z,w+.154,h+.091,18)
        band(p,q,y,y,shadow)
        for i in range(13):
            x=(i-6)*w/13
            height=h-abs(x)**1.6*.677
            b(x,y,z,.046,.05,height,pearl)
        for i in range(1,9):
            t=i*h/10
            W=w*(1-max(0,t/h-.56)*1.785)
            b(0,y,z+t,W,.04,.063,pearl)
    repeat(finish('Pishtaq   |   stone archivolts, screened doors and inlaid bands'),radial(28.5))
    # The crown of carved lotus leaves: sample the actual drum profile so the carved
    # surface fits the shell tightly and keeps the original apex and gilded fittings.
    rings={}
    for p in md.polygons:
        if p.center.z<55.1 or p.center.z>63.425:continue
        if md.materials[p.material_index] not in slabs+[white]:continue
        for i in p.vertices:
            x,y,z=md.vertices[i].co
            if 55<z<63.46:
                rings[round(z,4)]=math.hypot(x,y)
    profile=sorted(rings.items())
    def petals(profile,count,depth,outer,inner):
        # Convex leaves rise in relief, with a second inset tracing line on each.
        for j in range(count):
            vs=[]
            for k,(z,r) in enumerate(profile):
                t=k/(len(profile)-1)
                dz=profile[min(len(profile)-1,k+1)][0]-profile[max(0,k-1)][0]
                dr=profile[min(len(profile)-1,k+1)][1]-profile[max(0,k-1)][1]
                n=math.hypot(dz,dr)
                for u in [-1,-.87,-.71,-.51,0,.51,.71,.87,1]:
                    a=(j+.5*u*(.055+.945*sin(pi/2*min(1,t*2.06))**.71))*T/count
                    d=depth*((.09+.07*(abs(u)<.92))*sin(pi*t)**.55+(1-u*u)*sin(pi*t)**1.2)
                    radius=r+dz*d/n
                    vs.append((sin(a)*radius,-cos(a)*radius,z-dr*d/n))
            for l in [0,1,2]:
                sel=([0,7],[1,6],[2,3,4,5])[l]
                fs=[(k+i,k+i+1,k+i+10,k+i+9) for k in range(0,len(vs)-9,9) for i in sel]
                stone.mesh(vs,fs,[outer,inner,cream][l],True)
    if len(profile)>6:
        petals(profile[2:],24,.432,shadow,pearl)
    rounds(63.063,[(.83,.05),(.818,.174),(.667,.315),(.652,.391),(.569,.413)],pearl,48)
    disc(.832,63.295,.087,cream,48)
    disc(.749,63.395,.059,metal,48)
    finish('Lotus crown   |   overlapping sculptured petals')
    for j in range(8):
        face(4.62*.792,j*pi/4)
        for s in [-1,1]:
            b(s*1.381,-.11,38.79,.335,1.08,.462,white)
            b(s*1.381,-.16,39.157,.412,1.966,.238,white)
            b(s*.997,-.21,38.974,.26,1.306,.297,pearl)
            for h in [34.252,34.523,37.794,38.009]:
                b(s*1.47,.059,h,.897,.821,.088,pearl)
        for j in range(-5,6):
            b(j*.413,-1.335,39.565,.153,.211,.159,white)
    stone.frame()
    for r,z,h,mat in [(4.081,40.804,.083,shadow),(4.15,41.329,.077,pearl),(4.162,41.444,.061,cream)]:
        disc(r,z,h,mat,64)
    petals([(32.45+7.64*1.182+4.62*h,4.62*r) for r,h in [(.732,.835),(.624,.917),(.457,1.01),(.33,1.062),(.18,1.115),(.072,1.18)]],16,.118,shadow,pearl)
    repeat(finish('Chhatri   |   carved capitals and leaf relief'),[(s*14.68,t*14.68,0,0) for s in [-1,1] for t in [-1,1]])
    # Recessed panels along each of the diagonal facets of the roof.
    for z,w,d,h,m in [(31.005,16.77,.352,.089,shadow),(31.27,16.851,.419,.108,white),(31.72,16.8,.175,.096,shadow),(32.324,16.83,.266,.136,pearl)]:
        b(0,-.038,z,w,d,h,m)
    for i in range(-11,12):
        x=i*.685
        p=arch(x,31.814,.41,.455,5)
        q=arch(x,31.814,.545,.506,5)
        band(p,q,-.165,-.165,shadow)
    for s in [-1,1]:
        x=s*8.14
        for z,rad,h,m in [(31.38,.567,.137,pearl),(32.81,.553,.149,white),(33.031,.442,.12,shadow),(36.58,.439,.092,shadow),(37.14,.531,.097,pearl)]:
            rounds(z,[(rad,0),(rad,h)],m,12,x=x)
        for k in range(8):
            rounds(33.22+k*.418,[(.355,.0),(.355,.037)],pearl,12,x=x)
        for j in range(2):
            z=7.29+j*11.82
            x=s*6.49
            for k in range(3):
                low=z+.618+k*3.58
                border(x,-.122,low,2.127,3.209,.041,shadow)
                flower(x,-.16,low+.792,.178,pearl)
            for xx in [4.396,4.533]:
                b(s*xx,-.072,z+.06,.068,.055,11.511,pearl)
            border(s*6.49,-.086,z+.207,2.813,11.419,.061,pearl,.062)
            b(s*5.074,-.095,z+.18,.087,.118,11.4,pearl)
            flower(s*3.06,-.096,z+9.89,.64,pearl)
            flower(s*3.06,-.112,z+9.89,.391,shadow)
            flower(s*3.06,-.127,z+9.89,.182,ink)
    for j in range(2):
        z=7.29+j*11.82
        for w,depth,mat in [(7.842,.125,white),(8.033,.149,pearl),(8.228,.118,shadow),(8.599,.097,pearl)]:
            p=arch(0,z,w,10.118+(w-7.8)/2,22)
            q=arch(0,z,w+.126,10.18+(w-7.8)/2,22)
            band(p,q,-depth,-depth,mat)
            band(p,p,.012,-depth,pearl if mat!=shadow else shadow)
        for i in range(1,10):
            xx=(i-5)*.388
            b(xx,2.334,z+.405,.035,.047,6.46-.864*abs(xx)**1.6,pearl)
        for k in range(1,6):
            b(0,2.327,z+.33+k*.905,3.519,.047,.041,pearl)
    repeat(finish('Stone course   |   corner parapets and arch frames'),radial(31.957,pi/2,pi/4))
    for s in [-1,1]:
        x=s*12.86
        for z,w,d,h,m in [(31.005,7.74,.352,.089,shadow),(31.27,7.81,.419,.108,white),(31.72,7.802,.175,.096,shadow),(32.324,7.81,.266,.136,pearl)]:
            b(x,-.038,z,w,d,h,m)
        for i in range(-5,6):
            xx=x+i*.662
            p=arch(xx,31.814,.41,.455,5)
            q=arch(xx,31.814,.545,.506,5)
            band(p,q,-.165,-.165,shadow)
        for z in [7.35,18.996]:
            border(x,-.105,z+.1,7.79,11.597,.065,pearl,.092)
            for t in [-1,1]:
                flower(x+t*2.259,-.126,z+9.871,.54,pearl)
                flower(x+t*2.259,-.129,z+9.871,.391,shadow)
                flower(x+t*2.259,-.134,z+9.871,.161,ink)
            for w,depth,mat in [(5.619,.125,white),(5.72,.149,pearl),(5.846,.118,shadow),(6.149,.097,pearl)]:
                p=arch(s*12.72,z,w,9.811+(w-5.619)/2,22)
                q=arch(s*12.72,z,w+.121,9.89+(w-5.619)/2,22)
                band(p,q,-depth,-depth,mat)
                band(p,p,.012,-depth,pearl)
        for k in range(22):
            rounds(7.872+k*1.069,[(.455,0),(.455,.056)],shadow,12,x=16.621*s,y=-.051)
    repeat(finish('Marble colonnade   |   stone borders and corbel relief'),radial(28.5))
    # White stone edging and contrasting recessed red panels on the flanking buildings.
    clay=bpy.data.materials['Fatehpur Sikri  |  red sandstone']
    red=bpy.data.materials['Sandstone  |  oxblood']
    rose=bpy.data.materials['Sandstone  |  honey pink']
    transforms=[(-116,0,.12,pi/2),(116,0,.12,-pi/2)]
    for angle in [0,pi]:
        face(11.54,angle)
        for k in [-1,1]:
            x=k*7.51
            for z in [1.76,4.55,6.78,8.934,11.325,13.366,15.894,17.7]:
                rounds(z,[(.319,0),(.319,.114)],pearl,12,x=x,y=-1.712)
            for u,mat in [(5.868,white),(6.177,pearl),(6.881,white)]:
                b(k*u,-1.924,1.59,.117,.13,17.271,mat)
            for j in range(25):
                flower(k*6.534,-1.998,2.05+j*.678,.205,pearl)
            for z in [14.203,14.472,15.31]:
                b(k*17,-.132,z,18.566,.357,.111,white if z<15 else rose)
            for xx in [11.88,20.36]:
                x=k*xx
                border(x,-.176,1.81,7.471,11.776,.065,pearl)
                for sign in [-1,1]:
                    b(x+sign*3.932,-.086,1.435,.237,.332,12.835,clay)
                    for z in [2.541,4.858,7.001,9.35,11.693,13.91]:
                        b(x+sign*3.944,-.198,z,.263,.219,.064,white)
                    flower(x+sign*2.274,-.168,11.544,.642,white)
                    flower(x+sign*2.274,-.192,11.544,.414,red)
                    flower(x+sign*2.274,-.206,11.544,.27,rose)
                for w,depth,mat in [(5.91,.18,pearl),(6.248,.153,rose),(6.498,.101,white)]:
                    p=arch(x,1.319,w,10.281+(w-5.872)/2,19)
                    q=arch(x,1.319,w+.19,10.381+(w-5.872)/2,19)
                    band(p,q,-depth,-depth,mat)
                    band(p,p,.01,-depth,red)
                for w,mat in [(4.125,rose),(4.484,white)]:
                    p=arch(x,1.321,w,8.188+(w-4.125)*.42,18)
                    q=arch(x,1.321,w+.185,8.264+(w-4.125)*.42,18)
                    band(p,q,2.705,2.705,mat)
                for j in range(-3,4):
                    b(x+j*.495,2.672,1.33,.079,.096,7.854-.671*abs(j*.495)**1.92,red)
                for j in range(1,6):
                    b(x,2.663,1.323+j,3.945,.103,.09,rose)
                b(x,-.428,14.392,8.26,.557,.207,white)
                b(x,-.383,14.264,8.26,.528,.16,rose)
                for e in range(-7,8):
                    b(x+.518*e,-.167,13.884,.114,.685,.42,red)
            for j in range(21):
                x=(8.116+.847*j)*k
                p=arch(x,14.61,.539,.664,7,True)
                q=arch(x,14.61,.722,.768,7,True)
                band(p,q,-.381,-.381,pearl)
                line(p[::-1],-.355,red)
        for z,w,d,h,m in [(19.811,15.23,.48,.21,rose),(19.597,15.59,.632,.214,pearl),(19.323,15.41,.51,.37,red)]:
            b(0,-1.87,z,w,d,h,m)
        zig(-7.58,7.58,-2.145,19.332,.109,38,cream)
        for w,depth,mat in [(11.284,2.147,pearl),(11.517,2.071,red),(11.878,2.008,white)]:
            p=arch(0,1.32,w,15.552+(w-11.23)/2,28)
            q=arch(0,1.32,w+.18,15.662+(w-11.23)/2,28)
            band(p,q,-depth,-depth,mat)
            band(p,p,-1.86,-depth,rose)
        for i in [-1,1]:
            flower(4.239*i,-2.137,15.593,1.055,cream)
            flower(4.239*i,-2.157,15.593,.862,red)
            flower(4.239*i,-2.164,15.593,.571,rose)
            flower(4.239*i,-2.188,15.593,.308,white)
    for a in [pi/2,-pi/2]:
        face(29,a)
        for j in [-1,0,1]:
            x=j*6.34
            border(x,-.153,1.95,5.761,11.773,.068,pearl,.118)
            for sign in [-1,1]:
                flower(x+sign*1.674,-.281,11.455,.473,white)
                flower(x+sign*1.674,-.292,11.455,.322,red)
                flower(x+sign*1.674,-.316,11.455,.183,white)
            for w,depth,mat in [(4.936,.317,pearl),(5.24,.286,rose)]:
                p=arch(x,1.831,w,9.933+(w-4.91)/2,16)
                q=arch(x,1.831,w+.153,10.036+(w-4.91)/2,16)
                band(p,q,-depth,-depth,mat)
                band(p,p,-.14,-depth,red)
            for w,depth,mat in [(3.46,.331,rose),(3.775,.27,white)]:
                p=arch(x,1.876,w,7.344+(w-3.46)/2,14)
                q=arch(x,1.876,w+.145,7.405+(w-3.46)/2,14)
                band(p,q,-depth,-depth,mat)
            for j in range(-3,4):
                b(x+j*.456,-.282,1.877,.08,.092,6.943-.833*abs(j*.456)**1.833,red)
            for j in range(1,6):b(x,-.312,1.877+j*.932,3.35,.063,.096,rose)
        b(0,-.12,14.125,18.876,.661,.241,white)
        b(0,-.142,14.34,18.876,.455,.371,red)
        zig(-9.165,9.165,-.384,14.423,.088,43,pearl)
        b(0,-.077,14.702,18.785,.314,.68,clay)
        for j in range(-9,10):
            b(j*.989,-.059,15.366,.62,.26,.327,red)
            p=arch(j*.989,14.785,.61,.521,7,True)
            q=arch(j*.989,14.785,.806,.585,7,True)
            band(p,q,-.264,-.264,pearl)
        for j in range(-16,17):
            b(j*.524,-.153,13.691,.125,.606,.443,red)
    for s in [-1,1]:
        for t in [-1,1]:
            X=28.23*s;Y=10.45*t
            stone.frame(X,Y)
            for z,h,rad,mat in [(2.6,.17,2.58,white),(3.11,.077,2.519,pearl),(6.924,.113,2.638,white),(7.773,.15,2.591,pearl),(13.528,.107,2.577,pearl),(15.168,.22,2.70,white),(15.422,.141,2.61,rose),(18.669,.089,2.304,pearl)]:
                disc(rad,z,h,mat,8)
            for j in range(8):
                a=j*pi/4+pi/8
                stone.frame(X+2.33*sin(a),Y-2.33*cos(a),a)
                for z in [3.35,8.213]:
                    border(0,-.012,z,1.716,4.022,.083,white,.041)
                    p=arch(0,z+.127,1.188,3.443,11,True)
                    q=arch(0,z+.127,1.389,3.566,11,True)
                    band(p,q,-.091,-.091,rose)
                    line(p[::-1],-.067,red)
                zig(-.92,.92,-.067,14.592,.131,4,pearl)
                stone.frame(X+1.746*sin(j*pi/4),Y-1.746*cos(j*pi/4),j*pi/4)
                stone.fanned(0,0,16.491,1.109,2.403,clay,pearl)
    for j in [-1,0,1]:
        r=7.05 if j==0 else 5.72
        stone.frame(j*16.82,0)
        for z,h,rad,mat in [(15.497,.115,.966,rose),(15.844,.105,.959,pearl),(16.482,.185,.972,rose),(17.503,.143,.975,pearl)]:
            disc(rad*r,z,h,mat,72)
        decorative_band(r*.973,16.005,.14,49,pearl)
    repeat(finish('Masjid and jawab   |   two-tone dado, jalis and roof crenellations'),transforms)
