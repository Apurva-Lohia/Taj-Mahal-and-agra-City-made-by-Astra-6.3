"""Darwaza-i rauza, dawn approach. World portrait oriented toward the north.

The octagonal plan, chevron-bordered dado, relief cartouches, flowered
white spandrels and star vault follow the account in E. Koch, The Complete
Taj Mahal, pp. 129-133. Ornament and camera-facing proportions interpreted
for the moving view. Geometric friezes stand in for fine inscriptions.
All materials are generated in object/world coordinates and self-contained.
"""
import bpy
from math import sin,cos,atan2,hypot,sqrt,pi,tau
from random import Random

def stone_shader(name,hexcode,tint=.23,roughness=.56,pore=.0012,veining=False,metal=0):
    m=bpy.data.materials.new('Darwaza  /  '+name)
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
        finer.inputs[1].default_value=(1.27,1.19,7.932)
        wire(point,finer.inputs[0])
        layers=noise(finer.outputs[0],4.373,-1222,-321,4.8,.672)
        mix=add('MixRGB',-231,1245);mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=.446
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
    def frame(self,x=0,y=-344.9,a=0,z=1.26):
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

def add_gate():
    c=bpy.data.collections.new('Darwaza   |   Hall of the Great Gate')
    bpy.context.scene.collection.children.link(c)
    c['Period']='17th century reconstruction after Ebba Koch, The Complete Taj Mahal, pp.129–133. Open interior and garden-side iwan.'
    c['Detail']='Geometric bands and flowering scrolls. No simulated script. Dimensions composed for the view.'
    g=Builder(c)
    rng=Random(1647)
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
    def keyband(x,z,y,width,height,n,mat,alt,vertical=True):
        # Alternating chevrons in the manner of Mughal dados.
        if not vertical:width,height=height,width
        h=height/n
        def pt(u,v):return (x+u,z+v) if vertical else (x+v,z+u)
        for j in range(n):
            a=j*h
            p=[pt(0,a),pt(width/2,a+.44*h),pt(width,a)]
            q=[pt(0,a+.492*h),pt(width/2,a+.932*h),pt(width,a+.492*h)]
            strip(p,q,y,y,mat if j%2 else alt)
    def cartouche(x,z,y,w,h):
        # Lobed sandstone tablet flanked by a flush marble chevron.
        points=[]
        for j in range(4):
            for u,v in [(1,0),(1,.62),(.944,.64),(.882,.685),(.845,.776),(.815,.815),(.776,.845),(.685,.882),(.64,.944),(.62,1)]:
                if j==1:u,v=-v,u
                elif j==2:u,v=-u,-v
                elif j==3:u,v=v,-u
                points.append((u,v))
        points.append(points[0])
        def rect(t):return [(x+(w*.5-t)*u,z+(h*.5-t)*v) for u,v in points]
        for t,k,b,m in [(0,.016,.004,rose),(.016,.022,.011,red),(.022,.041,.013,rose),(.041,.057,.005,red)]:
            strip(rect(t),rect(k),y-b*.5,y-b,m)
        tile(rect(.06)[:-1],y-.004,red)
        blossom(x,z,y-.008,min(w,h)*.355,0,8,(rose,ochre,iv))
    def dado(x,w,y=0):
        # Compact, deeply articulated lower frieze. y is the ashlar face.
        for zz,hh,d,ma in [(-.01,.114,.123,black),(.104,.049,.147,black),(.153,.029,.12,rose),(.182,.061,.094,black),(.243,.42,.082,red),(.663,.038,.098,rose),(.701,.063,.117,red),(.764,.019,.087,iv),(.783,.041,.079,rose),(.824,1.112,.052,S[3]),(1.936,.022,.091,iv),(1.958,.059,.108,red),(2.017,.043,.133,rose),(2.06,.023,.129,red),(2.083,.092,.078,S[0])]:
            slab(x,y-d,zz,w-.003,hh,.19,ma,min(.009,hh/5))
        count=max(1,round(w/.91))
        for k in range(count):
            xc=x-w/2+w*(k+.5)/count
            cartouche(xc,.456,y-.083,w/count-.059,.347)
        W=w-.063
        border(x,y-.056,.856,W,1.053,.018,iv)
        border(x,y-.056,.894,W-.073,.978,.009,iv)
        border(x,y-.056,.935,W-.149,.89,.013,pearl)
        for s in [-1,1]:
            keyband(x+s*(W*.5-.056)-.026,.882,y-.061,.052,.961,15,iv,pearl)
        for z in [.878,1.828]:
            keyband(x-W*.5+.076,z,y-.061,W-.152,.051,max(1,round(W/.069)),iv,pearl,False)
        # Low-relief central cypress with chiseled leaf pairs.
        stem=[(x,1.016),(x+.014,1.243),(x-.034,1.42),(x,1.692)]
        tube(stem,y-.056,.012,rose,6)
        lim=min(w*.431,.341)
        for s in [-1,1]:
            for k in range(3):
                z=1.105+k*.144;xx=x+s*lim*(.994-.14*k)
                path=cubic((x,z),(x+s*lim*.282,z+.133),(xx,z+.051),(xx,z+.204),10)
                tube(path,y-.057,.009,rose,6)
                bud(*path[5],y-.063,.124,s*.865+pi/2,rose)
                blossom(*path[-1],y-.066,.061,.39,6,(rose,ochre,iv))
        blossom(x,1.674,y-.066,.083,0,8,(rose,ochre,iv))

    # The true aperture is held throughout a 2.5 m deep passage.
    # Each return wall is divided into hand-sized stone courses.
    Z=3.14;R=2.59
    width=8.38; side=width/2
    p=arch()
    q=p[1:-1]
    def arch_wall(radius,rise,shoulder,span,height,depth,m):
        e=arch(radius,rise,shoulder,n=52)[1:-1]
        for s in [-1,1]:box(s*(radius+span*.5)*.5,depth*.5,-.022,span*.5-radius,depth,height+.022,m)
        top=[(x,height) for x,z in e]
        strip(e,top,0,0,m);strip(top,e,depth,depth,m)
        strip(e,e,depth,0,m,True)
        box(0,.5*depth,height-.04,2*radius,depth,.04,m)
    arch_wall(R,3.15,Z,width,13.2,2.5,joint)
    # Segmental stone intrados and staggered pointed voussoirs.
    for a in range(0,104,4):
        aa=q[a:a+5]
        aa[0]=tuple(u*.987+v*.013 for u,v in zip(aa[0],aa[1]))
        aa[-1]=tuple(u*.987+v*.013 for u,v in zip(aa[-1],aa[-2]))
        for y,d in [(.0,.349),(.358,.898),(1.268,.87),(2.152,.348)]:
            inner=bevel_path(aa,-.009)
            strip(inner,inner,y+d,y,pick(),True)
        for k,(offset,t,depth) in enumerate([(.0,.094,-.027),(.097,.255,-.018),(.257,.459,-.018)]):
            strip(bevel_path(aa,offset),bevel_path(aa,t),depth,depth,pick())
    for s in [-1,1]:
        # Pilaster and side coursing around the inner arch.
        for j in range(18):
            z=1.97+j*.547
            if z<Z:slab(s*2.826,-.016,z,.463,.544,.081,pick(),.0021)
            for x,w in [(3.32,.517),(3.891,.587)]:
                slab(s*x,-.016,z,w,.543,.078,pick(),.0021)
        for xa,wa in [(2.838,.496),(3.364,.551),(3.926,.562)]:
            slab(s*xa,-.017,-.007,wa,2.182,.098,pick(),.0025)
        # Narrow incised panels with a pair of stacked blind lunettes.
        x=s*3.916
        for k in range(2):
            z=2.261+2.347*k
            slab(x,-.049,z,.461,2.269,.092,red,.006)
            border(x,-.052,z+.048,.392,2.172,.013,pearl)
            aa=[(x+u,v) for u,v in arch(.146,.233,z+1.87,z+.139,16)]
            ribbon(aa,-.054,.02,iv)
            tube(aa,-.053,.014,rose)
            for h in range(7):
                blossom(x,z+.242+h*.235,-.056,.068,pi/8,6,(rose,ochre,iv))
        dado(s*3.598,1.17,-.027)
        # Rectilinear inlaid border framing the spandrels without synthetic lettering.
        x=s*3.347
        slab(x,-.046,2.173,.513,4.925,.093,red)
        for u,w,ma in [(-.218,.018,iv),(-.152,.012,iv),(.21,.013,iv),(.148,.021,pearl)]:
            panel(x+u,-.048,2.195,w,4.841,ma)
        for u in [-.187,.184]:
            keyband(x+u-.019,2.203,-.052,.039,4.797,74,iv,pearl)
        for j in range(16):
            z=2.371+j*.294
            def diamond(r):
                return [(x+r*cos(t*pi/2),z+r*1.083*sin(t*pi/2)) for t in range(5)]
            strip(diamond(.143),diamond(.125),-.05,-.05,pearl)
            blossom(x,z,-.05,.079,j*pi/8,8,(iv,pearl,rose))
        # White marble spandrels with a continuous stem and inset petals.
        pext=bevel_path(q,.367)
        if s>0:pa=pext[52:];pa[0]=(0,6.71)
        else:pa=pext[:53];pa[-1]=(0,6.71)
        strip(pa,[(u,6.811) for u,v in pa],-.031,-.031,iv)
        panel(s*3.032,-.031,3.136,.151,3.673,iv)
        for xt in [2.145,2.553,2.951]:
            foot=min(z for x,z in pa if abs(x-s*xt)<.061)
            panel(xt*s,-.0319,foot,.0035,6.78-foot,pearl)
        x=2.31*s
        roundel(x,5.995,-.034,.498)
        # A curling arabesque growing from the lower tip of each spandrel.
        for controls,k in [([(3.004,3.856),(2.798,5.447),(3.152,5.8),(2.83,6.311)],.103),
                           ([(2.985,4.457),(2.765,4.887),(2.92,5.471),(2.592,5.484)],.097),
                           ([(.785,6.728),(1.842,6.354),(2.688,6.882),(2.87,6.521)],.109),
                           ([(1.357,6.46),(1.493,6.285),(1.799,6.464),(1.767,6.153)],.091)]:
            path=cubic(*[(u*s,v) for u,v in controls],count=34)
            floral_vine(path,-.0354,k)
        for u,v,r in [(2.89,5.799,.085),(2.533,6.544,.121),(1.71,6.38,.082),(2.972,6.072,.066)]:
            blossom(s*u,v,-.037,r,0,7)
    # Deep stepped arch moulding, paired schist stripes, and three nested rounded fillets.
    g.mould(p,[(-.012,.061),(-.012,-.012),(.014,-.036),(.046,-.036),(.063,-.054),(.094,-.054),(.125,-.038),(.197,-.038),(.211,-.072),(.241,-.072),(.263,-.054),(.327,-.054),(.358,-.037),(.38,-.028)],S[4],False)
    for offset,r,d,mat in [(.056,.024,-.052,rose),(.113,.03,-.053,pearl),(.176,.022,-.045,rose),(.232,.029,-.077,S[2]),(.313,.022,-.056,iv),(.363,.012,-.038,ink)]:
        tube(bevel_path(p,offset),d,r,mat,12)
    for k,w,ma in [(.267,.018,ink),(.342,.014,red),(.135,.01,ink)]:
        ribbon(bevel_path(p,k),-.062,w,ma)
    for s in [-1,1]:
        for z,h,r,m in [(-.005,.123,.494,black),(.118,.059,.487,red),(.177,.067,.434,rose),(.244,.066,.412,red),(.31,.406,.39,S[1]),(.716,.052,.417,pearl),(.768,.057,.454,S[4]),(.825,.03,.442,rose)]:
            slab(s*2.796,-.142,z,r,h,.221,m,.006)
    for z,w,h,mat in [(6.816,6.369,.066,pearl),(6.888,6.899,.232,red),(7.122,7.353,.144,rose),(7.265,8.379,.055,pearl),(7.323,8.378,.19,S[5]),(7.52,8.366,.14,S[0])]:
        slab(0,-.065,z,w,h,.196,mat)
    keyband(-3.278,6.932,-.071,6.556,.112,48,iv,pearl,False)
    # The upper-level window and its receding tower introduce a second storey.
    for i in range(10):
        slab(0,-.018,7.66+i*.554,8.366,.551,.085,pick(),.0031)
    ca=arch(1.978,2.077,10.322,7.77)
    tile(ca[::-1],-.021,black);ribbon(ca,-.058,.127,iv);tube(bevel_path(ca,.133),-.051,.048,rose)
    finish('01   |   North doorway • white spandrels and inlaid flower scrolls')
    # Returns, passing immediately next to the walking camera. Edges are physically raised.
    for s in [-1,1]:
        frame(R*s,-343.65,-pi/2*s)
        for j in range(6):
            z=.002+j*.524
            cut=(-.224 if j%2==0 else .402)+rng.uniform(-.178,.187)
            for lo,hi in [(-1.25,cut),(cut,1.25)]:
                slab((lo+hi)*.5,-.01,z,hi-lo-.0031,.521,.069,pick(),.00241)
        for u in [-.568,.568]:
            dado(u,1.109,-.006)
            slab(u,-.027,2.227,1.051,.805,.098,red)
            border(u,-.028,2.274,.971,.717,.022,iv)
            border(u,-.029,2.313,.898,.639,.009,pearl)
            roundel(u,2.643,-.031,.236)
            for t in [-1,1]:
                blossom(u+t*.31,2.644,-.029,.078,pi/8,8,(rose,iv,honey))
        for x in [-1.157,0,1.157]:
            for y,w,t,m in [(-.028,.042,.113,rose),(-.051,.019,.084,iv)]:
                box(x,y,2.203,w,t,.874,m)
    frame()
    # Simple ornamental outer iwan on the garden face.
    frame(0,-342.399,pi)
    for s in [-1,1]:
        for i in range(20):
            slab(s*3.465,-.012,-.009+i*.525,1.734,.522,.099,pick(),.0032)
        dado(3.326*s,1.373,-.022)
        for k in range(2):
            x=s*(3.032+.7*k)
            border(x,-.019,2.198,.644,4.59,.023,iv)
            border(x,-.019,2.257,.525,4.462,.008,pearl)
            for j in range(11):
                blossom(x,2.456+.392*j,-.026,.14,j*.167,8,(pearl,iv,rose))
    strip(q,[(x,11.318) for x,z in q],-.011,-.011,S[4])
    tube(bevel_path(p,.044),-.033,.042,rose,10)
    ribbon(bevel_path(p,.135),-.027,.081,iv)
    ribbon(bevel_path(p,.218),-.027,.032,red)
    ribbon(bevel_path(p,.265),-.027,.043,pearl)
    finish('02   |   Sandstone passage • dressed intrados and garden face')
    for s in [-1,1]:
        delta=1.63;length=hypot(delta,1.70)
        frame(4.19*s+delta*s/2,-341.55,-pi/2*s-s*atan2(delta,1.70))
        box(0,.664,-.03,length+.15,1.307,13.3,joint)
        for j in range(21):
            slab(0,-.009,-.007+j*.594,length-.005,.589,.094,pick(),.0035)
        dado(0,length-.01,-.016)
        for z in [2.269,6.912]:
            border(0,-.021,z,length-.171,4.452,.051,iv)
            border(0,-.022,z+.133,length-.399,4.191,.021,iv)
            e=arch(.748,1.023,z+2.813,z+.221,28)
            tile(e[::-1],-.031,red)
            ribbon(e,-.044,.071,pearl)
            tube(bevel_path(e,.073),-.031,.022,rose)
            for t in [-1,1]:
                flower=cubic((0,z+.521),(.094*t,z+1.098),(.524*t,z+1.939),(.138*t,z+2.577),count=34)
                floral_vine(flower,-.038,.113)
    frame(0,-342.399)
    box(0,.861,11.573,14.09,1.811,1.23,S[1])
    finish('03   |   Garden vestibule • flared half-octagon')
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
    # Fine joints in the arch lining. Polygon edges stay slightly recessed.
    frame()
    for y,dy,m,offset in [(.067,.034,pearl,.018),(.116,.014,ink,.017),(.237,.024,iv,.015),(.285,.013,pearl,.014),(.397,.036,red,.02),
                          (1.231,.049,red,.019),(1.249,.022,rose,.02),(2.202,.029,iv,.017),(2.284,.011,ink,.016),(2.311,.032,pearl,.017)]:
        e=bevel_path(q,-offset)
        strip(e,e,y+dy,y,m,True)
    # Flush diamond fillets repeated in the flat of the arch, slim enough to function as inlay.
    def lining(t,v,thickness=.018):
        i=min(len(q)-2,int(t));u=t-i
        a,b=q[i],q[i+1]
        dx,dz=b[0]-a[0],b[1]-a[1]
        length=hypot(dx,dz)
        return (a[0]+u*dx+thickness*dz/length,v,a[1]+u*dz-thickness*dx/length)
    for i in range(52):
        j=2*i
        for u in [0,2]:
            d=.062*u/2
            vs=[lining(j+.17+d,.183),lining(j+1,.131+d*.37),lining(j+1.83-d,.183),lining(j+1,.239-d*.37)]
            g.mesh(vs,[(0,1,2,3)],pearl if not u else S[0])
    for i in range(13):
        t=4+8*i
        for y in [.816,1.761]:
            ring=[];inner=[]
            for j in range(17):
                a=j*pi/8;r=.203 if j%2==0 else .133
                ring.append(lining(t+r*10.81*cos(a),y+r*sin(a),.025))
                inner.append(lining(t+r*8.68*cos(a),y+r*.807*sin(a),.025))
            g.mesh(ring+inner,[(j,j+1,j+18,j+17) for j in range(16)],ochre)
            center=[lining(t+.728*cos(j*pi/8),y+.066*sin(j*pi/8),.0245) for j in range(16)]
            g.mesh(center,[tuple(range(16))],rose)
    finish('06   |   Stone joints • inlaid bands beneath the arch')
    # Indirect daylight boards from the open east and west galleries.
    from mathutils import Vector
    for s,power,color in [(1,97,(1,.81,.634)),(-1,66,(.59,.775,1.))]:
        data=bpy.data.lights.new('Reflected sunlight • east' if s==1 else 'Open sky • west','AREA')
        data.energy=power;data.color=color;data.shape='RECTANGLE'
        data.size=4.82;data.size_y=3.96
        target=Vector((-s*1.898,-345.278,3.476))
        lamp=bpy.data.objects.new(data.name,data);c.objects.link(lamp)
        lamp.location=(s*6.955,-350.907,5.473)
        lamp.rotation_euler=(target-lamp.location).to_track_quat('-Z','Y').to_euler()
    return c



