import bpy
from mathutils import Vector as V
from math import *
from random import Random
R=Random(419);U=R.uniform;pick=R.choice
mats=[];vs=[];fs=[];idx=[];smooth=[]
def mat(name,h,rough=.61,metal=0,grain=48):
    m=bpy.data.materials.new(name);m.use_nodes=True
    col=[(x/255)**2.2 for x in bytes.fromhex(h)]
    m.diffuse_color=(*col,1)
    n=m.node_tree.nodes;l=m.node_tree.links.new
    p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    xyz=n.new('ShaderNodeTexCoord');no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=grain;no.inputs['Detail'].default_value=5
    l(xyz.outputs['Object'],no.inputs[0])
    ra=n.new('ShaderNodeValToRGB');a,b=ra.color_ramp.elements
    a.position=.24;b.position=.76;a.color=(*(v*.43 for v in col),1);b.color=(*(v*1.37 for v in col),1)
    l(no.outputs[0],ra.inputs[0]);l(ra.outputs[0],p.inputs[0])
    bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.003;bump.inputs['Strength'].default_value=.4
    l(no.outputs[0],bump.inputs['Height']);l(bump.outputs[0],p.inputs['Normal'])
    mats.append(m);return len(mats)-1
wood=mat('Sheesham','73412a',grain=12);edge=mat('Oiled wood','43231b',.38);reed=mat('Cane','c49452')
brass=mat('Bell metal','d79b48',.31,.81);tin=mat('Wrought iron','423732',.42,.73)
clay=mat('Fired clay','b45d39');cord=mat('Coir','a28355')
linen=[mat('Handloom',h,.78) for h in ['b02d1a','18495d','dc8a23','416445','753044','e9c998','442d46','14514b','cd5b36']]
fruit=[mat('Fruit and spice',h,.43) for h in ['ce2e14','a31213','e99514','a3a232','64311b','bd7933','6e8231','eac672']]
def poly(v,f,m,s=False):
    k=len(vs);vs.extend(v);fs.extend([tuple(k+j for j in t) for t in f]);idx.extend([m]*len(f));smooth.extend([s]*len(f))
def done(name,parent=None,bev=0):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs)
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',idx);me.polygons.foreach_set('use_smooth',smooth);me.update()
    ob=bpy.data.objects.new(name,me);col.objects.link(ob);ob.parent=parent
    if bev:
        b=ob.modifiers.new('Rounded edges','BEVEL');b.width=bev;b.segments=2
    vs.clear();fs.clear();idx.clear();smooth.clear()
    return ob
def box(x,y,z,a,b,c,m):
    poly([(x+i*a*.5,y+j*b*.5,z+k*c*.5) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],m)
def rings(v,n,m):
    L=len(v)
    poly(v,[(j+i,j+(i+1)%n,j+n+(i+1)%n,j+n+i) for j in range(0,L-n,n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(L-n,L))],m,True)
def tube(a,b,r,m,n=8,t=None):
    a,b=V(a),V(b);d=(b-a).normalized();j=d.orthogonal().normalized();k=d.cross(j)
    rings([p+(cos(i*tau/n)*j+sin(i*tau/n)*k)*w for p,w in [(a,r),(b,r if t is None else t)] for i in range(n)],n,m)
def vase(x,y,z,profile,m,n=20):
    rings([(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z+h) for h,r in profile for i in range(n)],n,m)
def oval(x,y,z,a,b,c,m,n=12):
    rings([(x+a*cos(j)*cos(i*tau/n),y+b*cos(j)*sin(i*tau/n),z+c*sin(j)) for j in [-1.53,-1.08,-.57,0,.57,1.08,1.53] for i in range(n)],n,m)
