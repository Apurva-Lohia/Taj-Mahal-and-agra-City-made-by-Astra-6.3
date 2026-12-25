"""Mumtaz Mahal, upper tomb. Reconstructed after the official description at
https://www.tajmahal.gov.in/the-taj-interiors.aspx and Calabria ch. 13.
Passages are genuine. Ornament, script and proportions are interpretive.
"""
from math import *
from pathlib import Path
import bpy
import numpy as np
from mathutils import Euler

D=Path(__file__).resolve().parent/'jewels'
A=2.945
W=2*A*tan(pi/8)/3

def stone(name,col):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*col,1)
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=n.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.33 if name.startswith('Makrana') else .26
    tc=n.new('ShaderNodeTexCoord')
    tc.location=(-1040,280)
    tex=n.new('ShaderNodeTexNoise')
    tex.location=(-790,300)
    tex.inputs['Scale'].default_value=4.3 if col[0]>.6 else 57
    tex.inputs['Detail'].default_value=7
    tex.inputs['Distortion'].default_value=.47
    link(tc.outputs['Object'],tex.inputs[0])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.location=(-520,320)
    for k,e in enumerate(ramp.color_ramp.elements):
        e.position=.32+k*.36
        e.color=tuple(q*((.81,1.13) if col[0]>.6 else (.46,1.48))[k] for q in col)+(1,)
    link(tex.outputs['Fac'],ramp.inputs[0])
    link(ramp.outputs[0],bs.inputs[0])
    if name.startswith('Makrana'):
        # A restrained tapering vein, lit by the same incident light as the stone.
        veins=n.new('ShaderNodeValToRGB')
        veins.location=(-510,670)
        veins.color_ramp.elements[0].position=.396
        veins.color_ramp.elements[1].position=.422
        veins.color_ramp.elements[0].color=(1,1,1,1)
        veins.color_ramp.elements[1].color=(.77,.80,.82,1)
        veins.color_ramp.elements.new(.429).color=(.87,.86,.84,1)
        veins.color_ramp.elements.new(.452).color=(1,1,1,1)
        link(tex.outputs['Fac'],veins.inputs[0])
        multiply=n.new('ShaderNodeMixRGB')
        multiply.location=(-180,450)
        multiply.blend_type='MULTIPLY'
        multiply.inputs[0].default_value=.54
        link(ramp.outputs[0],multiply.inputs[1])
        link(veins.outputs[0],multiply.inputs[2])
        link(multiply.outputs[0],bs.inputs[0])
    grain=n.new('ShaderNodeTexNoise')
    grain.location=(-740,-80)
    grain.inputs['Scale'].default_value=560
    grain.inputs['Detail'].default_value=2
    bump=n.new('ShaderNodeBump')
    bump.location=(-370,-90)
    bump.inputs['Strength'].default_value=.14
    bump.inputs['Distance'].default_value=.00023
    link(tc.outputs['Object'],grain.inputs[0])
    link(grain.outputs['Fac'],bump.inputs['Height'])
    link(bump.outputs['Normal'],bs.inputs['Normal'])
    return m

def make(name,v,f,i=0,bevel=0):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f)
    if isinstance(i,int): me.materials.append(mats[i])
    else:
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',np.asarray(i,dtype='i'))
    me.update()
    if bevel:
        ob=place(name,me)
        mod=ob.modifiers.new('Rolled arris','BEVEL')
        mod.width=bevel
        mod.use_clamp_overlap=False
        mod.segments=2
        mod.angle_limit=1.3
        dg=bpy.context.evaluated_depsgraph_get()
        out=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(me)
        out.name=name
        return out
    return me

def place(name,me,x=0,y=0,z=0,a=0,tilt=0):
    ob=bpy.data.objects.new(name,me)
    coll.objects.link(ob)
    ob.location=(x*cos(a)-y*sin(a),y*cos(a)+x*sin(a),z)
    ob.rotation_euler=(tilt,0,a)
    return ob

