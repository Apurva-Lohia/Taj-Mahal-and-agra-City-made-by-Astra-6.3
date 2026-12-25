"""Figures on the paired stone walks. One metre per unit, local +Y forward.

The Shah Jahan album and the Padshahnama guided the crossed jama, striped
turban, fitted lower trousers and long patka. These are unnamed fictional
visitors and garden workers. Poses and the groups in the garden are invented.
"""
import bpy
import random
from math import sin, cos, sqrt, pi, tau, exp, radians
from mathutils import Vector as V, Euler, Quaternion


def build_people():
    scene=bpy.context.scene
    coll=bpy.data.collections.new('Charbagh   /   Morning visitors & malis')
    scene.collection.children.link(coll)
    mats=[]
    def dye(name,hexcol,rough=.74,fabric=False):
        color=tuple(((int(hexcol[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1,)
        mat=bpy.data.materials.new('Charbagh   /   '+name)
        mat.use_nodes=True;mat.diffuse_color=color
        tr=mat.node_tree
        bs=next(n for n in tr.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=color
        bs.inputs['Roughness'].default_value=rough
        if fabric:
            bs.inputs['Sheen Weight'].default_value=.13
            bs.inputs['Sheen Roughness'].default_value=.774
            bs.inputs['Sheen Tint'].default_value=color
            coord=tr.nodes.new('ShaderNodeTexCoord');coord.location=(-768,312)
            tex=tr.nodes.new('ShaderNodeTexNoise');tex.location=(-531,312)
            tex.inputs['Scale'].default_value=31
            tex.inputs['Detail'].default_value=3
            ramp=tr.nodes.new('ShaderNodeValToRGB');ramp.location=(-292,355)
            for e,p,v in zip(ramp.color_ramp.elements,[.28,.72],[.84,1.073]):
                e.position=p;e.color=(*[v*c for c in color[:3]],1)
            tr.links.new(coord.outputs['Object'],tex.inputs['Vector'])
            tr.links.new(tex.outputs[0],ramp.inputs[0])
            tr.links.new(ramp.outputs[0],bs.inputs['Base Color'])
        mats.append(mat)
        return len(mats)-1
    skin=dye('Dawn · warm umber','8f5036',.57)
    skin2=dye('Dawn · toasted walnut','a36442',.57)
    face=dye('Dusky vermilion','603522')
    beard=dye('Black tea','261e1a')
    silver=dye('Grey moustache','817665')
    sole=dye('Oiled hide','452415',.52)
    shoe=dye('Embroidered leather','864328',.61)
    trim=dye('Gold couched thread','e0ae58',.4)
    ivory,linen,red,rust,saffron,teal,slate,indigo,soil,moss,plum,sage,rose=[
        dye(n,h,.78,True) for n,h in [
        ('Fine muslin','ece2c8'),('Handspun cotton','c9b28c'),
        ('Madder lake','9a3227'),('Silk · red ochre','a64a28'),
        ('Marigold','db9139'),('Malachite','33625b'),
        ('Faded indigo','47586c'),('Indigo ground','25364b'),
        ('Jute','886347'),('Olive','756c40'),
        ('Plum','692e3a'),('Sage','82917d'),('Hibiscus','ae6361')]]
    cane=dye('Cane','9e7042')
    reed=dye('Reed','bf9053')
    clay=dye('Earthenware','9c5738')
    leaf=dye('Cut stems','435530')
    wet=dye('Glazed water jar','426b69',.27)
    def empty(name,parent=None):
        ob=bpy.data.objects.new(name,None)
        coll.objects.link(ob)
        ob.empty_display_size=.087
        ob.parent=parent
        return ob
    def frame(o,path,v,f):
        setattr(o,path,v)
        o.keyframe_insert(data_path=path,frame=f)
    def pose(bar,a,b,f,length):
        u=b-a
        rot=V((0,0,1)).rotation_difference(u.normalized())
        if bar.rotation_mode!='QUATERNION':bar.rotation_mode='QUATERNION'
        if bar.rotation_quaternion.dot(rot)<0:rot.negate()
        frame(bar,'location',a,f)
        frame(bar,'rotation_quaternion',rot,f)
        bar.scale.z=u.length/length
        bar.keyframe_insert('scale',index=2,frame=f)
    def joint(a,b,pole,upper,lower):
        u=b-a
        l=max(.0001,u.length)
        d=u/l
        along=(upper*upper-lower*lower+l*l)/(2*l)
        side=(pole-d*pole.dot(d)).normalized()
        return a+d*along+side*sqrt(max(.000056,upper*upper-along*along))
    vs=[];fs=[];mi=[];smooth=[]
    def add(f,m,s=True):
        fs.append(f);mi.append(m);smooth.append(s)
    def band(rows,col,cap=True,rev=False):
        n=len(rows[0]);start=len(vs)
        for j,row in enumerate(rows):
            vs.extend(row)
            if not j:continue
            a=start+(j-1)*n
            c=col[j-1] if not isinstance(col,int) else col
            for i in range(n):
                k=(i+1)%n
                face=(a+i,a+k,a+k+n,a+i+n)
                add(face[::-1] if rev else face,c)
        if cap:
            c=col[0] if not isinstance(col,int) else col
            add(tuple(range(start+n-1,start-1,-1)),c,False)
            last=start+n*(len(rows)-1)
            add(tuple(range(last,last+n)),c if isinstance(col,int) else col[-1],False)
    def oval(p,r,m,euler=(0,0,0),n=12,lat=7):
        M=Euler(euler).to_matrix()
        band([[V(p)+M@V((r[0]*cos(a)*cos(t),r[1]*cos(a)*sin(t),r[2]*sin(a))) for t in [tau*i/n for i in range(n)]] for a in [-pi/2+.004+j*(pi-.008)/lat for j in range(lat+1)]],m,False)
    def rope(points,r,m,n=7):
        points=list(map(V,points))
        rows=[];b=None
        for j,p in enumerate(points):
            d=(points[min(j+1,len(points)-1)]-points[max(j-1,0)]).normalized()
            if b is None:b=d.orthogonal().normalized()
            u=d.cross(b).normalized()
            b=u.cross(d).normalized()
            R=r[j] if isinstance(r,(tuple,list)) else r
            rows.append([p+b*(R*cos(tau*i/n))+u*(R*sin(tau*i/n)) for i in range(n)])
        band(rows,m)
    def winding(p,r,h,m,tilt=0,depth=0,n=19):
        rope([(p[0]+r[0]*cos(t),p[1]+r[1]*sin(t),p[2]+tilt*cos(t)+depth*sin(t)) for t in [tau*i/n for i in range(n+1)]],h,m,6)
    def stack(profile,col,n=15,flute=0):
        rows=[]
        for row in profile:
            z,rx,ry,xx,yy=(*row,0,0)[:5]
            ring=[]
            for i in range(n):
                a=tau*i/n
                w=flute*(.57*sin(a*7-4*z)+.41*sin(a*11+5*z))
                ring.append((xx+(rx+w)*cos(a),yy+(ry+w)*sin(a),z+.45*w))
            rows.append(ring)
        band(rows,col)
    def commit(name,parent=None):
        md=bpy.data.meshes.new(name)
        md.from_pydata(vs,[],fs)
        palette=sorted(set(mi))
        for idx in palette:md.materials.append(mats[idx])
        ix={m:i for i,m in enumerate(palette)}
        md.polygons.foreach_set('material_index',[ix[m] for m in mi])
        md.polygons.foreach_set('use_smooth',smooth)
        md.update()
        ob=bpy.data.objects.new(name,md)
        coll.objects.link(ob)
        ob.parent=parent
        vs.clear();fs.clear();mi.clear();smooth.clear()
        return ob
    def mix(a,b,q):return a+(b-a)*q
    def easy(t):
        t=max(0,min(1,t))
        return t*t*(3-2*t)
    def visitor(label,x,y,yaw,size,dress,shift=0,period=32,stride=1.13,mode='walk',near=False,manner=0):
        walking=mode=='walk'
        gardener=mode in ['stoop','rest']
        jama,pagri,patka,legging,edging=dress
        tone=skin if manner%2 else skin2
        base=empty(label)
        zbase=.151 if walking else .157
        base.location=(x,y,zbase)
        base.rotation_euler.z=yaw
        base.scale=(size,)*3
        n=24 if near else 12
        l=13 if near else 8
        # Fitted torso and biased wrap. Cloth has slight gathering above the sash.
        stack([(-.052,.153,.122),(.038,.166,.128),(.095,.15,.115),
            (.17,.137,.108),(.208,.152,.125),(.232,.157,.125),
            (.26,.152,.117),(.359,.176,.121,0,.005),(.43,.184,.132,0,.007),
            (.48,.198,.112),(.522,.183,.086),(.557,.105,.071),(.56,.067,.065)],
            jama,n,.009 if near else .003)
        stack([(.488,.069,.071),(.552,.065,.06,0,.004),(.647,.058,.053,0,.025)],tone,l)
        stack([(.093,.154,.121),(.108,.157,.122),(.149,.146,.116),(.175,.151,.118),(.185,.152,.118)],patka,n,.003)
        if near:
            for k in range(5):
                winding((0,0,.103+.018*k),(.148-.002*k,.117-.001*k),.013,patka if k!=3 else edging,.019*sin(k),-.011)
            winding((0,0,.174),(.149,.115),.004,trim,.016,-.006)
            winding((0,0,.534),(.098,.078),.009,edging,0,-.022)
            rope([(-.05,.057,.545),(-.025,.108,.491),(.058,.126,.416),(.114,.086,.336),(.152,.039,.262),(.147,.022,.185)],.007,edging,7)
            # Trim at shoulder panel seams, visible from rear view.
            for side in [-1,1]:
                rope([(side*.071,-.056,.546),(side*.116,-.07,.508),(side*.166,-.061,.479),(side*.179,-.051,.423)],.004,edging,5)
        oval((-.126,.075,.139),(.058,.043,.045),patka,(0,-.16,.38),l,6)
        body=commit(label+'  •  wrapped jama',base)
        # Face, beard, neck, ear, layered turban. Each head turns independently.
        stack([(.026,.033,.047,0,.047),(.051,.062,.072,0,.029),(.084,.078,.083,0,.021),
            (.115,.077,.089,0,.017),(.169,.079,.093,0,.007),(.214,.071,.077),(.244,.038,.047)],tone,n)
        oval((0,-.021,.132),(.085,.081,.099),beard,n=l)
        oval((0,.101,.113),(.018,.027,.036),tone,(-.32,0,0),l,6)
        hair=silver if manner==3 else beard
        if manner!=2 or gardener:
            stack([(-.018,.033,.032,0,.075),(.021,.060,.053,0,.064),(.055,.066,.055,0,.048),(.092,.069,.044,0,.039)],hair,n)
        for side in [-1,1]:
            oval((side*.078,.005,.10),(.015,.019,.028),tone,n=9,lat=6)
            oval((side*.032,.097,.069),(.035,.013,.014),hair,(0,.23*side,0),n=9,lat=5)
            if near:
                oval((side*.036,.095,.134),(.017,.006,.006),face,n=8,lat=5)
                oval((side*.033,.094,.146),(.026,.006,.005),beard,(0,.14*side,0),n=8,lat=5)
        oval((0,-.008,.218),(.124,.14,.085),pagri,(.01,.127,0),n,8)
        if near:
            for j in range(8):
                winding((-.002*j,-.005,.163+.015*j),(.108-.0006*j*j,.122-.00063*j*j),.017,
                    (pagri,edging,pagri,pagri,pagri,edging,pagri,pagri)[j],
                    (.021 if j<3 else -.025)*(.91-.049*j),.018*sin(j*.73),n=25)
            for j in [0,3,6]:
                winding((-.002*j,-.005,.168+.015*j),(.124-.0006*j*j,.136-.00063*j*j),.0024,trim,(.021 if j<3 else -.025)*(.91-.049*j),.018*sin(j*.73),n=25)
            oval((.065,-.116,.17),(.053,.046,.042),pagri,(.15,.41,.2),n=15)
            rope([(.067,-.127,.175),(.069,-.133,.13),(.066,-.119,.075),(.078,-.115,.025)],[.022,.029,.021,.027],pagri)
        else:
            winding((0,0,.178),(.115,.128),.019,edging,.023,.004,n=12)
        head=commit(label+'  •  turban',body)
        head.location=(0,.024,.562)
        limbs={}
        for s in (-1,1):
            # Legs have a gathered pajama over the ankle, tapered knee and low slippers.
            stack([(-.014,.048,.049),(.091,.054,.051),(.24,.061,.057),(.395,.059,.062),(.442,.056,.054)],legging,l,.003)
            thigh=commit(label+'  •  thigh',base)
            stack([(-.032,.05,.061),(.01,.064,.064),(.12,.064,.061),(.265,.043,.048),
                (.302,.039,.037),(.32,.046,.041),(.333,.036,.036),(.354,.042,.038),(.384,.034,.035),
                (.398,.042,.041),(.412,.031,.031),(.449,.03,.027)],legging,l,.004)
            calf=commit(label+'  •  churidar',base)
            stack([(-.078,.044,.132,0,.07),(-.064,.049,.135,0,.073),(-.027,.047,.121,0,.055),
                (-.007,.042,.064,0,-.005),(.025,.036,.046,0,-.013)], [sole,shoe,shoe,tone],l)
            if near:
                rope([(0,.131,-.046),(0,.176,-.047),(0,.21,-.046),(0,.228,-.023)],[.03,.029,.016,.005],shoe,9)
                winding((0,.003,-.011),(.045,.068),.004,trim,0,-.009,n=14)
            foot=commit(label+'  •  jutti',base)
            oval((0,0,.003),(.071,.079,.075),jama,n=l)
            stack([(-.005,.068,.073),(.071,.077,.082),(.163,.071,.066),(.216,.06,.063),(.252,.068,.063),(.296,.049,.05),(.323,.052,.051)],jama,l,.004)
            arm=commit(label+'  •  sleeve',base)
            stack([(-.027,.049,.050),(.017,.057,.059),(.088,.054,.056),(.145,.045,.047),
                (.18,.042,.044),(.196,.046,.048),(.223,.039,.039),(.244,.041,.04),(.25,.032,.034),(.293,.029,.028)],
                [jama]*7+[edging,tone],l,.003)
            fore=commit(label+'  •  cuff',base)
            oval((0,0,.032),(.036,.024,.055),tone,n=l)
            if near:
                for ii in range(4):
                    p=(ii-1.5)*.015
                    rope([(p,0,.054),(p*.93,.006,.09),(p*.96,.018,.114-.005*abs(ii-1))],[.009,.008,.006],tone,6)
                oval((.026,0,.036),(.014,.015,.037),tone,(.4,.27,0),10,6)
            else:oval((0,0,.081),(.029,.019,.03),tone,n=7,lat=5)
            hand=commit(label+'  •  relaxed hand',fore)
            hand.location=(0,0,.284)
            hand.rotation_euler=(.01*s,.057*s,.4*s)
            limbs[s]=(thigh,calf,foot,arm,fore)
        def gait(ph,s):
            p=(ph+(0 if s==1 else .5))%1
            if mode=='stoop':
                return V((s*.139,.122*s,.078)),0
            if not walking:
                return V((s*.118,.088*s,.078)),0
            # A world-space point of the sole remains stationary through stance.
            # First rotate down from the heel. Rise from the toe on push-off.
            u=(p-.6)/.40
            travel=stride*(.30-p+easy(u))
            pitch=radians(13)*(1-easy(p/.093)+easy((u-.72)/.28))
            pitch-=radians(35)*easy((p-.465)/.155)*(1-easy((u-.138)/.59))
            axis=V((0,-.058 if pitch>=0 else .192,-.078))
            pivot=axis-Euler((pitch,0,0)).to_matrix()@axis
            dz=.081*sin(pi*max(0,u))**2
            return pivot+V((s*(.090+.017*sin(pi*max(0,u))),travel,.078+dz)),pitch
        def pelvis(ph):
            if mode=='stoop':return V((.026,-.11,.709))
            if not walking:return V((.016,0,.871))
            return V((.029*cos(tau*(ph-.245)),0,.868-.019*cos(2*tau*(ph-.064))))
        def bones(ph,s):
            pos=pelvis(ph)
            spin=.047*cos(tau*ph) if walking else 0
            hip=pos+V((s*.089,s*spin*.14,0))
            ankle,pitch=gait(ph,s)
            knee=joint(hip,ankle,V((s*.10,1,.02)),.442,.425)
            return hip,knee,ankle,pitch
        # One continuous rippling garment from the sash to just below the knee.
        # Advance the weighted hem behind the leg swing. Calculate each pleat
        # from the local bent thigh/shin envelope so knees remain underneath.
        rows=13 if near else 7
        width=54 if near else 21
        hem=.32 if near else (.47 if gardener else .36)
        def drapery(ph):
            hip=pelvis(ph)
            out=[]
            legs={s:bones(ph-.023,s) for s in (-1,1)}
            for j in range(rows+1):
                u=j/rows
                z=mix(hip.z+.111,hem,u)
                centers=[]
                for s in (-1,1):
                    a,b,c,_=legs[s]
                    if z<b.z:a,b=b,c
                    v=max(0,min(1,(a.z-z)/max(.02,a.z-b.z)))
                    centers.append(a.lerp(b,v))
                row=[]
                for i in range(width):
                    theta=tau*i/width
                    c=cos(theta);q=sin(theta)
                    pulse=sin(tau*(ph-.136)-3*theta)*u**2
                    pleat=((.013*sin(theta*14+u*.58+pulse*.45)+.006*sin(theta*22-u*1.36)+.005*cos(theta*9+u*1.62))*(.495+.79*u)) if near else .009*sin(theta*9)
                    # Left-right interpolation avoids intersecting the knees when they cross.
                    blend=.5+.5*max(-1,min(1,1.52*c))
                    target=centers[0].lerp(centers[1],blend)
                    envelope=easy(u/.32)*.91
                    x=hip.x+(.143+.126*(1-(1-u)**1.57)+pleat)*c
                    x+=u*.36*(target.x-hip.x-.085*c)+.019*u*pulse
                    y=(.106+.126*(1-(1-u)**2)+pleat)*q+target.y*envelope
                    y-=.029*u*u
                    tail=max(0,-q)**4
                    y-=tail*u*u*(.036+.018*sin(tau*ph+theta))
                    zz=z+u*u*(.012*sin(theta*5+ph*tau)+.012*cos(3*theta+.32)+.015*pulse)+.003*pleat
                    row.append((x,y,zz))
                out.append(row)
            return out
        cycles=16 if near else 10
        # Absolute shape keys interpolate the sampled gait with a smooth seam.
        def keyed_cloth(ob,getcoords):
            ob.shape_key_add(name='Neutral folds')
            sk=ob.data.shape_keys
            sk.use_relative=False
            for i in range(-1,cycles+2):
                key=ob.shape_key_add(name='Drape %02d'%i,from_mix=False)
                key.interpolation='KEY_CATMULL_ROM'
                xyz=[c for p in getcoords(i/cycles) for c in p]
                key.data.foreach_set('co',xyz)
            # A cyclic linear time track prevents reversing through a full
            # garment cycle during sub-frame motion-blur samples at the seam.
            for u in [0.,1.]:
                sk.eval_time=20+10*cycles*u
                sk.keyframe_insert('eval_time',frame=1+period*(u-shift))
            for layer in sk.animation_data.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for point in fc.keyframe_points:point.interpolation='LINEAR'
                            fc.modifiers.new('CYCLES')
        def skirt_coords(p):
            rings=drapery(p)
            return [v for r in rings for v in r]+[v for r in trim_rows(rings) for v in r]
        def trim_rows(r):
            if not near:return []
            out=[]
            for d in (.074,.173,.247,.305):
                out.append([(v[0]*1.004,v[1]*1.008,v[2]*(1-d)+w[2]*d) for v,w in zip(r[-1],r[-2])])
            # Above is not sufficient at oblique folds. Bias outward slightly.
            return [[(x*(1-d)+x2*1.013*d,y*(1-d)+y2*1.013*d,z) for (x,y,z),(x2,y2,z2) in zip(row,r[-2])] for row,d in zip(out,(.074,.173,.247,.305))]
        rings=drapery(shift)
        band(rings,jama,False,True)
        if near:band(trim_rows(rings),[edging,trim,edging],False)
        skirt=commit(label+'  •  pleated hem',base)
        if walking:keyed_cloth(skirt,skirt_coords)
        # A woven patka hangs from the side of the knot. Add a light cotton
        # shoulder drape to the visitors nearest the gate.
        if near:
            def scarf_rows(ph):
                rows=[]
                center=pelvis(ph)
                for j in range(23):
                    t=j/22
                    z=center.z+.154-.437*t
                    sway=.023*sin(tau*(ph-.33*t))+.018*sin(2*tau*ph-2.4*t)
                    x=center.x-.13-.137*t**.66-.019*t*t
                    y=.088-.142*t-.116*t*t+sway*t
                    rows.append([(x-.014*cos(k*pi/4)-.023*sin(t*pi)+.009*sin(8*t+ph*tau),y+(.016*k-.04)*cos(t*.87),z+.004*sin(k*2+t)) for k in range(6)])
                return rows
            def cloth_strip(rr,material):
                k=len(rr[0]);n=len(vs)
                for j,row in enumerate(rr):
                    vs.extend(row)
                    if not j:continue
                    for i in range(k-1):
                        a=n+(j-1)*k+i
                        add((a,a+1,a+1+k,a+k),material(i,j))
            cloth_strip(scarf_rows(shift),lambda i,j:trim if j in [19,21] or i in [0,4] else patka)
            sash=commit(label+'  •  flying patka',base)
            keyed_cloth(sash,lambda phase:[v for row in scarf_rows(phase) for v in row])
            def shawl_rows(ph):
                p=pelvis(ph)
                raw=[]
                side=1 if manner==1 else -1
                for j in range(25):
                    t=j/24
                    wave=sin(tau*ph+2*t)
                    wind=sin(tau*ph-5*t+.4)
                    x=side*(.12-.107*t+.044*sin(4*t)+.016*wind*t*t)
                    y=-.05-.132*easy(4*t)-.126*t**3+.032*t*t*wave
                    z=.524-(.745 if manner==1 else .609)*t
                    rr=[]
                    for k in range(10):
                        u=k/9
                        droop=.018*sin(4*u+2*t)+.018*sin(tau*ph+u)*t**2
                        rr.append((x+(.147+.067*t)*(u-.5),y+.011*sin(5*pi*u+2*t),z+droop))
                    raw.append(rr)
                return raw
            cloth_strip(shawl_rows(shift),lambda i,j:edging if j in [21,23] or i in [0,8] else (patka if manner==1 else ivory))
            shawl=commit(label+'  •  light cotton shawl',body)
            keyed_cloth(shawl,lambda phase:[v for row in shawl_rows(phase) for v in row])
        if mode=='rest':
            # Small gathered posy carried in the gardener's hand.
            fore=limbs[1][4]
            for i in range(8):
                angle=tau*i/8
                u=.068*cos(angle);v=.068*sin(angle)
                rope([(-.29*u,.081,-.032),(0,0,0),(u,-.133,v+.064)],.004,leaf,5)
                oval((u,-.141,v+.064),(.033,.035,.035),[saffron,rose,rust][i%3],n=8,lat=5)
            flowers=commit(label+'  •  hand-tied blossoms',fore)
            flowers.location=(0,0,.327)
        def gesture(t,on,off):
            return easy((t-on)/.84)*(1-easy((t-off)/.93))
        for f in range(-3,246,1 if near else 4):
            t=(f-1)/24
            ph=((f-1)/period+shift)%1
            pulse=cos(tau*ph)
            signal=gesture(t,1.35,3.95)+.5*gesture(t,6.1,7.4)
            rejoin=gesture(t,2.48,5.04)+.64*gesture(t,7.10,8.02)
            breath=.47*t+shift*3
            pos=pelvis(ph)
            if walking:
                lean=-.071+.014*sin(2*tau*ph+.19)
                turn=.109*pulse
                roll=.026*sin(tau*ph)
                view=(-.629*signal if manner==1 else .508*rejoin) if near else .226*sin(breath)
            elif mode=='stoop':
                lean=-1.106+.132*cos(2.34*t)
                turn=.197*sin(t*1.12)
                roll=.052*sin(t*1.06)
                view=.19*cos(1.31*t+.42)
            else:
                lean=-.014+.019*sin(1.38*t+shift)-(.234+.096*sin(t) if mode=='rest' else 0)
                turn=.063*sin(breath)
                roll=.027*cos(t*1.09+shift)
                view=.282*sin(breath)+.147*sin(.93*t)
            R=Euler((lean,roll,turn))
            frame(body,'location',pos,f)
            frame(body,'rotation_euler',R,f)
            nod=.06*sin(t*2.9+shift)*rejoin if near else .035*sin(t*.8)
            frame(head,'rotation_euler',(.025-.59*lean+nod if mode!='stoop' else .32,-.54*roll,view-.68*turn),f)
            for s in (-1,1):
                thigh,calf,foot,arm,fore=limbs[s]
                hip,knee,ankle,pitch=bones(ph,s)
                if walking or f==-3:
                    pose(thigh,hip,knee,f,.442)
                    pose(calf,knee,ankle,f,.425)
                    frame(foot,'location',ankle,f)
                    frame(foot,'rotation_euler',(pitch,0,-.053*s),f)
                a=pos+R.to_matrix()@V((s*.177,0,.466))
                if walking:
                    q=V((s*.073,.044-.199*s*pulse,-.564+.029*abs(pulse)))
                    b=a+q
                    if near and manner==1 and s==1:
                        tgt=V((.349+.052*sin(t*4.3),.303+.044*sin(t*2.2),-.111+.052*cos(t*3.4)))
                        b=a+q.lerp(tgt,signal)
                    if near and manner==2 and s==-1:
                        b=a+q.lerp(V((.06,.292,-.309-.05*sin(t*1.22))),.87*rejoin)
                elif mode=='stoop':
                    b=a+V((s*.087,.124+.18*sin(1.46*t+s),-.537+.062*sin(s+2.34*t)))
                elif mode=='rest':
                    b=pos+V((s*.171,.331,.183+.068*sin(t*1.72+s)))
                elif manner==3:
                    b=pos+V((s*.058,.23,.132+.024*sin(t*.89)))
                elif s==1:
                    b=a+V((.048+.073*sin(t),.248,-.274+.151*sin(.89*t+shift)))
                else:
                    b=a+V((-.061,-.057,-.553))
                delta=b-a
                if delta.length>.59:b=a+delta.normalized()*.59
                elbow=joint(a,b,V((.41*s,-.82,-.72)),.307,.286)
                pose(arm,a,elbow,f,.307)
                pose(fore,elbow,b,f,.286)
        if walking:
            for f in [-6,1,240,247]:
                d=(f-1)/period*stride*size
                frame(base,'location',(x-sin(yaw)*d,y+cos(yaw)*d,zbase),f)
            for layer in base.animation_data.action.layers:
                for st in layer.strips:
                    for bag in st.channelbags:
                        for fc in bag.fcurves:
                            for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        return base

    visitor('01  /  A conversation in passing',-5.66,-314.85,0,1.006,(rust,ivory,plum,linen,saffron),
            .33,34,1.166,'walk',True,1)
    visitor('02  /  Listening',-4.62,-314.62,.006,.953,(ivory,rust,red,slate,saffron),
            .12,31,1.14,'walk',True,2)
    visitor('03  /  Gathering blossoms',6.57,-311.3,-1.52,.971,(linen,ivory,moss,linen,soil),
            .14,mode='stoop',manner=2)
    visitor('04  /  Resting by the border',6.188,-309.87,-2.33,.932,(sage,red,soil,linen,moss),
            .78,mode='rest',manner=1)
    visitor('05  /  Beside the water',4.205,-299.48,1.26,.96,(teal,saffron,plum,ivory,linen),
            .37,mode='pause',manner=3)
    visitor('06  /  The elder',4.977,-298.5,2.33,1.015,(linen,ivory,indigo,linen,saffron),
            .56,mode='pause',manner=3)
    visitor('07  /  Arrival from the far terrace',-5.39,-281.7,pi-.017,.953,(indigo,linen,rust,ivory,saffron),
            .12,35,1.06,manner=1)
    visitor('08  /  Into the avenue',5.67,-276.2,0,.926,(plum,ivory,teal,linen,red),.83,32,1.112,manner=3)
    visitor('09  /  Into the avenue',4.82,-275.36,.003,.969,(linen,slate,rust,ivory,plum),.41,35,1.153,manner=0)
    visitor('10  /  At the water channel',-4.11,-266.72,-1.84,1.002,(saffron,ivory,rust,linen,red),.59,mode='pause',manner=3)
    visitor('11  /  At the water channel',-4.69,-267.85,-.68,.936,(ivory,indigo,saffron,slate,teal),.74,mode='pause',manner=1)
    # Distant groups share geometry, with separate rotations and static gestures.
    def cluster(x,y,angle,sz,name):
        parent=empty(name)
        parent.location=(x,y,.158);parent.rotation_euler.z=angle
        parent.scale=(sz,)*3
        return parent
    prototypes=[]
    for i,(robe,hat,belt) in enumerate([(linen,red,slate),(teal,ivory,soil),(rust,linen,indigo),(sage,slate,rust)]):
        for s in (-1,1):
            rope([(s*.092,s*.09,.05),(s*.095,.04,.43),(s*.074,0,.872)],(.04,.069,.088),ivory,7)
            oval((s*.092,s*.09+.043,.048),(.044,.128,.05),shoe,n=7,lat=5)
            rope([(s*.17,0,1.32),(s*.212,.033,1.08),(s*(.043 if i%2==0 else .236),.191,.97 if i%2==0 else .876)],(.071,.054,.043),robe,8)
        stack([(.369,.236,.213),(.895,.151,.127),(1.06,.147,.113),(1.29,.179,.128),(1.374,.168,.089),(1.41,.064,.071)],robe,12,.007)
        stack([(.96,.154,.136),(1.041,.15,.124)],belt,10)
        oval((0,.02,1.511),(.091,.096,.143),skin,n=9)
        oval((0,0,1.624),(.122,.137,.092),hat,n=11)
        oval((0,.072,1.448),(.066,.073,.063),beard,n=9)
        prototypes.append(commit('Along the walk   •   '+str(i+1)))
    placements=[(6.16,-254.71,1.34),(5.4,-254.17,-2.56),(-5.59,-245.9,.96),(-4.73,-244.68,.04),
        (4.49,-234.69,2.56),(5.27,-235.71,.28),(6.05,-235.3,1.24),(-5.93,-223.7,.03),(-6.15,-223.12,-.24)]
    for j,(x,y,a) in enumerate(placements):
        ob=prototypes[j%len(prototypes)]
        if j>=len(prototypes):ob=ob.copy();coll.objects.link(ob)
        ob.parent=cluster(x,y,a,.925+.066*sin(j*7.1),'Distance   •   '+str(j+1))
    # Gardeners' collection baskets and terracotta water pots.
    for i in range(8):
        z=.036+i*.031
        winding((0,0,z),(.154+.013*i,.154+.013*i),.017,reed if i%3 else cane,n=29)
    for i in range(20):
        a=i*tau/20
        rope([(.15*cos(a),.15*sin(a),.02),(.247*cos(a),.247*sin(a),.26)],.009,cane,5)
    rope([(.24*cos(t*pi/22),0,.241+.231*sin(t*pi/22)) for t in range(23)],.014,cane,7)
    oval((0,0,.169),(.202,.204,.105),leaf,n=14)
    rng=random.Random(35464)
    for j in range(96):
        a=rng.random()*tau;r=rng.random()**.5*.204
        oval((r*cos(a),r*sin(a),.246+.041*rng.random()-.47*r*r),(.027,.027,.021),rng.choice([rust,rose,saffron,leaf,ivory]),n=6,lat=4)
    basket=commit('Malis   •   cane basket of flowers')
    basket.location=(6.28,-310.72,.155)
    stack([(0,.086,.086),(.055,.145,.145),(.166,.192,.192),(.259,.17,.17),(.31,.083,.083),(.37,.078,.078),(.39,.093,.093)],clay,22)
    winding((0,0,.385),(.093,.093),.014,clay,n=25)
    winding((0,0,.268),(.162,.162),.009,wet,n=24)
    jar=commit('Malis   •   terracotta pot')
    jar.location=(6.379,-311.976,.155)
    return coll