def stall(s,y,kind):
    x=3.1*s
    for k in range(5):box(x+(.22*k-.44),y,.751,.217,3.49,.078,pick([wood,edge,wood]))
    for j in [-1,1]:
        box(x+j*.46,y,.629,.08,3.4,.16,edge)
        for t in [-1,1]:box(x+j*.46,y+t*1.57,.351,.115,.115,.708,wood)
    done('Timber counter',bev=.005)
    base=pick(linen)
    box(x,y,.795,1.12,3.22,.012,base)
    box(s*2.54,y,.55,.014,3.22,.498,base)
    for h in [.334,.36,.371,.681,.728]:box(s*2.531,y,h,.006,3.22,.007 if h!=.36 else .015,reed)
    if kind==0:
        for j in range(5):
            for k in range(2):
                if k==1 and j==2:continue
                a=x+s*(k-.5)*.508;b=y+(j-2)*.635
                h=.811+.076*k
                if k:box(a,b,.843,.454,.46,.084,wood)
                vase(a,b,h,[(0,.133),(.012,.145),(.135,.245),(.15,.246),(.15,.234),(.105,.19)],pick([cord,clay,brass]),22)
                for q in range(6):
                    t=.025+.022*q;radius=.135+t*.79
                    vase(a,b,h,[(t,radius),(t+.006,radius+.009),(t+.011,radius+.004)],reed,22)
                g=(j+3*k)%8
                if g in [2,4,5]:
                    vase(a,b,h,[(.121,.221),(.152,.207),(.31,.044),(.325,.008)],fruit[g])
                    for _ in range(160 if y<16 else 20):
                        rr=U(.02,.212);t=U(0,tau)
                        oval(a+rr*cos(t),b+rr*sin(t),h+.34-rr*.92,.009,.009,.006,fruit[g],5)
                else:
                    for q in range(4):
                        rad=.185-.045*q
                        for w in range(max(1,12-3*q)):
                            t=w*tau/(12-3*q)+.43*q
                            p=a+rad*cos(t);v=b+rad*sin(t);z=h+.15+.059*q+U(-.008,.008)
                            oval(p,v,z,.05,.049,.047,fruit[pick([g,1]) if g==0 else g],9)
                            if g<2:tube((p,v,z+.041),(p+.005,v,z+.059),.008,edge,5,.013)
        for j in range(4):
            a=s*2.15;b=y-1.19+j*.46
            vase(a,b,0,[(0,.103),(.05,.156),(.24,.201),(.37,.173),(.435,.08),(.485,.079),(.488,.103),(.518,.096),(.518,.069),(.43,.068)],clay)
    elif kind==1:
        for j in range(5):
            for k in range(2 if j==2 else R.randint(3,6)):
                a=x+U(-.04,.04);b=y+(j-2)*.628+U(-.023,.023);z=.844+.093*k
                m=pick(linen)
                box(a,b,z,.91,.57,.09,m)
                for l in [-1,1]:
                    for d in [.195,.226,.244]:box(a,b+l*d,z,.918,.008,.095,reed)
        for j in range(9):
            if j in [3,4,5]:continue
            a=s*3.455;b=y-1.32+.33*j
            h=U(1.39,1.98)
            tube((a,b,.8),(a,b,h),.119,pick(linen),16)
            tube((a,b,h-.068),(a,b,h-.05),.12,reed,16)
            tube((a,b,h),(a,b,h+.012),.062,edge)
    elif y==15 and s==1:
        for j in range(6):
            for k in [-1,1]:
                a=x+.25*k;b=y+(j-2.5)*.48
                for q in range(R.randint(2,6)):
                    oval(a+U(-.03,.03),b,.829+q*.042,.189,.167,.029,fruit[7],18)
                    for t in range(11):
                        oval(a+U(-.1,.1),b+U(-.09,.09),.853+q*.042,.012,.013,.002,fruit[5],6)
        vase(2.01,13.81,.01,[(0,.24),(.12,.35),(.55,.34),(.71,.229),(.721,.176),(.52,.233)],clay,32)
        vase(2.01,13.81,.01,[(.41,.21),(.47,.232),(.514,.231)],tin,24)
        ld=bpy.data.lights.new('Tandoor coals','POINT');ld.energy=14;ld.color=(1,.139,.019);ld.shadow_soft_size=.093
        ember=bpy.data.objects.new(ld.name,ld);col.objects.link(ember);ember.location=(2.01,13.81,.62)
    else:
        for j in range(7):
            for k in [-1,1]:
                a=x+.24*k;b=y+.477*(j-3);f=U(.55,1.05)
                vase(a,b,.801,[(p*f,r*f) for p,r in [(0,.11),(.035,.135),(.06,.118),(.183,.196),(.298,.191),(.401,.088),(.49,.075),(.52,.105),(.55,.102),(.55,.084),(.41,.071)]],pick([brass,clay,clay]))
    done('Wares • '+['spices, melons and fruit','brocades and cotton','brass and terracotta'][kind])
