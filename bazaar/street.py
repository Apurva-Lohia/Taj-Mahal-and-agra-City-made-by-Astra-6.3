"""Taj Ganj bazaar • 17th century interpretation for a street level camera.
Form after https://www.tajmahal.gov.in/outlying-building.aspx and
https://www.archnet.org/sites/1559. Shop modules and ground treatment are
reconstructed, using the cusped verandahs, small hujras, stone chhajjas
and carved brackets that survive on the adjacent bazaar streets.
Coordinates metres, Z up, street runs north. Self-contained materials.
"""
import math
from mathutils import Vector, noise
import bpy
from math import sin,cos,atan2,hypot,sqrt,pi,tau
from random import Random

def stone_shader(name,hexcode,tint=.23,roughness=.56,pore=.0012,veining=False,metal=0):
    m=bpy.data.materials.new('Ganj  /  '+name)
    m.use_nodes=True
    color=[((int(hexcode[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)]
    m.diffuse_color=(*color,1.)
    tree=m.node_tree;new=tree.nodes.new;wire=tree.links.new;bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Metallic'].default_value=metal
    def add(kind,x,y):
        n=new('ShaderNode'+kind);n.location=x,y;return n
    def op(op,a,b,x,y):
        n=add('Math',x,y);n.operation=op;wire(a,n.inputs[0])
        if isinstance(b,(float,int)):n.inputs[1].default_value=b
        else:wire(b,n.inputs[1])
        return n.outputs[0]
    def noise(p,scale,x,y,detail=4,rough=.63):
        n=add('TexNoise',x,y)
        wire(p,n.inputs[0]);n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=rough
        return n.outputs[0]
    point=add('NewGeometry',-1730,640).outputs['Position']
    warp=add('VectorMath',-1510,660);warp.operation='MULTIPLY'
    warp.inputs[1].default_value=(.77,.74,1.94 if not veining else 1.37)
    wire(point,warp.inputs[0])
    bed=noise(warp.outputs[0],1.39,-1240,970,5.3,.68)
    size=noise(point,19.4,-1240,507,4.3,.72)
    detail=noise(point,142,-1240,94,2.8,.642)
    grain=op('ADD',op('MULTIPLY',bed,.704,-998,986),op('MULTIPLY',size,.296,-998,735),-751,946)
    ramp=add('ValToRGB',-523,953);wire(grain,ramp.inputs[0])
    stops=[(.28,-1),(.421,-.32),(.648,.577),(.78,.786)]
    if veining:
        stops=[(.277,-.3),(.371,-.06),(.408,-1.22),(.425,.08),(.757,.432)]
    for i,(p,k) in enumerate(stops):
        e=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(p)
        e.position=p;e.color=tuple(c*(1+k*tint*t) for c,t in zip(color,[.87,1,1.16]))+(1,)
    wire(ramp.outputs[0],bs.inputs[0])
    if pore>.0011:
        # Mineral striations and porous bands from the original sandstone bedding.
        finer=add('VectorMath',-1490,-387);finer.operation='MULTIPLY'
        finer.inputs[1].default_value=(1.27,1.19,4.682)
        wire(point,finer.inputs[0])
        layers=noise(finer.outputs[0],4.373,-1222,-321,4.8,.672)
        mix=add('MixRGB',-231,1245);mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=.389
        wire(ramp.outputs[0],mix.inputs[1])
        tone=add('ValToRGB',-772,-262)
        tone.color_ramp.elements[0].position=.366
        tone.color_ramp.elements[0].color=(.36,.31,.266,1)
        tone.color_ramp.elements[1].position=.656
        tone.color_ramp.elements[1].color=(1.48,1.549,1.66,1)
        wire(layers,tone.inputs[0]);wire(tone.outputs[0],mix.inputs[2]);wire(mix.outputs[0],bs.inputs[0])
    # Broad rubbing on the bed and pits are separate bump scales.
    relief=op('ADD',op('MULTIPLY',size,.74,-993,463),op('MULTIPLY',detail,.26,-996,201),-773,401)
    bumps=add('Bump',-502,123);wire(relief,bumps.inputs['Height'])
    bumps.inputs['Strength'].default_value=.626;bumps.inputs['Distance'].default_value=pore
    wire(bumps.outputs[0],bs.inputs['Normal'])
    gloss=add('MapRange',-507,575)
    wire(size,gloss.inputs[0]);gloss.inputs['From Min'].default_value=.29;gloss.inputs['From Max'].default_value=.72
    gloss.inputs['To Min'].default_value=roughness-.105;gloss.inputs['To Max'].default_value=roughness+.12
    wire(gloss.outputs[0],bs.inputs['Roughness'])
    bs.location=(-38,805);tree.nodes.get('Material Output').location=(271,783)
    return m

def arch(r=2.59,rise=3.15,spring=3.14,bottom=-.025,n=52):
    # Pointed four-centred profile. Its crown forms a crisp arris, the shoulder a tangent.
    half=[]
    for i in range(n+1):
        u=i/n
        half.append((r*(1-1.319*u*u+.319*u*u*u),spring+rise*(1.798*u-1.443*u*u+.645*u*u*u)))
    return [(-r,bottom)]+[(-u,v) for u,v in half]+half[-2::-1]+[(r,bottom)]

def bevel_path(p,w):
    ans=[]
    for i,(x,z) in enumerate(p):
        x0,z0=p[max(0,i-1)];x1,z1=p[min(i+1,len(p)-1)]
        t=hypot(x1-x0,z1-z0) or 1.
        ans.append((x-w*(z1-z0)/t,z+w*(x1-x0)/t))
    return ans

def cubic(p0,p1,p2,p3,count=16):
    return [tuple((1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d for a,b,c,d in zip(p0,p1,p2,p3)) for t in [i/count for i in range(count+1)]]

class Builder:
    def __init__(self,col):
        self.collection=col
        self.clear()
        self.frame()
    def clear(self):
        self.verts=[];self.faces=[];self.materials={};self.mi=[];self.soft=[]
    def frame(self,x=0,y=0,a=0,z=0):
        self.origin=(x,y,z);self.c=cos(a);self.s=sin(a)
    def pos(self,p):
        x,y,z=p;xx,yy,zz=self.origin
        return (xx+x*self.c-y*self.s,yy+x*self.s+y*self.c,z+zz)
    def mesh(self,pts,faces,m,smooth=False):
        k=len(self.verts)
        self.verts.extend(self.pos(p) for p in pts)
        self.faces.extend(tuple(i+k for i in f) for f in faces)
        self.mi.extend([self.materials.setdefault(m,len(self.materials))]*len(faces))
        self.soft.extend([smooth]*len(faces))
    def strip(self,a,b,y,v,m,smooth=False):
        n=len(a)
        self.mesh([(x,y,z) for x,z in a]+[(x,v,z) for x,z in b],[(i,i+1,i+n+1,i+n) for i in range(n-1)],m,smooth)
    def tile(self,p,y,m):
        self.mesh([(x,y,z) for x,z in p],[tuple(range(len(p)))],m)
    def panel(self,x,y,z,w,h,m):
        self.tile([(x-w/2,z),(x+w/2,z),(x+w/2,z+h),(x-w/2,z+h)],y,m)
    def border(self,x,y,z,w,h,width,m):
        def p(t):
            a=w/2-t
            return [(x-a,z+t),(x+a,z+t),(x+a,z+h-t),(x-a,z+h-t),(x-a,z+t)]
        self.strip(p(0),p(width),y,y,m)
    def box(self,x,y,z,w,d,h,m):
        self.mesh([(x+u*w/2,y+v*d/2,k) for k in [z,z+h] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],
                  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def slab(self,x,y,z,w,h,d,m,bevel=.005):
        # Front plane y; the bevel catches grazing light. Back is concealed by the mortar.
        def path(t):
            a=w*.5-t
            return [(x-a,z+t),(x+a,z+t),(x+a,z+h-t),(x-a,z+h-t),(x-a,z+t)]
        self.strip(path(0),path(0),y+d,y+bevel,m)
        self.strip(path(0),path(bevel),y+bevel,y,m)
        self.tile(path(bevel)[:-1],y,m)
    def mould(self,p,pairs,m,smooth=True):
        a,b=pairs[0]
        for u,v in pairs[1:]:
            self.strip(bevel_path(p,a),bevel_path(p,u),b,v,m,smooth)
            a,b=u,v
    def ribbon(self,p,y,wd,m):
        self.strip(bevel_path(p,-wd/2),bevel_path(p,wd/2),y,y,m)
    def tube(self,p,y,r,m,n=8):
        # A continuous half-round moulding sunk in the substrate along a planar path.
        self.mould(p,[(r*cos(pi*i/n),y-r*sin(pi*i/n)) for i in range(n+1)],m)
    def finish(self,name):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts,[],self.faces)
        for mat in self.materials:mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index',self.mi)
        mesh.polygons.foreach_set('use_smooth',self.soft)
        mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        self.collection.objects.link(obj)
        self.clear()
        return obj


def add_street():
    c=bpy.data.collections.new('Taj Ganj   |   South bazaar')
    bpy.context.scene.collection.children.link(c)
    c['Interpretation']='Reconstructed 5 m shop modules, fitted to the walking route. Geometric trim, no simulated script. Native frames 985–1200.'
    g=Builder(c)
    rng=Random(1651)
    S=[stone_shader('Sikri sandstone %02d'%(i+1),col,.53,.567,.0023) for i,col in enumerate(['9a4935','a9583f','a4533c','9a4634','b0573d','9f4636','ac4f38'])]
    red=stone_shader('Burnished sandstone','8e3627',.475,.492,.0016)
    rose=stone_shader('Relief  /  pink sandstone','ca7054',.349,.537,.00168)
    ochre=stone_shader('Relief  /  worn arris','c08460',.329,.51,.00121)
    black=stone_shader('Basalt  /  plinth','532f29',.523,.431,.00164)
    joint=stone_shader('Deep mortar','4d2e29',.568,.69,.00265)
    iv=stone_shader('Makrana white marble','efe6cd',.221,.345,.00042,True)
    pearl=stone_shader('Intrados white marble','d9ccad',.263,.421,.00061,True)
    chalk=stone_shader('Limewash  /  mouldwork','e7cfb1',.298,.623,.00105)
    ink=stone_shader('Black schist','322827',.24,.343,.00059)
    green=stone_shader('Jasper leaf','344436',.29,.312,.00037,True)
    carnelian=stone_shader('Poppy  /  carnelian','a63222',.332,.29,.00024,True)
    umber=stone_shader('Red agate','773125',.296,.32,.00031,True)
    honey=stone_shader('Yellow jasper','e29a42',.22,.275,.00041,True)
    def pick():return rng.choice(S)
    strip,panel,tile,border,box,finish,slab,frame,ribbon,tube=g.strip,g.panel,g.tile,g.border,g.box,g.finish,g.slab,g.frame,g.ribbon,g.tube

    def blossom(x,z,y,r,a=0,n=8,palette=None):
        petal,mid,center=(carnelian,umber,honey) if palette is None else palette
        for j in range(n):
            ang=a+j*tau/n;curve=[]
            for k in [0,.24,.62,.81,1]:
                t=k
                w=r*(.23+.74*t)
                alpha=(.066+.934*sin(t*pi)**.68)*pi/n
                curve.append((x+w*cos(ang-alpha),z+w*sin(ang-alpha)))
            for t in [.81,.62,.24,0]:
                w=r*(.23+.74*t)
                alpha=(.066+.934*sin(t*pi)**.68)*pi/n
                curve.append((x+w*cos(ang+alpha),z+w*sin(ang+alpha)))
            tile(curve,y,petal if j%2 else mid)
        tile([(x+r*.26*cos(a+j*pi/6),z+r*.26*sin(a+j*pi/6)) for j in range(12)],y-.0009,center)
    def bud(x,z,y,l,a,m):
        # Pointed, curved leaves, with a slightly lighter interior stroke.
        def rot(t,v):return (x+l*(t*cos(a)-v*sin(a)),z+l*(t*sin(a)+v*cos(a)))
        p=cubic(rot(0,0),rot(.22,.226),rot(.68,.185),rot(1,.042),6)
        q=cubic(rot(0,0),rot(.268,-.155),rot(.661,-.232),rot(1,.042),6)
        strip(p,q,y,y,m)
        if l>.082:
            ribbon(cubic(rot(.07,0),rot(.336,.018),rot(.657,-.026),rot(.878,.036),6),y-.00057,.0042,pearl if m==green else rose)
    def floral_vine(p,y,k=.18):
        ribbon(p,y,.013*k/.16,green)
        for j in [4,9,15,22,29]:
            if j>=len(p)-1:break
            x,z=p[j];a=atan2(p[j+1][1]-z,p[j+1][0]-x)
            for s in [-1,1]:
                bud(x,z,y-.0007,k*(.75 if s==1 else .9),a+s*.97,green)
                if s==1 and j%2==1:
                    t=a+1.321;xx=x+k*1.292*cos(t);zz=z+k*1.292*sin(t)
                    ribbon([(x,z),(xx,zz)],y-.00092,.009,green)
                    blossom(xx,zz,y-.0014,k*.35,t,6)
        blossom(*p[-1],y-.001,.737*k,pi/8)
    def roundel(x,z,y,r):
        def ring(a,b,c,n,m,tilt=0):
            p=[(x+r*(a if j%2 else b)*cos(j*pi/n+tilt),z+r*(a if j%2 else b)*sin(j*pi/n+tilt)) for j in range(2*n+1)]
            q=[(x+(u-x)*c,z+(v-z)*c) for u,v in p]
            strip(p,q,y-.0014,y-.0014,m)
        ring(.767,1,.924,12,green)
        ring(.67,.87,.944,12,carnelian)
        for j in range(12):
            t=j*pi/6
            bud(x+.333*r*cos(t),z+.333*r*sin(t),y-.002,r*.422,t,green if j%2 else umber)
        blossom(x,z,y-.004,r*.38,pi/6,8)

    rg=rng.uniform;choose=rng.choice
    def color(name,hexcode,r=.57,met=0,fuzz=0):
        m=bpy.data.materials.new('Taj Ganj   |   '+name)
        m.use_nodes=True
        co=tuple(((int(hexcode[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
        m.diffuse_color=(*co,1)
        bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(*co,1)
        bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=met
        if fuzz:bs.inputs['Sheen Weight'].default_value=fuzz
        return m
    brass=stone_shader('Hammered brass','c28c3f',.36,.363,.0008,False,.94)
    iron=color('Blackened iron','362c28',.5,.72)
    jute=stone_shader('Hemp fibre','ab865b',.533,.79,.0015)
    jute2=stone_shader('Hemp cord','685036',.53,.78,.0015)
    wood=[]
    for i,col in enumerate(('542f1c','754322','8b5733','a2754c','422920')):
        m=stone_shader('Oiled hardwood  %s'%(i+1),col,.79,.539,.00141)
        for n in m.node_tree.nodes:
            if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='MULTIPLY':
                n.inputs[1].default_value=(9.74,7.97,.657)
        wood.append(m)
    lime=[stone_shader('Burnished lime  '+k,k,.503,.67,.0021) for k in ('d2aa7f','ceb58f','c3b79f','ddc69f','ce8659')]
    darkest=color('Recess shadow','251e1a')
    gravel=[color('Worn earth  '+k,k,.84) for k in ('bca282','a38664','9e775b','937257','ae8863','967c62','684632','c3ad86')]
    cobble=[stone_shader('Road flags  '+k,k,.538,.71,.0038) for k in ('b89673','b98864','9c7056','bc875e','a57758','be9072','bb855e')]
    straw=[color('Chaff  '+k,k,.86) for k in ('b68d45','c9a65f','d5bd83','916e49')]
    def soil_material():
        m=stone_shader('Worn tracks • sandy silt','b99a75',.777,.804,.0062)
        n=m.node_tree.nodes;link=m.node_tree.links.new
        bs=n.get('Principled BSDF')
        tc=n.new('ShaderNodeTexCoord');tc.location=(-1730,-891)
        cell=n.new('ShaderNodeTexVoronoi');cell.location=(-1480,-876)
        cell.inputs['Scale'].default_value=83
        link(tc.outputs['Object'],cell.inputs['Vector'])
        ramps=n.new('ShaderNodeValToRGB');ramps.location=(-1107,-883)
        e=ramps.color_ramp.elements
        e[0].position=.17;e[0].color=(1.157,1.15,1.11,1)
        e[1].position=.746;e[1].color=(.71,.67,.64,1)
        link(cell.outputs['Distance'],ramps.inputs['Fac'])
        blend=n.new('ShaderNodeMixRGB');blend.location=(-315,-728)
        blend.blend_type='MULTIPLY';blend.inputs[0].default_value=.56
        link(bs.inputs['Base Color'].links[0].from_socket,blend.inputs[1])
        link(ramps.outputs[0],blend.inputs[2])
        link(blend.outputs[0],bs.inputs['Base Color'])
        bump=n.new('ShaderNodeBump');bump.location=(-345,-1062)
        link(cell.outputs['Distance'],bump.inputs['Height'])
        bump.inputs['Strength'].default_value=.298;bump.inputs['Distance'].default_value=.0023
        link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal']);link(bump.outputs['Normal'],bs.inputs['Normal'])
        return m
    soil=soil_material()
    def rod(p,q,r,m,n=8,r2=None):
        u=Vector(p);v=Vector(q);d=(v-u).normalized()
        if (v-u).length<.00003:return
        a=d.cross(Vector((0,0,1) if abs(d.z)<.91 else (1,0,0))).normalized()
        b=d.cross(a).normalized()
        vs=[tuple(point+(a*cos(tau*j/n)+b*sin(tau*j/n))*rr) for point,rr in ((u,r),(v,r if r2 is None else r2)) for j in range(n)]
        fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        fs+=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        g.mesh(vs,fs,m)
    def rope(p,q,sag,m,r=.009,k=16):
        prev=p
        for j in range(1,k+1):
            f=j/k
            v=tuple(a*(1-f)+b*f-(4*sag*f*(1-f) if i==2 else 0) for i,(a,b) in enumerate(zip(p,q)))
            rod(prev,v,r,m,6)
            prev=v
    def lathe(x,y,z,profile,m,n=16,smooth=True):
        vs=[];fs=[]
        for j,(h,r) in enumerate(profile):
            for i in range(n):
                a=(i+.5)*tau/n
                vs.append((x+r*cos(a),y+r*sin(a),z+h))
                if j:
                    u=(j-1)*n+i;v=(j-1)*n+(i+1)%n
                    fs.append((u,v,v+n,u+n))
        g.mesh(vs,fs,m,smooth)
    def eased(name,t=.005,count=2):
        obj=finish(name)
        b=obj.modifiers.new('Worn arrises','BEVEL')
        b.width=t;b.segments=count;b.limit_method='ANGLE';b.harden_normals=True
        return obj
    # Real ground relief. Fine channels strengthen a diagonal sun and leave
    # the middle of the road hard-packed, with loose gravel towards the edges.
    def ground(x,y):
        unworn=noise.noise(Vector((x*1.1,y*.89,.628)),noise_basis='PERLIN_ORIGINAL')
        b=.0046*unworn+.0033*sin(7*x+.59*y)*sin(.671*y+2.881*x)+.0025*sin(1.715*x+1.192*y)
        if abs(x)>3.43:return b*.34
        for j in (-1,1):
            dx=x-j*.798-.245*sin(y*.214+.3)
            b-=.0116*math.exp(-dx*dx/.017)
            b+=.0034*math.exp(-((abs(dx)-.134)/.071)**2)
        return b
    frame()
    def terrain(x0,x1,y0,y1,n,k):
        pts=[];faces=[]
        for j in range(k+1):
            y=y0+(y1-y0)*j/k
            for i in range(n+1):
                x=x0+(x1-x0)*i/n
                pts.append((x,y,ground(x,y)))
                if i*j:
                    l=len(pts)-1
                    faces.append((l-n-2,l-n-1,l,l-1))
        g.mesh(pts,faces,soil,True)
    terrain(-4.5,4.5,-6,22,148,389)
    terrain(-4.5,4.5,22,63,148,135)
    box(0,29,-.147,72,74,.12,soil)
    finish('01   |   Alluvial earth and cart tracks')
    # Irregular kerb and sunken rectangular stone pavers, under the stalls.
    for sign in (-1,1):
        for k in range(3):
            y=-6+rg(-.44,.44)
            while y<53:
                length=rg(.378,.867) if k==0 else rg(.547,1.105)
                x=sign*(4.014-.426*k)
                if k==2 and rng.random()<.39:
                    y+=length;continue
                if k==1 and rng.random()<.085:
                    y+=length;continue
                width=rg(.4,.412)
                z=rg(.002,.019)-.008*k
                pts=[]
                for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    u=x+i*width*.5+rg(-.006,.006)
                    v=y+length*(1+j)*.5-j*.006+rg(-.004,.004)
                    pts.append((u,v,z+rg(-.004,.004)))
                pts.extend([(u,v,-.048) for u,v,t in pts[:]])
                g.mesh(pts,[(0,1,2,3),(7,6,5,4)]+[((i+1)%4,i,i+4,(i+1)%4+4) for i in range(4)],choose(cobble))
                y+=length
    eased('02   |   Roadside paving and damaged flags',.0065)
    # Loose grit, shards, bits of straw and powder washed off the stones.
    for sign in (-1,1):
        for i in range(3650):
            y=rg(-1,31)
            if y>19 and rng.random()>.46:continue
            x=sign*(.02+3.344*rng.random()**.545)
            z=ground(x,y)
            if i%7==0:
                t=rg(-pi,pi)
                l=rg(.027,.126)
                a=cos(t);b=sin(t)
                g.mesh([(x,y,z+.002),(x+.004*b,y-.004*a,z+.003),(x+l*a,y+l*b,z+.005),(x+l*a-.004*b,y+l*b+.004*a,z+.003)],[(0,1,2,3)],choose(straw))
                continue
            r=rg(.003,.008)+rng.random()**4*.026
            h=r*rg(.311,.695)
            pts=[(x+r*rg(.56,1.12)*cos(tau*j/5),y+r*.846*sin(tau*j/5),z-.003) for j in range(5)]
            pts+= [(x+(u-x)*rg(.41,.694),y+(v-y)*.66,z+rg(.53,1.14)*h) for u,v,w in pts[:]]
            g.mesh(pts,[(j,(j+1)%5,(j+1)%5+5,j+5) for j in range(5)]+[(5,6,7,8,9)],choose(gravel))
    finish('03   |   Gravel, flakes of stone and chaff')
    # The open colonnade fronts the individual hujras. A local frame for
    # each bay makes the surviving cadence compatible with the stall layout.
    def cusps(rad,base,rise,a=0,steps=99):
        p=[]
        for i in range(steps+1):
            t=pi*i/steps
            u=cos(t);v=sin(t)
            # Nine rounded lobes, pointed at the joins
            f=(abs(sin(9*t))**.723-.678)*.157
            p.append((-(rad+a+f)*u,base+(rise+a+f)*v*(1-.207*abs(u))))
        return p
    def archbay(m,v):
        p=cusps(2.204,2.263,1.426)
        y=-.008
        strip(p,[(x,3.941) for x,z in p],y,y,m)
        strip([(x,3.941) for x,z in p],p,.439,.439,m)
        strip(p,p,.44,y,rose)
        for a in (-1,1):
            box(a*2.298,.2155,2.263,.404,.447,1.678,m)
        for r,d,t,ma in [(.026,.035,.023,v),(.064,.063,.044,rose),(.112,.017,.018,iv),(.178,.019,.024,rose)]:
            q=cusps(2.204,2.263,1.426,r)
            b=cusps(2.204,2.263,1.426,r+t)
            strip(q,b,-d,-d,ma)
            strip(q,q,y,-d,red)
            strip(b,b,-d,y,ma)
        for a in (-1,1):
            for z,h,m1,d in [(2.015,.067,rose,.376),(2.082,.034,black,.413),(2.116,.076,m,.481),(2.192,.083,rose,.568)]:
                box(a*2.5,.219,z,d,d,h,m1)
            # A sandstone rosette with a recessed core.
            x=1.876*a
            for rr,mm,d in [(.217,v,.012),(.164,rose,.019),(.105,m,.023)]:
                tile([(x+rr*cos(j*tau/12),3.612+rr*sin(j*tau/12)) for j in range(12)],-d,mm)
            blossom(x,3.612,-.026,.118,0,10,(iv,iv,umber))
        for z,h,d,m1 in [(3.911,.059,.014,red),(3.97,.11,.033,m),(4.08,.107,.068,v),
                           (4.188,.114,.042,m),(4.302,.065,.01,v),(4.365,.042,.035,rose)]:
            box(0,.297-d,z,5,.619,h,m1)
        for i in range(-4,5):
            box(i*.532,-.038,4.003,.173,.098,.083,rose)
        # Sandstone rain ledge, with exposed sloped edges and drip course.
        for i in range(8):
            x0=-2.5+i*.625+.002;x1=x0+.621
            top=[(x0,-.666,3.892),(x1,-.666,3.892),(x1,.034,4.024),(x0,.034,4.024)]
            low=[(x,y,z-.073) for x,y,z in top]
            g.mesh(top+low,[(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)],pick())
        for i in range(-2,3):
            x=i*1.126
            outline=[(0,3.913),(-.56,3.822),(-.56,3.768),(-.451,3.735),(-.406,3.746),(-.371,3.795),
                     (-.294,3.799),(-.24,3.747),(-.201,3.667),(-.154,3.571),(-.104,3.535),(.026,3.53)]
            if i==0:continue
            vs=[(x+q,y,z) for q in (-.065,.065) for y,z in outline]
            n=len(outline)
            fs=[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
            g.mesh(vs,fs,v)
            for dx in (-.068,.068):
                rod((x+dx,-.437,3.785),(x+dx*1.111,-.437,3.785),.033,rose,12)
    def pillar(x,m):
        box(x,.193,.21,.532,.482,.122,black)
        box(x,.193,.332,.446,.451,.108,m)
        lathe(x,.193,.44,[(0,.262),(.039,.262),(.083,.191),(.142,.186),(.158,.214),(.193,.218),(.227,.163),(.271,.143),
                           (1.161,.127),(1.197,.141),(1.256,.138),(1.284,.17),(1.339,.168),(1.393,.207),(1.441,.23),(1.463,.238),(1.578,.27)],m,12,False)
        for z,r,h,ma in [(.487,.242,.017,rose),(.591,.221,.024,rose),(.659,.166,.017,black),(1.729,.175,.015,iv),(1.811,.203,.017,rose)]:
            lathe(x,.193,z,[(0,r),(h,r)],ma,16)
        for j in range(12):
            a=j*tau/12
            rod((x+.144*cos(a),.193+.144*sin(a),1.676),(x+.232*cos(a),.193+.232*sin(a),1.897),.021,rose,6,.037)
    def wooddoor(x,y,w,h,z,m,closed):
        # Framed lintel and planked shutters. Real recesses remain dark
        # through the half-open gaps between the leaves.
        for side in (-1,1):
            box(x+side*(w*.5+.079),y,z,.161,.235,h,m)
            box(x+side*(w*.5+.029),y-.137,z,.045,.05,h,wood[2])
            box(x+side*(w*.5+.137),y-.132,z,.037,.052,h,wood[3])
        box(x,y,z+h,w+.54,.279,.186,m)
        box(x,y-.112,z+h+.137,w+.63,.157,.075,wood[3])
        box(x,y+.369,z,w+.019,.04,h,darkest)
        # recessed panel above the lintel, ventilated with a wooden grid
        box(x,y,z+h+.252,w*.753,.044,.331,darkest)
        for i in range(-8,9):box(x+i*w*.042,y-.039,z+h+.249,.03,.072,.343,m)
        for j in range(3):box(x,y-.068,z+h+.244+j*.159,w*.757,.069,.034,m)
        for sign in (-1,1):
            angle=rg(.31,.91) if not closed else 0
            a=x+sign*w*.5
            def pt(u,v,zz):return a-sign*u*cos(angle)+sign*v*sin(angle),y+u*sin(angle)+v*cos(angle),zz
            n=max(4,round(.5*w/.126))
            for j in range(n):
                u0=j*w/(2*n);u1=u0+w/(2*n)-.004
                g.mesh([pt(u,v,t) for t in (z+.019,z+h-.012) for u,v in ((u0,-.058),(u1,-.058),(u1,.016),(u0,.016))],
                       [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],choose(wood[:3]))
            for t in (.139,h*.462,h-.143):
                rod(pt(0,-.108,z+t),pt(w*.5,-.108,z+t),.066,m,4)
                for j in range(6):rod(pt(j*w/12+.027,-.138,z+t),pt(j*w/12+.027,-.167,z+t),.018,iron,8)
            for j in range(12):
                t=tau*j/12
                rod(pt(.5*w-.14+.064*cos(t),-.153,z+.96+.071*sin(t)),pt(.5*w-.14+.064*cos(t+pi/6),-.153,z+.96+.071*sin(t+pi/6)),.012,brass)
    def shop(i,s):
        frame(4.545*s,i*5,-s*pi/2)
        m=choose([*S,*S,ochre,red]);v=choose([m,m,red,ochre,umber]);l=choose(lime)
        archbay(m,v)
        pillar(-2.5,m)
        if (i,s) in [(-1,1),(5,1),(6,-1),(10,-1)]:pillar(2.5,m)
        # Lined stone plinth and foundation joints
        box(0,1.677,-.051,5,3.824,.238,joint)
        for k in range(8):
            x=-2.5+.625*(k+.5)
            slab(x,-.286,.001,.621,.134,.209,pick(),.011)
            box(x,1.606,.134,.623,3.804,.075,pick())
        box(0,1.978,4.052,5,3.732,.216,v)
        box(0,1.981,3.991,5,3.658,.065,choose(lime))
        for j in range(-5,6):
            box(j*.435,1.992,3.842,.131,3.309,.163,wood[0])
        # Windowless storage cells behind the arcade.
        box(0,3.691,.203,5.016,.269,3.842,l)
        box(-2.484,3.016,.2,.251,1.551,3.81,l)
        box(2.484,3.016,.2,.251,1.551,3.81,l)
        for x in (-2.446,2.446):
            box(x,2.261,.2,.321,.255,3.794,m)
            box(x,2.255,.2,.399,.33,.41,v)
        wooddoor(rg(-.384,.308),3.157,rg(1.58,2.256),rg(2.044,2.427),.225,choose(wood[:3]),rng.random()<.23)
        for sign in (-1,1):
            x=1.942*sign
            # Built-in lamp cupboard and earthenware inside.
            box(x,3.464,.976,.568,.089,1.164,black)
            panel(x,3.416,1.026,.452,1.036,darkest)
            for z in (1.008,1.54,2.061):box(x,3.351,z,.589,.303,.05,v)
            for z in (1.059,1.593):
                lathe(x+rg(-.103,.103),3.324,z,[(0,.06),(.028,.074),(.119,.13),(.154,.129),(.224,.077),(.24,.052),(.294,.056),(.3,.066),(.32,.065),(.316,.034)],choose((brass,ochre,red,m)),14)
        # A few irregularities in the skyline, short parapets and scuppers.
        if i%4!=2:
            h=choose((.177,.318,.251,.421))
            for j in range(5):
                slab(-2+j,.364,4.267,.997,h,.341,l,.011)
                box(-2+j,.476,4.253+h,.997,.395,.057,m)
        for u in (-1.69,1.69):
            rod((u,.376,4.331),(u,-.538,4.141),.059,m,8)
            rod((u,-.539,4.141),(u,-.548,4.139),.048,darkest,8)
        finish('04   |   Arcade '+('east' if s>0 else 'west')+' • bay %02d'%(i+2))
    for s in (-1,1):
        for i in range(-1,11):
            if (s,i) in [(1,4),(-1,7)]:continue
            shop(i,s)
    frame()
    # Hand-dyed woven cotton. A translucent lobe transmits the warm light
    # through the cloth. Noise follows the fabric via generated coordinates.
    def cotton(name,hexcode,weight):
        m=color(name,hexcode,.718,0,.213)
        t=m.node_tree;new=t.nodes.new;link=t.links.new
        bs=t.nodes.get('Principled BSDF')
        co=tuple(bs.inputs['Base Color'].default_value)[:3]
        bs.inputs['Specular IOR Level'].default_value=.275
        tc=new('ShaderNodeTexCoord');tc.location=(-1140,80)
        dye=new('ShaderNodeTexNoise');dye.location=(-894,215)
        dye.inputs['Scale'].default_value=6.14;dye.inputs['Detail'].default_value=6.15
        dye.inputs['Roughness'].default_value=.707
        link(tc.outputs['Generated'],dye.inputs['Vector'])
        ramp=new('ShaderNodeValToRGB');ramp.location=(-594,224)
        e=ramp.color_ramp.elements
        e[0].color=(*(v*.562 for v in co),1);e[0].position=.306
        e[1].color=(*(v*1.418 for v in co),1);e[1].position=.696
        link(dye.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs[0])
        no=new('ShaderNodeTexNoise');no.location=(-834,-156)
        no.inputs['Scale'].default_value=277;no.inputs['Detail'].default_value=2
        link(tc.outputs['Generated'],no.inputs['Vector'])
        bump=new('ShaderNodeBump');bump.location=(-518,-130)
        bump.inputs['Distance'].default_value=.00091;bump.inputs['Strength'].default_value=.36
        link(no.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        translucent=new('ShaderNodeBsdfTranslucent');translucent.location=(-28,-317)
        link(ramp.outputs[0],translucent.inputs[0])
        mix=new('ShaderNodeMixShader');mix.location=(368,117)
        mix.inputs[0].default_value=weight
        link(bs.outputs[0],mix.inputs[1]);link(translucent.outputs[0],mix.inputs[2])
        dest=t.nodes.get('Material Output');dest.location=(622,117)
        link(mix.outputs[0],dest.inputs[0]);return m
    sand=cotton('Unbleached calico','d1ab7a',.38)
    ivory=cotton('Muslin','e5cda4',.39)
    gold=cotton('Turmeric','c78a34',.324)
    ruby=cotton('Madder red','9f3826',.246)
    rosecloth=cotton('Light lac','b86647',.319)
    indigo=cotton('Indigo','354957',.198)
    peacock=cotton('Indigo over yellow','316461',.227)
    crimson=cotton('Deep lac','732b2b',.226)
    purple=cotton('Plum','593c4c',.235)
    swatches=[(sand,ruby,ivory),(ivory,indigo,gold),(ruby,gold,ivory),(gold,ruby,sand),(rosecloth,crimson,sand),
              (peacock,ivory,gold),(crimson,sand,rosecloth),(indigo,ivory,ruby),(purple,gold,sand)]
    def clothmesh(label,cols,rows,point,pattern,palette,phase,frequency=1.0,animate=True):
        # shape 0 is static loaded sag, while 1 and 2 are orthogonal travelling
        # wind components. Boundary conditions are defined by each point map.
        def coordinates(state):
            return [g.pos(point(i/cols,j/rows,state)) for j in range(rows+1) for i in range(cols+1)]
        faces=[];mi=[]
        for j in range(rows):
            for i in range(cols):
                u=j*(cols+1)+i
                faces.append((u,u+1,u+cols+2,u+cols+1))
                mi.append(pattern(i,j,cols,rows))
        me=bpy.data.meshes.new(label);me.from_pydata(coordinates(0),[],faces)
        for mat in palette:me.materials.append(mat)
        me.polygons.foreach_set('material_index',mi)
        me.polygons.foreach_set('use_smooth',[True]*len(faces))
        me.update()
        o=bpy.data.objects.new(label,me);c.objects.link(o)
        if animate:
            o.shape_key_add(name='Rest tension',from_mix=False)
            for k in (1,2):
                kb=o.shape_key_add(name='Breeze '+str(k),from_mix=False)
                kb.slider_min=-1.2;kb.slider_max=1.2
                kb.data.foreach_set('co',[value for point3 in coordinates(k) for value in point3])
                for j in range(974,1220,5):
                    t=(j-985)/24
                    f=3.238*t*frequency+phase+.39*sin(t*2.49)
                    strength=.57+.213*sin(1.87*t+phase*.15)+.121*sin(.826*t+1.97)+.079*cos(4.918*t)
                    kb.value=strength*(sin(f) if k==1 else cos(f))
                    kb.keyframe_insert(data_path='value',frame=j)
            o.cycles.use_deform_motion=False
        return o
    def cloth_bay(s,bay,palette):
        frame(4.545*s,bay*5,-s*pi/2)
        h0=rg(3.32,3.74)
        h1=rg(2.618,2.917)
        aw=rg(2.017,2.148)
        front=-(4.545-rg(2.293,2.552))
        phase=rg(0,tau);style=rng.randrange(4)
        board=choose(wood[:4])
        # Two worn bamboo uprights with nodes, twine bindings and top pole.
        for a in (-1,1):
            x=a*aw
            dx=rg(-.068,.068);dy=rg(-.056,.056)
            rod((x+dx,front+dy,-.031),(x,front,h1+.164),.041,board,11,.032)
            for j in range(7):
                f=(j+.56)/7
                u=x+dx*(1-f);v=front+dy*(1-f)
                rod((u,v,h1*f),(u,v,h1*f+.024),.047-j*.0008,wood[2],11)
            for i in range(7):
                z=h1+rg(-.009,.009)+i*.012-.054
                lathe(x,front,z,[(0,.041),(.004,.048),(.012,.049),(.017,.042)],jute,9)
            for i in (-1,1):
                rod((x,front-.062,h1-.075*i),(x+.039*a,front+.047,h1+.066*i),.012,jute)
            rope((x,front,h1+.092),(x*1.11,-.121,h0+.135),.077,jute,.012,11)
            if bay<=3:
                rope((x,front,h1+.113),(x+.069,front-.073,h1-.247),.052,jute,.006)
                for k in range(4):
                    rod((x+.069,front-.073,h1-.246),(x+rg(.056,.093),front+rg(-.101,-.052),h1-rg(.27,.34)),.003,jute)
        rod((-aw-.141,front,h1),(aw+.141,front,h1),.035,board,12)
        rod((-2.366,-.145,h0),(2.366,-.145,h0),.036,wood[1],10)
        for a in (-1,1):rod((a*2.236,-.052,h0+.077),(a*2.236,-.16,h0-.101),.026,wood[1],8)
        finish('05   |   Canopy poles and lashings')
        def pattern(i,j,n,k):
            t=min(i,n-1-i)
            if t in (1,3):return 1
            if t==2:return 2
            if style==1 and (i%14 in (3,4)):return 1
            if style==2 and (i%11 in (3,)):return 2
            if style==3 and (i%17 in (9,10,11)):return 1
            if j in (1,k-3):return 2
            if j in (2,k-2):return 1
            return 0
        sag=rg(.117,.227)
        def cover(u,v,state):
            x=(2*u-1)*(aw+.065+.078*(1-v))
            y=-.136*(1-v)+front*v
            edge=sin(pi*v)
            load=sag*(.55+.61*sin(pi*u))
            ripple=.025*sin(u*51+v*3+phase)+.014*cos(89*u-5*v)+.009*cos(u*174+v*7)
            z=h0*(1-v)+h1*v+.042+(ripple-load)*edge
            if state:z+=edge*(.093*sin(phase+u*4.112-v*4.43+state*pi/2)+.038*sin(15.2*u+v*7.8+state*pi/2))
            return x,y,z
        near=bay<=5
        clothmesh('06   |   Dyed cotton canopy',84 if near else 42,24 if near else 14,cover,pattern,palette,phase,rg(.768,1.036),near)
        length=rg(.158,.263)
        def valance(u,v,state):
            x,y,z=cover(u,1,0)
            d=length*(.946+.137*sin(tau*10*u+phase)+.111*cos(4*u+phase))
            y+=-.043-.062*sin(3.171*v)+v*(.023*sin(83*u+phase)+.014*sin(126*u+4*v))
            z-=v*d
            if state:
                a=state*pi/2
                y+=v**1.59*(.092*sin(u*7.3+a)+.034*cos(u*31+v*2+a))
                z+=v**1.72*(.02*cos(14*u+a))
                x+=.028*v*sin(u*6+v*8+a)
            return x,y,z
        def edgeprint(i,j,n,k):
            if j in (k-1,k-3):return 1
            if j==k-2:return 2
            if (i%10 in (4,5)) and j in (3,4):return 2
            if (i%10 in (3,4,5,6)) and j in (2,3,4,5):return 1
            return pattern(i,j,n,k)
        clothmesh('07   |   Fluttering selvedge',120 if near else 60,10,valance,edgeprint,palette,phase+.15,rg(1.166,1.453),near)
    def swags(s,bay,count):
        # Goods above the arcade, draped from a cord under the beam. Pinning
        # is strongest at top. Weight gathers into tapering vertical folds.
        frame(s*4.545,5*bay,-s*pi/2)
        high=rg(2.814,3.116)
        back=rg(.339,.881)
        rod((-2.43,back,high),(2.43,back,high),.029,wood[0])
        for a in (-1,1):
            rope((a*2.422,back,high),(a*2.444,.136,3.638),.018,jute,.008,5)
            rope((a*2.41,back,high),(a*2.39,1.985,3.866),.124,jute,.008,9)
        finish('08   |   Timber cloth rails')
        start=-2.212+rg(.032,.137)
        for j in range(count):
            width=rg(.418,.73) if count<6 else rg(.348,.555)
            if j==count-1 and count<=4:start=1.368
            length=rg(.768,1.748) if count>=4 else rg(1.01,1.993)
            tint=swatches[(rng.randrange(9)+j)%len(swatches)]
            angle=rg(-.121,.121)
            phase=rg(0,tau)
            n1=rg(19,29)
            style=rng.randrange(5)
            def pattern(i,j,n,k):
                t=min(i,n-i-1);r=k-j-1
                if t in (0,2) or r in (0,3,7):return 1
                if t==1 or r==2:return 2
                if style==0 and j%9 in (3,4):return 1
                if style==1 and i%5==2:return 2
                if style==2 and (i+j)%11==3:return 1
                if style in (3,4):
                    # Offset rows of tiny lozenges in block-printed fabric.
                    u=(i+4*(j//9))%8
                    v=(j%9)
                    d=abs(u-4)+abs(v-4)
                    if d==2:return 1
                    if d==1:return 2
                return 0
            def hanging(u,v,state):
                fold=phase+n1*u+.63*sin(v*4.516+phase)+v*.975
                x=start+width*(u+.021*sin(fold))+angle*v*v
                y=back-.029-.033*sin(v*3.142)+(.033+.031*v)*sin(fold)+.018*cos(fold*2)+.009*sin(fold*3)
                z=high+.026-length*v-.016*sin(u*pi)-v*.023*cos(6.1*u+phase)
                if state:
                    a=phase+state*pi/2
                    x+=v*v*.044*sin(3.46*u-3*v+a)
                    y+=v**1.482*(.081*cos(4*u-2*v+a)+.013*sin(fold-5*v+a))
                    z+=v**2*.021*sin(u*7+v*3+a)
                return x,y,z
            near=bay<=5
            clothmesh('09   |   Lengths of block-printed cotton',36 if near else 19,45 if near else 22,
                      hanging,pattern,tint,phase,rg(.748,1.124),near)
            start+=width+rg(.027,.133)
    for s in (-1,1):
        for bay in range(10):
            if (s,bay) in [(1,4),(-1,7)]:continue
            if bay in ([0,1,2,4,5,7,9] if s<0 else [0,2,3,5,7,8]):
                code={(-1,1):0,(-1,2):2,(1,2):1,(1,3):3}.get((s,bay),choose([0,1,2,3,4,5,6,7]))
                cloth_bay(s,bay,swatches[code])
            if bay in (1,2,3,4,6,8) or rng.random()<.51:
                swags(s,bay,6 if (s,bay) in [(-1,2),(1,2)] else rng.randint(2,5))
    frame()

    # A short flight descends towards the southern entry. The distant portal
    # repeats the engaged guldastas of the pedestrian Sidhi Darwaza.
    frame(0,55)
    def doorway(x,depth,r,h,spring,b,cap,half,m,d,white=False):
        p=[(x+u,z) for u,z in arch(r,h,spring,b,32)]
        strip(p[1:-1],[(u,cap) for u,z in p[1:-1]],depth,depth,m)
        strip(p,p,depth+d,depth,red)
        for s in (-1,1):
            box(x+s*(half+r)/2,depth+d/2,b,half-r,d,cap-b,m)
        t=.079*r
        q=[(0,0),(.008,.032),(.089,.032),(.098,.014),(.192,.014),(.22,.01),(.32,.01),(.343,.033),(.372,.034),(.39,.013)]
        for i,((a,u),(b1,v)) in enumerate(zip(q,q[1:])):
            factor=min(1,r*.49)
            def layer(l):return [(x+xx,zz) for xx,zz in arch(r+l*factor,h+l*factor,spring,b,32)]
            strip(layer(a),layer(b1),depth-u*factor,depth-v*factor,
                ([iv,pearl,ink,iv,green,iv,ink,pearl,rose] if white else [red,rose,black,ochre,red,rose,iv,rose,red])[i])
    doorway(0,0,2.501,3.352,5.268,-.176,10.236,4.798,pick(),2.688,True)
    doorway(0,2.683,1.683,2.187,3.716,-.146,8.852,2.541,umber,3.31)
    for z,d,h,m in [(.011,-.112,.149,black),(.16,-.076,.143,rose),(9.951,-.056,.127,rose),
                   (10.078,-.036,.174,red),(10.251,-.13,.123,rose),(10.374,-.221,.064,iv),(10.438,-.13,.468,pick()),(10.906,-.16,.135,rose)]:
        if z<1:
            for s in (-1,1):box(s*3.686,d+.203,z,1.885,.44,h,m)
        else:box(0,d+.377,z,9.724,.809,h,m)
    for z in (.23,3.118,5.518,7.186,9.404):
        if z>9:
            box(0,-.014,z,8.014,.057,.054,iv)
            box(0,-.014,z+.189,8.016,.057,.051,iv)
        else:
            for s in (-1,1):box(s*3.663,-.002,z,2.11,.009,.024,red)
    for s in (-1,1):
        for u,t,mat in [(3.274,.038,iv),(3.396,.053,iv),(3.548,.036,red),(3.721,.084,rose),
                       (3.823,.044,iv),(3.94,.047,iv),(4.269,.063,red)]:
            box(u*s,-.018,.18,t,.047,9.438,mat)
        # Accents of white hardstone at the springing and the spandrels.
        for i in range(13):
            x=3.603*s;z=.632+i*.669
            blossom(x,z,-.047,.146,pi/6,8,(pearl,chalk,red))
        x=2.166*s
        roundel(x,8.318,-.012,.716)
        for i in range(9):
            blossom(x+s*.534*cos(tau*i/9),8.318+.534*sin(tau*i/9),-.025,.094,0,6,(iv,pearl,red))
        # Two octagonal engaged shafts.
        x=4.592*s
        lathe(x,.03,-.091,[(0,.479),(.239,.47),(.321,.426),(.383,.47),(.464,.343),(.583,.296),
                     (9.789,.273),(9.846,.331),(9.924,.353),(10.051,.408),(10.143,.422),
                     (10.226,.361),(10.414,.382),(10.475,.46),(10.637,.482),(10.737,.389),
                     (11.17,.381),(11.229,.443),(11.351,.387),(11.667,.269),(11.936,.212),(12.337,.228),(12.379,.173)],red,8,False)
        for z,h,r in [(1.133,.061,.322),(9.355,.13,.298),(10.131,.094,.424),(10.968,.081,.397),(11.523,.09,.359),(12.113,.052,.246)]:
            lathe(x,.03,z,[(0,r),(.049,r+.014),(h,r)],iv,8,False)
        lathe(x,.03,12.218,[(0,.168),(.117,.263),(.231,.276),(.332,.231),(.486,.042),(.575,.019)],iv,16)
        lathe(x,.03,12.734,[(0,.023),(.081,.094),(.166,.032),(.36,.012)],brass)
        for side in (-1,1):
            box(x+side*.236,-.201,.66,.039,.166,8.624,rose)
        # Secondary lower wings with paired cusped shadowed apertures.
        for i in range(2):
            x0=(6.585+i*3.58)*s
            doorway(x0,.569,1.214,1.551,2.614,-.11,5.369,1.802,pick(),.981)
            box(x0,1.647,0,3.623,.235,5.392,black)
            for k in range(-5,6):
                box(x0+k*.193,1.49,.102,.053,.132,3.472-.434*(k/5)**2,wood[1])
            border(x0,.526,.237,3.199,4.648,.087,rose)
            for dx in (-1,1):
                blossom(x0+dx*.963,4.186,.541,.225,0,9,(pearl,rose,red))
        for z,h,m,w in [(5.369,.088,rose,1.613),(5.457,.133,red,1.45),(5.59,.073,iv,1.478),(5.663,.329,red,1.48),(5.992,.126,rose,1.579)]:
            box(8.339*s,1.071,z,7.192,w,h,m)
        for j in range(21):
            box(s*(4.97+j*.333),.564,6.093,.213,.408,.218,red)
        box(s*20.5,1.548,-.163,17.185,2,3.657,pick())
        box(s*20.5,1.474,3.49,17.202,2.225,.181,rose)
        box(s*20.5,1.493,3.666,17.211,2.19,.221,pick())
    for i in range(-12,13):
        x=i*.341
        box(x,.025,10.985,.228,.456,.219,red)
        blossom(x,10.691,-.161,.119,0,8,(iv,chalk,red))
    for k in range(4):box(0,-.992+k*.245,.019+.061*k,5.285,.271,.088,cobble[0])
    box(0,1.281,.019,5.285,2.592,.242,cobble[3])
    box(0,7.01,-.197,12,12.1,.248,cobble[0])
    # Rear courtyard, glimpsed only within the central recess.
    box(0,16,.041,24,1.9,3.861,ochre)
    for j in (-1,0,1):
        x=j*3.256
        tile([(x+u,z) for u,z in arch(1.122,1.271,2.236,.034,19)],14.992,black)
        border(x,14.921,.133,2.818,3.616,.08,red)
    finish('10   |   Southern gateway and flanking arcades')
    # Returns close the sightline across two narrow transverse lanes.
    frame()
    for side,at in [(1,20),(-1,35)]:
        frame(side*13,at,-side*pi/2)
        box(0,1.426,-.066,17.434,2.932,4.451,choose(lime))
        box(0,1.328,4.378,17.527,3.221,.162,rose)
        for j in range(-2,3):
            x=j*3.13
            tile([(x+u,z) for u,z in arch(1.012,1.118,2.083,.114,18)],-.052,wood[0])
            border(x,-.063,.115,2.412,3.424,.083,red)
        box(0,1.313,4.538,12.748,2.998,2.96,choose(lime))
        for i in range(5):
            x=2.487*(i-2)
            slab(x,-.22,5.197,1.152,1.603,.153,red)
            panel(x,-.237,5.269,.926,1.401,wood[0])
            for k in range(7):box(x+(k-3)*.121,-.269,5.273,.038,.103,1.394,wood[2])
            box(x,-.316,6.838,1.48,.719,.081,rose)
    finish('11   |   Returns at the cross streets')
    # Recessed return walls provide a sunlit end to the alleys. Behind
    # the arcades these conceal the edge of the courtyard from a grazing view.
    for s,y in ((1,26.25),(-1,40.95)):
        frame(10.164*s,y,-s*.119)
        box(0,.622,-.156,5.966,1.562,5.265,choose(lime[:3]))
        for i in (-1,1):
            x=i*1.373
            tile([(x+u,z) for u,z in arch(1.016,1.334,2.04,-.044,23)],-.165,red)
            tile([(x+u,z) for u,z in arch(.918,1.243,1.96,-.044,23)],-.174,wood[0])
            border(x,-.188,.023,2.411,3.776,.063,red)
            for k in range(7):
                box(x+(k-3)*.241,-.213,.014,.031,.074,2.837-.361*abs(k/3),wood[2])
            box(x,-.232,.76,1.727,.081,.072,wood[2])
            box(x,-.232,2.01,1.727,.081,.072,wood[2])
        for z,d,m in [(3.868,.45,red),(3.953,.339,rose),(4.8,.231,red),(5.016,.375,rose)]:
            box(0,-d,z,6.077,.638,.09,m)
        box(0,-.691,-.064,6,1.37,.234,red)
        box(0,-.97,-.071,6,.942,.17,rose)
    frame(0,55)
    for z,d,h,m in [(3.896,15.232,.124,red),(4.021,15.241,.072,rose),(4.094,15.34,.207,red),
                    (4.293,15.375,.717,ochre),(4.994,15.232,.123,rose)]:
        box(0,d,z,24.118,.823,h,m)
    for k in range(-10,11):
        box(k*.821,14.956,4.336,.633,.084,.531,red)
        blossom(k*.821,4.585,14.912,.201,0,8,(iv,pearl,ochre))
    for side in (-1,1):
        x=3.783*side
        for k in range(8):
            a=k*pi/4
            lathe(x+.995*cos(a),17.17+.995*sin(a),5.101,[(0,.171),(.12,.164),(.216,.094),(1.658,.094),(1.783,.172),(1.826,.173)],red,8,False)
        lathe(x,17.17,6.914,[(0,1.23),(.127,1.324),(.204,1.319),(.309,1.112)],rose,8,False)
        lathe(x,17.17,7.201,[(0,1.093),(.17,1.083),(.301,1.039),(.567,.926),(.802,.734),(1.07,.368),(1.239,.038)],iv,24)
        rod((x,17.17,8.38),(x,17.17,9.051),.05,brass,8,.018)
    finish('12   |   Alley doors and forecourt')
    frame()
    return c
