import bpy, math, random, os, sys, time
from math import sin, cos, pi, sqrt, atan2, hypot, radians
from mathutils import Vector
from pathlib import Path
from collections import defaultdict

root=Path(__file__).resolve().parent.parent
work=root/'work'
out=root/'outputs'
random.seed(1653)
R=random.uniform
TAU=2*pi
scene=bpy.context.scene
scene.name='Agra  |  Taj Mahal  •  1653'
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
scene.unit_settings.system='METRIC'
scene['Historical scope']='Exterior interpretation, circa 1653. Planting, pigments and distant landscape are conjectural. Decorative borders use geometric and floral motifs in place of inscriptions.'
scene['Orientation']='North is +Y, towards the Yamuna. One Blender unit is one metre.'
scene['Views']='Select a camera in the Cameras collection and press Ctrl + Numpad 0 to compose that view.'
groups={}
def group(name):
    global coll
    if name not in groups:
        c=bpy.data.collections.new(name)
        scene.collection.children.link(c)
        groups[name]=c
    coll=groups[name]

def srgb(hexcode):
    return tuple(((int(hexcode[i:i+2],16)/255+0.055)/1.055)**2.4 for i in (0,2,4))+(1,)

def mat(name,hexcode,rough=.62,metal=0,noise=None):
    m=bpy.data.materials.new(name)
    m.diffuse_color=srgb(hexcode)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if noise:
        scale,contrast,strength,dist=noise
        tc=nodes.new('ShaderNodeTexCoord')
        tc.location=(-850,50)
        tex=nodes.new('ShaderNodeTexNoise')
        tex.location=(-620,50)
        tex.inputs['Scale'].default_value=scale
        tex.inputs['Detail'].default_value=5
        tex.inputs['Roughness'].default_value=.68
        link(tc.outputs['Object'],tex.inputs['Vector'])
        ramp=nodes.new('ShaderNodeValToRGB')
        ramp.location=(-380,200)
        for e,k,p in zip(ramp.color_ramp.elements,[1-contrast,1+contrast*.35],[.24,.78]):
            e.position=p
            e.color=tuple(min(1,v*k) for v in m.diffuse_color[:3])+(1,)
        link(tex.outputs[0],ramp.inputs[0])
        link(ramp.outputs[0],bs.inputs['Base Color'])
        bump=nodes.new('ShaderNodeBump')
        bump.location=(-320,-140)
        bump.inputs['Strength'].default_value=strength
        bump.inputs['Distance'].default_value=dist
        link(tex.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
    return m

iv=mat('Makrana  |  warm white marble','f3efe6',.33,noise=(.8,.095,.09,.012))
cream=mat('Carved marble highlights','fff9ed',.35)
ash=mat('Marble  |  pale grey veining','d4cdc0',.4,noise=(1,.14,.1,.01))
shadow=mat('Shadowed stone  |  soffits','aba7a0')
dark=mat('Deep opening','17161a')
ink=mat('Inlay  |  black stone','383136',.4)
clay=mat('Fatehpur Sikri  |  red sandstone','b35639',noise=(1,.25,.18,.04))
red=mat('Sandstone  |  oxblood','823b2d',noise=(1.3,.23,.12,.02))
rose=mat('Sandstone  |  honey pink','d08057',noise=(1.6,.23,.2,.02))
path=mat('Walkways  |  riven sandstone','d48a64',noise=(2.4,.29,.18,.021))
gold=mat('Gilt copper  |  finials','f7b94a',.24,.78)
jade=mat('Inlay  |  jasper leaves','28594c',.35)
petal=mat('Inlay  |  carnelian','a53219',.4)
water=mat('Reflecting pools  |  turquoise stone bed','387c80',.105,.24,noise=(2.7,.2,.12,.012))
water.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.41
water.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.063
jet=mat('Fountain spray  |  sunlit water','a8d2d5',.17,.24)
jet.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.66
river=mat('Yamuna  |  rippled water','668d92',.19,.34,noise=(.68,.26,.22,.075))
earth=mat('Alluvial bank','b49865',noise=(.09,.44,.3,.3))
grass=mat('Orchard floor  |  mixed herbs','77913e',noise=(.7,.55,.35,.09))
soil=mat('Garden soil','70482b',noise=(2,.45,.4,.04))
wood=mat('Bark','5c3f27')
green=[mat('Foliage  |  '+str(i),color,noise=(3,.42,.4,.075)) for i,color in enumerate(['163d28','255432','386534','4e792e','678c39','829537','345e26','9eae4e'])]
flower=[mat('Petals  |  '+str(i),color) for i,color in enumerate(['f6b52a','d02820','ed5771','fff4cd','b43b67','ff8024'])]

# Each batch is an independently editable architectural assembly.
def start():
    global verts,faces,indices,smooth,materials
    verts=[]; faces=[]; indices=[]; smooth=[]; materials={}
    frame()

def frame(x=0,y=0,a=0):
    global ox,oy,co,si
    ox,oy,co,si=x,y,cos(a),sin(a)

def pos(x,y,z):
    return (ox+x*co-y*si,oy+x*si+y*co,z)

def add(v,f,m,soft=False):
    i=len(verts)
    verts.extend(v)
    faces.extend(tuple(i+j for j in face) for face in f)
    indices.extend([materials.setdefault(m,len(materials))]*len(f))
    smooth.extend([soft]*len(f))

def finish(name,bevel=0):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    for m in materials: mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',indices)
    mesh.polygons.foreach_set('use_smooth',smooth)
    mesh.update()
    o=bpy.data.objects.new(name,mesh)
    coll.objects.link(o)
    if bevel:
        mod=o.modifiers.new('Soft-cut stone edges','BEVEL')
        mod.width=bevel; mod.segments=2; mod.limit_method='ANGLE'
    return o

def copy(o,x,y,z=0,a=0,scale=(1,1,1),name=None):
    n=o.copy(); n.location=(x,y,z); n.rotation_euler.z=a; n.scale=scale
    if name: n.name=name
    coll.objects.link(n)
    return n

cube_faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(x,y,z,w,d,h,m):
    X=w/2; Y=d/2
    add([pos(x+u,y+v,k) for k in (z,z+h) for u,v in [(-X,-Y),(X,-Y),(X,Y),(-X,Y)]],cube_faces,m)

def prism(points,z,h,m):
    n=len(points)
    add([pos(x,y,k) for k in [z,z+h] for x,y in points],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)

def lathe(x,y,z,profile,m,n=32,soft=True,phase=0):
    angles=[TAU*i/n+phase for i in range(n)]
    vs=[pos(x+r*cos(a),y+r*sin(a),z+h) for r,h in profile for a in angles]
    fs=[(k+i,k+(i+1)%n,k+(i+1)%n+n,k+i+n) for k in range(0,len(vs)-n,n) for i in range(n)]
    add(vs,fs,m,soft)
    if profile[0][0]>.001:add(vs[:n],[tuple(reversed(range(n)))],m)
    if profile[-1][0]>.001:add(vs[-n:],[tuple(range(n))],m)

def cyl(x,y,z,r,h,m,n=32):
    lathe(x,y,z,[(r,0),(r,h)],m,n,n>12)

def orb(x,y,z,r,h,m,n=20):
    lathe(x,y,z,[(max(.0001,r*cos(a)),h*sin(a)) for a in [pi*(j/10-.5) for j in range(11)]],m,n)

def panel(points,y,m):
    add([pos(x,y,z) for x,z in points],[tuple(range(len(points)))],m)

def strip(p,q,y,yy,m,soft=False):
    add([pos(x,y,z) for x,z in p]+[pos(x,yy,z) for x,z in q],[(i,i+1,i+1+len(p),i+len(p)) for i in range(len(p)-1)],m,soft)

def border(x,y,z,w,h,t,m,depth=.04):
    for s in (-1,1):box(x+s*(w-t)/2,y,z,t,depth,h,m)
    for a in (z,z+h-t):box(x,y,a,w,depth,t,m)

def curve(x,z,w,h,n=18):
    a=w*.5; rise=min(h*.48,w*.76)
    # Mughal four-centred arch: vertical haunch, tangent shoulder, pointed crown.
    half=[]
    for j in range(n+1):
        u=j/n
        X=1-1.41*u*u+.41*u**3
        H=1.89*u-1.56*u*u+.67*u**3
        half.append((a*X,rise*H))
    return [(x-a,z)]+[(x-X,z+h-rise+H) for X,H in half]+[(x+X,z+h-rise+H) for X,H in half[-2::-1]]+[(x+a,z)]

def archband(x,y,z,w,h,t,m,n=18):
    strip(curve(x,z,w,h,n),curve(x,z,w+2*t,h+t,n),y,y,m)

def archface(x,y,z,w,h,m,n=18):
    p=curve(x,z,w,h,n)
    panel(p[::-1],y,m)

def niche(x,y,z,w,h,W,H,depth,m,trim,inner,steps=18):
    p=curve(x,z,w,h,steps)
    for sign in [-1,1]:
        box(x+sign*(W+w)/4,y+depth/2,z,(W-w)/2,depth,H,m)
    top=[(a,z+H) for a,b in p[1:-1]]
    strip(p[1:-1],top,y,y,m)
    strip(p[1:-1],p[1:-1],y+depth,y,m,True)
    box(x,y+depth+.08,z,w+.04,.16,H,inner)
    box(x,y+depth/2,z-.035,w,depth,.07,m)
    archband(x,y-.023,z,w,h,min(.18,w*.036),trim,steps)
    archband(x,y-.025,z,w*1.065,h+w*.034,w*.013,trim,steps)

def rosette(x,y,z,r,m,other):
    pts=[(x+r*cos(i*pi/8)*(1 if i%2==0 else .62),z+r*sin(i*pi/8)*(1 if i%2==0 else .62)) for i in range(16)]
    panel(pts,y,m)
    panel([(x+r*.46*cos(i*pi/4),z+r*.46*sin(i*pi/4)) for i in range(8)],y-.008,other)

def vine(x,y,z,r):
    rosette(x,y,z,r*.26,ink,cream)
    rosette(x,y-.014,z,r*.14,petal,cream)
    for k in range(8):
        a=TAU*k/8
        pts=[]
        for j in range(13):
            t=j/12
            angle=a+.33*sin(t*pi*1.33)
            rad=r*(.21+.67*t)
            pts.append((x+rad*cos(angle),z+rad*sin(angle)))
        strip(pts,[(u+r*.016*cos(a+pi/2),v+r*.016*sin(a+pi/2)) for u,v in pts],y,y,jade)
        for j in [3,6,9]:
            u,v=pts[j]
            b=a+(-1)**j*.93
            panel([(u,v),(u+r*.14*cos(b-.38),v+r*.14*sin(b-.38)),(u+r*.22*cos(b),v+r*.22*sin(b)),(u+r*.14*cos(b+.38),v+r*.14*sin(b+.38))],y-.008,jade)
        u,v=pts[-1]
        rosette(u,y-.012,v,r*.089,petal,gold)

def jali(x,y,z,w,h,m):
    archface(x,y,z,w,h,dark)
    archband(x,y-.015,z,w,h,.105,m)
    for s in (-1,1):
        for i in range(1,10):
            a=x-w/2+i*w/10
            for j in range(int((h-w*.3)/(w*.2))):
                b=z+j*w*.2
                u=w*.1
                if b+2*u>z+h-w*.22-abs(a-x)*.8:continue
                strip([(a,b),(a+s*u,b+u),(a,b+2*u)],[(a+.072,b),(a+s*u+.072,b+u),(a+.072,b+2*u)],y-.021,y-.021,m)

def finial(x,y,z,h,big=False):
    profile=[(.09,0),(.09,.04),(.045,.08),(.027,.26),(.067,.31),(.075,.365),(.055,.42),(.023,.45),(.025,.51),(.055,.55),(.055,.60),(.023,.65),(.018,.75),(.038,.8),(.031,.842),(.012,.86),(.002,1)]
    lathe(x,y,z,[(a*h,b*h) for a,b in profile],gold,32)
    if big:
        pp=[(x+h*.139*cos(a),z+h*(.852+.139*sin(a))) for a in [pi*(.87+1.26*i/36) for i in range(37)]]
        qq=[(x+h*.139*cos(a),z+h*(.852+.139*sin(a)+.04*sin(pi*i/36))) for i,a in enumerate([pi*(.87+1.26*j/36) for j in range(37)])]
        strip(pp,qq,y,y,gold)

# Smooth pointed onion profiles with raised lotus-leaf ribs.
def dome(x,y,z,r,h,m,tip,n=64):
    controls=[(.86,0),(.955,.135),(1,.288),(.985,.417),(.91,.548),(.775,.67),(.575,.78),(.37,.855),(.16,.93),(.018,1)]
    prof=[]
    for k in range(len(controls)-1):
        a,b,c,d=[controls[min(len(controls)-1,max(0,i))] for i in (k-1,k,k+1,k+2)]
        for j in range(5):
            t=j/5
            prof.append(tuple(.5*(2*B+(-A+C)*t+(2*A-5*B+4*C-D)*t*t+(-A+3*B-3*C+D)*t*t*t) for A,B,C,D in zip(a,b,c,d)))
    prof.append(controls[-1])
    lathe(x,y,z,[(a*r,b*h) for a,b in prof],m,n)
    count=32 if r>10 else 16
    for j in range(count):
        vs=[]
        for k,(a,b) in enumerate(prof[31:]):
            t=k/(len(prof)-32)
            for l in range(5):
                u=l/4
                ang=TAU*(j+(u-.5)*min(1,t*3.4)**.65)/count
                rad=a*r+.005+r*.019*sin(pi*u)*sin(pi*t)**.6
                vs.append(pos(x+rad*cos(ang),y+rad*sin(ang),z+b*h))
        add(vs,[(i,i+1,i+6,i+5) for i in range(len(vs)-5) if i%5<4],cream,True)
    lathe(x,y,z,[(r*.866,-.12),(r*.89,0),(r*.889,h*.017),(r*.875,h*.022)],cream,n)
    finial(x,y,z+h-.04,tip if r>10 else tip*1.17,r>10)

def kiosk(x,y,z,r,H,m=iv):
    # Open pillared octagonal chhatri, scalloped spandrels and projecting eaves.
    cyl(x,y,z,r*1.05,.082*H,m,8)
    for j in range(8):
        a=TAU*j/8+pi/8
        u=x+r*.83*cos(a); v=y+r*.83*sin(a)
        lathe(u,v,z,[(r*s,H*t) for s,t in [(.14,.07),(.14,.13),(.092,.17),(.081,.78),(.145,.84),(.145,.91)]],m,8,False)
    lathe(x,y,z,[(r*a,H*b) for a,b in [(.93,.8),(.98,.86),(1.18,.91),(1.18,.945),(.9,1.01),(.9,1.08)]],m,8,False,pi/8)
    cyl(x,y,z+H*1.08,r*.84,H*.127,iv)
    dome(x,y,z+1.195*H,.96*r,1.21*r,iv,r*.75,40)

def spire(x,y,z,r,h,m=iv):
    lathe(x,y,z,[(a*r,b*h) for a,b in [(1,0),(1,.05),(.68,.07),(.57,.67),(.86,.7),(.86,.73),(.52,.74),(.51,.8),(.82,.85),(.65,.9),(.11,.96)]],m,12,False)
    finial(x,y,z+h*.935,h*.17)

group('01   |   Rauza   •   marble mausoleum')
Z=6.7
start()
def octagon(a,b):
    return [(-b,-a),(b,-a),(a,-b),(a,b),(b,a),(-b,a),(-a,b),(-a,-b)]
prism(octagon(25.96,15.45),Z,24.55,iv)
for z,a,b,h,m in [(Z,28.85,16.95,.42,ash),(Z+.42,28.64,16.8,.2,cream),(30.95,28.65,16.77,.46,ash),(31.41,28.97,16.88,.24,cream),(31.65,28.55,16.73,.85,iv),(32.5,28.7,16.8,.14,cream)]:
    prism(octagon(a,b),z,h,m)
finish('Chamfered octagon  |  roof and continuous cornice',.035)

def bay(x,z,W,H,upper):
    w=W*.701; h=H*.833
    niche(x,0,z,w,h,W,H,2.47,iv,ash,iv)
    border(x,-.055,z+.12,W-.32,H-.26,.084,ash)
    border(x,-.084,z+.32,W-.73,H-.69,.05,ink)
    archband(x,-.04,z,w+.33,h+.17,.062,ink)
    for s in (-1,1):
        vine(x+s*W*.297,-.084,z+H*.813,.567)
        for i in range(3):
            border(x+s*W*.422,-.094,z+.59+2.15*i,.54,1.98,.048,ash)
            rosette(x+s*W*.422,-.13,z+1.61+2.15*i,.162,petal,jade)
        box(x+s*(w*.5-.06),1.1,z,.12,2.18,.47,ash)
    archband(x,2.413,z+.3,w*.72,h*.8,.09,ash)
    jali(x,2.38,z+.42,w*.46,h*.61,ash)
    box(x,-.035,z,w+.3,.28,.36,cream)
    if upper:
        for j in range(15):
            u=x+(j-7)*w/15
            box(u,-.045,z+.36,w/19,.12,.59,ash)
            rosette(u,-.119,z+.66,.158,iv,ink)
        box(x,-.05,z+.95,w+.15,.27,.11,iv)

start()
for s in [-1,1]:
    for j in range(2):
        bay(s*12.72,Z+.59+11.82*j,7.96,11.82,j)
for s in [-1,1]:
    x=s*16.62
    cyl(x,-.05,Z+.3,.43,25.5,iv,12)
    for z in [Z+.7,18.9,30.65,31.6]:cyl(x,-.05,z,.53,.23,ash,12)
    spire(x,-.05,32.47,.63,6.35)
side=finish('Double arcades  |  south')
side.location.y=-28.5
start()
for j in range(2):
    z=Z+.59+11.82*j
    niche(0,0,z,7.8,10.12,16.69,11.82,2.52,iv,ash,iv)
    for x in (-6.49,6.49):
        border(x,-.05,z+.24,2.64,11.31,.09,ash)
        for k in range(3):border(x,-.065,z+.47+k*3.58,2.2,3.42,.045,ash)
    border(0,-.06,z+.23,10.3,11.34,.08,ink)
    archband(0,-.055,z,8.28,10.36,.08,ink)
    jali(0,2.43,z+.13,3.6,6.96,ash)
    for s in (-1,1):
        vine(s*3.59,-.09,z+9.82,.76)
        for k in range(3):
            archband(s*6.49,-.117,z+.65+3.58*k,1.56,2.75,.055,shadow,9)
            rosette(s*6.49,-.16,z+2.55+3.58*k,.31,ash,ink)
    box(0,-.04,z,8.2,.24,.43,cream)
corner=finish('Corner galleries  |  southeast')
corner.location=(22.6,-22.6,0); corner.rotation_euler.z=pi/4

start()
B=Z+.51
niche(0,-1.56,B,13.82,24.42,18.2,28.3,3.98,iv,ash,iv,32)
# Deep portal recess, stepped archivolts and upper perforated screens.
for t,m in [(.38,cream),(.54,ink),(.68,ash),(.84,cream)]:
    archband(0,-1.61-t*.018,B,13.82+2*t,24.42+t,.075,m,32)
for t,w,m in [(0,.21,cream),(.25,.078,ink),(.43,.06,ink),(.81,.085,ink),(.96,.15,cream)]:
    border(0,-1.625-t*.031,B,18.2-2*t,28.24-t,w,m,.095)
for s in [-1,1]:
    for j in range(108):
        x=s*8.47
        z=B+.28+j*.251
        rosette(x,-1.705,z,.134,ink,cream)
    vine(s*4.88,-1.706,B+24.18,1.88)
    for j in range(8):
        vine(s*(1.4+j*.77),-1.703,B+26.38,.334)
    for j in range(72):
        x=s*7.97
        z=B+.54+j*.365
        panel([(x-.046,z),(x+.046,z),(x+.046,z+.225),(x-.046,z+.27)],-1.719,ink)
    for j in range(6):
        border(s*8.165,-1.707,B+.52+j*3.08,.18,2.95,.03,ash)
    cyl(s*9.02,-1.49,B,.33,28.45,cream,12)
    spire(s*9.02,-1.49,B+28.28,.69,6.46)
for j in range(66):rosette((j-32.5)*.252,-1.709,B+27.61,.129,ink,cream)
for z,h,d,m in [(B+28.19,.23,.6,ash),(B+28.42,.19,.82,cream),(B+28.61,.33,.4,iv)]:
    box(0,-1.41,z,18.7,d,h,m)
box(0,1.55,B+24.86,17.9,5.79,3.68,iv)
frame(0,-2.22)
for i in range(3):
    y=4.48-i*.05
    archband(0,y,B+.24,10.02+i*.58,19.36+i*.44,.11,ash)
border(0,4.27,B+.18,8.35,11.21,.23,ash)
border(0,4.24,B+.4,7.78,10.66,.11,ink)
archface(0,4.13,B+.05,5.43,9.04,dark)
archband(0,4.1,B+.05,5.5,9.06,.29,ash)
archband(0,4.06,B+.05,6.29,9.49,.08,ink)
jali(0,4.01,B+11.64,4.9,6.33,ash)
for k in range(-4,5):
    box(k*.583,4.026,B+.14,.055,.045,5.49,ash)
for k in range(6):
    box(0,4.019,B+.31+.94*k,5.31,.081,.043,ash)
for k in range(3):
    for s in [-1,1]:
        vine(s*5.48,4.012,B+2.33+4*k,.81)
for s in (-1,1):
    for j in range(3):
        border(s*5.47,4.18,B+.5+j*4,1.92,3.7,.1,ash)
        rosette(s*5.47,4.1,B+2.3+j*4,.49,petal,jade)
for i in range(17):
    t=i/16
    w=13.75-3.92*t
    p=curve(0,B+13.05,w,11.29-2.2*t,28)[1:-1]
    q=curve(0,B+13.05,w-.105,11.23-2.2*t,28)[1:-1]
    strip(p,q,.7+3.3*t,.73+3.3*t,ash,True)
portal=finish('Pishtaq  |  south  •  floral inlay and vaulted iwan')
portal.location.y=-28.5
for j,label in enumerate(['East','North','West'],1):
    a=j*pi/2
    for ob in [side,corner,portal]:
        x,y,z=ob.location
        copy(ob,x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z,ob.rotation_euler.z+a,name=ob.name.split('|')[0]+'|  '+label)

start()
cyl(0,0,31.95,13.43,8.4,iv,128)
for z,r,h,m in [(32.6,13.9,.35,cream),(33.2,13.74,.27,ash),(38.21,13.54,.14,ash),(38.55,13.72,.25,cream),(39.1,13.59,.15,ink),(39.36,13.86,.29,cream),(39.7,13.79,.58,ash)]:
    cyl(0,0,z,r,h,m,128)
for j in range(96):
    a=TAU*j/96
    frame(13.44*sin(a),-13.44*cos(a),a)
    archband(0,-.012,33.62,.79,3.88,.07,shadow,6)
    rosette(0,-.03,36.16,.226,ash,shadow)
frame()
dome(0,0,40.09,15.53,24.54,iv,8.55,144)
finish('Great dome  |  drum, lotus crown and gilded crescent')
start()
kiosk(0,0,32.52,4.59,7.4)
ch=finish('Roof chhatri  |  southwest')
ch.location=(-14.15,-14.15,0)
for x,y in [(14.15,-14.15),(-14.15,14.15),(14.15,14.15)]:copy(ch,x,y)
start()
for x,y in octagon(28.48,16.66):
    if abs(x)>20:continue
    spire(x,y,32.58,.46,4.9)
for i in range(4):
    a=pi/4+i*pi/2
    frame(31.91*sin(a),-31.91*cos(a),a)
    for s in (-1,1):spire(8.17*s,0,32.5,.56,6.5)
finish('Guldastas  |  corner pinnacles')

group('02   |   Four minarets and marble platform')
start()
box(0,0,.02,96.4,96.4,.61,ash)
box(0,0,.63,95.5,95.5,5.63,iv)
box(0,0,6.26,96,96,.29,ash)
box(0,0,6.55,96.14,96.14,.15,cream)
for j in range(4):
    a=j*pi/2
    frame(47.76*sin(a),-47.76*cos(a),a)
    for i in range(-15,16):
        x=i*3.05
        border(x,-.03,.91,2.89,5.02,.084,ash)
        archband(x,-.083,1.19,2.11,4.16,.117,ash,9)
        archface(x,-.056,1.19,2.11,4.16,ash,9)
        archface(x,-.093,1.31,1.93,3.78,iv,9)
    for s in (-1,1):
        for i in range(16):
            box(s*(3.1+i*.435),-1.27,.09,.47,2.99,(i+1)*.41,iv)
finish('Chabutra  |  marble plinth and twin flights')
start()
cyl(0,0,Z,3.82,.54,ash,12)
cyl(0,0,Z+.54,3.57,.49,iv,12)
for k,(z,h,r,b) in enumerate([(7.71,11.15,3.03,2.65),(18.86,10.66,2.65,2.24),(29.52,10.14,2.24,1.85)]):
    lathe(0,0,z,[(r,0),(b,h)],iv,64)
    for j in range(1,10):
        rr=r+(b-r)*j/10
        cyl(0,0,z+h*j/10,rr+.021,.045,shadow,64)
    for j in range(12):
        a=j*TAU/12
        frame(0,0,a)
        add([pos(u,-v-.014,t) for u,v,t in [(-.035,r,z),(.035,r,z),(.035,b,z+h),(-.035,b,z+h)]],[(0,1,2,3)],ash)
        if j%3==0:
            archface(0,-(r*.39+b*.61)-.05,z+h*.63,.49,1.47,dark,8)
            archband(0,-(r*.39+b*.61)-.065,z+h*.63,.5,1.47,.096,ash,8)
    frame()
    top=z+h
    lathe(0,0,top,[(b+.06,-1.36),(b+.22,-1.19),(b+.25,-1.03),(b+.48,-.78),(b+.58,-.54),(b+.98,-.27),(b+1,-.08),(b+.98,0)],cream,56)
    for j in range(40):
        a=TAU*j/40
        frame(0,0,a)
        box(0,-b-.83,top,.21,.18,.82,iv)
        box(0,-b-.46,top-.82,.17,.65,.49,ash)
    frame()
    for dz in [0,.76]:cyl(0,0,top+dz,b+.99,.14,iv,64)
    cyl(0,0,top+.89,b+.96,.042,ash,64)
kiosk(0,0,40.56,2.37,3.56)
minaret=finish('Minar  |  three balconies and open crown')
minaret.location=(-42.9,-42.9,0)
for x,y in [(42.9,-42.9),(42.9,42.9),(-42.9,42.9)]:copy(minaret,x,y)

group('03   |   Masjid and Mihman Khana')
start()
box(0,0,0,63,25,.91,rose)
box(0,0,.91,61.4,23.6,.36,iv)
box(0,1,1.27,58,18.4,13.2,clay)
for j in range(2):
    frame(0,(-1 if j==0 else 1)*11.54,pi*j)
    for s in (-1,1):
        for k in range(2):
            x=s*(11.88+k*8.48)
            niche(x,0,1.32,5.87,10.28,8.48,12.88,2.88,clay,iv,red,12)
            archface(x,2.81,1.33,4.08,8.18,dark,12)
            border(x,-.08,1.58,8.1,12.27,.12,iv)
            for t in [-1,1]:rosette(x+2.46*t,-.11,10.85,.46,cream,red)
        box(s*26.9,0,1.26,4.66,2,13.19,red)
        for k in range(2):
            border(s*26.9,-1.09,1.58+6.22*k,4.28,5.9,.12,iv)
            archface(s*26.9,-1.16,1.83+k*6.22,2.6,4.87,clay)
    niche(0,-1.86,1.33,11.23,15.55,15.38,18.11,4.45,red,iv,clay)
    archface(0,2.49,1.33,8.21,12.67,dark)
    archband(0,2.46,1.33,8.21,12.67,.21,iv)
    border(0,-1.94,1.4,14.92,17.8,.24,iv)
    border(0,-1.95,1.61,14.15,17.14,.068,iv)
    for t in [-1,1]:
        rosette(4.3*t,-2,15.77,.91,iv,red)
        spire(7.52*t,-1.7,19.34,.54,3.92,clay)
    for z,w,d,h,m in [(14.06,59,.45,.26,iv),(14.34,59,.66,.19,rose),(14.58,58,.31,.67,red)]:
        box(0,0,z,w,d,h,m)
    for j in range(59):box(j-29,0,15.24,.59,.29,.43,clay)
for s in [-1,1]:
    frame(s*29,0,s*pi/2)
    for j in range(-1,2):
        border(j*6.34,-.09,1.72,6.02,12.32,.12,iv)
        archface(j*6.34,-.18,1.86,4.91,9.98,red)
        archband(j*6.34,-.21,1.86,4.91,9.98,.16,cream)
        archface(j*6.34,-.23,1.88,3.44,7.32,dark)
frame()
for j in [-1,0,1]:
    x=j*16.82; r=7.05 if j==0 else 5.72
    cyl(x,0,14.35,r*.94,3.27,red,48)
    for z in [14.68,16.94,17.31]:cyl(x,0,z,r*.97,.2,iv,48)
    dome(x,0,17.61,r,r*1.42,iv,r*.55)
for s in [-1,1]:
    for t in [-1,1]:
        x=s*28.23;y=t*10.45
        cyl(x,y,1.26,2.51,14.45,clay,8)
        for z in [2,7.3,13.8,15.48]:cyl(x,y,z,2.66,.29,iv,8)
        kiosk(x,y,15.72,2.14,3.72,clay)
mosque=finish('Masjid  |  west')
mosque.location=(-116,0,.12);mosque.rotation_euler.z=pi/2
copy(mosque,116,0,.12,-pi/2,name='Jawab  |  east guest pavilion')

group('04   |   Riverfront terrace and garden walls')
start()
box(0,-2,-8.83,302,114,8.86,red)
box(0,-2,.03,302,114,.065,clay)
for s in (-1,1):
    box(s*74,-1,.1,46,92,.025,rose)
    for j in range(19):
        box(s*74,-45+5*j,.13,46,.1,.02,iv)
    for j in range(10):
        box(s*(51.4+j*5),0,.13,.1,90,.016,iv)
for j in range(61):
    x=(j-30)*4.9
    border(x,55.052,-8.35,4.64,7.75,.105,rose)
    archface(x,55.12,-8.32,3.98,7.02,clay,9)
    archband(x,55.19,-8.32,3.98,7.02,.1,rose,9)
    if j%3==0: archface(x,55.23,-7.94,1.48,3.47,red)
for z,m in [(-8.56,rose),(-1.19,rose),(-.53,iv),(-.25,clay)]:box(0,55,z,302,.78,.21,m)
for s in (-1,1):
    for y in (51,-55,-206,-352):
        x=s*147.3
        cyl(x,y,-8.62 if y>0 else -.44,6.01,18.12 if y>0 else 9.94,clay,8)
        for z in [.36,7.68,9.24]:cyl(x,y,z,6.21,.33,iv,8)
        kiosk(x,y,9.57,4.94,4.55,clay)
    box(s*150,-201,-1,2.2,300,6.53,clay)
    box(s*150,-201,5.53,2.48,300,.29,rose)
    for j in range(100):
        box(s*150,-349+j*3,5.82,2,1.65,.61,red)
    box(86*s,-354,-.2,128,2.31,6.71,clay)
    box(86*s,-354,6.45,128,2.66,.25,rose)
finish('Enclosure  |  red sandstone ramparts and octagonal towers')
group('05   |   Darwaza-i Rauza   •   southern gateway')
start()
box(0,0,.04,45,27,1.18,red)
for s in [-1,1]:
    box(14.94*s,0,1.22,12.24,22,18.89,clay)
    for t in [-1,1]:
        cyl(20.65*s,10*t,1.21,3.72,19.72,red,8)
        for z in [1.81,10.25,19.82,20.76]:cyl(20.65*s,10*t,z,3.95,.26,iv,8)
        kiosk(20.65*s,10*t,21.04,3.16,4.01,clay)
for j in range(2):
    frame(0,(-1 if j==0 else 1)*13.01,pi*j)
    niche(0,0,1.2,13.45,20.51,18.22,23.42,4.11,clay,iv,red)
    archface(0,4.03,1.27,10.69,17.44,dark)
    border(0,-.13,1.24,17.72,22.99,.41,iv)
    for s in [-1,1]:
        rosette(s*5.16,-.2,20.65,1.04,cream,red)
        for k in [0,1]:
            niche(13.34*s,1.21,1.22+9.37*k,5.96,7.65,8.39,9.35,.66,clay,cream,red)
            border(13.34*s,1.13,1.42+9.37*k,8.06,8.82,.109,iv)
        spire(s*9.14,0,24.54,.63,5.37)
    box(0,.28,24.58,18.9,2,.45,iv)
    for k in range(-5,6):kiosk(k*1.61,.27,25.02,.71,1.24)
gate=finish('Great gate  |  two rows of eleven cupolas')
gate.location.y=-355

group('06   |   Chahar bagh   •   four gardens and waterworks')
start()
C=-205
box(0,-209,-8.92,305,300,8.35,earth)
box(0,-207,-.57,300,296,.32,grass)
for j in range(2):
    frame(0,C,j*pi/2)
    for s in [-1,1]:
        # Axial waterways, stone kerbs, planting strips and paved walks.
        box(0,83*s,-.265,6.4,134,.33,water)
        for t in [-1,1]:
            box(3.36*t,83*s,-.3,.44,134,.57,iv)
            box(5.17*t,83*s,-.26,3.22,134,.415,path)
            box(6.86*t,83*s,-.26,.25,134,.49,cream)
            box(8.41*t,83*s,-.25,2.9,134,.29,soil)
            box(10.04*t,83*s,-.27,.38,134,.5,rose)
            box(12.08*t,83*s,-.265,3.76,134,.39,path)
            for i in range(67):
                u=(16+2*i)*s
                box(5.17*t,u,.157,3.2,.034,.01,red)
                box(12.08*t,u,.127,3.75,.045,.012,red)
            for off in [3.89,6.44,10.48,13.68]:box(off*t,83*s,.16,.077,134,.015,iv)
        for i in range(16):
            y=(19.75+i*8.16)*s
            cyl(0,y,.06,.29,.14,ash,16)
            lathe(0,y,.18,[(.18,0),(.095,.12),(.06,.28),(.115,.33),(.037,.37)],gold,14)
    for j2 in (-1,1):
        for off in [47.6,81.6,115.6,146]:
            for s in [-1,1]:
                box(off*j2,80*s,-.32,2.23,132,.39,path)
                for t in [-1,1]:box(off*j2+1.14*t,s*80,-.21,.135,132,.35,rose)
frame()
box(0,C,-.28,32.3,32.3,.54,ash)
box(0,C,.26,31.8,31.8,.27,iv)
box(0,C,.53,25.3,25.3,.102,water)
for j in range(4):
    frame(0,C,j*pi/2)
    box(0,-12.9,.53,26.3,.55,.29,cream)
    box(0,-14.78,.53,30,.083,.021,ink)
    box(0,-15.4,.53,31,.16,.019,ash)
    for s in (-1,1):box(13.41*s,-13.43,.53,.43,.43,.22,iv)
frame()
finish('Raised marble tank  |  axial channels and paths')
start()
for axis in [0,pi/2]:
    frame(0,C,axis)
    for s in (-1,1):
        for i in range(16):
            y=(19.75+i*8.16)*s
            H=R(.49,.82)
            lathe(0,y,.51,[(.034,0),(.023,.24),(.017,H*.84),(.038,H)],jet,8)
            for j in range(9):
                a=TAU*j/9
                for k in range(5):
                    t=R(.03,1)
                    d=(.14+i%3*.024)*t
                    cyl(d*cos(a),y+d*sin(a),.51+H-(H+.39)*t*t,R(.006,.019),R(.026,.092),jet,5)
            for r in [.381,.53,.71]:
                lathe(0,y,.066,[(r,0),(r+.025,.007),(r+.087,0)],water,32)
finish('Fountains  |  jets and ripples')

group('07   |   Cypress avenues, orchard groves and flowers')
def clump(x,y,z,r,h,m,n=9,rows=6,irregular=.21):
    vs=[]
    for i in range(rows+1):
        a=pi*(i/rows-.5)
        for j in range(n):
            b=TAU*(j+.33*(i%2))/n
            k=R(1-irregular,1+irregular)
            vs.append((x+r*k*cos(a)*cos(b),y+r*k*cos(a)*sin(b),z+h*sin(a)*k))
    fs=[]
    for i in range(rows):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n
            fs.extend([(a,b,a+n),(b,b+n,a+n)])
    add(vs,fs,m,True)

def twig(p,q,r,m):
    v=Vector(q)-Vector(p)
    axis=v.normalized()
    b=axis.orthogonal().normalized()*r
    c=axis.cross(b)
    vs=[Vector(pt)+(b*cos(a)+c*sin(a))*k for pt,k in [(p,1),(q,.47)] for a in [j*TAU/5 for j in range(5)]]
    add(vs,[(j,(j+1)%5,(j+1)%5+5,j+5) for j in range(5)],m)

def spray(x,y,z,r,h,m,count):
    vs=[];fs=[]
    for i in range(count):
        a=R(0,TAU); b=R(-1.3,1.45)
        X=x+r*cos(a)*cos(b)*R(.81,1.12)
        Y=y+r*sin(a)*cos(b)*R(.81,1.12)
        Z=z+h*sin(b)*R(.84,1.13)
        l=R(.078,.205); u=R(0,TAU); dx=l*cos(u); dy=l*sin(u)
        dz=l*R(-.45,1.65)
        k=len(vs)
        vs.extend([(X,Y,Z),(X+dx*.5-dy*.39,Y+dy*.5+dx*.39,Z+dz*.66),(X+dx,Y+dy,Z+dz),(X+dx*.5+dy*.39,Y+dy*.5-dx*.39,Z+dz*.58)])
        fs.append((k,k+1,k+2,k+3))
    add(vs,fs,m)

def sarv(kind):
    start()
    cyl(0,0,0,.107,4.6,wood,9)
    for i in range(19):
        f=i/19
        r=.845*(1-f**1.48)**.83
        z=1.13+f*5.98
        clump(0,0,z,r*.71,.59,green[kind],10,5)
        for j in range(6):
            a=(j+R(-.45,.45))*TAU/6+i*2.44
            x=cos(a)*r*.65;y=sin(a)*r*.65
            u=r*R(.32,.53); h=R(.41,.77)
            m=green[random.choice([kind,kind,kind+1])]
            clump(x,y,z,u*.89,h*.86,m,7,5,.21)
            spray(x,y,z,u*1.21,h*1.12,m,225)
            spray(x,y,z,u*1.33,h*1.16,green[kind+1],41)
    return finish('Sarv  |  cypress')

def tree(kind):
    start()
    twig((0,0,0),(.11,.04,3.92),.23,wood)
    for j in range(11):
        a=j*2.4; r=R(1.12,2.32) if j<9 else .6
        z=R(3.2,4.5) if j<9 else 5.34
        x=r*cos(a);y=r*sin(a)
        twig((0,0,R(1.36,2.64)),(x,y,z),.091,wood)
        for k in range(5):
            u=x+R(-.68,.68);v=y+R(-.68,.68);w=z+R(-.18,.71)
            rad=R(.63,1.17); h=R(.54,1.06)
            m=green[random.choice([kind,kind+1,kind,kind+2])]
            clump(u,v,w,rad*.82,h*.8,m,9,6,.2)
            spray(u,v,w,rad,h,m,340)
            spray(u,v,w,rad*1.09,h*1.09,green[kind+1],150)
            if kind==3 and k%2==0:
                for i in range(6):
                    ang=R(0,TAU)
                    clump(u+.93*rad*cos(ang),v+.93*rad*sin(ang),w-R(.1,.62),.085,.087,flower[5],5,3,.08)
    return finish('Orchard  |  citrus and flowering trees')

cypresses=[sarv(i) for i in [0,1,0]]
trees=[tree(i) for i in [2,3,4,3,2]]
def plant(templates,x,y,z,sz,factor=1):
    o=random.choice(templates)
    copy(o,x,y,z,R(0,TAU),(sz,sz,sz*factor))

for orient in [0,1]:
    for s in [-1,1]:
        for t in [-1,1]:
            for i in range(17):
                u=8.44*t;v=s*(20+i*7.93)
                x,y=(u,C+v) if not orient else (v,C+u)
                plant(cypresses,x,y,0,R(.81,1.03),R(.86,1.12))
for s in [-1,1]:
    for t in [-1,1]:
        for i in range(4):
            for j in range(4):
                for k in range(4):
                    for l in range(4):
                        if random.random()<.16:continue
                        x=18.3+i*34+k*7.8+R(-.93,.93)
                        y=18.3+j*34+l*7.8+R(-.93,.93)
                        sz=R(.76,1.56) if i>0 else R(.55,1.01)
                        plant(trees,s*x,C+t*y,-.24,sz,R(.91,1.26))

# Repeated flower beds with individual leaves and cups, interspersed with topiary.
beds=[]
for k in range(4):
    start()
    for j in range(25):
        x=R(-1.08,1.08);y=R(-1.87,1.87)
        z=R(.26,.52)
        clump(x,y,z-.04,.271,.239,random.choice(green[1:4]),8,5,.25)
        spray(x,y,z,.327,.268,green[3],191)
        spray(x,y,z,.36,.255,green[2],102)
        for l in range(13):
            u=x+R(-.31,.31);v=y+R(-.31,.31);w=z+R(.16,.39)
            m=flower[random.choice([[0,5,0],[1,2,1],[2,3,4],[3,5,3]][k])]
            twig((x,y,z-.13),(u,v,w),.006,green[3])
            radius=R(.041,.071)
            a=R(0,TAU)
            for p in range(6):
                angle=a+p*TAU/6
                c=cos(angle);s=sin(angle)
                lift=R(.34,.86)
                shape=[(0,0,0),(.48,-.32,.11),(.83,-.41,lift*.71),(1.03,-.12,lift),(.998,.28,lift),(.61,.39,lift*.46),(.43,.13,.16)]
                add([(u+radius*(b*c-d*s),v+radius*(b*s+d*c),w+radius*h) for b,d,h in shape],[(0,1,6),(1,2,3,6),(3,4,5,6),(5,0,6)],m,True)
            clump(u,v,w+.009,.017,.014,flower[0],6,3,.11)
    beds.append(finish('Parterre  |  seasonal blossoms'))
for orient in (0,1):
    for s in (-1,1):
        for t in (-1,1):
            for j in range(34):
                u=8.46*s;v=(18.2+3.922*j)*t
                x,y=(u,C+v) if not orient else (v,C+u)
                copy(beds[(j//2)%4],x,y,0,orient*pi/2)
for o in trees+cypresses+beds:bpy.data.objects.remove(o,do_unlink=True)
group('08   |   Yamuna and distant riverbank')
start()
box(0,224,-9.69,3500,337,.84,river)
box(0,1411,-16,4200,2040,7.31,earth)
for s in (-1,1):
    box(s*910,-466,-13.45,1518,1042,12,earth)
box(0,-712,-11,304,706,9.67,earth)
for j in range(2200):
    x=R(-980,980);y=R(405,1320)
    a=R(3,12)
    clump(x,y,-8+a*.37,a*1.57,a,random.choice(green[2:7]),8,5,.33)
for s in [-1,1]:
    for j in range(260):
        x=R(156,430)*s; y=R(-390,43)
        r=R(2.5,8)
        clump(x,y,-2+r*.4,r*1.22,r,random.choice(green[2:7]),8,5,.3)
finish('Yamuna  |  floodplain and wooded far bank')
start()
for j in range(165):
    x=j*12-980
    y=396+14*sin(x*.016)+9*sin(x*.036)
    clump(x,y,-13,18,6.35,earth,16,7,.15)
finish('Sandbars along the Yamuna')
far_trees=[]
for k in range(3):
    start()
    twig((0,0,0),(.1,0,4),.28,wood)
    for i in range(13):
        a=TAU*i/13
        clump(1.75*cos(a),1.75*sin(a),R(3,5.4),R(1.2,2.3),R(1.2,2.4),random.choice(green[1:6]),8,5,.32)
    far_trees.append(finish('Far bank  |  forest'))
for j in range(1160):
    x=R(-740,740)
    y=R(410,590)+14*sin(x*.016)+9*sin(x*.036)
    plant(far_trees,x,y,-8.76,R(1.25,3.2))
for o in far_trees:bpy.data.objects.remove(o,do_unlink=True)

group('09   |   Morning light and cameras')
world=bpy.data.worlds.new('Agra  |  early morning')
scene.world=world;world.use_nodes=True
nt=world.node_tree; nd=nt.nodes; link=nt.links.new
bg=nd.get('Background')
bg.inputs['Strength'].default_value=.64
tc=nd.new('ShaderNodeTexCoord');tc.location=(-1080,0)
sep=nd.new('ShaderNodeSeparateXYZ');sep.location=(-860,120)
link(tc.outputs['Normal'],sep.inputs[0])
mul=nd.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=-1;mul.location=(-660,150)
link(sep.outputs['Z'],mul.inputs[0])
sky=nd.new('ShaderNodeValToRGB');sky.location=(-440,210)
ramp=sky.color_ramp
ramp.elements[0].color=(1.24,1.14,.94,1)
ramp.elements[1].color=(.084,.27,.64,1)
for f,color in [(.095,(.74,.97,1.18,1)),(.34,(.31,.609,1.02,1)),(.69,(.15,.42,.87,1))]:
    ramp.elements.new(f).color=color
link(mul.outputs[0],sky.inputs[0])
noise=nd.new('ShaderNodeTexNoise');noise.location=(-670,-210)
noise.inputs['Scale'].default_value=5.45;noise.inputs['Detail'].default_value=6
noise.inputs['Roughness'].default_value=.62
link(tc.outputs['Normal'],noise.inputs['Vector'])
cloud=nd.new('ShaderNodeValToRGB');cloud.location=(-405,-172)
cloud.color_ramp.elements[0].position=.501
cloud.color_ramp.elements[1].position=.698
cloud.color_ramp.elements[1].color=(.68,.68,.68,1)
link(noise.outputs[0],cloud.inputs[0])
mix=nd.new('ShaderNodeMixRGB');mix.location=(-130,20)
mix.inputs[2].default_value=(1.43,1.32,1.17,1)
link(cloud.outputs[0],mix.inputs[0]);link(sky.outputs[0],mix.inputs[1]);link(mix.outputs[0],bg.inputs['Color'])
bg.location=(110,0);nd.get('World Output').location=(360,0)
ld=bpy.data.lights.new('Sunrise  |  east-southeast','SUN')
ld.energy=5.3;ld.angle=radians(2.7);ld.color=(1,.805,.59)
sun=bpy.data.objects.new('Morning sun',ld);coll.objects.link(sun)
sun.location=(86,-62,54);sun.rotation_euler=Vector((-86,62,-54)).to_track_quat('-Z','Y').to_euler()

def camera(name,eye,target,lens):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);coll.objects.link(o)
    d.lens=lens; d.clip_end=3200;d.clip_start=.15;d.passepartout_alpha=1
    o.location=eye;o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return o

hero=camera('01  |  The reflecting pool',(0,-215.9,4.3),(0,0,23.8),46)
aerial=camera('02  |  Above the orchards',(82,-281,126),(0,-35,11),33)
detail=camera('03  |  Marble and pietra dura',(65,-121,23),(0,0,32),37)
plan=camera('04  |  The garden from the great gate',(32,-493,266),(0,-137,1),36)
reflection=camera('05  |  A mirror of heaven',(0,-217.1,2.04),(0,0,1.55),33)
scene.camera=hero
scene.render.engine='CYCLES'
scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=2
scene.cycles.transparent_max_bounces=4
scene.cycles.use_adaptive_sampling=True
scene.render.resolution_x=2000;scene.render.resolution_y=1350
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.28
scene.render.filepath='//Taj Mahal - Garden.png'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active
        v.clip_end=3500;v.clip_start=.1
        v.overlay.show_overlays=False
        v.shading.color_type='MATERIAL';v.shading.light='STUDIO';v.shading.show_cavity=True
        v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=6
        v.region_3d.view_distance=155;v.region_3d.view_location=(0,-42,15)
scene.cycles.device='GPU'
exec(compile((work/'life.py').read_text(encoding='utf-8'),'life.py','exec'))
bpy.context.preferences.filepaths.save_version=0
print('Built', len(scene.objects),'objects',sum(len(m.polygons) for m in bpy.data.meshes),'unique faces',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(work/'model.blend'),compress=True)