def add():
    global col
    col=bpy.data.collections.new('Taj Ganj | the caravan trade')
    bpy.context.scene.collection.children.link(col)
    for s in [-1,1]:
        for j in range(10):
            if (s,j) in [(1,4),(-1,7)]:continue
            stall(s,5*j,(j+1+(s<0))%3)
    ox()
def ox():
    # A single draught bullock and a timber goods cart.
    hide=mat('Dun hide','aa8361',grain=28)
    pale=mat('Zebu forehead','cfb598',grain=85)
    nose=mat('Muzzle','442d27',.47)
    eye=mat('Eyes','190e08',.18)
    horn=mat('Ivory horn','ba9874',grain=98)
    root=bpy.data.objects.new('Cotton convoy',None);col.objects.link(root)
    def loft(data,m,n=24):
        rings([(cos(tau*i/n)*w,y,z-sin(tau*i/n)*r) for y,z,w,r in data for i in range(n)],n,m)
    loft([(-.94,1.04,.10,.15),(-.84,1.05,.23,.32),(-.63,1.09,.314,.416),(-.3,1.04,.348,.388),(.03,1.01,.37,.398),(.37,1.05,.344,.36),(.61,1.14,.33,.337),(.79,1.13,.293,.26),(.89,1.16,.12,.19)],hide)
    oval(0,-.554,1.413,.222,.236,.154,hide)
    loft([(-1.335,1.18,.137,.159),(-1.17,1.152,.182,.235),(-.96,1.087,.213,.276),(-.72,1.07,.283,.342)],hide)
    loft([(-1.234,.99,.028,.035),(-1.08,.877,.047,.134),(-.887,.75,.066,.152),(-.74,.705,.063,.132),(-.62,.709,.048,.02)],pale)
    tube((0,.777,1.315),(.147,.975,.85),.03,hide,9,.017)
    tube((.147,.975,.85),(.114,.965,.515),.017,hide,9,.013)
    oval(.114,.96,.474,.042,.038,.112,nose)
    done('Bullock • yoke and shoulders',root)
    loft([(-.471,-.245,.082,.069),(-.414,-.204,.112,.104),(-.307,-.11,.109,.147),(-.166,.01,.154,.184),(-.038,.068,.173,.184),(.014,.062,.111,.138)],pale)
    oval(0,-.451,-.229,.125,.078,.073,nose)
    oval(0,-.373,-.3,.104,.084,.039,hide)
    for s in [-1,1]:
        oval(.081*s,-.509,-.223,.031,.018,.019,eye)
        oval(.133*s,-.192,.038,.045,.044,.047,hide)
        oval(.161*s,-.21,.038,.022,.024,.023,eye)
        oval(.171*s,-.224,.044,.006,.005,.005,pale)
        tube((s*.102,-.037,.078),(s*.284,-.017,.04),.037,hide,12,.066)
        tube((s*.284,-.017,.04),(s*.389,-.055,-.017),.066,hide,12,.007)
        oval(s*.266,-.065,.029,.087,.022,.043,nose)
        last=(s*.117,-.073,.179)
        for i in range(1,8):
            u=i/7;p=(s*(.117+.157*sin(1.76*u)),.011*u-.073,.179+.222*u**1.45)
            tube(last,p,.048*(1-(i-1)/7),horn if i<5 else nose,12,.048*(1-u)+.002);last=p
        tube((s*.12,-.345,-.09),(s*.185,.026,.11),.011,linen[0])
        tube((s*.116,-.354,-.117),(s*.113,-.296,-.242),.013,linen[0])
    tube((-.121,-.364,-.092),(.121,-.364,-.092),.013,linen[0])
    head=done('Bullock • brow, horn and red bridle',root)
    head.location=(0,-1.178,1.205)
    for s in [-1,1]:
        for j in [0,1]:
            y=.591 if j else -.61
            # The knee and hoof are skinned between successive keyframes.
            x=s*.218
            oval(x,y,.971,.15,.196,.31,hide)
            done('Haunch',root)
            tube((0,0,0),(0,0,1),.132,hide,14,.061)
            upper=done('Upper leg',root)
            tube((0,0,0),(0,0,1),.061,pale,14,.046)
            lower=done('Hock',root)
            oval(0,0,0,.073,.078,.087,pale)
            knee=done('Knee',root)
            oval(0,-.014,.084,.061,.079,.075,pale)
            for f in [-1,1]:oval(f*.033,-.049,.042,.037,.084,.044,nose)
            hoof=done('Cloven hoof',root)
            for i in range(981,1206,2):
                u=((i-985)/32+.25*j+.5*(s>0))%1
                a=V((x,y,.98))
                dy=.96*(u-.267) if u<.534 else .256-.512*(1-cos((u-.534)*pi/.466))/2
                h=.13*sin(pi*(u-.534)/.466)**1.7 if u>.534 else 0
                e=V((x,y+dy,.114+h))
                k=(a+e)/2+V((0,(.114 if j else -.048)+h*.56,-.024))
                for ob,p,q in [(upper,a,k),(lower,k,e)]:
                    ob.location=p;ob.rotation_mode='QUATERNION';ob.rotation_quaternion=(q-p).to_track_quat('Z','Y');ob.scale.z=(q-p).length
                    for prop in ('location','rotation_quaternion','scale'):ob.keyframe_insert(data_path=prop,frame=i)
                for ob,p in [(hoof,e-V((0,0,.114))),(knee,k)]:
                    ob.location=p;ob.keyframe_insert(data_path='location',frame=i)
    tube((-.62,-.89,1.344),(.62,-.89,1.344),.047,wood)
    for s in [-1,1]:
        tube((.35*s,-.89,1.34),(.314*s,-.88,.862),.025,reed)
        tube((.526*s,-.89,1.35),(.538*s,2.47,.667),.041,wood)
        tube((.214*s,-1.146,.986),(0,-1.02,.726),.015,linen[0])
        for j in range(3):oval(s*(.175-.043*j),-1.13+.03*j,.94-.061*j,.029,.028,.03,brass)
        for j in range(4):box(s*.56,2.22,.81+.117*j,.046,2.12,.063,wood)
        for j in [1.23,2.19,3.23]:box(s*.56,j,.937,.057,.065,.579,edge)
    tube((-.83,2.32,.59),(.83,2.32,.59),.077,wood)
    for j in range(9):box(-.5+.125*j,2.22,.703,.12,2.134,.102,wood)
    for j in range(3):
        for s in [-1,1]:
            x=s*.267;y=1.55+j*.667
            oval(x,y,1.036,.285,.346,.339,cord)
            tube((x,y,1.31),(x+.05,y,1.459),.067,cord,9,.115)
            tube((x,y,1.36),(x+.01,y,1.391),.075,edge)
    done('Freight • tied sacks and cart',root,bev=.003)
    for s in [-1,1]:
        for j in range(36):
            a=j*tau/36;b=(j+1)*tau/36
            for d,m,t in [(.55,wood,.041),(.587,tin,.012)]:
                tube((0,d*cos(a),d*sin(a)),(0,d*cos(b),d*sin(b)),t,m)
            if j%3==0:tube((0,0,0),(0,.55*cos(a),.55*sin(a)),.022,reed,8,.019)
        tube((-.125,0,0),(.125,0,0),.101,edge)
        tube((-.139,0,0),(.139,0,0),.057,tin)
        wheel=done('Rolling cart wheel',root);wheel.location=(.701*s,2.32,.599)
        for i in range(981,1207,4):
            wheel.rotation_euler.x=.03*(i-985)/.599
            wheel.keyframe_insert(data_path='rotation_euler',frame=i)
    for i in range(981,1207,3):
        root.location=(-.83,5.36-.03*(i-985),0)
        root.keyframe_insert(data_path='location',frame=i)
        head.rotation_euler=(.054*sin(i*tau/16),0,.067*sin(i*tau/49))
        head.keyframe_insert(data_path='rotation_euler',frame=i)