def block(w,d,h,b=.0025,i=0):
    key=(w,d,h,b,i)
    if key not in blocks:
        v=[(x*w/2,y*d/2,z*h/2) for z in [-1,1] for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        f=[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
        blocks[key]=make('Cut stone',v,f,i,b)
    return blocks[key]

def cutout(data,keys,depth,name):
    v,f,e=[data[k] for k in keys]
    verts=[(x,y,z) for y in [-depth/2,depth/2] for x,z in v]
    n=len(v)
    faces=f.tolist()+(f[:,::-1]+n).tolist()+[(int(i),int(i+n),int(j+n),int(j)) for i,j in e]
    return make(name,verts,faces,0,.00067)

def urn(scale=1):
    profile=[(.078,0),(.08,.021),(.061,.035),(.055,.052),(.076,.066),(.081,.082),(.073,.097),(.047,.11),(.061,.128),(.076,.142),(.086,.167),(.086,.19),(.075,.214),(.048,.24),(.031,.248),(.039,.262),(.04,.274),(.025,.284),(.036,.306),(.03,.325),(.016,.344),(.002,.388)]
    n=40
    v=[(r*scale*cos(t*tau/n),r*scale*sin(t*tau/n),z*scale) for r,z in profile for t in range(n)]
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    return make('Kalasha',v,f)

def arc(inner,outer,deep):
    v=[]
    f=[]
    for j in range(101):
        a=j*pi/100
        v.extend([(r*cos(a),y,r*sin(a)) for r,y in [(inner,-deep/2),(outer,-deep/2),(outer,deep/2),(inner,deep/2)]])
        if j:
            q=4*(j-1)
            f.extend((q+k,q+(k+1)%4,q+(k+1)%4+4,q+k+4) for k in range(4))
    return make('Arched moulding',v,f,0,.0013)

class Inlay:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.m=[]
    def add(self,v,f,i):
        n=len(self.v)
        self.v.extend(v)
        self.f.extend(tuple(n+j for j in face) for face in f)
        self.m.extend([i]*len(f))
    def ribbon(self,pts,width,depth=.0002,i=2):
        v=[]
        f=[]
        for j,(x,z) in enumerate(pts):
            l,r=pts[max(0,j-1)],pts[min(len(pts)-1,j+1)]
            a=atan2(r[1]-l[1],r[0]-l[0])+pi/2
            w=width if isinstance(width,float) else width[j]
            v.extend((x+k*w*cos(a),-depth,z+k*w*sin(a)) for k in (-1,1))
            if j:f.append((2*j-2,2*j,2*j+1,2*j-1))
        self.add(v,f,i)
    def leaf(self,x,z,a,L,w,i,depth,bend=0):
        pts=[]
        widths=[]
        for j in range(13):
            t=j/12
            p=t*L
            q=bend*sin(t*pi)
            pts.append((x+cos(a)*p-sin(a)*q,z+sin(a)*p+cos(a)*q))
            widths.append(w*(.42+t)*max(.005,sin(t*pi))**.62)
        self.ribbon(pts,widths,depth,i)
        if w>.002:
            self.ribbon(pts[2:10],.085*w,depth+.000022,6 if i in [3,4] else 5)
    def flower(self,x,z,a,R,i):
        for k in range(-3,4):
            self.leaf(x,z,a+k*.42,R*(1-.092*abs(k)),.183*R,i if k%2 else (6 if i==3 else 5),.00047+.000055*(3-abs(k)),k*.035*R)
        self.leaf(x,z,a,.37*R,.115*R,5,.00073)
        for k in (-1,1):self.leaf(x,z,a+k*1.26,.47*R,.08*R,2,.00075)
    def finish(self):return make('Parchin kari',self.v,self.f,self.m)

def border(w,h,n,rich=True,curve=0):
    b=Inlay()
    H=h/n
    for sign in [-1,1]:
        for j,t in enumerate([.47,.415]):
            b.ribbon([(w*sign*t,z) for z in np.linspace(-h/2,h/2,121 if curve else 2)],w*(.011 if j else .016),.0002,1 if j else 3)
    for j in range(n):
        z=-h/2+j*H
        i=3 if j%2==0 else 4
        for s in (-1,1):
            b.ribbon([(s*w*.31*sin(t*pi),z+H*t) for t in np.linspace(0,1,27)],float(w*.014),.00024,2)
            for k in range(3):
                t=.18+.2*k
                x=w*s*.31*sin(pi*t)
                a=pi/2+s*(.93-.33*k)
                b.leaf(x,z+H*t,a,w*.25,w*.045,2,.00029,s*w*.04)
            if rich:b.flower(s*w*.185,z+.72*H,pi/2-s*.41,w*.161,3 if i==4 else 4)
        b.ribbon([(0,z),(0,z+.47*H)],w*.012)
        b.flower(0,z+.35*H,pi/2,w*.29,i)
        b.leaf(0,z+H*.95,-pi/2,w*.145,w*.047,3,.00037)
    if curve:
        b.v=[((curve+x)*cos(z/curve+pi/2),y,(curve+x)*sin(z/curve+pi/2)) for x,y,z in b.v]
    return b.finish()

def add_jewel():
    global coll,mats,blocks
    blocks={}
    coll=bpy.data.collections.new('1643  |  Mahjar and upper cenotaph')
    bpy.context.scene.collection.children.link(coll)
    mats=[stone(n,c) for n,c in [('Makrana | ivory',(.785,.736,.654)),('Black stone',(.016,.013,.011)),('Jade',(.022,.095,.052)),('Carnelian',(.42,.042,.014)),('Lapis',(.016,.051,.16)),('Ochre jasper',(.55,.243,.056)),('Sard',(.21,.017,.007))]]
    with np.load(D/'pierced.npz') as p:
        vine=cutout(p,'vfe',.048,'Pierced curling foliage')
        crest=cutout(p,'abc',.064,'Kangura')
    finial=urn()
    bud=urn(.55)
    small=urn(.34)
    pier=border(.124,1.56,9)
    corner=border(.165,1.79,8)
    rail=border(.113,W,6)
    archinlay=border(.108,.429*pi,10,curve=.429)
    jamb=border(.122,.335,2)
    foot=border(.12,.168,1)
    rings=[arc(*v) for v in [(.361,.507,.162),(.347,.371,.189),(.487,.519,.184)]]
    for j in range(8):
        a=j*pi/4
        x=1.5*W
        y=-A
        place('Junction',block(.204,.218,1.98),x,y,.99,a)
        place('Corner lily',corner,x,y-.109,.96,a)
        place('Cap',block(.239,.251,.046),x,y,1.987,a)
        place('Kalasha',finial,x,y,2.01,a)
        for s in [-1,1]:
            x=s*W*.5
            tall=j in (0,4)
            z=2.077 if tall else 1.92
            if tall:x=s*.43
            place('Mullion',block(.137,.16,z),x,y,z/2,a)
            for side in (-1,1):
                place('Twin flowering sprays',pier,x,y+side*.08,.96,a,pi if side>0 else 0)
                place('Iris',foot,x,y+side*.08,.093,a,pi if side>0 else 0)
                if tall:place('Bloom',jamb,x,y+side*.08,1.908,a,pi if side>0 else 0)
            for dx in (-1,1):
                place('Bead',block(.014,.175,z,.004),x+dx*.066,y,z/2,a)
                if not tall:
                    place('Rebate',block(.019,.101,1.56,.003),x+dx*.078,y,.96,a)
        for k in [-1,0,1]:
            if k==0 and j==0:continue
            x=k*W
            place('Jali',vine,x,y,.18,a)
            for w,d,h,z in [(W,.181,.153,.086),(W,.199,.032,.016),(W,.161,.14,1.83),(W,.194,.034,1.903),(W,.172,.033,.164),(W,.174,.023,1.751)]:
                place('Rail',block(w,d,h),x,y,z,a)
            for hh,dd in [(.087,.181),(1.824,.161)]:
                for s in [-1,1]:
                    ob=place('Rail flowers',rail,x,y+s*dd/2,hh,a)
                    ob.rotation_euler=(Euler((0,0,a)).to_matrix() @ Euler((0,pi/2,0)).to_matrix() @ Euler((0,0,pi if s==1 else 0)).to_matrix()).to_euler()
            if k==0 and j==4:
                for l in [-1,0,1]:
                    place('Northern crest',crest,x+l*.24,y,1.92,a)
                place('Northern kalasha',finial,0,y,1.91,a)
                continue
            for l in range(-1,2):
                place('Crest',crest,x+l*W/3,y,1.92,a)
                if l>-1:place('Crest urn',bud,x+(l-.5)*W/3,y,1.92,a)
        if j in (0,4):
            for ring in rings:place('Arched doorway',ring,0,y,2.077,a)
            place('Arch scroll',archinlay,0,y-.081,2.077,a)
            place('Arch scroll',archinlay,0,-y-.081,2.077,a+pi)
            for s in [-1,1]:
                place('Pendant acanthus',small,s*.341,y,2.084,a,pi)
            place('Door crown',bud,0,y,2.573,a)
    memorial()
    return coll

def memorial():
    # block and stepped plinth
    for w,d,z,h,m in [
        (1.55,2.65,.002,.005,1),(1.53,2.63,.005,.005,0),
        (1.385,2.485,.008,.004,1),(1.36,2.46,.03,.05,0),
        (1.325,2.425,.062,.021,0),(1.3,2.4,.184,.226,0),
        (1.338,2.438,.307,.024,0),(1.357,2.457,.334,.031,0),
        (.97,2.07,.366,.034,0),(.923,2.023,.391,.02,0),
        (.883,1.983,.447,.094,0),(.9,2,.502,.018,0),
        (.812,1.912,.526,.031,0),(.737,1.837,.554,.027,0),
        (.71,1.81,.748,.37,0),(.744,1.844,.944,.024,0),
        (.786,1.886,.968,.026,0),(.8,1.90,.993,.025,0),
        (.756,1.856,1.012,.016,0),(.704,1.804,1.03,.02,0)]:
        place('Mumtaz Mahal',block(w,d,h,min(h*.22,.004),m),0,0,z)
    def band(w,l,y,z,a,n,flat):
        ob=place('Inlaid lily chain',border(w,l,n),0,y,z,a)
        ob.rotation_euler=(Euler((0,0,a)).to_matrix() @ Euler((-pi/2 if flat else 0,0,0)).to_matrix() @ Euler((0,pi/2,0)).to_matrix()).to_euler()
    for j in range(4):
        a=j*pi/2
        t=1.10*(j%2)
        band(.203,1.28+t,-1.20+t/2,.184,a,6+5*(j%2),False)
        band(.147,.96+t,-1.128+t/2,.3495,a,6+6*(j%2),True)
        band(.073,.78+t,-1.28+t/2,.0075,a,8+10*(j%2),True)
        band(.048,.698+t,-.905+t/2,.599,a,8+11*(j%2),False)
        band(.048,.698+t,-.905+t/2,.894,a,8+11*(j%2),False)
        band(.039,.596+t,-.882+t/2,1.04,a,9+12*(j%2),True)
        if j!=2:band(.073,.864+t,-.9915+t/2,.447,a,9+10*(j%2),False)
    with np.load(D/'verses.npz') as data:
        def txt(i,label,w,h,x,y,z,a=0,flat=False):
            u,v=data[f'v{i}'].T
            verts=np.column_stack(((u-.5)*w,np.full_like(u,-.00032),(v-.5)*h))
            me=make(label,verts.tolist(),data[f'f{i}'].tolist(),1)
            place(label,me,x,y,z,a,-pi/2 if flat else 0)
        txt(0,'83.22–28',1.71,.229,0,-.355,.746,pi/2)
        txt(1,'83.28',.59,.115,0,-.905,.806)
        txt(2,'41.30',.59,.111,0,-.905,.681)
        txt(3,'41.30',1.71,.112,0,-.355,.806,-pi/2)
        txt(4,'2.286',1.71,.111,0,-.355,.681,-pi/2)
        txt(5,'2.286',.58,.219,0,-.905,.746,pi)
        txt(6,'59.22',.83,.078,0,-.9915,.447,pi)
        for i in range(3):
            txt(7+i,['41.30','40.7','40.8'][i],1.658,.171,0,(1-i)*.19,1.04,pi/2,True)
