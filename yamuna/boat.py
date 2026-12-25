"""A small river craft for the Agra landing. Local directions: bow +X, up +Z, waterline at 0.
The human poses and profile draw on the boat passages of the Akbarnama. The
covered working boat and gear are an interpretation, not a documented vessel.
"""
import bpy, random, math
from math import sin, cos, sqrt, atan2, pi, tau
from mathutils import Vector as V, Euler, Quaternion


def build_boat():
    rnd=random.Random(1694)
    R=rnd.uniform
    coll=bpy.data.collections.new('Yamuna   /   Ferrymen & cargo')
    bpy.context.scene.collection.children.link(coll)
    root=bpy.data.objects.new('Ferry   /   motion on the current',None)
    coll.objects.link(root)
    root.empty_display_size=.28
    root['Provenance']='Interpretive country boat, Agra. Travel and working craft in the Akbarnama informed silhouettes, clothing and the oars.'
    ms=[]
    def mat(name,hexcol,rough=.63,grain=0):
        c=tuple(((int(hexcol[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1,)
        m=bpy.data.materials.new('Ferry   /   '+name)
        m.use_nodes=True
        m.diffuse_color=c
        tree=m.node_tree
        bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=c
        bs.inputs['Roughness'].default_value=rough
        if grain:
            tex=tree.nodes.new('ShaderNodeTexNoise')
            tex.location=(-475,300)
            tex.inputs['Scale'].default_value=grain
            tex.inputs['Detail'].default_value=4
            coord=tree.nodes.new('ShaderNodeTexCoord')
            coord.location=(-920,305)
            mult=tree.nodes.new('ShaderNodeVectorMath')
            mult.operation='MULTIPLY'
            mult.inputs[1].default_value=(.14,1,1.55)
            mult.location=(-707,300)
            link=tree.links.new
            link(coord.outputs['Object'],mult.inputs[0]);link(mult.outputs[0],tex.inputs[0])
            ramp=tree.nodes.new('ShaderNodeValToRGB')
            ramp.location=(-275,327)
            for e,frac,p in zip(ramp.color_ramp.elements,(.43,1.66),(.27,.73)):
                e.position=p
                e.color=tuple(min(1,k*frac) for k in c[:3])+(1,)
            link(tex.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
        ms.append(m)
        return len(ms)-1
    dark=mat('Bitumen below water','291f19',.26,11)
    wood=[mat('Plank '+str(i+1),c,.48,8) for i,c in enumerate(('553328','694732','533728','6a4734','483028'))]
    oak=mat('Oiled rails','805036',.45,12)
    pitch=mat('Seams','2c2018',.55,10)
    paint=mat('Red earth','8c3926',.56,11)
    gold=mat('Ochre','c99246',.61,7)
    line=mat('Coarse hemp','aa865a',.76,9)
    reed=[mat('Split reeds '+str(i),col,.78,25) for i,col in enumerate(('ab8453','bf945f','bd9055','a37948','95754b'))]
    bamboo=mat('Bound cane','88603b',.63,12)
    skin=mat('Skin','884e32',.63)
    shadow=mat('Brow','48291e',.65)
    hair=mat('Beard','2b201b',.75)
    cotton=mat('Unbleached cotton','e6d9bd',.83,7)
    cloth=mat('Cotton folds','bbab8c',.87)
    rose=mat('Madder red','a23d26',.87)
    rust=mat('Red wrap','782f23',.8)
    blue=mat('Indigo','35495a',.87)
    indigo=mat('Indigo deep','1e2c38',.8)
    vv=[]; ff=[]; ii=[]; ss=[]
    def face(j,f,m,smooth=True):
        ff.append(tuple(j+k for k in f));ii.append(m);ss.append(smooth)
    def obj(name):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(vv,[],ff)
        uniques=sorted(set(ii))
        for i in uniques:mesh.materials.append(ms[i])
        ids={m:n for n,m in enumerate(uniques)}
        mesh.polygons.foreach_set('material_index',[ids[i] for i in ii])
        mesh.polygons.foreach_set('use_smooth',ss)
        mesh.update()
        ob=bpy.data.objects.new(name,mesh)
        coll.objects.link(ob)
        ob.parent=root
        vv.clear();ff.clear();ii.clear();ss.clear()
        return ob
    def band(rows,m,ends=True,reverse=False):
        base=len(vv); n=len(rows[0])
        for j,row in enumerate(rows):
            vv.extend(row)
            if j==0:continue
            for i in range(n):
                b=(i+1)%n
                f=(i,b,b+n,i+n)
                face(base+(j-1)*n,f[::-1] if reverse else f,m if type(m)==int else m[j-1])
        if ends:
            face(base,range(n-1,-1,-1),m if type(m)==int else m[0],False)
            face(base+n*(len(rows)-1),range(n),m if type(m)==int else m[-1],False)
    def tube(points,r,m,n=7):
        points=list(map(V,points))
        rows=[]
        v=None
        for j,p in enumerate(points):
            t=(points[min(len(points)-1,j+1)]-points[max(0,j-1)]).normalized()
            if v is None:v=t.orthogonal().normalized()
            w=t.cross(v).normalized()
            v=w.cross(t).normalized()
            rad=r[j] if isinstance(r,(tuple,list)) else r
            rows.append([p+v*(rad*cos(tau*i/n))+w*(rad*sin(tau*i/n)) for i in range(n)])
        band(rows,m)
    def bar(p,q,r,m,n=7):
        tube([p,q],r,m,n)
    def ell(loc,size,m,rot=(0,0,0),n=13):
        rows=[];matrix=Euler(rot).to_matrix()
        for j in range(9):
            a=.002+(pi-.004)*j/8-pi/2
            rows.append([V(loc)+matrix@V((size[0]*cos(a)*cos(tau*i/n),size[1]*cos(a)*sin(tau*i/n),size[2]*sin(a))) for i in range(n)])
        band(rows,m,False)
    def box(x,y,z,a,b,c,m):
        j=len(vv)
        vv.extend([(x+a*s*.5,y+b*t*.5,z+c*u*.5) for u in [-1,1] for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:face(j,f,m,False)
    def loop(x,y,z,rx,ry,r,m,n=15,tilt=0):
        tube([(x+rx*cos(i*tau/n),y+ry*sin(i*tau/n),z+tilt*cos(i*tau/n)) for i in range(n+1)],r,m,6)

    # Curved strakes built from the same longitudinal sections as the timber ribs.
    def width(x):
        return .972*(1-abs(x/4.8)**2.4)+.028
    def sheer(x):
        return .56+(.46 if x>0 else .34)*abs(x/4.8)**4+.13*abs(x/4.8)**18
    def section(x,s,k,extra=0):
        y=width(x)*(.44+.56*(1-(1-k)**2.3))+extra
        return (x,s*y,sheer(x)-(.98-.29*(x/4.8)**6)*(1-k))
    X=[-4.8+i*.15 for i in range(65)]
    for s in [-1,1]:
        for k,m in enumerate([dark,dark,dark,dark,wood[2],wood[3],wood[0],wood[1],wood[4]]):
            j=len(vv)
            for x in X:
                for e in [(k-.03)/9,(k+.98)/9]:vv.append(section(x,s,e,.005*(e-k/9)))
            for i in range(len(X)-1):face(j+i*2,(0,1,3,2) if s>0 else (0,2,3,1),m)
            if k>3:tube([section(x,s,k/9,.003) for x in X],.006,pitch,5)
        for z,r,m in [(.99,.039,pitch),(.97,.022,oak),(.93,.019,paint),(.9,.009,gold),(.61,.017,dark)]:
            tube([section(x,s,z,.028) for x in X],r,m,7)
        for x in X[2:-2:4]:
            tube([section(x,s,k/6,-.055) for k in range(2,7)],.034,wood[3],6)
            for k in [.72,.83,.94]:ell(section(x,s,k,.007),(.011,.009,.012),pitch,n=6)
        # The free coil of a mooring rope drapes over the rail.
        for a,b,h in [(-3.58,-2.38,.20),(-2.38,-.9,.26),(1.48,3.62,.265)]:
            path=[]
            for j in range(15):
                t=j/14
                x=a+(b-a)*t
                z=sheer(x)+.022-h*sin(t*pi)
                path.append((x,s*(width(x)+.037),z))
            tube(path,.012,line,6)
        for i in range(4):
            tube([(-2.29+.071*cos(k*tau/18),s*(width(-2.29)+.055+.014*i),.426+.165*sin(k*tau/18)) for k in range(19)],.011,bamboo,6)
    j=len(vv)
    vv.extend([section(x,s,0) for x in X for s in (-1,1)])
    for i in range(len(X)-1):face(j+i*2,(0,1,3,2),dark)
    for k in range(-25,26):
        x=k*.178
        box(x,0,sheer(x)-.276,.176,1.80*width(x),.042,rnd.choice(wood))
    for s in [-1,1]:
        z=sheer(s*4.8)
        tube([(4.39*s,0,z-.96),(4.75*s,0,z-.55),(4.82*s,0,z-.21),(4.83*s,0,z+.093)],[.031,.067,.077,.061],pitch,8)
        for j in range(4):loop(4.823*s,0,z-j*.024,.078,.075,.012,line,10)
        ell((4.83*s,0,z+.092),(.063,.065,.046),paint)
        for k in range(5):
            x=(4.45-k*.166)*s
            box(x,0,sheer(x)-.024,.161,1.79*width(x),.05,wood[k])
        tube([(4.81*s,0,z-.09),(4.27*s,.041,z-.31),(3.67*s,.082,sheer(3.69)),(3.42*s,.2,.42)],.015,line)
        for y in [-.2,.2]:
            bar((3.64*s,y,.393),(3.64*s,y,.82),.039,oak)
            for i in range(3):loop(3.64*s,y,.718+i*.021,.047,.049,.011,line)
    for x in [-1.94,2.06]:
        box(x,0,.545,.26,width(x)*1.97,.063,oak)
        box(x,0,.579,.24,width(x)*1.85,.023,bamboo)
    for s in [-1,1]:
        y=s*.838
        for dx in [-.066,.066]:
            bar((-2.34+dx,y,.46),(-2.34+dx,y,.80),.026,oak)
        for i in range(4):loop(-2.34,y,.596+.024*i,.106,.044,.012,line)
    obj('01   /   Nine strakes, cross ribs & oarlocks')

    # Curved reed mat shelter. Different courses share the same support hoops.
    def cover(x,a,d=0):
        t=(x-.28)/1.27
        b=.84-.041*t*t+.009*sin(5*x)
        return (x,(b+d)*cos(a),.61+(1.30-.058*t*t+d)*sin(a)+.011*sin(9*x)+.012*cos(a*9)*sin(x*4))
    for i in range(97):
        x=-.99+i*2.54/96
        j=len(vv)
        for k in range(31):
            a=(k/30)*(pi+.16)-.08
            for q in [-1,1]:vv.append(cover(x+.01345*q,a,R(-.004,.004)))
        for k in range(30):face(j+2*k,(0,1,3,2),rnd.choice(reed))
    for i in range(10):
        x=-1.004+2.568*i/9
        for d,r,m in [(-.024,.031,bamboo),(.012,.014,pitch),(.026,.009,line)]:
            tube([cover(x,(pi+.18)*k/32-.09,d) for k in range(33)],r,m,6)
        for s in [-1,1]:
            start=cover(x,0 if s>0 else pi)
            bar(start,(x,s*.815,.259),.022,bamboo,6)
            if i in [0,3,6,9]:
                tube([cover(x,.245 if s>0 else pi-.245,.029),(x,s*width(x),.58),(x,s*(width(x)+.032),.431),(x,s*.83,.565)],.013,line)
    for i in range(17):
        a=-.043+(pi+.086)*i/16
        tube([cover(-1.03+2.62*j/23,a,.01) for j in range(24)],.013 if i%8==0 else .005,bamboo if i%8==0 else line,5)
    for end in [-1.026,1.588]:
        tube([cover(end,-.09+(pi+.18)*j/40,.003) for j in range(41)],.032,paint,8)
        tube([cover(end,-.09+(pi+.18)*j/40,.031) for j in range(41)],.008,gold,6)
    for s in [-1,1]:
        for i in range(5):
            x=-.96+i*.548
            for k in range(3):
                tube([(x+.025*k,s*.9,.4),(x+.025*k,s*1.038,.46),(x+.025*k,s*1.05,.602),(x+.025*k,s*.86,.663)],.012,bamboo)
    obj('02   /   Woven shade, split cane hoops & bindings')
    # Bundles of goods wrapped with crossed cord, ballast and a coil at the bow.
    def parcel(x,y,z,w,d,h,m):
        rows=[]
        for j in range(15):
            a=j*pi/14-pi/2
            l=sin(a)
            r=(max(0,cos(a))**.69)
            row=[]
            for k in range(26):
                t=tau*k/26
                u=cos(t);v=sin(t)
                crest=.027*sin(10*t+3*a)+.011*sin(6*t-a)+.026*sin(3*t+.36*y)+.02*sin(2*t)
                wr=r*(1+crest)
                row.append((x+w*wr*u,y+d*wr*v,z+h*l*(1.01+crest)+.013*u))
            rows.append(row)
        band(rows,m,False)
        for t in [-.41,.41]:
            tube([(x+t*w,y+.981*d*cos(i*tau/20),z+.995*h*sin(i*tau/20)) for i in range(21)],.012,line,5)
        tube([(x+1.03*w*cos(i*tau/20),y,z+1.054*h*sin(i*tau/20)) for i in range(21)],.012,line,5)
        ell((x,y,z+h+.008),(.072,.074,.034),m,(0,.18,.55),9)
        loop(x,y,z+h+.019,.046,.048,.016,bamboo,12,.019)
        tube([(x,y,z+h+.03),(x+.017,y+.03,z+h+.049),(x+.074,y+.032,z+h+.087)],[.024,.047,.07],m,9)
    for i,x in enumerate([-1.42,-.82,-.07,.71,1.51,3.18,-3.43]):
        for s in [-1,1]:
            w=.269 if i in [0,4] else .338
            parcel(x,s*(.247 if abs(x)>3 else .42),sheer(x)-.008,w,.292,.265,rnd.choice([reed[2],cloth,bamboo,blue]))
    parcel(-.15,.43,.965,.36,.264,.219,rose)
    for i in range(7):
        loop(3.935,R(-.028,.028),.721+i*.018,.248+R(-.016,.016),.188,.014,line,24,.044)
    # Two boat poles, lashed along the far gunwale.
    for n in range(2):
        tube([(-3.8,-.44,.732+n*.055),(-1.66,-.917,.625+n*.055),(1.17,-.938,.629+n*.055),(3.52,-.62,.697+n*.055)],.026,bamboo,8)
    obj('03   /   Wrapped bundles, rope coil & landing poles')

    # Two figures. Clothes follow a gathered profile with overlapping bands at
    # the waist and a scarf over one shoulder. Heads have independent gaze.
    def torso(d,coat,sash,trim):
        rows=[]
        for z,rx,ry in [(-.08,.122,.174),(-.028,.135,.176),(.041,.128,.167),(.13,.10,.142),(.174,.113,.148),(.28,.121,.169),(.38,.118,.181),(.437,.112,.194),(.486,.082,.126),(.5,.067,.082)]:
            rows.append([(.01*d+rx*cos(a)+.007*sin(13*a+3*z),ry*sin(a)+.007*sin(11*a+5*z),z+.008*sin(6*a-5*z)) for a in [tau*i/32 for i in range(32)]])
        band(rows,coat)
        bar((0,0,.427),(.028*d,0,.611),(.083,.062),skin,11)
        for j in range(4):
            loop(0,0,.047+.021*j,.125,.157,.019,sash,22,-.016*d)
        loop(0,0,.122,.121,.15,.008,trim,22,-.013*d)
        tube([(.113*d,.03,.087),(.144*d,.017,.004),(.145*d,.09,-.136)],[.029,.044,.037],sash,8)
        for i in range(5):
            tube([(-.118*d,-.019+i*.015,.112),(-.11*d,.052+i*.013,.213),(-.079*d,.075+i*.015,.408),(-.049*d,.093+i*.014,.482),(.031*d,.087+i*.014,.492),(.111*d,.06+i*.016,.384),(.127*d,.023+i*.015,.228),(.107*d,-.032+i*.011,.127)],.016,trim if i in (0,4) else sash)
    def head(d,turban,fold):
        # Origin at base of skull.
        ell((0,0,.106),(.099,.083,.122),hair)
        ell((d*.036,0,.089),(.082,.077,.104),skin)
        ell((d*.113,0,.077),(.025,.019,.034),skin,(0,.29*d,0))
        ell((d*.079,0,.004),(.052,.062,.042),hair)
        ell((d*.11,0,.042),(.015,.046,.013),hair)
        for s in [-1,1]:
            ell((d*.015,s*.079,.075),(.019,.016,.031),skin)
            ell((d*.094,s*.045,.109),(.019,.019,.009),shadow)
            ell((d*.083,s*.045,.014),(.021,.021,.043),hair,(0,.21*d,0))
        ell((-.01*d,0,.185),(.139,.121,.082),turban,(0,.051*d,0),19)
        for k in range(5):
            loop(-.007*d,0,.146+k*.021,.124-k*.002,.101-k*.001,.019,fold if k in [0,3] else turban,19,.027*d*(1 if k<3 else -1))
        ell((-.137*d,.038,.144),(.049,.042,.038),turban)
        tube([(-.142*d,.047,.138),(-.151*d,.064,.112),(-.136*d,.072,.044),(-.163*d,.051,-.035)],(.022,.03,.024,.032),turban,8)
    def legs(x,z,d,m):
        for s in [-1,1]:
            hip=(x,s*.10,z)
            knee=(x+d*.374,s*.202,z+.073)
            ankle=(x+d*.553,s*.217,z-.266)
            tube([hip,(x+d*.14,s*.12,z+.009),(x+d*.305,s*.184,z+.065),knee],[.107,.108,.083,.071],m,11)
            ell(knee,(.082,.082,.08),m)
            tube([knee,(x+d*.451,s*.219,z-.027),(x+d*.48,s*.216,z-.13),ankle],[.069,.067,.058,.031],[m,m,skin],9)
            ell((x+d*.604,.214*s,z-.306),(.101,.047,.044),skin,(0,.17*d,0))
    legs(-1.94,.688,-1,cotton)
    legs(2.06,.688,1,cloth)
    obj('04   /   Ferrymen, seated')
    torso(1,blue,rose,rust)
    for s in [-1,1]:
        p=(0,.164*s,.425)
        q=(.129,.216*s,.165)
        r=(.352,.16*s,.126)
        tube([p,(.02,.190*s,.37),q,r],[.078,.072,.055,.036],[blue,blue,indigo],10)
        ell(q,(.055,.055,.061),blue)
        ell((.378,.17*s,.13),(.061,.049,.04),skin)
    passenger=obj('05   /   Trader with indigo coat')
    passenger.location=(2.06,0,.688)
    passenger.rotation_euler.y=.084
    head(1,cotton,cloth)
    face2=obj('05   /   Trader, looking ashore')
    face2.parent=passenger;face2.location=(.032,0,.53)
    for f,angle,incline in [(1,-.165,.13),(50,-.151,.11),(83,-.46,.047),(121,-.59,.083),(146,-.58,.067),(198,.18,.144),(240,.164,.093)]:
        face2.rotation_euler=(0,incline,angle)
        face2.keyframe_insert('rotation_euler',frame=f)
    torso(-1,cotton,rose,rust)
    body=obj('06   /   Boatman, driving the stroke')
    body.location=(-1.94,0,.688)
    head(-1,rose,rust)
    face1=obj('06   /   Boatman, madder turban')
    face1.parent=body;face1.location=(-.036,0,.53)
    limbs=[]
    for s in [-1,1]:
        bar((0,0,-.714),(0,0,2.02),(.023,.034),oak,10)
        for i in range(3):loop(0,0,.074+i*.024,.032,.032,.01,line,11)
        for z in [1.346,1.386,1.406]:loop(0,0,z,.035,.035,.008,paint,11)
        # Blade faces normal to boat's direction of travel at mid stroke.
        band([[(dx*cos(i*tau/10),dy*sin(i*tau/10),z) for i in range(10)] for z,dx,dy in [(1.44,.024,.033),(1.62,.024,.068),(1.87,.022,.1),(2.064,.017,.09),(2.103,.016,.053)]],wood[1])
        ell((0,0,-.621),(.052,.052,.068),skin)
        pole=obj('06   /   Ash sweep '+str(s))
        pole.location=(-2.34,s*.838,.71)
        ell((0,0,.006),(.072,.072,.076),cotton)
        tube([(0,0,0),(0,0,.061),(0,0,.081),(0,0,.091),(0,0,.146),(0,0,.164),(0,0,.201),(0,0,.21),(0,0,.259),(0,0,.305)],(.066,.071,.077,.068,.079,.069,.065,.047,.05,.045),[cotton,cotton,cotton,cotton,cotton,cloth,skin,skin,skin],13)
        ell((0,0,.306),(.048,.048,.049),skin)
        arm=obj('06   /   Shoulder '+str(s))
        tube([(0,0,0),(0,0,.076),(0,0,.22),(0,0,.291)],(.043,.047,.035,.029),skin,10)
        fore=obj('06   /   Forearm '+str(s))
        limbs.append((s,pole,arm,fore))
    def rotate(ob,rot,f):
        if ob.rotation_mode!='QUATERNION':ob.rotation_mode='QUATERNION'
        if rot.dot(ob.rotation_quaternion)<0:rot.negate()
        ob.rotation_quaternion=rot
        ob.keyframe_insert('rotation_quaternion',frame=f)
    def bend(ob,a,b,f,L):
        ob.location=a
        ob.keyframe_insert('location',frame=f)
        ob.scale.z=(b-a).length/L
        ob.keyframe_insert('scale',index=2,frame=f)
        rotate(ob,V((0,0,1)).rotation_difference((b-a).normalized()),f)
    # Two-bone IK evaluated analytically in boat space. The tips cross z=0 at
    # frames 9 and 38, with a 72 frame recovery cycle.
    for f in range(-1,244,2):
        phase=tau*(f-5.5)/72
        lean=-.29*cos(phase+.391)-.125
        body.rotation_euler=(.026*sin(phase),lean,0)
        body.keyframe_insert('rotation_euler',frame=f)
        face1.rotation_euler=(0,-.67*lean-.116,.067*cos(phase*.47))
        face1.keyframe_insert('rotation_euler',frame=f)
        for s,pole,arm,fore in limbs:
            dx=.46*cos(phase)
            dz=(.13-.38*sin(phase)-.71)/2.103
            u=V((dx,s*sqrt(1-dx*dx-dz*dz),dz))
            # Feather the blade on recovery, broadside to the flow on the drive.
            feather=.72*(1-math.tanh(3*sin(phase)))
            rotate(pole,u.to_track_quat('Z','Y')@Quaternion((0,0,1),feather),f)
            a=body.location+body.rotation_euler.to_matrix()@V((-.009,s*.169,.422))
            b=pole.location-u*.621
            ray=(b-a).normalized()
            p=V((.35,s*.7,-1))
            p=(p-ray*p.dot(ray)).normalized()
            L=(b-a).length
            h=(.307**2-.292**2+L*L)/(2*L)
            q=a+ray*h+p*sqrt(max(.00025,.307**2-h*h))
            bend(arm,a,q,f,.307)
            bend(fore,q,b,f,.292)
    return root
